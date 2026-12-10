# Phase 12 Developer Runner optimization

Recovery `phase12-r2` is prepared for ASRLAB-EQUIPMENT-001. Its plan SHA-256 is `bb55164b416306e295572cc975b227018e6db3b740b8899a454ad261ab281d53`. It links the failed r1 execution, approved architecture and requirements, unchanged 34-task graph, exact checkpoint hashes, and normalized candidate evidence. The original Phase 12 and r1 remain failed and their audit and attempt records are intact. [Pinned plan](../state/evidence/pilot/recovery/phase12-r2/preflight/RECOVERY_PLAN.json) · [Workflow state](../state/WORKFLOW_STATUS.json)

| Finding | Disposition |
| --- | --- |
| r1 connection attempt 1 | Behavioral defect. The bare connection omitted all three required settings. |
| r1 connection attempt 2 | The first statement repeats the exact sqlite3 import already supplied by the approved contract. Its use is compatible with the controller’s fixed module binding. The remaining AST matches after removal. Signature and dependency checks passed on the normalized copy. Sandbox behavior is pending authorization. |
| r1 connection attempts 3 and 4 | Interface and behavioral defects. Both placed an import outside the one allowed definition and omitted the sqlite3.Row factory. |
| Unauthorized imports and prohibited operations | Remain rejected. Tests covered aliases, combined imports, same-line operations, rebinding, undeclared modules, and prohibited operations that survive normalization. |

The normalized copy removes a single Markdown fence, the verified redundant import, and AST-equivalent trailing whitespace. Python line endings may be normalized and logged when needed. Multiline string content retains its lexical meaning. The system records original model output, controller scaffold, normalized source and independent test receipt separately. It leaves missing settings, SQL, validation and business logic to the original candidate or a bounded model repair. [Original and normalized evidence](../state/evidence/pilot/recovery/phase12-r2/preflight/CANDIDATE_PROVENANCE.json) · [Normalization policy](../validators/recovery_normalization.py)

The controller will take these steps after BKANBER or another authorized reviewer supplies an exact-plan decision.

1. Bind the three previously accepted checkpoints to r2 with historical provenance.
2. Verify the reviewed normalized SQLite source in the existing network-disabled rootless sandbox. The independent test checks foreign keys, synchronous FULL and sqlite3.Row. Revalidation accounts for zero new inference calls.
3. If the SQLite test passes, use local Nemotron function-body generation for the 30 remaining units. The controller supplies exact signatures, imports, approved paths and integration entrypoints. Each unit has its prior fixture before generation. Only reviewed, independently passing source can become a checkpoint.
4. Verify the integrated source before QA. Release approval and production deployment remain separate.

One job may execute at a time. The database enforces a lifetime limit of four model calls and one targeted repair per recovery task, plus a cumulative limit of 100 implementation and recovery inference attempts. Nineteen attempts are already consumed. The prior SQLite budget is exhausted, so a failing historical revalidation stops r2. The runner records normalization, parse and interface rejection, behavior failure, infrastructure failure and uncertain execution in separate evidence. Uncertain execution requires reconciliation. No automatic recovery revisions, external fallbacks or production deployments are enabled.

Thirty regression tests passed. Two trusted rootless fixtures proved that the SQLite test accepts a configured connection and rejects a missing row factory. The historical Nemotron candidate remains unexecuted and the application acceptance status is `NOT_RUN`. [Regression evidence](../logs/recovery-r2-regression-evidence.json) · [Sandbox fixtures](../logs/recovery-r2-fixture-rootless_fixture.log)

BKANBER subsequently authorized the exact plan. The historical connection passed and the recovery stopped on the exhausted initialization task. [Execution report](PHASE_12_RECOVERY_R2_EXECUTION_REPORT.md)
