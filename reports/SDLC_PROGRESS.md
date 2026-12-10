# ASRLab Ubuntu deployment progress

| Phase | Result |
| --- | --- |
| 00–04 | Host, NVIDIA, Ollama, Nemotron and OpenClaw verified. OpenClaw deep audit has one operator.read scope warning. |
| 05 | Authorized rootless ownership correction verified. Calculator passed six independent and seven generated tests. Rootless Docker limits verified. |
| 06 | Eight private roles configured. Eight effective OpenClaw policies and eight disposable mount fixtures passed. Role profile is dormant. |
| 07 | Requirements revision 3 is ready for human review. It contains 12 functional and six non-functional requirements, with 18 mapped acceptance criteria and software test statuses of NOT_RUN. |
| 08–09 | Persistent controller and exact-hash approval gate implemented. 59 imported tests and seven Ubuntu regression tests passed. The live architecture gate denied execution before approval. |
| 10–11 | Architecture and separate review package implemented and fixture-tested. Live architecture is blocked until requirements are approved. |

The requirements pipeline used the exact pinned local Nemotron model through the inference-only Gateway at 16,384 tokens. It generated five batch checkpoints, with 14 calls across initial generation and targeted revisions. Four calls failed validation. All calls kept their persisted attempt charges and original outputs. The largest reported prompt was 730 tokens and the largest reported total was 1,138 tokens. Package checks verified six physical files and all 18 mappings. [Live receipts](../logs/phase-07-live-receipts.json) · [Latest SRS](../state/artifacts/requirements/b036d809c6e44b6a856112f117aa2210/SRS.md) · [Artifact manifest](../state/artifacts/requirements/b036d809c6e44b6a856112f117aa2210/SOURCE_MANIFEST.json)

The five Windows archives were verified and preserved. The Ubuntu controller reuses their queue transaction handling, pilot scope, architecture partition, query guard and review proposals. The Ubuntu runner, live receipts and approval state were created locally. [Archive hashes](../logs/windows-import-sha256.txt) · [Original suites](../logs/phase-08-ported-tests.log) · [Ubuntu tests](../logs/phase-08-linux-tests.log)

The requirements approval is pending for revision 3 and canonical SHA-256 `10c7b2e8c5ba9751d3b1533abf7ceb339899ddc2b9aeb9e839bc2f45dc1ad08e`. The operator must provide a decision and declare their reviewer identity. Live architecture, application implementation and production deployment remain gated. [Installation state](../state/INSTALLATION_STATE.json) · [Workflow state](../state/WORKFLOW_STATUS.json) · [Gate receipt](../logs/phase-09-architecture-gate.log)

The measured combined operating context is 16,384 tokens. Combined 32,768-token operation was held at preflight. WD archival benchmark results were 110.58 MB/s write and 130.59 MB/s direct read. [Infrastructure acceptance](INFRASTRUCTURE_ACCEPTANCE_REPORT.md) · [Sandbox report](PHASE_05_SANDBOX_REPORT.md)

Follow-up architecture work is recorded in the [current readiness report](SDLC_READINESS_REPORT.md).
