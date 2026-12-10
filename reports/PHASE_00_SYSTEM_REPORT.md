# Phase 00 — System discovery

Discovery ran on 2 December 2026 at 16:52 in Europe/Istanbul. The native host probe verified GPU access and systemd directly. The initial sandbox probe could not access the NVIDIA device nodes or host PID 1.

| Area | Observed |
| --- | --- |
| OS | Native UEFI Ubuntu 22.04.5 LTS, Linux `6.8.0-149-generic`, x86-64. `systemd-detect-virt` returned `none` with its expected exit code 1. |
| CPU | Intel Core i7-14700F, 20 physical cores, 28 logical CPUs |
| System RAM | 31.18 GiB usable, 26.73 GiB available at the sample |
| Swap | 8.00 GiB swap file, 0 used |
| Storage | 1 TB NVMe disk. The ext4 root filesystem backing the workspace, `/var`, and `/tmp` had 97.87 GiB capacity and 59.65 GiB available. |
| NVIDIA GPU | GeForce RTX 4060 with 8,188 MiB total VRAM, 383 MiB used, and 7,420 MiB free as reported by NVIDIA. GPU utilization was 23% at the sample. |
| NVIDIA driver | Ubuntu `nvidia-driver-580-open` package `580.178.04-0ubuntu0.22.04.1`. Kernel driver and `nvidia-smi` reported `580.178.04`. |
| Secure Boot | `mokutil --sb-state` reported disabled on the host |
| systemd | PID 1, version `249.11-0ubuntu3.23`, running |
| Development tools | Python 3.10.12 and Git 2.34.1 available. Node.js, npm, Docker, and Ollama were absent from the active PATH. |
| Relevant services | No listener on TCP ports 11434, 2375, or 2376. Ollama and Docker systemd units and standard Docker and Podman sockets were absent. |
| Git | Local repository initialized on `main` with no remotes |

Full command output and exit codes are in [the discovery log](../logs/phase-00-discovery.log). [Machine-readable inventory](SYSTEM_INVENTORY.json).

## Model feasibility

The official Ollama listing shows `nemotron-3.5-lightning:30b-a3b-q4_K_M`, short ID `e7a64ff15fb1`, architecture `nemotron_h_moe`, quantization `Q4_K_M`, and an advertised 25 GB download (about 23.3 GiB). Disk space is sufficient for one model download at the observed capacity. About 36 GiB would remain on that filesystem before accounting for Ollama, temporary files, any later sandbox images, and normal system growth. [Official model listing](https://ollama.com/library/nemotron-3.5-lightning:30b-a3b-q4_K_M)

The model is too large for the sampled 7.25 GiB of free VRAM. A split across CPU RAM and GPU VRAM is a plausible path for one inference workload at a short context. As a rough sizing calculation, if 5–7 GiB of weights fit on the GPU, roughly 16–18 GiB of the 23.3 GiB download size would remain for host memory. That leaves about 8–11 GiB of the sampled available RAM for runtime and context allocations, desktop fluctuations, and other tasks. This is a planning estimate. Actual placement can differ from download size, and some VRAM must be available for inference buffers. [Ollama context and offloading documentation](https://docs.ollama.com/context-length)

The sample already reflects the running desktop and operating system. Retain additional host headroom and allow a provisional 2–4 GiB for a future lightweight Docker sandbox, depending on its workload. Treat swap as a fallback signal. A conservative 4,096-token run is justified once the service and download are authorized. Advance through 8,192, 16,384, and 32,768 only if measured RAM, VRAM, offloading, and runtime stability support each step. A production context and concurrent sandbox capacity require real measurements.
