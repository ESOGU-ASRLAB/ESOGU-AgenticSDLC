# Phase 02 — Ollama

**Complete.** The first attempt stopped at the noninteractive sudo check with exit 1. After the user authenticated in a local Ubuntu terminal, the installer exited 0 and a separate host verification exited 0. [Installation transcript](../logs/phase-02-install.log) · [Independent verification](../logs/phase-02-verification.log)

The selected version is **Ollama 0.40.19**, the official latest stable release returned by GitHub on 2 December 2026. The project’s published security guidance recommends staying current. This release is newer than the fix for CVE-2026-103663 listed by NVD. The RTX 4060 and driver 580.178.04 meet Ollama's documented GPU requirements. The exact target model is listed in Ollama's official library. Actual model loading will be verified in Phase 03. [Release](https://github.com/ollama/ollama/releases/tag/v0.40.19) · [Security guidance](https://github.com/ollama/ollama/security) · [NVD](https://nvd.nist.gov/vuln/detail/CVE-2026-103663) · [GPU support](https://docs.ollama.com/gpu) · [Model listing](https://ollama.com/library/nemotron-3.5-lightning:30b-a3b-q4_K_M)

## Installer review

The download of the official shell installer succeeded. Syntax validation exited 0 and its SHA-256 was `17659c2456c9e65a3b11056b76da51774911cb822f47bf44f7f3ecc0c40528a8`. Review found that the default installer can delete an existing library directory and change GPU packages and user groups. The deployment uses the official manual installation procedure with the versioned Linux AMD64 archive, checks GitHub's published asset length and SHA-256 before extraction, and configures the service before starting it. [Official Linux documentation](https://docs.ollama.com/linux)

- CLI path `/usr/local/bin/ollama` points to the pinned binary under `/opt/asrlab/ollama/0.40.19`.
- The systemd unit uses a dedicated `ollama` service account and persistent model storage at `/var/lib/ollama/models`.
- The prepared configuration binds `127.0.0.1:11434`, sets `OLLAMA_NO_CLOUD=1`, allows one request at a time and one loaded model, and sets a 4,096-token default context. [Ollama local settings](https://docs.ollama.com/faq)
- The preliminary and installed service unit validation both exited 0. Host systemd reported messages about existing netplan and snapd units. [Preflight transcript](../logs/phase-02-preflight.log)

[Installation script](../scripts/02_install_ollama.sh) · [Prepared systemd unit](../configs/ollama.service)

## Verified archive

The official Linux AMD64 archive was staged at `/tmp/asrlab-ollama-review.yL4BPpEG/ollama-linux-amd64.tar.zst`. The observed length was 1,649,689,331 bytes. The checksum matched the published SHA-256 `8eb99f9dd91c82f4c51a2c891415bfbdf07bd43f627d82514c47dfd613d2070f`. The installer accepts this staged archive and rechecks it before extraction. [Archive transcript](../logs/phase-02-archive.log)

## Installed service checks

| Check | Observed | Exit |
| --- | --- | --- |
| `ollama --version` | 0.40.19 | 0 |
| `systemctl is-active ollama` and `systemctl status ollama` | Active since 17:01:51 TRT. Exactly one serving process matched systemd PID 11765 at verification. | 0 |
| `systemctl is-enabled ollama` | Enabled | 0 |
| `GET /api/version` | `{"version":"0.40.19"}` | 0 |
| `GET /api/tags` | `{"models":[]}` | 0 |
| `ss` on port 11434 | One listening socket bound to `127.0.0.1:11434` | 0 |
| Effective systemd settings | Service user and group `ollama`. One parallel inference and one loaded model. Default context 4,096. | 0 |
| Service journal | Cloud disabled. CUDA 13.0 detected the RTX 4060 at compute capability 8.9, with 7.1 GiB available at startup. | 0 |

[Independent verification transcript](../logs/phase-02-verification.log)
