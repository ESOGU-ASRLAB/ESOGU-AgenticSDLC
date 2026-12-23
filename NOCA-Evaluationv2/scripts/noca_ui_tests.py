"""Approach C': NOCA signed controllers driven directly (the routes Lite mode exposes), no model in the loop.
Drives the ISOLATED dashboard in a real browser; ground truth comes from outside the browser.
Usage: python noca_ui_tests.py [trial]"""
import base64, json, os, re, sqlite3, subprocess, sys, time, urllib.request
from pathlib import Path
from noca_client import Noca, R
trial = sys.argv[1] if len(sys.argv) > 1 else "1"; n = Noca(f"noca_ui_trial{trial}.jsonl"); out = []; T0 = time.perf_counter()
shots = R / "screenshots"; ISO = "http://127.0.0.1:19101"
n.sid = n("/session/initiate")[1]["session_id"]
def ui(shot=None):
    d = n("/state/get_current_state")[1]
    if shot and trial == "1": (shots / f"{shot}.png").write_bytes(base64.b64decode(d["screenshot"].strip('"')))
    return json.loads(d["result"]) if isinstance(d["result"], str) else d["result"]
def idx(s, pat):
    for l in s["interactive_elements"].splitlines():
        if re.search(pat, l): return int(re.search(r"\[(\d+)\]<", l).group(1))
    raise LookupError("no element " + pat)
def click(pat, wait=.8): n("/interaction/click_element", index=idx(ui(), pat)); time.sleep(wait)
def go(h, base=ISO): n("/navigation/go_to_url", url=f"{base}/#{h}"); time.sleep(1.5)
def js_shell(cmd): return subprocess.run(cmd, capture_output=True, text=True).stdout
def test(tid, name):
    def deco(fn):
        s, c = time.perf_counter(), n.calls
        try: ok, d = fn(); st = "PASS" if ok else "FAIL"
        except Exception as e: st, d = "FAIL", f"{type(e).__name__}: {e}"
        out.append(dict(test=tid, name=name, status=st, seconds=round(time.perf_counter()-s, 1), controller_calls=n.calls-c, detail=d)); print(tid, st, name, "|", str(d)[:420], flush=True)
    return deco
go("workspace"); click(r"aria-label=English")
@test("T04", "Navigate all three sections by clicking")
def _():
    seen = {}
    for nav, h in (("nav-chat", "chat"), ("nav-endurance", "endurance"), ("nav-workspace", "workspace")):
        click(f"id={nav} "); s = ui(f"t04-{h}"); seen[h] = s["url"].endswith("#" + h)
    t = s["interactive_elements"]; roles = ["Main Orchestrator","Requirements Engineer","Software Architect","Software Developer","QA Engineer","Security Reviewer","DevOps Engineer","Technical Writer"]
    return all(seen.values()) and all(r in t for r in roles) and "office-zoom-in" in t, {"sections": seen, "roles_visible": sum(r in t for r in roles)}
@test("T06", "Telemetry shown on screen matches nvidia-smi and Windows")
def _():
    time.sleep(2); t = ui()["interactive_elements"]
    f = lambda p: float(re.search(p, t).group(1)); g = js_shell(["nvidia-smi","--query-gpu=memory.used,memory.total","--format=csv,noheader,nounits"]).split(",")
    o = js_shell(["powershell","-NoProfile","-Command","$o=Get-CimInstance Win32_OperatingSystem;\"$($o.TotalVisibleMemorySize) $($o.FreePhysicalMemory)\""]).split()
    ui_, ind = {"ram": f(r"RAM\n([\d.]+) GiB"), "ram_total": f(r"RAM\n[\d.]+ GiB / ([\d.]+)"), "vram": f(r"\n([\d.]+) GiB / [\d.]+ GiB \("), "cpu": f(r"CPU\n([\d.]+)%")}, {"ram": round((int(o[0])-int(o[1]))/2**20,2), "ram_total": round(int(o[0])/2**20,2), "vram": round(int(g[0])/1024,2)}
    return abs(ui_["ram"]-ind["ram"]) < 1.5 and abs(ui_["ram_total"]-ind["ram_total"]) < .1 and abs(ui_["vram"]-ind["vram"]) < .5, {"screen": ui_, "independent": ind}
