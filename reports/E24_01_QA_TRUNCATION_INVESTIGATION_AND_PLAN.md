# ASRLab — Read-Only Investigation of Paused Workload `e24-t1248z-01-metadata` & Post-Endurance Improvement Plan

**Scope:** Strictly read-only investigation during live 24-hour endurance baseline `endurance-24h-20261204T1248Z`.  
**Live Impact:** Zero live configuration changes, zero service restarts, zero SQLite mutations, zero budget resets.

---

## 1. Executive Findings

1. **Root Cause of `e24-t1248z-01-metadata` Pause (`qa_test_spec` Truncation):**
   - `main`, `requirements` (+ Architect cross-review), and `architect` (+ QA & Security cross-review) all passed on `qwen4:35b-a3b-q4_K_M` on Attempt 1.
   - Both pre-Developer `qa_test_spec` attempts hit the fixed **`4,096`-token output cap** (`done_reason: "length"`), consuming `0` thinking tokens (`think: false` verified in `native_worker.py:1808`), while leaving **`> 9,300` actual context tokens unused** inside the `16,384`-token window.
   - **Attempt 2 reused the exact same `4,096`-token budget** and produced **38 verbose test methods** (up from 36 on Attempt 1), truncating mid-method again.
2. **CRITICAL BLOCKING FINDING — Will Paused Workload #1 Block Workloads #2–#6?**
   - **Worker Queue (`asrlab-native-worker.service`):** **NO** — `Workflow.ready()` filters `WHERE j.status='READY' AND r.control='ACTIVE'`, so `e24-t1248z-01-metadata` (`control='PAUSED'`) does **not** block the worker (`ACTIVE READY rows: []`, `queue_depth: 0`).
   - **Running Endurance Scheduler (`asrlab-endurance-24h.service`):** **YES — IT WILL BLOCK ALL 5 REMAINING WORKLOADS (`02-summarizer` through `06-repair`)** in the currently running baseline unless explicitly authorized to fix/restart:
     - `orchestrator/native_worker.py:2180` writes `encoded({**update, "qa_test_spec_prep": True, "model": model})` inside `usage(update)`, so line 2225's cleanup (`"qa_test_spec_prep": False`) is silently overwritten back to `True` in SQLite `native_turn_usage` (while `inference.json` on disk correctly writes `false`).
     - `orchestrator/native_endurance.py:322` treats `up.get("request_active") or up.get("qa_test_spec_prep")` in the 4 most recent `native_turn_usage` rows as an active execution—even when `request_active == False` and `request_terminal_state == "completed"`.
     - `orchestrator/native_endurance.py:480` (`evaluate_safety_gates`) rejects workload dispatch whenever `wf.get("active_execution") is not None` with reason `"active_job_running"`.
     - Live read-only simulation of `evaluate_safety_gates` against `SUMMARY.json` returned: `{"ok": false, "reasons": ["active_job_running"], "thermal_triggered": false}`.
     - Per baseline preservation instructions, the running endurance job has **not** been modified or restarted; this defect is documented for post-endurance remediation (or operator decision).

---

## 2. Exact Token, Context & Timing Measurements (`e24-t1248z-01-metadata`)

| Metric | Attempt 1 (`turns/qa_test_spec/1`) | Attempt 2 (`turns/qa_test_spec/2`) | Reference `qwen4-sdlc-01` Att 2 (Passed) |
| :--- | :---: | :---: | :---: |
| Model | `qwen4:35b-a3b-q4_K_M` | `qwen4:35b-a3b-q4_K_M` | `qwen4:35b-a3b-q4_K_M` |
| Context Window (`num_ctx`) | `16,384` | `16,384` | `16,384` |
| Requested / Effective Output Budget (`num_predict`) | `4,096` / `4,096` | `4,096` / `4,096` *(unchanged)* | `4,096` / `4,096` |
| Estimated Prompt Tokens | `4,186` | `4,238` | — |
| Actual Prompt Tokens (`prompt_eval_count`) | `2,927` (`0` cached) | `2,959` (`2,415` cached) | `2,965` |
| Actual Completion Tokens (`eval_count`) | `4,096` | `4,096` | `4,038` *(58 tokens from cliff)* |
| Thinking Tokens (`think: false`) | `0` | `0` | `0` |
| Actual Total Context Used | `7,023 / 16,384` (`42.9%`) | `7,055 / 16,384` (`43.1%`) | `7,003 / 16,384` (`42.7%`) |
| Actual Unused Context Headroom | `9,361` tokens | `9,329` tokens | `9,381` tokens |
| Conservative Remaining Headroom (`context_budget`) | `8,102` tokens | `8,050` tokens | — |
| `done_reason` / Truncated | `length` / `True` | `length` / `True` | `stop` / `False` |
| Visible Output Size | `15,936` chars (`36` `test_*` methods) | `15,890` chars (`38` `test_*` methods) | `35` `test_*` methods |
| Prompt Eval / Generation / Total Duration | `9.38s` / `119.54s` / `128.96s` | `2.41s` / `120.56s` / `123.04s` | `116.47s` total |
| Measured Generation Throughput | `34.26 tok/s` | `33.98 tok/s` | `~34.7 tok/s` |
| Timeout Policy (`total` / `inactivity`) | `375s` / `110s` (`34%` used) | `375s` / `110s` (`33%` used) | `375s` / `110s` |

