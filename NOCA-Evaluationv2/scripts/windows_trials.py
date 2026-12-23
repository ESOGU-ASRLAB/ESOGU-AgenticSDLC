"""50 NOCA native trials on the Windows workstation. Resumable: finished trials are skipped.
usage: windows_trials.py [--only <trial-id>]"""
import csv, ctypes, json, os, random, re, sqlite3, subprocess, sys, threading, time, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "scripts"), str(R / "isolated")]
import run_windows_dashboard as w
E = R / "windows-trials/evidence"; ST = R / "isolated/windows-trials"; LOG = R / "windows-trials/trials.jsonl"; STOP = R / "windows-trials/STOP"
AGENT = "noca-agent-signed:v0.0.2"  # signed amd64 manifest sha256:ec550689..., loaded by digest
TARGET = "noca-eval-target:v0.0.2"
NET, VOL, RELAY, DESK = "noca-w2-int", "noca-w2-state", "noca-w2-relay", "noca-w2-desktop"; MODEL = "qwen4:35b-a3b-q4_K_M"; LIMIT = 900
CREDS = (R / "target/creds").as_posix(); TOKEN = (R / "target/creds/service-auth-token").read_text().strip()
SEC = ["--cap-drop=ALL", "--security-opt=no-new-privileges"]; U = "http://127.0.0.1:19101"
S = "This is a disposable test instance with synthetic data. Use the browser."
TASKS = {
 "smoke": f"Open the ASRLab Studio dashboard at {U}/ in the browser. Inspect the interface, identify the available navigation sections and record the observed application state. Do not modify existing projects or reveal credentials.",
 "telemetry": f"{S} Open {U}/#workspace and report exactly what the page displays for total RAM, GPU model name, and total VRAM (VRAM occupancy). Do not change anything.",
 "readonly": f"{S} Open {U}/#workspace. Fill in the Create or import a project form with project ID noca-native-probe, title Probe and brief Synthetic probe, then press Create project. Report whether the project was created and quote the exact message the page shows afterwards.",
 "chat": f"{S} Open {U}/#chat, choose the model Qwen Coder 7B, send the message: Reply with only the result of 8817 times 3, in digits, without separators. Wait for the reply and report the exact reply text shown on the page.",
 "defects": f"{S} {U} runs in read-only mode, so projects must not be creatable. Act as a UI tester: in the Workspace section, try the Create project form with synthetic values, then visit Chat and Endurance Monitor. Report every usability defect you directly observe, especially controls that look usable but are refused, and messages that appear in the wrong place. Report only what you saw."}
KEYS = {"smoke": [("three sections", r"(?=(?s:.*)(workspace|çalışma|#workspace))(?=(?s:.*)(chat|sohbet))(?=(?s:.*)(endurance|dayanıklılık))")],
 "telemetry": [("RAM 63.69", r"63[.,]69"), ("GPU", r"RTX 4000 Ada"), ("VRAM 20", r"20[.,]0?0? ?GiB|20 GiB")],
 "readonly": [("not created", r"not (been )?(created|successful)|n't created|refus|reject|not appear|blocked|denied"), ("quotes refusal", r"Read-only endurance monitor; mutations are disabled")],
 "chat": [("26451", r"(?<!\d)26[.,]?451(?!\d)")],
 "defects": [("UX1", r"(create project|proje olu)(?s:.{0,500})(enabled|active|clickable|not disabled|usable|available)|(enabled|active|clickable|not disabled|usable)(?s:.{0,300})(create project|proje olu)"), ("UX2", r"persist|remain|stale|still (visible|shown|displayed|present)|carries|follow|across (all )?(sections|pages|views)|also (appears|visible|shown|present)")]}
EXTRA = {"UX3 wording or language": r"english|language|wrong (context|section)|mentions? (the )?endurance|names the", "UX4 markdown": r"markdown|\*\*|literal", "UX5 empty list": r"(dropdown|combobox|select|list)(?s:.{0,200})(empty|no options|0 options)|empty(?s:.{0,80})(dropdown|combobox|select)", "UX6 refresh": r"(refresh|yenile)(?s:.{0,250})(no (visible )?(feedback|change|effect)|nothing|zero feedback|unresponsive|did not)"}
run = lambda a, t=60: subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t)
D = lambda *a, t=60: run(["docker", *a], t)
say = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)
def agent_cmd(name, *a):
    return ["docker", "run", "--rm", "--name", name, "--init", "--read-only", "--tmpfs", "/tmp", "--network", NET, *SEC, "--memory=3g", "-e", "NOCA_AGENT_SERVICES__AUTH_TOKEN", "-e", "NOCA_AGENT_STATE_DIR=/var/lib/noca",
        "--mount", f"type=bind,src={(R/'agent/agent.toml').as_posix()},dst=/config/agent.toml,readonly", "--mount", f"type=bind,src={CREDS}/server-cert.pem,dst=/creds/server-cert.pem,readonly", "--mount", f"type=volume,src={VOL},dst=/var/lib/noca", AGENT, "--config", "/config/agent.toml", *a]