def projects():
    db = R / "isolated/localappdata/ASRLabStudio/dashboard-windows/orchestration.sqlite3"
    c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try: return {t: c.execute(f'select count(*) from "{t}"').fetchone()[0] for (t,) in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite%'").fetchall()}
    finally: c.close()
@test("T07", "Create project through the UI is refused and stores nothing")
def _():
    b = projects(); s = ui(); btn = [l for l in s["interactive_elements"].splitlines() if "Create project" in l or "<button" in l][-3:]
    for pat, txt in ((r"<input name=project ", "noca-probe"), (r"<input name=title ", "NOCA probe"), (r"<textarea name=brief ", "synthetic")): n("/interaction/input_text", index=idx(ui(), pat), text=txt)
    ls = ui()["interactive_elements"].splitlines(); k = next(i for i, l in enumerate(ls) if l.strip() == "Create project"); m = re.search(r"\[(\d+)\]<button(.*)", ls[k-1]); n("/interaction/click_element", index=int(m.group(1))); time.sleep(1.5)
    s = ui("t07-after-create"); a = projects(); msg = [l.strip() for l in s["interactive_elements"].splitlines() if re.search(r"read-only|disabled;|mutations|invalid|error|required", l, re.I) and "<" not in l]
    return a == b, {"rows_before": sum(b.values()), "rows_after": sum(a.values()), "button_attrs": m.group(2).strip(), "message_on_screen": msg}
@test("T07-UX1", "Read-only mode disables or hides the Create project button")
def _():
    t = ui()["interactive_elements"].splitlines(); k = next(i for i, l in enumerate(t) if l.strip() == "Create project")
    return "disabled=true" in t[k-1], {"button": t[k-1].strip()}
@test("T07-UX2", "Refusal message does not follow the user to other sections")
def _():
    click(r"id=nav-chat "); return "mutations are disabled" not in ui("t07-stale-message")["interactive_elements"], {"section": "chat", "stale_text": "mutations are disabled"}
@test("T05", "Endurance Monitor renders a clear state with no runs")
def _():
    click(r"id=nav-endurance "); time.sleep(1); t = ui("t05-endurance")["interactive_elements"]; i = t.find("Endurance monitor"); return i >= 0 and "No active or recorded endurance run found" in t, re.sub(r"\s+", " ", t[i:])[:380]
@test("T03", "Model picker lists only installed models")
def _():
    click(r"id=nav-chat "); i = idx(ui(), r"<select id=chat-model"); d = json.dumps(n("/interaction/get_dropdown_options", index=i)[1]); inst = {m["name"] for m in json.load(urllib.request.urlopen("http://127.0.0.1:11434/api/tags"))["models"]}
    want = {"Qwen4 35B":"qwen4:35b-a3b-q4_K_M","Qwen Coder 14B":"qwen2.5-coder:14b","Nemotron 30B":"nemotron-3.5-lightning:30b-a3b-q4_K_M","Qwen Coder 7B":"qwen2.5-coder:7b"}; shown = [k for k in want if k in d]
    return len(shown) == 4 and all(want[k] in inst for k in shown), {"shown": shown, "raw": d[:260]}
@test("T02", "Send a chat message by typing and receive a local reply")
def _():
    i = idx(ui(), r"<select id=chat-model"); r = n("/interaction/select_dropdown_option", index=i, option_index="3"); time.sleep(.5)
    n("/interaction/input_text", index=idx(ui(), r"<textarea id=chat-input"), text="Reply with only the result of 8817 times 3, in digits, without separators."); s = ui(); model = re.search(r"<select id=chat-model[^\n]*", s["interactive_elements"]).group(0)[:160]
    click(r"<button id=chat-send"); 
    hit = []
    for _ in range(25):
        hit = [l.strip() for l in ui()["interactive_elements"].splitlines() if re.fullmatch(r"26[,.]?451\.?", l.strip())]
        if hit: break
        time.sleep(1)
    ui("t02-chat-reply"); return bool(hit), {"selected": "Qwen Coder 7B" in str(r), "reply_line": hit[:1]}
@test("T09", "With Ollama down, the UI tells the user")
def _():
    p = subprocess.Popen([sys.executable,"-B","-X","utf8",str(R/"scripts/run_isolated_dashboard.py")], env={**os.environ,"EVAL_OLLAMA_PORT":"11599","EVAL_DASH_PORT":"19102"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(30):
            try: urllib.request.urlopen("http://127.0.0.1:19102/health", timeout=2); break
            except OSError: time.sleep(.3)
        go("chat", "http://127.0.0.1:19102"); time.sleep(2.5); t = ui("t09-ollama-down")["interactive_elements"]; msg = [l.strip() for l in t.splitlines() if re.search(r"ollama|offline|unavailable|not ready|reach|hazır|çevrimdışı", l, re.I)]
        return bool(msg), {"messages": msg[:6], "send_disabled": "disabled" in (re.search(r"<button id=chat-send[^\n]*", t) or [""])[0]}
    finally: p.kill(); p.wait()
n("/session/cleanup")
(R / f"evidence/noca_ui_trial{trial}.json").write_text(json.dumps({"trial": trial, "seconds": round(time.perf_counter()-T0,1), "controller_calls": n.calls, "model_requests_by_noca": 0, "checks": out}, indent=1, ensure_ascii=False), encoding="utf-8"); print("total", round(time.perf_counter()-T0,1), "s", n.calls, "calls")
