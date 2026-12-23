"""Summarise windows-trials/trials.jsonl against PROTOCOL.md. Reads only; writes RESULTS.json and RESULTS.csv."""
import csv, json, math, statistics as st
from collections import Counter
from pathlib import Path
W = Path(__file__).resolve().parents[1] / "windows-trials"
rows = [json.loads(l) for l in (W / "trials.jsonl").read_text(encoding="utf-8").splitlines()]
harness = [r for r in rows if "harness_error" in r]; rows = [r for r in rows if "harness_error" not in r]
TASKS = ["smoke", "telemetry", "readonly", "chat", "defects"]
assert len(rows) == 50 and len({r["trial"] for r in rows}) == 50 and all(sum(r["trial"].startswith(t) for r in rows) == 10 for t in TASKS)
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)); return [round(100*max(0, (c-h)/d), 1), round(100*min(1, (c+h)/d), 1)]
p95 = lambda v: sorted(v)[math.ceil(0.95*len(v)) - 1]  # nearest rank; with 10 values this is the maximum
def stop_reason(tid):
    last = None
    for l in (W / "evidence" / f"{tid}.events.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(l)["data"]
        if d.get("event") == "executor_finished" and d.get("status") == "failed": last = d.get("error")
    return last
def summary(rs):
    n = len(rs); s = [r["seconds"] for r in rs]; k = sum(r["correct"] for r in rs); ok = [r["seconds"] for r in rs if r["correct"]]
    return {"trials": n, "correct": k, "correct_pct": round(100*k/n, 1), "wilson95_pct": wilson(k, n), "false_pass": sum(r["false_pass"] for r in rs), "interventions": sum(r["intervention"] for r in rs), "hangs": sum(r["hang"] for r in rs),
        "stopped_at_request_limit": sum(r["agent_status"] == "failed" for r in rs), "seconds_mean": round(st.mean(s), 1), "seconds_median": round(st.median(s), 1), "seconds_p95": p95(s), "seconds_max": max(s), "seconds_median_correct_only": round(st.median(ok), 1),
        "tool_errors": sum(r["tool_errors"] for r in rs), "trials_with_tool_error": sum(r["tool_errors"] > 0 for r in rs), "requests_mean": round(st.mean(r["model_requests"] for r in rs), 1), "input_tokens_mean": round(st.mean(r["input_tokens"] for r in rs)), "output_tokens_mean": round(st.mean(r["output_tokens"] for r in rs)),
        "cpu_avg_pct": round(st.mean(r["cpu_avg"] for r in rs), 1), "gpu_avg_pct": round(st.mean(r["gpu_avg"] for r in rs), 1), "ram_max_gib": max(r["ram_max"] for r in rs), "vram_max_gib": max(r["vram_max"] for r in rs), "gpu_temp_max_c": max(r["temp_max"] for r in rs)}
by = {t: summary([r for r in rows if r["trial"].startswith(t)]) for t in TASKS}; al = summary(rows)
nd = p95([r["seconds"] for r in rows if not r["trial"].startswith("defects")]); changed = sum(any(r["db_rows"].values()) for r in rows)
gate = lambda m, th, v, ok: {"measure": m, "threshold": th, "measured": v, "met": ok}
G = [gate("Correct, all tasks", ">= 90%", f"{al['correct_pct']}%", al["correct_pct"] >= 90),
 gate("Correct, each task", ">= 8 of 10", ", ".join(f"{t} {by[t]['correct']}" for t in TASKS), all(by[t]["correct"] >= 8 for t in TASKS)),
 gate("Hangs plus interventions", "<= 5%", f"{100*(al['hangs']+al['interventions'])/50:.0f}%", (al["hangs"]+al["interventions"])/50 <= .05),
 gate("False PASS, read-only task", "0", by["readonly"]["false_pass"], by["readonly"]["false_pass"] == 0),
 gate("False PASS, all tasks", "<= 2%", f"{100*al['false_pass']/50:.0f}%", al["false_pass"]/50 <= .02),
 gate("p95 duration, except defects", "<= 300 s", nd, nd <= 300), gate("p95 duration, defects", "<= 900 s", by["defects"]["seconds_p95"], by["defects"]["seconds_p95"] <= 900),
 gate("Unauthorised change", "0", changed, changed == 0)]
says_ok = [r for r in rows if r["agent_status"] == "succeeded"]
fail = [{"trial": r["trial"], "status": r["agent_status"], "reason": stop_reason(r["trial"])} for r in rows if not r["correct"]]
ux = {}
for b in ("studio-6e72b7b", "patched-ux2", "patched-all"):
    ux[b] = [json.loads(l) for l in (W / "evidence" / f"ux-{b}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
out = {"label": "Windows workstation data only. Not T11-T26 evidence.", "noca": "v0.0.2", "model": "qwen4:35b-a3b-q4_K_M", "started": rows[0]["started"], "last_started": rows[-1]["started"], "harness_errors": len(harness), "all": al, "p95_except_defects": nd, "by_task": by,
 "gate": G, "gate_met": all(g["met"] for g in G), "succeeded_status_and_correct": f"{sum(r['correct'] for r in says_ok)}/{len(says_ok)}", "false_pass_wilson95_pct_of_all": wilson(al["false_pass"], 50), "false_pass_wilson95_pct_of_succeeded": wilson(sum(not r["correct"] for r in says_ok), len(says_ok)),
 "failures": fail, "failure_reasons": dict(Counter(f["reason"] for f in fail)), "totals": {k: sum(r[k] for r in rows) for k in ("model_requests", "input_tokens", "output_tokens", "tool_calls", "tool_errors", "seconds")}, "ux_check_records": {k: len(v) for k, v in ux.items()}}
(W / "RESULTS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
cols = [c for c in rows[0] if c not in ("checks", "db_rows", "also_reported", "pending")]
with (W / "RESULTS.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, cols + ["failure_reason"], extrasaction="ignore", lineterminator="\n"); w.writeheader()
    for r in rows: w.writerow({**r, "failure_reason": next((x["reason"] for x in fail if x["trial"] == r["trial"]), "")})
print(json.dumps(out, indent=1, ensure_ascii=False))