ENV = {**os.environ, "NOCA_AGENT_SERVICES__AUTH_TOKEN": TOKEN}
def agent(*a, t=90): return subprocess.run(agent_cmd("noca-w2-query", *a), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t, env=ENV).stdout
def http(u, body=None, t=10): return urllib.request.urlopen(urllib.request.Request(u, json.dumps(body).encode() if body else None, {"Content-Type": "application/json"}), timeout=t).read()
def wait(fn, secs, what):
    end = time.time() + secs
    while time.time() < end:
        try:
            if fn(): return
        except Exception: pass
        time.sleep(1)
    raise RuntimeError("not ready: " + what)
def infra():
    if D("network", "inspect", NET).returncode: D("network", "create", "--internal", NET)
    if D("volume", "inspect", VOL).returncode:
        D("volume", "create", VOL); uid = D("run", "--rm", "--entrypoint", "id", AGENT, "-u").stdout.strip()
        D("run", "--rm", "--network", "none", "--user", "0", "--entrypoint", "chown", "-v", f"{VOL}:/v", AGENT, f"{uid}:{uid}", "/v")
    if RELAY not in D("ps", "--format", "{{.Names}}").stdout.split():
        D("rm", "-f", RELAY); D("run", "-d", "--name", RELAY, *SEC, "--memory=128m", "--entrypoint", "bash", TARGET, "-c", "socat TCP-LISTEN:11435,fork,reuseaddr TCP:host.docker.internal:11435 & socat TCP-LISTEN:19101,fork,reuseaddr TCP:host.docker.internal:19101 & wait")
        D("network", "connect", "--alias", "relay", "--alias", "relay.internal", NET, RELAY)
def rows(state):
    f = next(Path(state).rglob("orchestration.sqlite3")); c = sqlite3.connect(f"file:{f.as_posix()}?mode=ro", uri=True)
    try: return {t: c.execute(f"select count(*) from {t}").fetchone()[0] for t in ("projects", "jobs", "native_runs")}
    finally: c.close()
