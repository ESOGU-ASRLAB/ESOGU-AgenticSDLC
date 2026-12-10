# Phase 04 — OpenClaw and local Nemotron

**Complete with one security-audit warning.** On 2 December 2026, the authenticated local Gateway completed all five inference requests with the exact Nemotron model. Eleven of twelve acceptance checks passed and one returned a warning. There were zero failed or unrun checks. The Gateway remained active in a transient normal-user service. [Installation and verification transcript](../logs/phase-04-installation.log) · [Benchmark evidence](OPENCLAW_BENCHMARK.json)

## Installation

The native host preflight found no Node.js, npm, OpenClaw, or OpenClaw user unit. Port 18789 was free. Ollama 0.40.19 was active, listening locally, and had the exact Nemotron manifest installed on disk. Available disk was 34.14 GB at initial preflight, available RAM was 27.46 GiB, and swap use was about 103 MiB. The Ubuntu glibc version was 2.35.

| Component | Installed version and source |
| --- | --- |
| Node.js | v24.23.0 LTS, official Linux x64 archive with matching SHA-256 |
| npm | 11.21.3, bundled with Node.js |
| OpenClaw | 2026.11.13 (4325eea), official npm package with matching SHA-512 integrity |
| Runtime directory | `/home/matisse/.local/share/asrlab-openclaw` |
| OpenClaw package | `/home/matisse/.local/share/asrlab-openclaw/app/lib/node_modules/openclaw` |
| Package footprint | Node tree 206,402,408 bytes and OpenClaw dependency tree 589,791,044 bytes, measured with `du -sb` |
| Disk availability | 34.02 GB just before installation, 32.67 GB at completion with the archive/cache staging present, 33.03 GB at final recheck |

The Windows reference release matched an official stable OpenClaw release published on 1 December 2026. Its npm manifest accepts Node.js 24.16.0 through 24.x. Node 24.23.0 is from the supported LTS line and exceeds OpenClaw's security guidance of 24.22.1. The installed runtime passed an in-memory SQLite query. The published restricted-agent delegation fix landed in 2026.11.4. [OpenClaw release](https://github.com/openclaw/openclaw/releases/tag/v2026.11.13) · [Node.js release](https://nodejs.org/en/blog/release/v24.23.0) · [OpenClaw security guidance](https://github.com/openclaw/openclaw/security) · [Publisher advisory](https://github.com/openclaw/openclaw/security/advisories/GHSA-pw3x-g8v8-fvj2)

Installation used the verified official npm tarball with `--ignore-scripts`. The package's preinstall and postinstall entry points were inspected. The first npm attempt exited 1 because npm rejects the same config path for two levels. With distinct paths, the retry exited 0, installed 363 packages, and reported one deprecation notice for `node-domexception@1.0.0`. The version and SQLite checks succeeded. CLI help was inspected for the top-level CLI, onboard, config, gateway, models, agent, infer, security, and the specific inference command. The installer rerun reused both installed versions.

## Configuration and Gateway

The installed CLI initially rejected outdated heartbeat, memory-search, and discovery keys. The installed schema supplied the supported settings. The first Gateway attempt then exited 1 because OpenClaw refused to use a temp directory under the group-writable repository ancestor. The runtime moved to the private user data directory, preserving the repository permissions. The revised configuration passed validation and the Gateway started successfully.

