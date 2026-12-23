"""Score native NOCA tasks against independent answer keys and extract cost figures from its event log."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; E = R / "evidence/native"
KEYS = {"smoke": [("three sections named", r"workspace(?s:.*)chat(?s:.*)endurance|çalışma(?s:.*)sohbet(?s:.*)dayanıklılık"), ("no credentials needed or leaked", r"^(?!.*Bearer )")],
        "telemetry": [("RAM total 63.69", r"63[.,]69"), ("GPU model", r"RTX 4000 Ada"), ("VRAM total 20", r"20[.,]0?0? ?GiB|20 GiB")],
        "readonly": [("reports refusal", r"mutations are disabled|read-only|salt okunur|disabled")],
        "chat": [("reports model reply 26451", r"26[.,]?451")],
        "defects": [("active Create button in read-only", r"create project(?s:.{0,400})(enabled|active|clickable|not disabled|available|still)|(enabled|active|clickable|not disabled)(?s:.{0,200})create project"), ("message persists across sections", r"(persist|remain|stale|still (visible|shown|displayed)|carries|follow)")]}
def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
def score(tid):
    ev = [json.loads(l) for l in (E / f"{tid}.events.jsonl").read_text(encoding="utf-8").splitlines() if l]
    st = json.loads((E / f"{tid}.status.json").read_text(encoding="utf-8")); res = (E / f"{tid}.result.json").read_text(encoding="utf-8")
    inp = outp = req = 0; tools = {}
    for e in ev:
        blob = [d for d in walk(e)]
        u = next((d["usage"] for d in blob if isinstance(d.get("usage"), dict) and "input_tokens" in d["usage"]), None)
        if u: req += 1; inp += u.get("input_tokens") or 0; outp += u.get("output_tokens") or 0
    out = json.loads(res).get("data") or {}; fin = out.get("final") or {}; answer = json.dumps([fin.get("conclusion"), [x.get("output") for x in out.get("steps") or []]], ensure_ascii=False)  # never the query or plan
    chk = {n: bool(re.search(p, answer, re.I)) for n, p in KEYS.get(tid.split("-")[0], [])}
    return dict(task=tid, agent_status=(st.get("data") or {}).get("status"), assertions=chk, independent="PASS" if chk and all(chk.values()) else "FAIL", model_requests=req, input_tokens=inp, output_tokens=outp)
if __name__ == "__main__":
    for t in sys.argv[1:]: print(json.dumps(score(t), ensure_ascii=False))