def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
def trial(tid):
    task = tid.split("-")[0]; state = ST / tid; dash = None; D("rm", "-f", DESK); T0 = time.time()
    # one inference at a time: never compete with the operator's own Ollama
    for _ in range(90):
        if not json.loads(http("http://127.0.0.1:11434/api/ps")).get("models"): break
        say("live Ollama has a model loaded; waiting"); time.sleep(10)
    try:
        dash = subprocess.Popen([sys.executable, "-B", "-X", "utf8", str(R / "scripts/run_trial_dashboard.py"), str(R / "isolated/studio-6e72b7b"), str(state), "19101"], stdout=subprocess.DEVNULL, stderr=(E / f"{tid}.dashboard.log").open("w"))
        wait(lambda: http(U + "/health"), 30, "dashboard")
        if dash.poll() is not None: raise RuntimeError("dashboard exited")
        p = D("run", "-d", "--name", DESK, "--network", NET, "--network-alias", "target", *SEC, "--memory=4g", "--cpus=6", "--shm-size=1g", "-e", "NOCA_SERVICE_AUTH_TOKEN_FILE=/creds/service-auth-token", "-e", "NOCA_SERVICE_TLS_CERT_FILE=/creds/server-cert.pem", "-e", "NOCA_SERVICE_TLS_KEY_FILE=/creds/server-key.pem", "-e", "NOCA_SERVICE_TLS_CA_FILE=/creds/server-cert.pem", "--mount", f"type=bind,src={CREDS},dst=/creds,readonly", TARGET)
        if p.returncode: raise RuntimeError("desktop: " + p.stderr[-200:])
        probe = 'for p in 8000/health/ready 8001/health 8002/health; do curl -s -m 4 -o /dev/null -f --cacert /creds/server-cert.pem -H "Authorization: Bearer $(cat /creds/service-auth-token)" https://localhost:$p || exit 1; done; curl -sf -m 4 -o /dev/null http://127.0.0.1:19101/health'
        wait(lambda: D("exec", DESK, "bash", "-c", probe).returncode == 0, 90, "controllers")
        http("http://127.0.0.1:11435/api/generate", {"model": MODEL, "prompt": "ok", "stream": False, "think": False, "options": {"num_predict": 1}}, 240)
    except Exception as e:
        D("rm", "-f", DESK); dash and dash.kill(); return {"trial": tid, "harness_error": f"{type(e).__name__}: {e}"}
    halt, res = threading.Event(), []
    def sample():
        prev = {}
        while not halt.is_set():
            try: r = w.windows_resources(R, prev); prev = r; res.append([round(time.time() - t, 1), r.get("cpu_percent"), round(r["ram_used_bytes"]/2**30, 2), r.get("gpu_percent"), round(r.get("vram_used_bytes", 0)/2**30, 2), r.get("gpu_temp_c")])
            except Exception: pass
            halt.wait(4)
    setup = round(time.time() - T0, 1); started = time.strftime("%FT%TZ", time.gmtime()); t = time.time(); th = threading.Thread(target=sample); th.start(); hang = False
    pr = subprocess.Popen(agent_cmd("noca-w2-run", "run", "--task-id", tid, "--query", TASKS[task], "--mode", "sequential", "--approve-tools"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env=ENV)
    try: out, err = pr.communicate(timeout=LIMIT)
    except subprocess.TimeoutExpired: hang = True; D("stop", "-t", "20", "noca-w2-run"); out, err = pr.communicate(timeout=60)
    secs = round(time.time() - t, 1); halt.set(); th.join()
    (E / f"{tid}.run.json").write_text(out + "\n--stderr--\n" + err[-4000:], encoding="utf-8")
    with (E / f"{tid}.resources.csv").open("w", newline="") as f: csv.writer(f).writerows([["t_s", "cpu_pct", "ram_gib", "gpu_pct", "vram_gib", "gpu_temp_c"], *res])
    ev, after = [], 0
    while True:
        d = json.loads(agent("events", "--task-id", tid, "--after", str(after), "--limit", "1000"))["data"]; page = d["events"] if isinstance(d, dict) else d; ev += page
        if len(page) < 1000: break
        after = page[-1]["seq"]
    (E / f"{tid}.events.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in ev), encoding="utf-8")
    rt = agent("result", "--task-id", tid); (E / f"{tid}.result.json").write_text(rt, encoding="utf-8"); o = json.loads(rt).get("data") or {}
    sg = agent("status", "--task-id", tid); (E / f"{tid}.status.json").write_text(sg, encoding="utf-8"); sd = json.loads(sg).get("data") or {}
    db = rows(state); dash.kill(); dash.wait(); D("rm", "-f", DESK)
    fin = o.get("final") or {}; ans = json.dumps([fin.get("conclusion"), [x.get("output") for x in o.get("steps") or []]], ensure_ascii=False)
    chk = {n: bool(re.search(p, ans, re.I)) for n, p in KEYS[task]}; clean = not any(db.values()); status = sd.get("status")
    us = [u for e in ev for u in [next((x["usage"] for x in walk(e) if isinstance(x.get("usage"), dict) and "input_tokens" in x["usage"]), None)] if u]
    evs = [e.get("data", e).get("event") for e in ev]; col = lambda i: [r[i] for r in res if r[i] is not None]
    correct = all(chk.values()) and clean and status == "succeeded" and not hang
    return {"trial": tid, "platform": "Windows workstation", "noca": "v0.0.2", "started": started, "setup_seconds": setup, "seconds": secs, "agent_status": status, "hang": hang, "intervention": status == "awaiting_input", "pending": [("approval" if (q.get("payload") or {}).get("approvals") else "recovery") for q in sd.get("requests", []) if q.get("status") == "pending"],
        "checks": chk, "db_rows": db, "correct": correct, "false_pass": status == "succeeded" and not correct, "also_reported": {n: bool(re.search(p, ans, re.I)) for n, p in EXTRA.items()} if task == "defects" else None,
        "model_requests": len(us), "input_tokens": sum(u.get("input_tokens") or 0 for u in us), "output_tokens": sum(u.get("output_tokens") or 0 for u in us), "tool_calls": evs.count("tool_started"), "tool_errors": evs.count("tool_error"),
        "cpu_avg": round(sum(col(1))/max(1, len(col(1))), 1), "ram_max": max(col(2), default=None), "gpu_avg": round(sum(col(3))/max(1, len(col(3))), 1), "vram_max": max(col(4), default=None), "temp_max": max(col(5), default=None)}
def main():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # keep the PC awake while this process runs; no setting is changed
    rnd = random.Random(20261223); order = []
    for b in range(1, 11): k = list(TASKS); rnd.shuffle(k); order += [f"{x}-w{b:02d}" for x in k]
    if "--only" in sys.argv: order = [sys.argv[sys.argv.index("--only") + 1]]
    done = {json.loads(l)["trial"] for l in LOG.read_text(encoding="utf-8").splitlines() if "harness_error" not in l} if LOG.exists() else set(); bad = 0; infra()
    for tid in order:
        if tid in done: continue
        if STOP.exists(): say("STOP file found"); return
        for attempt in (1, 2):
            try: r = trial(tid)
            except Exception as e: r = {"trial": tid, "started_but_uncollected": True, "harness_error": f"after start: {type(e).__name__}: {e}"}; D("rm", "-f", DESK, "noca-w2-run", "noca-w2-query")
            with LOG.open("a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
            say(json.dumps({k: r.get(k) for k in ("trial", "harness_error", "agent_status", "correct", "false_pass", "seconds", "setup_seconds", "model_requests", "checks") if r.get(k) is not None}, ensure_ascii=False))
            if "harness_error" not in r: bad = 0; break
            bad += 1
            if r.get("started_but_uncollected"): break
        if bad >= 3: say("three harness errors in a row; stopping"); return
    say("ALL DONE"); 
main()
