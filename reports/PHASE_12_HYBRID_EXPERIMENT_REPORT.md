# Phase 12 r3 hybrid feasibility result

The controller recorded BKANBER’s authorization against plan SHA-256 `b25cc00607ff6d59e00e0f896f84132bf3b242a1cb38f74f542e7505a83f8ac2`. The experiment stopped on equipment creation after its fourth lifetime attempt. Maintenance creation and Unicode-aware search were never called. The experiment used 4 of its 12 calls, including one targeted repair. First-attempt and final acceptance were both 0 of 3 planned units. The only attempted unit failed, so calls per accepted unit is undefined. [Controller result](../state/evidence/pilot/recovery/phase12-r3/EXPERIMENT_RESULT.json)

| Attempt | Prompt tokens | Output tokens | Duration (s) | Observed result |
| --- | ---: | ---: | ---: | --- |
| 1 · initial | 253 | 69 | 8.968 | The source validator requires inline literal SQL. The candidate passed a variable holding a constant parameterized query. This was a conservative static restriction. The source also used attribute access on a dict and tried to convert a cursor into the created row. |
| 2 · repair | 267 | 200 | 8.133 | Python syntax failed on literal JSON-style escapes. The proposed code also placed two SQL statements in one execute call. |
| 3 · retry | 273 | 107 | 5.779 | The body repeated the outer function definition. The sandbox test failed because the assembled function returned None. |
| 4 · retry | 648 | 88 | 11.548 | Source review found the nested definition again, plus a commit that violates caller-owned transactions and conversion of a cursor instead of the inserted row. The candidate stayed unexecuted. |

Live calls ran through the pinned local OpenClaw/Nemotron route at a 16,384-token context. They consumed 1,441 prompt tokens and 464 output tokens, and took 34.428 seconds of recorded model-call time. Controller elapsed time was 1 hour 58 minutes 18 seconds, including the session interruption. All four Gateway calls returned terminal success with no cloud fallbacks. The confirmed bottleneck was compliance with the function-body format and SQLite interface contract. The first rejection also exposed a narrow validator restriction, but its candidate contained additional defects. [Raw receipts](../logs/hybrid-r3-live-receipts.json) · [Sandbox test](../state/evidence/pilot/recovery/phase12-r3/register/03/unittest.log)

The original implementation, r1, and r2 receipts and audit records matched their saved copies. The four earlier checkpoints and test evidence were verified against the plan. No new checkpoint was accepted. Integrated application acceptance remains `NOT_RUN`, and QA and the release gate remain blocked. Production deployment is unauthorized. [Execution summary](../logs/hybrid-r3-execution-summary.json) · [Workflow state](../state/WORKFLOW_STATUS.json)
