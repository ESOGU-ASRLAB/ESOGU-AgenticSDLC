# Phase 12 recovery execution

BKANBER authorized `phase12-r1` for plan SHA-256 `f3166f29add1f6def0ac1c01f89f5a7ea5699dfa63fa3b80503684f4f32fb380`. The controller marked the recovery `FAILED` after four attempts on the SQLite `connect` task. The original Phase 12 execution remains `FAILED`, and its receipts and audit events matched their saved originals. [Authorization](../logs/recovery-authorized.json) · [Workflow state](../state/WORKFLOW_STATUS.json)

| Unit | Attempts | Result |
| --- | ---: | --- |
| `Invalid` | 1 | Independent rootless test passed and checkpoint registered. |
| `Missing` | 1 | Independent rootless test passed and checkpoint registered. |
| UTC timestamp | 4 | Three rejected candidates included one failing sandbox test. The fourth preserved six fractional digits and a literal Z, passed the independent test, and was checkpointed. |
| SQLite `connect` | 4 | No checkpoint. All four candidates were rejected before execution. |

The SQLite connection task requires foreign keys enabled, synchronous FULL, and a `sqlite3.Row` row factory. The first candidate returned a bare connection. The targeted repair set all three options and included a function-local `import sqlite3`. The approved validator rejected that redundant import because the controller already provides it. That response was never executed. Attempts 3 and 4 added a top-level import and omitted the row factory. This exposed a limitation in the recovery plan's strict source format. The attempt budget and raw responses remain intact. [Preserved connection attempts](../state/evidence/pilot/recovery/phase12-r1/connect) · [Live audit](../logs/recovery-live-audit.json)

Ten Developer calls completed through the pinned Nemotron model and tool-free local Gateway. The controller recorded three accepted and seven rejected calls, including two targeted repairs. No tool failures, fallbacks or uncertain outcomes occurred. Context stayed at 16,384 tokens. The highest reported prompt was 317 tokens and the highest total was 333. The recovery elapsed time was 125 seconds, with 42.225 seconds in model calls. [Live receipts](../logs/recovery-live-receipts.json) · [Checksums and timing](../logs/recovery-live-summary.json)

Twenty preflight regressions passed. The rootless test harness also accepted a correct synthetic maintenance fixture and rejected an incomplete one. Live recovery verified three isolated units. Integrated application acceptance remains `NOT_RUN`. QA, defensive security review, offline packaging, documentation and release candidate validation remain blocked. Production deployment remains unauthorized. [Recovery plan and fixture evidence](PHASE_12_RECOVERY_PLAN.md)
