# Phase 12 hybrid engineering plan

The controller prepared `phase12-r3` for ASRLAB-EQUIPMENT-001. Its plan SHA-256 is `b25cc00607ff6d59e00e0f896f84132bf3b242a1cb38f74f542e7505a83f8ac2`. The plan names the exact approved requirements and architecture, the verified framework sources, trusted test receipts, and four compatible checkpoint hashes. The original implementation, r1 and r2 remain failed. Their audit and receipt records match the saved history. [Pinned plan](../state/evidence/pilot/recovery/phase12-r3/RECOVERY_PLAN.json) · [Workflow state](../state/WORKFLOW_STATUS.json)

## Why initialization exhausted its budget

| Attempt | Evidence |
| --- | --- |
| 1 | Used forbidden `open`, guessed the schema location and suppressed initialization errors. It returned on the first startup. |
| 2 | Added undeclared imports, bypassed the connection contract and rejected every existing database. |
| 3 | Classified any existing table as a partial schema. Its `executescript` call implicitly committed the preceding transaction, leaving the final commit with no active transaction. |
| 4 | Violated the function-body format. The nested implementation used procedural SQL constructs unsupported by SQLite and looked for the artifact beside the database. |

The task mixed API and output policy failures with a generic transaction problem. The SQL attachment already defines the tables, index, defaults, foreign key and constraints. Its observed SHA-256 is `5dd1151be6e01437890180c5b8b39200bbdbad51d06a1774c854f6f055881fca`, matching architecture revision 2. The harness now verifies that digest, prepares the expected catalog and applies complete statements inside a serialized write transaction. It accepts an identical existing catalog without replaying DDL, rejects partial or different catalogs and rolls back a failed DDL transaction. The approved SQL bytes and schema semantics are unchanged. [Historical r2 evidence](PHASE_12_RECOVERY_R2_EXECUTION_REPORT.md) · [Python SQLite transaction documentation](https://docs.python.org/3.12/library/sqlite3.html) · [SQLite schema catalog](https://sqlite.org/schematab.html)

## Reusable interfaces and routing

| Owner | Responsibilities |
| --- | --- |
| Codex-authored framework | SQLite connection settings, explicit transactions, verified schema loading, backup and restore, shape validation, loopback transport, safe error and logging helpers, deterministic scaffolding and evidence hashes. |
| Local Nemotron through OpenClaw | Equipment and maintenance decisions, domain validation, Unicode search, project-specific API and frontend behavior, semantic repairs and documentation. |
| Trusted controller | Verify baselines, supply exact scaffolds, preserve raw generation and normalized source separately, assemble artifacts, run independent tests and bind checkpoints to dependencies. |
| Authorized human | Architecture and hybrid methodology decisions and final release approval. |

The feasible slicing keeps all 34 original task IDs and all 18 requirements traceable. Each task records its implementation owner, assembly responsibility and independent verification gate. No checkpoint is promoted by model output alone. The preserved `Invalid`, `Missing`, `utc_now` and `connect` records matched the same architecture, contract, task fingerprints and independent test-log digests. The experiment supplies those exact code bytes and the approved SQL alongside the generic infrastructure. [Hybrid task graph](../state/evidence/pilot/recovery/phase12-r3/HYBRID_TASK_GRAPH.json)

## Bounded feasibility experiment

After exact-plan approval, the reviewed candidates are equipment creation, maintenance record creation and Unicode-aware search. The controller supplies the transaction-owned connection and test inputs. The model supplies only the semantic bodies. Independent tests check stable timestamps and constraints, append-only history and deleted-equipment policy, and literal Unicode matching with optional exact status. Commit, rollback and resource handling remain framework responsibilities.

The experiment allows 12 local calls in all, with at most four lifetime calls and one targeted repair per task. The existing cumulative 100-call cap remains in place with 23 historical attempts already consumed. The independent report will record initial and final acceptance, calls per accepted task, model usage and elapsed call times, semantic or format failures, and supervisor interventions. An exhausted task terminates the experiment. Uncertain execution requires reconciliation. Three accepted units permit continuing toward full integration. Final wiring for remaining tasks, independent browser and human checks, and the container listener and egress checks are still downstream work.

## Verified before authorization

Twelve trusted rootless framework tests passed against synthetic data with the exact approved schema, including first and concurrent startup, repeat startup, existing data and maintenance history, rollback, partial schema handling, database constraints, foreign keys, synchronous FULL, row factory, integrity, backup and restore, HTTP rejection and error handling, and checkpoint dependency changes. Thirty-four controller regressions also passed. The historical SQLite candidate was not rerun for this preparation. No new Nemotron calls occurred and application acceptance is still `NOT_RUN`. [Rootless transcript](../logs/hybrid-rootless-framework-final.log) · [Regression transcript](../logs/hybrid-regression.log) · [Approval-gate check](../logs/hybrid-r3-authorization-gate.log)
