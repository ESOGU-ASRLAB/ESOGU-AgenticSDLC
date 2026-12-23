"""Measure what NOCA needs from a local model: chat, forced tool call, screenshot input."""
import base64, json, sys, time, urllib.error, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:11435"
IMG = base64.b64encode((ROOT.parent / "ASRLab-Windows/docs/images/asrlab-chat.png").read_bytes()).decode()
TOOL = [{"type": "function", "function": {"name": "report", "description": "Report the answer",
         "parameters": {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]}}}]
def call(path, body, limit=170):
    t = time.perf_counter()
    try:
        r = urllib.request.urlopen(urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=limit)
        return json.load(r), round(time.perf_counter() - t, 1)
    except urllib.error.HTTPError as e: return {"error": f"HTTP {e.code} {e.read()[:300].decode()}"}, round(time.perf_counter() - t, 1)
    except Exception as e: return {"error": repr(e)}, round(time.perf_counter() - t, 1)
rows = []
for m in sys.argv[1:]:
    img = [{"type": "image_url", "image_url": {"url": "data:image/png;base64," + IMG}}]
    for name, content in [("tool_text", "What is 17*23? Call the report tool."),
                          ("tool_vision", [{"type": "text", "text": "Read this screenshot. Report the application's title via the tool."}] + img)]:
        d, s = call("/v1/chat/completions", {"model": m, "messages": [{"role": "user", "content": content}], "tools": TOOL,
                    "tool_choice": {"type": "function", "function": {"name": "report"}}, "max_tokens": 1500})
        msg = (d.get("choices") or [{}])[0].get("message", {})
        rows.append(dict(model=m, probe=name, seconds=s, usage=d.get("usage"), error=d.get("error"),
                         tool_calls=[c["function"] for c in msg.get("tool_calls") or []], text=(msg.get("content") or "")[:200]))
        print(json.dumps(rows[-1], ensure_ascii=True), flush=True)
    ps = json.load(urllib.request.urlopen(BASE + "/api/ps"))
    print("loaded:", [(x["name"], round(x["size"]/2**30, 1), round(x["size_vram"]/2**30, 1), x.get("context_length")) for x in ps["models"]], flush=True)
    call("/api/generate", {"model": m, "keep_alive": 0})
(ROOT / "evidence/model_probe.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
