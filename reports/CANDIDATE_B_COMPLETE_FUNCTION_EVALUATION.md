# Candidate B complete-function evaluation

**Result.** Qwen2.5-Coder 14B passed equipment creation and maintenance record creation in nine of 12 authorized calls. Its four Unicode-aware search candidates failed source validation. It matched Nemotron’s final acceptance of two of three tasks and was the only model to pass a task on its first attempt. All three models fell short of the three-task Developer integration gate.

## Three-model complete-function comparison

| Measure | Nemotron 3.5 Lightning 30B-A3B | Qwen2.5-Coder 7B | Qwen2.5-Coder 14B |
| --- | ---: | ---: | ---: |
| Equipment creation | Pass on call 3 | Fail after 4 | Pass on call 4 |
| Maintenance record creation | Pass on call 3 | Pass on call 4 | Pass on call 1 |
| Unicode-aware search | Fail after 4 | Fail after 4 | Fail after 4 |
| First-attempt acceptance | 0/3 | 0/3 | 1/3 |
| Final acceptance | 2/3 | 1/3 | 2/3 |
| Inference calls | 10 | 12 | 9 |
| Total calls per accepted task | 5.0 | 12.0 | 4.5 |
| Interface or source-policy failures | 4 | 10 | 7 |
| Behavioral failures | 4 | 1 | 0 |
| Formatting failures | 0 | 0 | 0 |
| Mean generation, tokens/s | 40.573 | 50.985 | 8.607 |
| Minimum available host RAM, MiB | 26,113.68 | 26,645.30 | 25,026.43 |
| Peak sampled VRAM, MiB | 6,817 | 5,779 | 6,638 |
| Inference call wall time, s | 89.603 | 62.616 | 161.133 |
| Controller elapsed, s | 160.552 | 79.510 | 176.827 |
| Prompt / output tokens | 5,738 / 1,496 | 6,270 / 1,617 | 4,238 / 1,137 |

Call wall time sums the measured OpenClaw calls. Controller elapsed includes source review and testing. Generation speed averages the rates reported by Ollama for each call. The machine-readable comparison includes exact model tags, manifest digests, per-attempt metrics, resource samples and evidence paths. [Three-model comparison data](THREE_MODEL_COMPLETE_FUNCTION_COMPARISON.json)

## Common failure and recommendation

All 12 Unicode-aware search candidates across the three models reached the static source gate and failed its inline SQL requirement. Candidate B’s four search attempts assembled SQL or passed it through a variable. All four also relied on SQLite `LIKE`, which fails to provide the required Unicode case folding. The outputs showed additional problems with literal wildcard handling and optional filters. No search candidate reached the behavioral suite. Across all Candidate B tasks, seven outputs failed the inline SQL requirement and the two that reached the sandbox passed. No fully compliant false rejection was established.

Keep the three-task integration gate. If this work is authorized separately, move fixed, parameterized SQL and Unicode matching into deterministic framework components, then verify Unicode case folding, literal `%` and `_`, status filtering, soft deletes and result ordering with the existing behavioral acceptance criteria. Keep transaction ownership in the framework. Nemotron is the stronger interactive baseline for the two tasks it passed on this host, with the same final acceptance as 14B and about 4.7 times its mean generation rate. Qwen 14B’s first-call maintenance pass and fewer calls per accepted task merit preserving its two successful candidates for future review. The benchmark provides too few tasks to establish a broader model ranking.

The two accepted Nemotron functions and the accepted Qwen 7B maintenance function were verified against their original hashes. Candidate B’s two reviewed functions and sandbox receipts are also preserved with the original prompts and responses. [Candidate B equipment receipt](../state/model_evaluation/complete-function-openclaw/qwen14/register/04/unittest.log) · [Candidate B maintenance receipt](../state/model_evaluation/complete-function-openclaw/qwen14/history_append/01/unittest.log) · [Preservation hashes](../state/model_evaluation/complete-function-openclaw/qwen14/preservation-baseline.json)

## Download, runtime and provenance

BKANBER authorized only `qwen2.5-coder:14b`, Q4_K_M, with manifest SHA-256 `9ec8897f747e246e970bc5cfdda85d22f1123dc2e3d34978a010a75968716849`. The downloaded registry manifest matched byte for byte, its small config and Apache 2.0 license blobs matched their individual digests, and Ollama verified the downloaded blob digests before writing the installed manifest. The manifest declared 8,988,124,298 bytes. The installed downloader writes its parts into one partial blob and renames it in place. Preflight allowed another 64 MiB for temporary metadata. The minimum observed free space was 17.03 GiB, above the 15 GiB reserve. [Official model listing](https://ollama.com/library/qwen2.5-coder:14b) · [Ollama v0.40.19 downloader](https://github.com/ollama/ollama/blob/v0.40.19/server/download.go) · [Download preflight](../state/model_evaluation/complete-function-openclaw/qwen14/download-preflight.json) · [Pull receipt](../state/model_evaluation/complete-function-openclaw/qwen14/download-receipt.json)

- Ollama offloaded 25 of 49 layers to the RTX 4060. Its runtime reported 12,436,824,390 bytes total with 6,376,159,969 bytes on GPU, leaving 6,060,664,421 bytes attributed to CPU by subtraction.
- Loader diagnostics reported 4,187.30 MiB of CPU-mapped model weights and 4,378.74 MiB of GPU model weights. The KV cache used 1,536 MiB on each device.
- Actual context was 16,384 tokens for all nine calls. The output cap remained 2,048 tokens. Cold load took 3.525 s and the native Ollama durations totaled 139.381 s.
- Peak sampled GPU utilization was 95%. Swap moved 77 pages in and zero pages out during call sampling. Available host RAM stayed above the 2 GiB stop threshold used for this run. [Allocation diagnostics](../state/model_evaluation/complete-function-openclaw/qwen14/ollama-allocation.log)

The three initial prompts matched the previous approved scope byte for byte. The existing validators, SQLite contract, OpenClaw transport, native Ollama recorder, trusted tests and pinned rootless Docker image were reused. All 12 regression checks passed. The final audit verified nine local inference receipts, two independent sandbox receipts, zero fallbacks, and zero overlapping inference intervals. Ollama’s resident list was empty before loading and after unloading 14B. The earlier reports, workflow status, role files and checkpoint inputs matched their preserved hashes. Release approval, deployment and Phase 12 remain gated. [Regression log](../logs/candidate-b-complete-function-regressions.log) · [Candidate B provenance and SHA-256 index](../state/model_evaluation/complete-function-openclaw/qwen14/verification.json)

## Historical function-body baseline

Qwen 7B passed zero of three tasks over 12 body-protocol calls. Nemotron failed equipment creation in four body-protocol calls, and its other two tasks were unattempted. The historical Nemotron run used OpenClaw Gateway, and the complete-function prompt supplied more explicit SQLite and return contracts. Candidate B was evaluated only with the complete-function protocol. [Historical function-body results](MODEL_COMPARISON.json) · [Earlier complete-function results](COMPLETE_FUNCTION_EVALUATION.md)
