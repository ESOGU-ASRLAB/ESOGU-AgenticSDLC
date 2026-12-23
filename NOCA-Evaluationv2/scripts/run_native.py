"""Run one NOCA native-agent task with resource sampling. usage: run_native.py <task-id> <limit-seconds> <query> [--gate|--collect]
--gate leaves approvals on (the task must pause before acting). Without it, tools are pre-approved for this disposable target."""
import csv, json, os, subprocess, sys, threading, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "isolated")); import run_windows_dashboard as w
tid, limit, q = sys.argv[1], int(sys.argv[2]), sys.argv[3]; gate = "--gate" in sys.argv; E = R / "evidence/native"; E.mkdir(exist_ok=True)
BASH = r"C:\Program Files\Git\bin\bash.exe"
def agent(*a, t=60): return subprocess.run([BASH, str(R / "scripts/stack.sh"), "agent", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t)
stop, rows = threading.Event(), []
def sample():
    prev = {}
    while not stop.is_set():
        r = w.windows_resources(R, prev); prev = r
        rows.append([round(time.time() - T, 1), r.get("cpu_percent"), round(r["ram_used_bytes"]/2**30, 2), r.get("gpu_percent"), round(r.get("vram_used_bytes", 0)/2**30, 2), r.get("gpu_temp_c")]); stop.wait(3)
T = time.time(); th = threading.Thread(target=sample); th.start(); note = "finished"
CN = f"noca-eval-run-{tid}"
if "--collect" in sys.argv: note = "collected after the runner had exited; no resource samples"
else:
    proc = subprocess.Popen([BASH, str(R / "scripts/stack.sh"), "agent", "run", "--task-id", tid, "--query", q, "--mode", "sequential", *([] if gate else ["--approve-tools"])],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env={**os.environ, "NOCA_RUN_NAME": CN})
    try: out, err = proc.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        # Stopping only the client leaves the container alive, and it holds NOCA's runner lock.
        note = "stopped by harness limit"; subprocess.run(["docker", "stop", "-t", "20", CN], capture_output=True); out, err = proc.communicate(timeout=60)
    (E / f"{tid}.run.json").write_text(out + "\n--stderr--\n" + err[-4000:], encoding="utf-8")
stop.set(); th.join(); secs = round(time.time() - T, 1)
if "--collect" not in sys.argv:
  with (E / f"{tid}.resources.csv").open("w", newline="") as f: csv.writer(f).writerows([["t_s","cpu_pct","ram_gib","gpu_pct","vram_gib","gpu_temp_c"], *rows])
ev, after = [], 0
while True:
    d = json.loads(agent("events", "--task-id", tid, "--after", str(after), "--limit", "1000").stdout)["data"]; page = d["events"] if isinstance(d, dict) else d
    ev += page
    if len(page) < 1000: break
    after = page[-1]["seq"]
(E / f"{tid}.events.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in ev), encoding="utf-8")
res = agent("result", "--task-id", tid).stdout; (E / f"{tid}.result.json").write_text(res, encoding="utf-8"); st = json.loads(agent("status", "--task-id", tid).stdout)
(E / f"{tid}.status.json").write_text(json.dumps(st, indent=1), encoding="utf-8")
mx = lambda i: max((r[i] for r in rows if r[i] is not None), default=None); av = lambda i: round(sum(v := [r[i] for r in rows if r[i] is not None]) / max(1, len(v)), 1)
print(json.dumps({"task": tid, "note": note, "seconds": secs, "events": len(ev), "cpu_avg": av(1), "ram_max": mx(2), "gpu_avg": av(3), "gpu_max": mx(3), "vram_max": mx(4), "temp_max": mx(5)}))
print("STATUS", json.dumps(st.get("data") or st.get("error"))[:1500]); print("RESULT", res[:3500])
