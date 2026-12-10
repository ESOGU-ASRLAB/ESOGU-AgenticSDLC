# Assisted reference implementation proposal

**Approval pending.** The proposal establishes a separate Codex-assisted application for ASRLAB-EQUIPMENT-001 under `reference_work/ASRLAB-EQUIPMENT-001`. It uses its own synthetic databases, evidence and acceptance records. The prior autonomous jobs and retry counters remain historical. The reference application will use Python standard library, SQLite and local HTML/CSS/JavaScript, with the approved requirements revision 4, architecture revision 2, schema and public API. No code or application data has been created in the reference target. [Closure findings](AUTONOMOUS_DEVELOPMENT_FINDINGS.md) · [Exact approval packet](../state/reference_implementation/proposal-1/REFERENCE_PLAN.json)

## Work and reuse

The task graph preserves all 34 original task IDs, dependencies, signatures and all 18 requirement mappings. It identifies **14 verified task checkpoints** for exact reuse and **20 unfinished tasks**. Two of those unfinished tasks have verified Nemotron semantic cores. Their public entrypoints still need to be wired to the approved validators and independently tested.

| Work area | Verified reuse | Reference completion |
| --- | --- | --- |
| Validation | `Invalid` and status validator | Implement equipment create and PATCH validation, and strict maintenance field and UTC-date validation |
| Equipment | `Missing`, UTC timestamp, SQLite connection and exact Nemotron creation core | Finish public creation, lookup and read, patch and confirmed soft deletion |
| Maintenance | Ordered rows, caller-owned low-level insert and exact Nemotron append core | Finish public history read and append, including eligibility and rollback |
| Search | Exact fixed-query contract, Unicode casefold adapter and listing checkpoint | Wire into REST and UI, then rerun Unicode and combined-filter tests |
| CSV and dashboard | Approved output contracts and existing independent fixtures | Implement spreadsheet text handling, fixed UTF-8 export and exact status counts |
| REST and CLI | Response encoding, request scope, bounded JSON and trusted HTTP infrastructure | Implement routes and dispatch, finish static serving and CLI, verify local bindings |
| Frontend | Approved design constraints and fixture specifications | Author labeled HTML, responsive CSS and same-origin JavaScript for all pilot flows |
| Data reliability | Exact schema, initialization, backup and restore checkpoints | Verify integrated startup, restart, durable writes, rollback and a separate restored database |
| Delivery | Existing rootless sandbox and pinned local image inventory | Verify offline build and runtime, document usage and validate the exact release candidate |

Existing draft adapters are review inputs and still require independent behavioral acceptance. The original Nemotron function bytes stay identifiable in the reference build. Codex will author remaining logic and may adapt compatible wiring after approval. Record implementation and verification authorship, method, source SHA-256 and evidence for each unit. Preserve the three accepted Qwen alternatives as research artifacts. [Task graph](../state/reference_implementation/proposal-1/REFERENCE_TASK_GRAPH.json) · [Reuse and provenance manifest](../state/reference_implementation/proposal-1/ARTIFACT_REUSE_AND_PROVENANCE.json)

## Execution and gates

1. Verify exact baseline, implementation and test inputs against the approved hashes. Stage the isolated reference workspace and reuse the verified task units. Recheck storage before development, builds and packaging.
2. Complete the pending tasks in dependency order. Exercise original task behavior as each lands, then run original integrated acceptance and QA. Use only synthetic inputs and the existing rootless sandbox for automated component checks.
3. Complete the defensive review and verify offline packaging. Use trusted independent fixtures to verify browser performance, same-origin behavior, isolated local runtime and data preservation. Record representative human acceptance and stop for the operator when required.
4. Complete technical documentation and validate the exact release candidate against all 18 requirements. Stop at human Release Approval. The assisted work uses zero local model calls. Production deployment, final release and external service exposure are outside the approval scope.

The internal disk had about 654 MiB of headroom over the 15 GiB reserve at inspection. The external copy is a separate optional archive operation with its own approval. Stop if a planned operation cannot maintain the reserve, a required check cannot be run, baseline hashes differ, or a human gate needs a decision. [Independent verification plan](../state/reference_implementation/proposal-1/INDEPENDENT_VERIFICATION_PLAN.md) · [Storage audit](STORAGE_AUDIT.md)

## Approval

Approve the exact packet by naming `reference-implementation-1`, declaring the reviewer and giving the full SHA-256 from the checksum file. This authorizes the Codex-assisted reference implementation and local independent verification through release-candidate validation. External archival, production deployment, final release and external service exposure require separate decisions. [Plan SHA-256](../state/reference_implementation/proposal-1/REFERENCE_PLAN.sha256)
