# Autonomous development findings

## Conclusion

The evaluated Nemotron autonomous Developer configuration did not meet the original three-task qualification gate or the integrated pilot objective. The standalone complete-function benchmark accepted two of three Nemotron tasks. The hybrid recovery reached 14 independently verified checkpoints out of 34 tasks, then exhausted the four-call lifetime limit for maintenance input validation. The recovery remains `FAILED`. The assisted reference application is a separate proposal and has no implementation or acceptance result yet. [Research closure record](../state/reference_implementation/proposal-1/RESEARCH_CLOSURE.json) · [Recovery execution](PHASE_12_FRAMEWORK_EXECUTION_REPORT.md)

## Standalone local model capability

The models generated code for equipment creation, maintenance creation and Unicode-aware search. The same complete-function prompts, source policy, sandbox and behavioral criteria were used for all three models. Each task stopped on acceptance within a four-call limit.

| Model | First attempt | Final acceptance | Calls | Mean generation, tokens/s | Peak sampled VRAM |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nemotron 3.5 Lightning 30B-A3B | 0/3 | 2/3 | 10 | 40.573 | 6,817 MiB |
| Qwen2.5-Coder 7B | 0/3 | 1/3 | 12 | 50.985 | 5,779 MiB |
| Qwen2.5-Coder 14B | 1/3 | 2/3 | 9 | 8.607 | 6,638 MiB |

Across 31 calls, 21 candidates failed the interface or source gate, five failed behavioral tests and five passed. All 12 Unicode search candidates failed the static SQL gate. The common pattern was passing statements through variables or assembling SQL at runtime. Source inspection also found repeated reliance on SQLite `LIKE` for Unicode matching. Zero search candidates reached behavioral testing, and the evidence established zero validator false rejections of fully compliant candidates. Qwen 14B needed fewer calls per accepted task than Nemotron in this sample. It generated more slowly on this host, where Ollama placed 25 of its 49 layers on the GPU. [Complete-function results](THREE_MODEL_COMPLETE_FUNCTION_COMPARISON.json) · [Candidate B resource measurements](CANDIDATE_B_COMPLETE_FUNCTION_EVALUATION.md)

The earlier function-body protocol was a separate experiment. Qwen 7B passed zero of three tasks in 12 calls. Nemotron exhausted four calls on equipment creation, and the other two tasks were unattempted. The complete-function prompts also added clearer SQLite and return-contract instructions, and historical Nemotron used a different OpenClaw transport. Those differences limit attribution to generation format. The sample has three tasks on one host and one bounded run per model and protocol. The results describe these model, prompt, runtime and validator configurations. [Historical function-body comparison](MODEL_COMPARISON.json)

## Framework-assisted autonomous development

The offline hybrid assembly passed all three original component fixtures together, plus lifecycle tests. The assembly used existing Nemotron creation cores, trusted validation fixtures and Codex-authored Unicode search. Its result applies to that composite. The subsequent authorized recovery used four local Nemotron calls on production-path maintenance validation. Two responses supplied annotated signatures, one supplied a placeholder that failed behavior, and the fourth added an in-function import and used incorrect field limits and local-date handling. The 14 passing checkpoints remain independently verified at task level. Full application acceptance and downstream SDLC stages were never reached in that recovery. [Hybrid integration evidence](HYBRID_INTEGRATION_REPORT.md) · [Recovery receipts](../state/evidence/pilot/recovery/phase12-framework/EXECUTION_RECEIPT.json)

## Verified infrastructure and its limits

Historical receipts cover pinned local Ollama and OpenClaw execution, single-job and single-model control, zero fallback, durable exact-hash approval and attempt records, and reviewed execution of untrusted candidates in pinned rootless Docker. Existing fixtures verified schema initialization and repeat startup, caller-owned transactions and rollback, backup and restore, and Unicode literal matching. The repository-level search measurement was 2.478 ms p95 on the 1,000-record fixture. Browser request-to-render performance, representative human interface acceptance and application container ingress and egress remain release-candidate gates. [Sandbox acceptance](PHASE_05_SANDBOX_REPORT.md) · [Query verification](QUERY_FRAMEWORK_VERIFICATION.md)

## Assisted reference result and future work

The reference project will record Codex-authored logic, exact reuse of Nemotron artifacts, deterministic scaffolding and independent verification as separate provenance. Any eventual acceptance will apply to the reference application and leave the autonomous scores and recovery outcome intact. [Reference implementation proposal](REFERENCE_IMPLEMENTATION_PLAN.md)

For future projects, local models can propose versioned structured specifications for entities, field constraints, lifecycle rules, permissions, queries, API responses and acceptance scenarios. A trusted validator should check the schema and approved policy, then require explicit review of semantic changes. Deterministic generators can emit bound CRUD repositories, validators, query adapters, REST wiring and baseline tests from the reviewed specification. A separate verifier should test the generated artifacts against user-approved behavioral cases. Record specification, generator and output hashes so a change can be reproduced and reviewed. Reserve model-generated code for genuinely project-specific behavior under a bounded review gate. This proposal is outside the immediate reference implementation work.
