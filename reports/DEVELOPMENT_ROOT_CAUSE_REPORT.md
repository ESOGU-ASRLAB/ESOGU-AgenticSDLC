# Phase 12 development root cause

The maintenance task exhausted its four-attempt budget because its responses failed the file-envelope checks. The old runner required one JSON key whose value was an entire escaped Python module. The prompt bundled validation, lookup, insertion, retrieval, ordering, transaction ownership and deletion policy. It named the maintenance table but omitted the approved column lists and did not require an independent behavior test before recording a checkpoint.

| Attempt | Classification | Observed reason | Prompt / output / total tokens |
| --- | --- | --- | --- |
| 1 | Output syntax | The field contained double-escaped newlines. The outer object ended with a comma and a quoted fragment where a key and value were required. The parser reported the missing colon at character 2001. | 349 / 566 / 915 |
| 2 · targeted repair | Output syntax and semantic contract | An otherwise parseable JSON object was followed by the literal characters `\n`, producing an extra-data error. Its code still used fields outside the approved maintenance schema. | 383 / 818 / 1,201 |
| 3 | Output syntax and parser framing | The closing code fence was attached to the JSON closing brace, so the fence matcher passed the entire response to the JSON parser. The inner JSON also had a stray quote after the code string. | 349 / 467 / 816 |
| 4 | Output interface and semantic contract | The parsed object contained an extra `type` key. The Python string also queried `history`, `eq_id` and `deleted` instead of the approved `maintenance`, `equipment_id` and `deleted_at` names, applied equipment validation to maintenance input, and sorted by creation time. | 349 / 506 / 855 |

The four outputs were below the 2,048-token response budget and the 16,384-token context. The Gateway receipts lack a finish-reason field. The evidence shows neither context exhaustion nor demonstrated output truncation. All four Gateway calls returned successfully. No generated application code ran, so there was no sandbox failure or observed missing installed dependency. [Historical receipts](../logs/phase-12-live-receipts.json) · [Preserved raw maintenance attempts](../state/evidence/pilot/implementation/04-history)

The old retry code sent parser feedback only on the one targeted repair. Attempts 3 and 4 received the initial prompt again. The old checkpoint gate checked envelope shape and AST parseability. It did not require signatures, schema compatibility or tests. The supervised recovery keeps the most recent failure in the retry prompt, accepts a single source unit whose path is assigned by the controller, and verifies independently before accepting a checkpoint. [Historical runner](../orchestrator/pilot.py) · [Recovery runner](../orchestrator/recovery.py)

| Preserved source | New gate disposition | Reason |
| --- | --- | --- |
| `database.py` | Excluded | Incorrect Backup API call passes a path to `Connection.backup`; the connection omits the promised row factory. The code does not check integrity results. |
| `validation.py` | Excluded | The promised top-level `equipment`, `maintenance` and `status` functions are absent. The class also applies a 100-character maintenance type limit where the reviewed contract proposes 120. |
| `equipment.py` | Excluded | Queries use unapproved columns, including `serial`, `location` and `notes`. The search uses SQL wildcards instead of literal Unicode casefold matching, and the update omits the required status-change timestamp behavior. |
| `DATABASE_SCHEMA.sql` | Retained | Its bytes match the approved architecture attachment. It is deterministic input to the new sandbox tests. |

The three Python modules were reviewed as text and remain unexecuted. They contribute no accepted recovery checkpoints. The original Git repository has an unborn `main` and no tracked diff. This review instead verified the worktree files, historical receipt hashes and SQLite checkpoint records. The former `orchestrator/pilot_sandbox.py` was absent in that worktree, so the original isolation review used the existing sandbox policy and its saved evidence. The recovery supplies a test-only rootless runner with the same network, capability and resource restrictions. [Partial source manifest](../pilot_work/PARTIAL_SOURCE_MANIFEST.json) · [Historical audit](../logs/phase-12-implementation-audit.json)
