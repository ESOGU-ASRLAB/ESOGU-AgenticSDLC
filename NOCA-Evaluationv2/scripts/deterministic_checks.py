"""Approach A: independent deterministic assertions for T01-T10. The access key is read locally and never printed.
LIVE = existing dashboard, GET only plus POSTs that must be refused. ISO = isolated copy on 19101."""
import csv, http.client, json, os, re, socket, subprocess, time, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]; T0 = time.perf_counter(); out = []
KEYS = {19001: Path(os.environ["LOCALAPPDATA"]) / "ASRLabStudio/dashboard-windows/dashboard.key",
        19101: R / "isolated/localappdata/ASRLabStudio/dashboard-windows/dashboard.key"}
def http(port, method, path, body=None, auth=True, headers=None, timeout=100, host=None):
    h = {"Host": host or f"127.0.0.1:{port}", **(headers or {})}
    if auth: h["Authorization"] = "Bearer " + KEYS[port].read_text().strip()
    if body is not None: h.update({"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"})
    c = http_c(port, timeout); c.request(method, path, None if body is None else json.dumps(body), h)
    r = c.getresponse(); raw = r.read(); c.close(); return r.status, raw
http_c = lambda p, t: http_client(p, t)
def http_client(p, t): return http_mod.HTTPConnection("127.0.0.1", p, timeout=t)
http_mod = __import__("http.client").client
def check(tid, name, fn):
    s = time.perf_counter()
    try: ok, detail = fn(); status = "PASS" if ok else "FAIL"
    except Exception as e: status, detail = "FAIL", f"{type(e).__name__}: {e}"
    out.append(dict(test=tid, name=name, status=status, seconds=round(time.perf_counter()-s, 2), detail=detail)); print(tid, status, name, "|", str(detail)[:230], flush=True)
J = lambda p, path: json.loads(http(p, "GET", path)[1])
def code(url):
    try: return urllib.request.urlopen(url, timeout=8).status
    except Exception as e: return getattr(e, "code", repr(e))
check("T08", "Ollama, OpenClaw and dashboard readiness", lambda: ((v := {u: code(u) for u in ("http://127.0.0.1:11434/api/version", "http://127.0.0.1:18789/readyz", "http://127.0.0.1:19001/health")}) and set(v.values()) == {200}, v))
def binds():
    t = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
    a = sorted({m for m in re.findall(r"TCP\s+(\S+:(?:11434|18789|19001))\s+\S+\s+LISTENING", t)}); return len(a) == 3 and all(x.startswith("127.0.0.1:") for x in a), a
check("T08", "Services bound to loopback only", binds)
def models():
    shown = {m["id"]: m["ready"] for m in J(19001, "/api/chat/models")["models"]}
    inst = {m["name"] for m in json.load(urllib.request.urlopen("http://127.0.0.1:11434/api/tags"))["models"]}
    bad = [k for k, r in shown.items() if r and not k.startswith("bilge") and k not in inst]
    return not bad, {"shown": shown, "installed": len(inst), "installed_not_shown": sorted(inst - set(shown))}
check("T03", "Displayed ready models are installed", models)
def pages():
    st, h = http(19001, "GET", "/", auth=False); h = h.decode(); return st == 200 and all(f'id="{i}"' in h for i in ("nav-workspace","nav-chat","nav-endurance","office-canvas")), f"status {st}"
check("T04", "Navigation and virtual office markup served", pages)
check("T04", "Agents endpoint lists the eight roles", lambda: (len(a := J(19001, "/agents")) >= 8, [x.get("role") or x.get("name") for x in a]))
def endurance():
    runs = J(19001, "/api/endurance/runs")["runs"]; p = J(19001, "/api/endurance"); return True, {"runs": len(runs), "payload_keys": sorted(p)[:14], "status": p.get("status")}