---

## 3. Feasibility Analysis

### 3.1 Adaptive QA Output Token Budget (`4096 → 8192` on Truncation)
- **Context Safety:** Completely feasible within `16,384` tokens. With estimated prompt `~4,240` tokens (actual `~2,960`) and `min_prompt_reserve_tokens = 1,024`, clamping retry output to `min(8192, context_window - estimated_prompt - safety_margin)` grants up to `8,192` output tokens while leaving `~3,952` estimated (`~5,232` actual) tokens of safety margin.
- **Timeout Safety:** At Qwen4's measured `~34.0 tok/s`, a full `8,192`-token generation takes `~241s` + `~3–10s` prompt eval = `~245–251s`—comfortably inside `375s` total timeout (or `450s` if scaled linearly with `num_predict`). For slower local models (e.g., `qwen2.5-coder:14b`), `model_timeout_policy` already provisions `600s+` and scales transport/total limits proportionally.
- **VRAM / RAM Safety:** KV cache is already sized for `num_ctx = 16,384`; raising `num_predict` from `4,096 → 8,192` adds **zero** VRAM or RAM allocation overhead.
- **File-Size Bound Caveat (`MAX_SOURCE = 32 KiB`):** At `~3.9 bytes/token`, `8,192` tokens equals `~31.9 KiB`, which sits right against `Workflow.bind_test_spec`'s `32,768`-byte limit (`native_worker.py:240`). A practical retry cap of `6,144`–`7,168` tokens (or `8,192` paired with compact test guidance so generated `test_file` stays `< 28 KiB`) avoids hitting `MAX_SOURCE` on JSON unescaping.

### 3.2 Compact / Bounded Acceptance Test Specifications
- **Highly feasible and high-leverage:** `build_qa_test_spec_prompt` (`native_worker.py:2116-2144`) currently enforces only a lower bound (`>= 3 test_* methods`) with no upper bound or style guidance. Consequently, Qwen4 generated 36–38 individual test methods with repetitive per-test docstrings and duplicated setup code.
- Adding explicit bounded-specification rules—e.g., targeting **12–20 concise, high-signal `test_*` methods**, shared `setUp` helpers, `self.subTest(...)` loops for validation matrices, no redundant multi-line docstrings on trivial tests, and explicit truncation-recovery feedback instructing consolidation—will cut typical QA test specs from `~4,100+` tokens down to `~1,800–2,800` tokens while preserving full requirement coverage and 100% red-phase rigor.

---

## 4. Proposed Post-Endurance Improvement Plan (Deferred Until After 24h Baseline Completes)

1. **P0 — Fix Stale `qa_test_spec_prep` Flag & Endurance Active-Execution Detection:**
   - `orchestrator/native_worker.py:2180`: Change `{**update, "qa_test_spec_prep": True, "model": model}` to `{"qa_test_spec_prep": True, "model": model, **update}` so `final_counts` (`"qa_test_spec_prep": False`) persists properly to SQLite `native_turn_usage`.
   - `orchestrator/native_endurance.py:322`: Only treat a `native_turn_usage` row as active when `up.get("request_active") is True` (or `up.get("qa_test_spec_prep") is True and up.get("request_terminal_state") in {"in_flight", "idle"} and up.get("finished_at") is None`) AND the owning project's `native_runs.control == 'ACTIVE'`.
   - Add unit test verifying a `PAUSED` project after failed `qa_test_spec` never causes `active_job_running` or blocks subsequent scheduled endurance workloads.
2. **P1 — Compact QA Acceptance Test Prompting (`native_worker.py:build_qa_test_spec_prompt`):**
   - Add bounded structure contract: target `12–20` concise `test_*` methods using shared fixtures/`subTest` matrices, avoid repetitive docstrings/boilerplate, keep total `test_file` under `~22 KiB`, and include explicit compaction guidance when retrying after `done_reason='length'`.
3. **P1 — Adaptive QA Output Token Budget on Truncation (`configs/model_timeouts.json` + `native_policy.py` + `native_worker.py`):**
   - Keep initial `qa_test_spec` budget at `4,096` tokens (fast, compact default).
   - If Attempt 1 terminates with `done_reason='length'`, allow Attempt 2 to escalate `output_token_budget` up to a configurable `qa_test_spec_retry_budget` (e.g., `6,144` or `8,192`), dynamically clamped by `validate_context_budget` (`<= context_window - estimated_prompt - min_prompt_reserve_tokens`) and paired with proportional `total_seconds` headroom (`>= 420s` for Qwen4) while preserving `16,384` context window, `MAX_SOURCE` checks, red-phase sandbox verification, and `MAX_SPEC_ATTEMPTS = 2`.
4. **P2 — Endurance Workload Failure Accounting:**
   - Classify `PAUSED` projects caused by `POLICY_BLOCKED` distinctly as `POLICY_BLOCKED_PAUSED` in endurance summaries so failed/blocked workloads are clearly distinguished from actively running ones.
