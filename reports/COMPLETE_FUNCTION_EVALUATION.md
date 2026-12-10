# Complete-function generation evaluation

The comparison completed on 3 December 2026 using **22 of 24 authorized local inference calls**. Nemotron passed two of three tasks and Qwen 7B passed one of three. Both exhausted their Unicode-aware search budgets at the SQL source gate. Neither met the three-task threshold for a Developer integration trial.

**Recommendation.** Evaluate Qwen2.5-Coder 14B in a separately authorized complete-function benchmark with the same trusted tests. Nemotron is the stronger of the two installed models on this benchmark, and Unicode-aware search should remain an independent acceptance gate. The recommendation is for evaluation only.

## Live results

| Task | Qwen2.5-Coder 7B | Nemotron 3.5 Lightning 30B-A3B |
| --- | --- | --- |
| Equipment creation | Failed after 4 calls | Passed on call 3 |
| Maintenance record creation | Passed on call 4 | Passed on call 3 |
| Unicode-aware search | Failed after 4 calls | Failed after 4 calls |
| First-attempt acceptance | 0/3 | 0/3 |
| Final acceptance | 1/3 | 2/3 |
| Calls used | 12 | 10 |
| Total calls per accepted task | 12.0 | 5.0 |
| Follow-up calls, including targeted repairs | 9, including 3 repairs | 7, including 3 repairs |

| Failure category | Qwen 7B | Nemotron |
| --- | ---: | ---: |
| Formatting | 0 | 0 |
| Interface or source policy | 10 | 4 |
| Behavioral | 1 | 4 |
| Confirmed validator false rejections | 0 | 0 |
| Independent sandbox runs | 2 | 6 |

Thirteen of the 14 static failures passed SQL via a variable or constructed it dynamically. The remaining static failure used an unauthorized UPDATE. All eight search candidates failed the inline SQL requirement. Review of their preserved outputs also found recurring reliance on SQLite LIKE for Unicode matching, including variants that case-folded only the query. The search candidates did not reach behavioral testing. Several fixed statements were supplied through variables, which the approved policy rejects by design. Zero confirmed false rejections means the evidence established no fully compliant candidate that the validator rejected.

Nemotron’s four behavioral failures came from treating `lastrowid` as an SQL column. Its third equipment and maintenance attempts passed the unchanged tests. Qwen’s behavioral failure came from passing an integer as the positional argument to `dict`. Its fourth maintenance attempt passed. [Qwen maintenance receipt](../state/model_evaluation/complete-function-openclaw/qwen/history_append/04/unittest.log) · [Nemotron equipment receipt](../state/model_evaluation/complete-function-openclaw/nemotron/register/03/unittest.log) · [Nemotron maintenance receipt](../state/model_evaluation/complete-function-openclaw/nemotron/history_append/03/unittest.log)

## Inference and host measurements

| Metric | Qwen 7B | Nemotron |
| --- | ---: | ---: |
| Prompt / output tokens | 6,270 / 1,617 | 5,738 / 1,496 |
| Inference calls, summed wall time | 62.616 s | 89.603 s |
| Controller elapsed, including source review and testing | 79.510 s | 160.552 s |
| First model load | 1.439 s | 8.295 s |
| Mean generation speed | 50.985 tokens/s | 40.573 tokens/s |
| Peak sampled GPU memory used | 5,779 MiB | 6,817 MiB |
| Minimum sampled available host RAM | 26,645.30 MiB | 26,113.68 MiB |
| Peak sampled host CPU busy | 9.46% | 33.81% |
| Swap-out pages during call sampling | 0 | 2,666 |

Generation speeds are the means of the per-call native Ollama rates. GPU memory and available RAM are host-wide samples. Controller elapsed time includes source review and testing.

| Pinned model tag | Ollama manifest SHA-256 |
| --- | --- |
| `qwen2.5-coder:7b` | `dae161e27b0e90dd1856c8bb3209201fd6736d8eb66298e75ed87571486f4364` |
| `nemotron-3.5-lightning:30b-a3b-q4_K_M` | `e7a64ff15fb174c42b4f463e5c888c4f2c7b9cabf9e8d65a1c0874405426c1b2` |

## Historical function-body results

| Model | Historical body protocol | Current complete-function protocol |
| --- | --- | --- |
| Qwen 7B | 0/3 over 12 calls. Nine interface or source-policy failures and three behavioral failures. 3,257 prompt tokens, 1,565 output tokens, 69.244 s of calls, 51.53 tokens/s, 5,797 MiB peak sampled VRAM. | 1/3 over 12 calls. Maintenance creation passed. |
| Nemotron | Equipment creation failed in 4 calls. Maintenance and search were unattempted. 1,441 prompt tokens, 464 output tokens, 34.428 s of calls. | 2/3 over 10 calls. Equipment and maintenance creation passed. |

Both models accepted more tasks under the complete-function protocol in the observed runs. The complete-function prompts also provided approved DDL, clearer SQLite responsibilities and more explicit return contracts. Nemotron’s historical run used OpenClaw Gateway and covered only equipment creation. These differences limit what the runs establish about the effect of output format alone. [Historical results](MODEL_COMPARISON.json)

## Controls and evidence

BKANBER authorized scope SHA-256 `8e17e8c97f2934627affeab40c5f54712fdf40b6f6fa59a86d303a03148eb4ff`. Both models used the same OpenClaw local CLI, loopback Ollama wire recorder, 16,384-token context and 2,048-token output limit. The initial user prompts matched byte for byte for each task. Each task had up to four calls, including at most one targeted repair, and stopped on acceptance. The protocol required one exact function definition. The prompt explained that the caller owns the transaction, the connection executes SQL, and the cursor provides row access and `lastrowid`. The assembler added approved imports and preserved the function AST.

Before inference, 12 regression checks passed. A known-correct synthetic function passed behavior and read-only input checks. Three known-incorrect functions failed the original task fixtures independently. The static tests confirmed rejection of forbidden operations and extra code. The eight live sandbox receipts used the same trusted suite SHA-256 `f7f997bb67dfd4256192dee86704fd98bd229de1c3a42162ebffa28f4e128c07`, with the rootless Docker socket, disabled networking, read-only input mounts and pinned image. [Sandbox fixture evidence](../logs/complete-function-rootless-fixtures.json) · [Protocol regressions](../logs/complete-function-regressions.log) · [Transport regressions](../logs/complete-function-base-regressions.log)

The final audit verified the raw outputs, prompt and response hashes, provider identity and all eight sandbox receipts. It found zero cloud fallbacks and zero overlapping inference intervals. Ollama reported Qwen unloaded before Nemotron started and an empty resident list after Nemotron unloaded. The host retained about 25.4 GiB free against the 15 GiB reserve. The workflow status hash matched its pre-run value, and the authorized scope still matched the verified checkpoint inputs. Historical records, production role assignments and model files were preserved. Phase 12, production deployment and final release approval remain separately gated. [Authorization](../state/model_evaluation/complete-function-openclaw/authorization.json) · [Live verification and evidence index](../logs/complete-function-live-verification.json) · [Machine-readable comparison](CODE_GENERATION_METHOD_COMPARISON.json)