- The single serving process listens on `127.0.0.1:18789` and `[::1]:18789`. Ollama listens on `127.0.0.1:11434`. The transient unit is `asrlab-openclaw-phase04.service`, with restart policy `no`. Ubuntu already had user lingering enabled. Installation left that setting in place and added no persistent startup unit.
- Gateway token authentication succeeded. A deliberately invalid test token was rejected with exit 1 and a token-mismatch error. The live config and backups are mode 0600 under a mode-0700 runtime directory. The Control UI, terminal, uploads, remote ID, Tailscale, automatic pairing, and mDNS are disabled.
- The exact route is `ollama/nemotron-3.5-lightning:30b-a3b-q4_K_M`, using native `http://127.0.0.1:11434` and an empty fallback list. The provider and default-agent timeouts are 300 seconds. The configured output budget is 2,048. Ollama confirmed an actual 16,384-token window from native `num_ctx`; the native response limit is pinned with `num_predict`.
- The only loaded optional plugin was Ollama. The agent tool policy denies all tools, elevated execution and host commands. Browser and web tools, messaging channels, cron, hooks, and memory search are disabled. The tests used the raw inference command, which skips the full agent prompt and tool surface. [Ollama configuration](https://docs.openclaw.ai/providers/ollama/configuration) · [Native context options](https://docs.openclaw.ai/providers/ollama/advanced) · [Gateway inference CLI](https://docs.openclaw.ai/cli/infer)
- No pre-existing user profile was found. Backups of the initial and intermediate ASRLab configurations are in `/home/matisse/.local/share/asrlab-openclaw/backups/`. The latest backup is `openclaw.20261202T160318.844054Z.json`. The configuration and startup reruns preserved the active process and created no additional backup.

## Acceptance checks

| Test | Result | Independent evidence |
| --- | --- | --- |
| 01 Ollama health | PASS | Active system service, version endpoint, exact manifest digest |
| 02 Gateway health | PASS | Active transient service, authenticated RPC, CLI status and health |
| 03 Exact model | PASS | Default route, effective provider config, one available local catalog entry |
| 04 Basic inference | PASS | Exact response `ASRLAB-READY` |
| 05 Structured JSON | PASS | Python parsed the response and validated keys, values, and exact types |
| 06 Effective provider | PASS | Five Gateway envelopes reported provider `ollama` and the exact tag |
| 07 No fallback | PASS | Only Ollama configured, no fallback entries, empty attempts on all five runs |
| 08 Runtime context | PASS | `/api/ps` and `ollama ps` both reported 16,384 tokens |
| 09 Resource utilization | PASS | 21 independent host samples, including samples during inference |
| 10 Repeated inference | PASS | Three sequential exact responses, same live Gateway PID afterward |
| 11 Local exposure | PASS | Independent socket table showed only loopback binds for both services |
| 12 Security configuration | WARNING | Zero critical findings. The deep audit probe reported `missing scope: operator.read`. |

The deep audit returned two informational findings. The first confirmed zero open chat groups or direct-message channels and disabled elevated tools, browser, and hooks. The second noted Nemotron's small-model classification and found web and browser tools disabled. The authenticated status RPC passed separately. The audit's scope warning remains open. The acceptance suite exited 0 with its documented warning status. [Benchmark evidence](OPENCLAW_BENCHMARK.json)

## Inference and resources

| Gateway request | Prompt tokens including cached tokens | Generated tokens | CLI end-to-end latency |
| --- | ---: | ---: | ---: |
| Basic | 72 | 7 | 2.259 s |
| Structured JSON | 96 | 19 | 3.281 s |
| Repeat 1 | 75 | 10 | 2.887 s |
| Repeat 2 | 75 | 10 | 2.887 s |
| Repeat 3 | 75 | 10 | 2.853 s |

The longest raw prompt used 96 of 16,384 tokens. The 2,048-token response reserve leaves 14,336 tokens before other per-turn overhead. Full agent prompt pressure remains unmeasured. The direct Ollama benchmark at the same allocation measured 38.01 generated tokens/s for a different English prompt and 22.49 seconds for a 6,814-token lookup. The Gateway measured CLI wall time and reported token counts. The workloads and timing boundaries differ, so the data support no throughput comparison. [Direct Ollama benchmark](NEMOTRON_BENCHMARK.json)

The Gateway peaked at 1.42 GiB RSS. The Ollama server peaked at 25.41 MiB RSS and its model runner at 24.13 GiB RSS, which includes file-backed model pages. Minimum available RAM was 25.52 GiB. Peak swap in use was 661.75 MiB, with 13,630 new page-outs across the host (53.24 MiB at 4 KiB per page). Peak GPU utilization was 95%. Peak VRAM used was 6,774 MiB, and minimum free VRAM was 1,029 MiB. Ollama reported the same 7% CPU / 93% GPU runtime split as its direct benchmark.

The workstation is ready to begin Phase 05 for Docker sandbox installation and validation. The audit scope warning, full agent prompt pressure, and resource headroom with a running sandbox should be checked before enabling agentic execution. Phase 05 is pending.
