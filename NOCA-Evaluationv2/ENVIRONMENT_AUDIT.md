# Environment audit

Measured on 22–23 December 2026. Commands are in `scripts/`; raw output is in `evidence/`.

## Workstation

| Item | Measured |
|---|---|
| OS | Windows 11 Pro, build 26300 |
| CPU | Intel Core i9-14900, 24 cores / 32 threads |
| RAM | 63.7 GiB |
| GPU | NVIDIA RTX 4000 Ada, 20,475 MiB VRAM, driver 596.71, CUDA 13.2 |
| Free disk on C: | 394.8 GiB at the start |
| Virtualization | Hypervisor active. WSL2 present with one distribution, `docker-desktop`. No Ubuntu. |
| Docker | Desktop engine 29.1.2, kernel 5.15.146, cgroup v1, NVIDIA runtime present. It was stopped at the start. |
| Host tools | Node 22.15.0, Python 3.13.3, `codex` CLI present. `gh` is not logged in. No `uv`, no `openshell`. |

## ASRLab runtime (found running)

| Service | Address | State |
|---|---|---|
| Ollama 0.40.21 | 127.0.0.1:11434 | HTTP 200, loopback only |
| OpenClaw 2026.11.13 | 127.0.0.1:18789 | `/readyz` 200, loopback only |
| Dashboard | 127.0.0.1:19001 | HTTP 200, loopback only, read-only |

18 Ollama models are installed. The relevant ones are `qwen4:35b-a3b-q4_K_M` (vision, tools, thinking), `nemotron-3.5-lightning:30b-a3b-q4_K_M` (tools, thinking), and `qwen2.5-coder` 14B and 7B.

## Repositories

| Repository | Commit | Role |
|---|---|---|
| ASRLab-Windows | `6281761d` | Windows launcher plus the `studio-6e72b7b` source snapshot |
| ESOGU-AgenticSDLC | `9cf8cbe3` | Ubuntu source backup |
| NVIDIA/NOCA | `ae9ed5d1` (v0.0.2-dev-v1) | Evaluated here |

The snapshot is the AgenticSDLC source plus a local chat module, translations and dashboard changes.

## Is AgenticSDLC runnable on this machine?

Not the full pipeline. The repository calls itself a source backup for Ubuntu 22.04. The worker needs all of these, and none exist here:

- a rootless Docker socket at `/run/user/<uid>/asrlab-docker/docker.sock` (`native_profile.py:130`, `pilot_sandbox.py:63`)
- OpenClaw under `~/.local/share/asrlab-openclaw` (`native_profile.py:18`)
- POSIX calls that Windows lacks: `fcntl`, `os.getuid`, `os.statvfs`, `O_NOFOLLOW`

What does run here: the dashboard (through the Windows launcher's lock adapter), local chat, telemetry, and most of the test suites.

## Things to know about this machine

- **Port 8100 was open on all interfaces during the evaluation; it is now closed.** Starting Docker Desktop also started an unrelated `stlc-manager` stack that published the port on a Public Wi-Fi network. The operator later had that stack removed and added a firewall rule blocking inbound TCP 8100.
- **The network was unreliable.** The campus DNS servers stopped answering for about ten minutes, and GitHub's own addresses (140.82.x) kept dropping afterwards.
