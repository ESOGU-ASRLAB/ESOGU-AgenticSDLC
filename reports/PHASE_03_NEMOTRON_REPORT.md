# Phase 03 — NVIDIA Nemotron

**Complete.** The authorized model pull exited 0. Ollama verified the downloaded blobs and the installed manifest matches the official registry digest. The local service passed independent verification. Sequential inference was stable at all four tested context allocations through 32,768 tokens. [Download transcript](../logs/phase-03-download.log) · [Model verification](../logs/phase-03-model-verification.log) · [Final host verification](../logs/phase-03-final-host-verification.log)

| Property | Official registry or host preflight |
| --- | --- |
| Exact tag | `nemotron-3.5-lightning:30b-a3b-q4_K_M` |
| Registry manifest SHA-256 | `e7a64ff15fb174c42b4f463e5c888c4f2c7b9cabf9e8d65a1c0874405426c1b2` |
| Advertised architecture and quantization | `nemotron_h_moe`, `Q4_K_M` |
| Model weights | 25,430,738,944 bytes |
| Declared total blobs | 25,430,749,387 bytes |
| Available disk at preflight | 59,702,136,832 bytes on the model-store filesystem |
| RAM and GPU at preflight | 29,007,704,064 bytes of available system RAM, 7,419 MiB of free VRAM |

The model occupies 25,430,749,387 bytes in Ollama's listing. After the pull, 34,264,776,704 bytes were available on the model-store filesystem. The local CLI reported 32.9B total parameters, a 2,688 embedding length, and a minimum Ollama version of 0.32.9. The installed 0.40.19 meets this requirement. [Official listing](https://ollama.com/library/nemotron-3.5-lightning:30b-a3b-q4_K_M) · [Manifest and host checks](../logs/phase-03-preflight.log)

## Inference verification

The benchmark begins with 4,096 tokens and checks Ollama's actual allocation before progressing through 8,192, 16,384, and 32,768. A lookup prompt grows as the requested context grows. The report records processed prompt tokens alongside the configured context.

The first run stopped after 4,096 because its zero-page-out threshold detected about 162 MiB written to swap. All local calls completed, minimum available RAM was 26.1 GiB, and minimum free VRAM was 1,307 MiB. The retry retains the 4 GiB RAM and 256 MiB VRAM floors and allows up to 256 MiB of swap growth or page-outs per stage. Review also found that the first requirements brief omitted role permissions and CSV export. The retry makes all six required functional areas explicit and validates their presence. [Initial benchmark data](../logs/phase-03-benchmark-initial.json) · [Initial benchmark transcript](../logs/phase-03-benchmark-initial.log)

The benchmark preflight exercised the real host sampler and local version endpoint. It also checked the JSON validator and verified source staging. The model was unloaded between context stages and after inference. Every request used the loopback API with Ollama cloud features disabled. [Benchmark preflight](../logs/phase-03-benchmark-preflight.log) · [Benchmark transcript](../logs/phase-03-benchmark.log)

## Benchmark

The first call on this host at 4,096 tokens took 62.82 seconds. The API attributed 31.44 seconds to loading, 29.14 seconds to prompt evaluation, and 2.23 seconds to generating 45 tokens at 20.16 tokens/s. On the retry, the operating system's file cache was warm. Each row gives the model load from the first call at the context and the metrics from the subsequent lookup. [Full benchmark data](NEMOTRON_BENCHMARK.json)

| Allocated context | Cached reload (s) | Lookup prompt tokens | Prompt evaluation (s) | Generation (s) | Generated tokens | Generation tokens/s | Lookup latency (s) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4,096 | 3.62 | 1,739 | 6.55 | 0.067 | 3 | 45.04 | 6.64 |
| 8,192 | 3.54 | 3,421 | 11.41 | 0.068 | 3 | 44.40 | 11.51 |
| 16,384 | 3.44 | 6,814 | 22.38 | 0.069 | 3 | 43.38 | 22.49 |
| 32,768 | 3.54 | 13,571 | 42.26 | 5.856 | 3 | 0.51 | 48.20 |
| 32,768 repeat | 3.64 | 13,571 | 42.04 | 0.080 | 3 | 37.60 | 42.18 |

The 5.856-second generation outlier occurred once. The repeat processed the same 13,571-token lookup with 0.080 seconds of generation. The short English prompt generated at approximately 38 tokens/s at all four allocations. The requirements brief at 4,096 generated 1,060 tokens at 35.18 tokens/s with 33.06 seconds of total latency. [32,768-token repeat](../logs/phase-03-32k-repeat.json)

| Allocated context | Minimum available RAM (GiB) | Peak GPU memory used (MiB) | Minimum free VRAM (MiB) | Peak host CPU | Peak GPU |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4,096 | 26.10 | 6,496 | 1,308 | 25.7% | 100% |
| 8,192 | 26.74 | 6,524 | 1,280 | 26.3% | 99% |
| 16,384 | 26.78 | 6,590 | 1,214 | 24.5% | 99% |
| 32,768 | 26.51 | 6,733 | 1,071 | 27.8% | 99% |
| 32,768 repeat | 26.73 | 6,812 | 992 | 23.9% | 99% |

The completed runs recorded zero new swap page-outs. `ollama ps` reported a 7% CPU and 93% GPU split for the runtime allocation at every context. After unloading, `/api/ps` returned an empty list. The service cgroup still held about 24 GiB in file cache and about 13 MiB of anonymous memory. Available disk space was 34.14 GB in the final host check. [Benchmark transcript](../logs/phase-03-benchmark.log) · [Cache accounting](../logs/phase-03-32k-repeat.log) · [Final host verification](../logs/phase-03-final-host-verification.log)

## Test results and readiness

| Checks | Passed | Failed |
| --- | ---: | ---: |
| Completed inference benchmark, including English, structured JSON, generated Python, requirements coverage, three repeat requests, and context lookups | 14 | 0 |
| Additional 32,768-token inference repeat | 2 | 0 |
| Independent local API and installed model integration tests | 3 | 0 |
| Independent tests of the reviewed inventory class | 6 | 0 |

The generated Python was saved in a temporary directory and reviewed before execution. The six tests exercised stock accumulation, removal, validation, missing SKUs, case sensitivity, and snapshot isolation. Both benchmark attempts produced the same reviewed SHA-256. [Generated-code unit tests](../logs/phase-03-inventory-tests.log)

The Ollama installer and model pull script each exited 0 when rerun. The scripts recognized the existing service and exact model without a service restart or another download. Git remained local on `main` with zero remotes. [Idempotency transcript](../logs/phase-03-idempotency.log)

The first requirements draft failed manual coverage review. The retry included all six functional areas and the requested performance, recovery, retention, and access constraints. Manual review still found an unsupported rule to escalate ordinary stock underflow and a missing conflict-review acceptance check. [Full benchmark data](NEMOTRON_BENCHMARK.json)

The local inference stack is ready for a single-job OpenClaw integration. Use 16,384 tokens for routine work and 32,768 when the task needs the additional context. The service default is 4,096. The longest measured input was 13,571 tokens inside the 32,768 allocation. Full-window input and a concurrent Docker sandbox remain unmeasured. Phase 04 is pending.

[Download script](../scripts/03_download_nemotron.sh) · [Benchmark script](../scripts/04_benchmark_nemotron.py) · [Integration tests](../tests/test_ollama_integration.py)
