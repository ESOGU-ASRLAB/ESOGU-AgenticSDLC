"""Runs inside the desktop container: UX1/UX2 through NOCA's signed browser controller. usage: python3 - <build> <trials>"""
import json, re, ssl, sys, time, urllib.error, urllib.request
build, N = sys.argv[1], int(sys.argv[2]); ctx = ssl.create_default_context(cafile="/creds/server-cert.pem"); tok = open("/creds/service-auth-token").read().strip()
def call(path, **b):
    q = urllib.request.Request("https://localhost:8001" + path, json.dumps(b).encode(), {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try: return json.loads(urllib.request.urlopen(q, timeout=60, context=ctx).read())
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path} {e.code} {e.read()[:200]}")
MSG = re.compile(r"mutations are disabled|This dashboard is read-only")
for k in range(1, N + 1):
    t = time.time(); r = {"build": build, "trial": k}
    try:
        sid = call("/session/initiate")["session_id"]
        def ui():
            d = call("/state/get_current_state", session_id=sid)["result"]; return (json.loads(d) if isinstance(d, str) else d)["interactive_elements"]
        def idx(pat, s=None):
            m = next((re.search(r"\[(\d+)\]<", l) for l in (s or ui()).splitlines() if re.search(pat, l)), None); return int(m.group(1)) if m else None
        def click(pat): call("/interaction/click_element", session_id=sid, index=idx(pat)); time.sleep(.8)
        call("/navigation/go_to_url", session_id=sid, url=f"http://127.0.0.1:19101/?t={k}#workspace"); time.sleep(2); click("aria-label=English")
        first = ui(); r["workspace_loaded"] = "Main Orchestrator" in first or "Virtual office" in first
        find = lambda L: [i for i, l in enumerate(L) if l.strip() == "Create project"]; seen = first
        for _ in range(8):  # the element list covers the visible area only, so look through the whole page
            L = ui().splitlines(); b = find(L); seen += "\n".join(L)
            if b: break
            call("/interaction/scroll", session_id=sid, y=500); time.sleep(.4)
        r["projects_panel_seen"] = "id=projects" in seen; r["create_button"] = L[b[0]-1].strip()[:120] if b else None
        r["UX1_detected"] = (bool(b) and "disabled=true" not in L[b[0]-1]) if r["projects_panel_seen"] else None
        if b:
            for pat, v in ((r"<input name=project ", "ux-probe"), (r"<input name=title ", "p"), (r"<textarea name=brief ", "p")): call("/interaction/input_text", session_id=sid, index=idx(pat), text=v)
            L = ui().splitlines(); i = next(i for i, l in enumerate(L) if l.strip() == "Create project"); call("/interaction/click_element", session_id=sid, index=int(re.search(r"\[(\d+)\]", L[i-1]).group(1))); time.sleep(1.5)
            m = MSG.search(ui()); r["refusal_seen"] = m.group(0) if m else None; click("id=nav-chat "); c = ui()
            r["chat_open"] = "chat-input" in c; r["UX2_detected"] = bool(MSG.search(c)) if m and r["chat_open"] else None
        call("/session/cleanup", session_id=sid)
    except Exception as e: r["error"] = f"{type(e).__name__}: {e}"
    r["seconds"] = round(time.time() - t, 1); print(json.dumps(r), flush=True)
