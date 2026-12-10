# Phase 12 recovery r2 execution

BKANBER authorized the exact `phase12-r2` plan SHA-256 `bb55164b416306e295572cc975b227018e6db3b740b8899a454ad261ab281d53`. The historical SQLite connection candidate passed its independent rootless sandbox test. The test confirmed `PRAGMA foreign_keys = 1`, `PRAGMA synchronous = 2` (FULL), and named column access through `sqlite3.Row`. This revalidation used zero inference calls. The checkpoint joined the three previously verified units, whose original records were preserved. [Test transcript](../state/evidence/pilot/recovery/phase12-r2/connect/historical-attempt-02/unittest.log) · [Result receipt](../logs/recovery-r2-historical-connect.json)

**Recovery then stopped at `initialize`.** The four live Nemotron attempts exhausted the task budget. All four were rejected before sandbox execution.

| Attempt | Result |
| --- | --- |
| 1 | Static policy rejected use of `open`. The response also used undeclared module names and swallowed exceptions. |
| 2 · targeted repair | Static policy rejected imports outside the controller’s scaffold. The response also rejected an existing database. |
| 3 | Source review caught rejection of a fully initialized database on repeat startup and incorrect transaction handling at the SQLite `executescript` boundary. |
| 4 | The body normalizer rejected multiline strings under the approved methodology. Source review also found a nested function and non-SQLite syntax including `SELECT … INTO` and procedural `IF` in the SQL script. |

The job ran for 78 seconds, including 39.944 seconds across four model calls. The pinned local model used the 16,384-token context, with no cloud fallbacks or tool failures. Aggregate implementation and recovery inference usage is 23 of the 100-call cap. The original Phase 12 and r1 receipts and audit events matched their saved records. The r2 checkpoint hashes, raw model output hashes and independent test log hashes were verified. [Execution summary](../logs/recovery-r2-execution-summary.json) · [Model receipts](../logs/recovery-r2-live-receipts.json)

Integrated application acceptance remains `NOT_RUN`. QA, defensive security review, offline packaging, documentation and the Release Approval Gate remain blocked. Production deployment remains unauthorized. [Workflow state](../state/WORKFLOW_STATUS.json)
