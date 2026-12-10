# Qwen4-35B-A3B local evaluation

## Hardware and artifact selection

The workstation reported 31 GiB of system RAM, about 25 GiB available before testing, and an NVIDIA RTX 4060 with 8,188 MiB VRAM and 405 MiB in use. The approved ext4 model storage had about 576 GiB available before the download. The Ubuntu root filesystem had 20.23 GiB available against a 15 GiB reserve.

The selected model is Ollama's official `qwen4:35b-a3b-q4_K_M` package, derived from Alibaba's published Qwen4-35B-A3B. Its registry configuration declares Q4_K_M and a minimum Ollama version of 0.40.21. Its pinned manifest SHA-256 is `2590105c1e3ff8b0af8a47323af2ad954b1d4d547ff93b56ec765f9967d397cd`. Its five blobs total 36,981,025,364 bytes. The ggml-org estimates for its corresponding Q4_K_M and Q6_K packages are 21.9 GB and 29.2 GB of resident memory respectively, before runtime-dependent allocations. Q4_K_M was selected for headroom and will be judged on measured performance. [Qwen source model](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [Quantized packages](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) · [Official Ollama package](https://ollama.com/library/qwen4:35b-a3b-q4_K_M)

The official Ollama 0.40.21 Linux AMD64 runtime archive is pinned by SHA-256 `cd138f8e33433ad7d5c227859e7dc04f6333e69fb1ad1729da5d972602064d7b`. Download parts and weights are staged on `/srv/asrlab-data/qwen4-evaluation`. The runtime is started separately on loopback with local inference, one request and one loaded model at a time. The existing service configuration remains active during the download and trial. [Ollama 0.40.21 release](https://github.com/ollama/ollama/releases/tag/v0.40.21)

## Acceptance evidence

The coding harness accepted a known-correct synthetic implementation and rejected a known-incorrect one inside the existing rootless sandbox. The trial runs a cold text smoke test, two synthetic Python function tasks with independently authored acceptance fixtures, and a structured synthetic tool call followed by tool-result handling. The coding trial requests the platform's 16,384-token context and stays separate from the historical equipment-inventory experiments.

Requests, raw responses, resource samples, loaded model allocation, candidate code, independent test logs and result hashes are saved under `state/evidence/dual-boot-storage-20261204/qwen4/`. Download progress and resumable parts are stored on the data mount.

## Download and checksum verification (VERIFIED)

All five model blobs and the pinned Ollama `0.40.21` runtime archive completed download and passed strict SHA-256 verification on `/srv/asrlab-data/qwen4-evaluation`:

- **Model tag:** `qwen4:35b-a3b-q4_K_M` (`qwen4exp`, GGUF `Q4_K_M`, declared parameter size `56.4B`, runner `llamacpp`, capabilities: `completion`, `vision`, `tools`, `thinking`).
- **Pinned manifest SHA-256:** `2590105c1e3ff8b0af8a47323af2ad954b1d4d547ff93b56ec765f9967d397cd`.
- **Total declared package size:** `36,981,025,364` bytes (~`34.44 GiB`) across 5 verified blobs:
  - Main weights (`34 GiB`): `sha256-daea797ee6a0390bb39e5326cc8655400d2adaff038a9ef663991723546af1f5`
  - Vision projector (`861 MiB`): `sha256-fa3362663e3f003bf4b5af85b263beab3f9ca2deb1375b4237445cba3e159b2e`
  - License / metadata / template blobs: `sha256-a77197ae634a...` (`11,311` B), `sha256-8115ca07fd44...` (`179` B), `sha256-906ee87bde6c...` (`114` B).
- **Verified Ollama `0.40.21` archive:** `/srv/asrlab-data/qwen4-evaluation/ollama-linux-amd64.tar.zst` (`1,678,084,821` bytes, SHA-256 `cd138f8e33433ad7d5c227859e7dc04f6333e69fb1ad1729da5d972602064d7b`, extracted cleanly to `state/evidence/dual-boot-storage-20261204/qwen4/runtime-0.40.21` expanding `2,710,560,768` bytes).

## Isolated Ollama 0.40.21 acceptance results (VERIFIED — 8/8 PASSED)

All isolated trials ran on loopback `127.0.0.1:11435` under `asrlab-qwen4-evaluation.service` (`OLLAMA_NO_CLOUD=1`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1`, `MemoryHigh=27G`, `MemoryMax=29G`, `MemorySwapMax=512M`) while live Ollama `0.40.19` remained idle (`0` resident models).

### Primary prepared suite (`benchmarks/qwen4_local_acceptance.py` — 6/6 PASSED)

| Check | Context | Elapsed | Load | Input / Output Tokens | Prompt Speed | Decode Speed | Peak VRAM | Min Free RAM | Swap Out Pages | Result |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `smoke` (cold load) | `4096` | `79.70s` | `46.02s` | `31` / `2` | `1.15 tok/s` | `0.31 tok/s` | `7,282 MiB` | `23.74 GiB` | `0` | **PASS** (`READY`) |
| `intervals` (Python + sandbox) | `16384` | `13.86s` | `4.62s` | `75` / `126` | `17.70 tok/s` | `29.14 tok/s` | `7,268 MiB` | `23.91 GiB` | `81` | **PASS** (sandbox exit `0`) |
| `window` (Python + sandbox) | `16384` | `4.61s` | `0.002s` | `78` / `100` | `65.64 tok/s` | `35.81 tok/s` | `7,216 MiB` | `23.93 GiB` | `0` | **PASS** (sandbox exit `0`) |
| `tool_call` (native function call) | `4096` | `9.21s` | `5.45s` | `201` / `31` | `94.39 tok/s` | `35.21 tok/s` | `7,199 MiB` | `23.91 GiB` | `2,189` | **PASS** (`read_fixture_temperature(VALVE-17)`) |
| `tool_result` (tool follow-up) | `4096` | `0.77s` | `0.001s` | `252` / `3` | `1070.42 tok/s` | `34.17 tok/s` | `7,160 MiB` | `23.76 GiB` | `1,254` | **PASS** (`23`) |
| `openclaw` (`openclaw_call` stream) | `16384` | `5.61s` | `5.02s` | `31` / `2` | `63.50 tok/s` | `20.21 tok/s` | `7,162 MiB` | `23.61 GiB` | `6,218` (cum.) | **PASS** (`READY`, `0` stderr) |

### Supplementary isolated suite (`benchmarks/qwen4_supplementary_acceptance.py` — 2/2 PASSED)

| Check | Context | Elapsed | Streaming TTFT | Load | Input / Output Tokens | Prompt Speed | Decode Speed | Peak VRAM | Min Free RAM | Result |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `structured_json` (`format="json"`) | `16384` | `6.02s` | `5.266s` | `3.85s` | `79` / `29` | `55.81 tok/s` | `38.58 tok/s` | `7,180 MiB` | `24.02 GiB` | **PASS** (exact schema match) |
| `code_repair` (test feedback + sandbox) | `16384` | `3.78s` | `1.696s` | `0.001s` | `280` / `81` | `167.17 tok/s` | `38.87 tok/s` | `7,254 MiB` | `23.84 GiB` | **PASS** (sandbox exit `0`) |

### Memory, offloading, and stability summary

- **CPU/GPU offloading (`16,384` context, `intervals.allocation.json` & `runtime-journal.txt`):** `42/42` layers offloaded to GPU (`CUDA0` RTX 4060, `size_vram = 5,267,836,106` B ≈ `4.91 GiB`, peak nvidia-smi VRAM `7,282 MiB / 8,188 MiB`) with overflowing MoE expert tensors memory-mapped on CPU (`CPU_Mapped` ≈ `13.16 GiB`, total resident `19,400,847,520` B ≈ `18.07 GiB`).
- **RAM & swap stability:** Peak system RAM used stayed around `7.4–7.6 GiB` above OS baseline (`>= 23.6 GiB` RAM available throughout), zero OOM events, zero `swap_in_pages` during active inference, and `done_reason: "stop"` on all 8 requests.
- **Evidence receipts:** `state/evidence/dual-boot-storage-20261204/qwen4/acceptance/{summary.json,sha256.json}`, `state/evidence/dual-boot-storage-20261204/qwen4/supplementary/{summary.json,sha256.json}`, `state/evidence/dual-boot-storage-20261204/qwen4/runtime-journal.txt`.

## Production Ollama 0.40.21 switch & dashboard activation status

- **Current live state (verified):**
  - Live Ollama service remains `active`/`enabled` on `0.40.19` (`/opt/asrlab/ollama/0.40.19/bin/ollama`) bound to `127.0.0.1:11434`, `0` resident models, all 3 original pinned model digests verified unchanged (`nemotron-3.5-lightning:30b-a3b-q4_K_M`, `qwen2.5-coder:7b`, `qwen2.5-coder:14b`).
  - Both ASRLab SQLite queues (`state/orchestration.sqlite3`, `state/native_openclaw/orchestration.sqlite3`) have `0` active/pending jobs and `0` started attempts.
  - All 7 system/user services are `active` and `enabled`; `scripts/27_verify_asrlab_storage_services.sh` passed completely.
  - Disk headroom: **`17.60 GiB` free on `/`** (`18,902,056,960` bytes, well above the 15 GiB reserve) and **`540.06 GiB` free on `/srv/asrlab-data`** (`579,881,611,264` bytes).
  - Timeout policy calibrated in `configs/model_timeouts.json` (`qwen4:35b-a3b-q4_K_M`: `total_seconds: 300`, `inactivity_seconds: 90`).
- **Pending step (blocked only on local TTY `sudo` password):**
  - `sudo -n true` requires the local operator password (no `NOPASSWD` sudoers entry is configured).
  - All preconditions of `scripts/30_enable_qwen4_ollama.sh` are verified green (same-filesystem `dev=66309` atomic move to `/opt/asrlab/ollama/0.40.21`, `0.40.19` preserved at `/opt/asrlab/ollama/0.40.19`, automatic rollback on failure, live smoke test, `scripts/31_register_qwen4_dashboard.py`, and authenticated headless Chrome verification via `scripts/32_verify_qwen4_dashboard.cjs`).
  - Operator execution command on local TTY:
    ```bash
    sudo bash /home/matisse/ASRLab-AI-SDLC-Ubuntu/scripts/30_enable_qwen4_ollama.sh
    ```

## Rollback instructions (after activation)

If live activation ever needs to be reverted to Ollama `0.40.19` and the original three models:

```bash
python3 -B /home/matisse/ASRLab-AI-SDLC-Ubuntu/scripts/31_register_qwen4_dashboard.py \
    /home/matisse/ASRLab-AI-SDLC-Ubuntu/state/evidence/dual-boot-storage-20261204/qwen4 rollback
sudo systemctl stop ollama.service
sudo rm -f /etc/systemd/system/ollama.service.d/95-asrlab-qwen4-runtime.conf \
    /srv/asrlab-data/ollama/models/manifests-v2/ollama.com/library/qwen4/35b-a3b-q4_K_M
sudo ln -sfn /opt/asrlab/ollama/0.40.19/bin/ollama /usr/local/bin/ollama
sudo systemctl daemon-reload
sudo systemctl start ollama.service
```
