# Infrastructure acceptance

| Component | Observed status |
| --- | --- |
| Ubuntu and NVIDIA | Ubuntu 22.04.5 LTS and working NVIDIA 580.178.04 driver |
| Ollama | 0.40.19, local-only on 127.0.0.1:11434, cloud disabled, inference concurrency one |
| Nemotron | Exact Q4_K_M tag and digest verified. Routine context 16,384 |
| OpenClaw | 2026.11.13 on Node.js 24.23.0, loopback Gateway and inference-only active profile |
| Rootless Docker | 29.10.1 with enforced CPU, memory, swap and PID limits |
| Calculator acceptance | Reviewed mapped-writer run passed six independent tests |
| Storage | Internal active data and separately verified WD Elements archive location |

The deep OpenClaw audit returned an operator.read scope warning. Authenticated Gateway inference passed independently. The 32,768-token Docker and inference combination remains unverified. [OpenClaw report](PHASE_04_OPENCLAW_REPORT.md) · [Sandbox report](PHASE_05_SANDBOX_REPORT.md) · [Storage strategy](STORAGE_STRATEGY.md)
