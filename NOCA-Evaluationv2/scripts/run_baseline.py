"""Run the ASRLab unittest suites in parallel, each in its own disposable source copy.

Modes: native = plain Windows Python; shim = the fcntl adapter that the ASRLab Windows
launcher itself installs. Standard library only. Usage: python run_baseline.py [workers]
"""
import concurrent.futures as cf, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence" / "baseline"
TREES = ["agenticsdlc", "studio-6e72b7b"]
SUITES = ["tests.test_endurance_monitor", "tests.test_native_endurance", "tests.test_native_platform",
          "tests.test_linux_controller", "tests.test_downstream", "tests.test_sandbox_policy", "ported"]
LIMIT = 55
SHIM = ("import sys,runpy;sys.path.insert(0,{launcher!r});import run_windows_dashboard as w;"
        "w.install_windows_lock_adapter();sys.path.insert(0,'.');sys.argv={argv!r};"
        "runpy.run_module('unittest',run_name='__main__',alter_sys=True)")

def run(job):
    tree, suite, mode = job
    args = ["discover", "-s", "tests/ported", "-v"] if suite == "ported" else [suite, "-v"]
    work = Path(tempfile.mkdtemp(prefix="asrlab-base-"))
    try:
        shutil.copytree(ROOT / "isolated" / tree, work / "src")
        cmd = [sys.executable, "-B", "-X", "utf8"]
        cmd += ["-m", "unittest", *args] if mode == "native" else [
            "-c", SHIM.format(launcher=str(ROOT / "isolated"), argv=["unittest", *args])]
        env = {**os.environ, "LOCALAPPDATA": str(work / "local")}
        start = time.perf_counter()
        try:
            p = subprocess.run(cmd, cwd=work / "src", env=env, stdin=subprocess.DEVNULL, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=LIMIT)
            text, code = p.stdout + p.stderr, p.returncode
        except subprocess.TimeoutExpired as e:
            text = "".join(x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "") for x in (e.stdout, e.stderr))
            code = "TIMEOUT"
        secs = round(time.perf_counter() - start, 2)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    log = OUT / f"{tree}__{suite}__{mode}.log"
    log.write_text(text, encoding="utf-8")
    ran = re.search(r"^Ran (\d+) test", text, re.M)
    tail = re.search(r"^(OK|FAILED)(?: \((.*)\))?\s*$", text, re.M)
    counts = {k: int(v) for k, v in re.findall(r"([\w ]+)=(\d+)", tail.group(2) or "")} if tail else {}
    counts = {k.strip(): v for k, v in counts.items()}
    n = int(ran.group(1)) if ran else 0
    bad = counts.get("failures", 0) + counts.get("errors", 0)
    return dict(tree=tree, suite=suite, mode=mode, exit=code, ran=n, failures=counts.get("failures", 0),
                errors=counts.get("errors", 0), skipped=counts.get("skipped", 0),
                passed=max(0, n - bad - counts.get("skipped", 0)), seconds=secs, log=log.name,
                error_lines=sorted(set(re.findall(r"^(?:\w+\.)*\w*(?:Error|Exception)\b.*", text, re.M)))[:12])

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(t, s, m) for t in TREES for s in SUITES for m in ("native", "shim")]
    with cf.ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as pool:
        rows = list(pool.map(run, jobs))
    (OUT / "summary.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    for r in rows:
        print(f"{r['tree'][:12]:12} {r['suite']:30} {r['mode']:6} exit={r['exit']} ran={r['ran']} pass={r['passed']} "
              f"fail={r['failures']} err={r['errors']} skip={r['skipped']} {r['seconds']}s")
        for e in r["error_lines"][:4]: print("      ", e[:170])