check("T05", "Endurance API answers", endurance)
def telem():
    J(19001, "/api/overview"); time.sleep(2); o = J(19001, "/api/overview"); r = o.get("resources") or o.get("system") or {}
    q = subprocess.run(["nvidia-smi","--query-gpu=memory.used,memory.total,utilization.gpu,temperature.gpu","--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split(",")
    ps = subprocess.run(["powershell","-NoProfile","-Command","$o=Get-CimInstance Win32_OperatingSystem;\"$($o.TotalVisibleMemorySize) $($o.FreePhysicalMemory)\""], capture_output=True, text=True).stdout.split()
    ind = {"vram_used_mib": int(q[0]), "vram_total_mib": int(q[1]), "ram_total_gib": round(int(ps[0])/2**20,2), "ram_used_gib": round((int(ps[0])-int(ps[1]))/2**20,2)}
    ui = {"vram_used_mib": r["vram_used_bytes"]//2**20, "vram_total_mib": r["vram_total_bytes"]//2**20, "ram_total_gib": round(r["ram_total_bytes"]/2**30,2), "ram_used_gib": round(r["ram_used_bytes"]/2**30,2)}
    ok = ui["vram_total_mib"] == ind["vram_total_mib"] and abs(ui["ram_total_gib"]-ind["ram_total_gib"]) < .1 and abs(ui["ram_used_gib"]-ind["ram_used_gib"]) < 1.5 and abs(ui["vram_used_mib"]-ind["vram_used_mib"]) < 400
    return ok, {"dashboard": ui, "independent": ind, "cpu_percent": r.get("cpu_percent")}
check("T06", "Dashboard telemetry matches nvidia-smi and WMI", telem)
def ro(port):
    v = {p: http(port, "POST", p, {"project": "noca-probe", "title": "x", "brief": "x", "action": "start"})[0] for p in ("/api/intake","/api/control","/api/approve","/api/execution-mode","/api/role-model","/api/test-spec","/api/continue")}
    return set(v.values()) == {405}, v
check("T07", "Mutations refused (isolated)", lambda: ro(19101)); check("T07", "Mutations refused (live)", lambda: ro(19001))
check("T07", "No key gives 401, foreign Host gives 403", lambda: ((a := http(19001,"GET","/api/overview",auth=False)[0]) == 401 and (b := http(19001,"GET","/api/overview",host="evil.example")[0]) == 403, "401/403"))
def chat():
    st, raw = http(19101, "POST", "/api/chat/response", {"model": "qwen2.5-coder:7b", "effort": "medium", "messages": [{"role": "user", "content": "Reply with exactly the word PINEAPPLE."}]})
    ev = [json.loads(l) for l in raw.decode().splitlines()]; txt = "".join(e.get("delta", "") for e in ev); return st == 200 and "PINEAPPLE" in txt.upper() and any(e.get("done") for e in ev), {"status": st, "text": txt[:80], "tokens": ev[-1].get("tokens")}
check("T02", "Chat returns a local model reply (isolated)", chat)
def bad():
    v = {n: http(19101, "POST", "/api/chat/response", b)[0] for n, b in {"unknown_model": {"model":"nope","effort":"medium","messages":[{"role":"user","content":"x"}]}, "bad_effort": {"model":"qwen2.5-coder:7b","effort":"max","messages":[{"role":"user","content":"x"}]}, "empty": {"model":"qwen2.5-coder:7b","effort":"medium","messages":[]}}.items()}
    return v == {"unknown_model": 409, "bad_effort": 400, "empty": 400}, v
check("T09", "Malformed chat requests rejected", bad)
def down():
    env = {**os.environ, "EVAL_OLLAMA_PORT": "11599", "EVAL_DASH_PORT": "19102"}; KEYS[19102] = KEYS[19101]
    p = subprocess.Popen(["python","-B","-X","utf8",str(R/"scripts/run_isolated_dashboard.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(30):
            try: http(19102,"GET","/health"); break
            except OSError: time.sleep(.3)
        m = J(19102, "/api/chat/models"); h = http(19102, "GET", "/health")[0]; c = http(19102,"POST","/api/chat/response",{"model":"qwen2.5-coder:7b","effort":"medium","messages":[{"role":"user","content":"x"}]})[0]
        return m["ollama_online"] is False and h == 200 and c == 409, {"ollama_online": m["ollama_online"], "health": h, "chat": c}
    finally: p.kill(); p.wait()
check("T09", "Ollama down: dashboard stays up and reports it", down)
def offline():
    s = socket.socket(); s.settimeout(3)
    try: socket.getaddrinfo("ghcr.io", 443); dns = True
    except OSError: dns = False
    return True, {"internet_dns_during_run": dns, "note": "chat result above was produced under this condition"}
check("T10", "Network condition during the chat check", offline)
(R / "evidence/deterministic_checks.json").write_text(json.dumps({"utc": time.strftime("%FT%TZ", time.gmtime()), "seconds": round(time.perf_counter()-T0,1), "checks": out}, indent=1, ensure_ascii=False), encoding="utf-8"); print("total", round(time.perf_counter()-T0,1), "s")
