# Phase 01 — NVIDIA and system dependencies

**Complete.** The native host checks succeeded with the existing Ubuntu driver and utilities. No package installation or reboot was required.

| Check | Observed result | Exit |
| --- | --- | --- |
| NVIDIA PCI and kernel binding | GeForce RTX 4060 at PCI ID `10de:2808`, bound to the NVIDIA kernel driver | 0 |
| NVIDIA GPU query | Driver `580.178.04`, CUDA compute capability 8.9, 8,188 MiB VRAM | 0 |
| NVIDIA sample | 363 MiB used, 7,440 MiB free, 9% GPU utilization | 0 |
| Python | 3.10.12. JSON, SSL, and HTTP client imports and JSON parsing succeeded. | 0 |
| Git | 2.34.1. `git hash-object --stdin` returned the empty input hash. | 0 |
| Required utilities | curl, tar, zstd, lspci, ss, systemctl, jq 1.6, flock 2.37.2, pgrep 3.3.17, and the CA certificate bundle available | 0 |

The loaded `580.178.04` open kernel module matches the installed Ubuntu `nvidia-driver-580-open` package. Ollama lists the RTX 4060 as supported and specifies driver 550 or newer for compute capability 8.9. The installed driver meets that documented requirement. Local inference will verify actual GPU offloading. [Ollama GPU hardware support](https://docs.ollama.com/gpu)

[Dependency script](../scripts/01_system_dependencies.sh) · [Verification transcript](../logs/phase-01-dependencies.log)
