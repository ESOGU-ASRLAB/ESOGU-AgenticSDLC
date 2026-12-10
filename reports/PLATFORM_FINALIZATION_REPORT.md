# ASRLab AI-SDLC Platform Finalization Report

Date: 3 December 2026  
Maintenance reviewer: `BKANBER`  
Workstation: `matisse` (Ubuntu 22.04.5 LTS, RTX 4060 8 GiB VRAM, loopback-only runtime)

## 1. Persistent services and controlled restart verification

Pre-migration state was verified empty (`0` running/ready/reconciliation-required jobs) and backed up consistently via `sqlite3.Connection.backup()` alongside transient unit definitions in `state/native_openclaw/backups/pre-migration-20261203/`.

During migration, `configs/systemd/asrlab-docker-rootless.service` initially exited with status 127 because `sysctl` requires `/usr/sbin` in `PATH`. Adding `/usr/sbin` and `XDG_RUNTIME_DIR=%t` (matching the prior transient unit) resolved startup immediately. All four units passed `systemd-analyze --user verify`, were installed to `~/.config/systemd/user/` (mode `0600`), enabled (`Linger=yes`), and passed controlled restart verification:

| User unit | Active | Enabled | PID (post-restart) | Parent | Restart verified |
| --- | --- | --- | --- | --- | --- |
| `asrlab-docker-rootless.service` | `active` | `enabled` | `1344493` | `systemd` (PID 1001) | Yes (`rootless`, `seccomp`, Docker 29.10.1) |
| `asrlab-openclaw-phase04.service` | `active` | `enabled` | `1344937` | `systemd` (PID 1001) | Yes (`Gateway Health OK (0ms)`, loopback 18789) |
| `asrlab-native-worker.service` | `active` | `enabled` | `1344497` | `systemd` (PID 1001) | Yes (cycled via `Requires=asrlab-docker-rootless.service`) |
| `asrlab-native-dashboard.service` | `active` | `enabled` | `1344880` | `systemd` (PID 1001) | Yes (`http://127.0.0.1:19001/health` -> `{"ok": true}`) |

- **Duplicate worker prevention:** Verified (`orchestrator.native_worker serve --once` exited `1` with `worker.lock` contention while the persistent worker was running).
- **Host independence:** All four services run directly under `systemd --user` (`Linger=yes`) with no VS Code, Codex, or interactive terminal dependency.
- **Preserved services:** `ssh`, `rustdesk`, and `ollama` remained `active` and untouched. No OS reboot occurred.
- **Evidence:** `state/native_openclaw/evidence/PERSISTENT_SERVICES_VERIFICATION.json`

## 2. Management dashboard and Virtual Office integration

- **Loopback URL:** `http://127.0.0.1:19001` (Host + `Sec-Fetch-Site` + same-origin JSON + Bearer key `state/native_openclaw/dashboard.key` mode `0600`).
- **Completed workflows:** Project intake, staged repository import listing (`GET /api/imports`), natural-language task submission (`POST /api/control` with `task`), local model selection, start/pause/resume/cancel, artifact & file preview, unified code diff (`GET /api/diff`), independent sandbox test receipt & log inspection (`GET /api/verifications`), exact SHA-256 human approvals, deliverable ZIP download (`GET /api/package`), and live CPU/RAM/GPU/VRAM/disk (15 GiB reserve headroom) telemetry.
- **Virtual Office (`dashboard/office.js`):**
  - Pinned upstream `ringhyacinth/Star-Office-UI` commit: `f29c107e9728a72f2635f10b4e8203b29b37221d` (`dashboard/vendor/star-office/UPSTREAM_PIN.json`).
  - MIT-licensed `frontend/layout.js` (`sha256: 5f70b690...`) and `LICENSE` (`sha256: 7607d66f...`) verified byte-for-byte. Upstream non-commercial raster artwork and third-party LimeZu sprites were excluded and replaced with original lightweight Canvas pixel-art avatars and room zones.
  - Total `dashboard/` footprint: **60,415 bytes (~59 KiB)**, zero external dependencies, zero artificial activity, all 12 office states mapped from real controller/tool/telemetry state.
- **Deterministic tests:** `python3 -B -m unittest -v tests/test_native_platform.py` -> **9/9 OK** (including all 8 installed OpenClaw read-only profiles, 12 Virtual Office states, diff/task/lock checks, reusable project-scoped native edit session policy, and endurance snapshot invariants).
- **Real Chrome screenshots:**
  - Idle unlocked dashboard & Virtual Office: `state/native_openclaw/evidence/screenshots/01-dashboard-idle.png`
  - Live active `Main Orchestrator (Planning)` on `temp-range-01`: `state/native_openclaw/evidence/screenshots/02-virtual-office-active.png`
  - Preserved `RECONCILIATION_REQUIRED` failure & live VRAM/model telemetry: `state/native_openclaw/evidence/screenshots/03-dashboard-gate-or-stop.png`

## 3. Native SDLC improvements and reusable native edit workflow

- **General Developer worker (`orchestrator/native_worker.py`):** Uses nonroot read-only snapshots and structured file proposals with bounded Markdown for planning/documentation stages and structured validation for Developer/QA/Security/DevOps.
- **Reusable project-scoped native edit session (`orchestrator/native_edit_session.py`):** Explicitly separated from the general worker. Requires per-project `AUTHORIZATION.json`, confines container UID/GID `0:0` (rootless-mapped to host `1000:1000`) strictly to that project's disposable Developer edit session with `exec` denied, never enables global UID 0, and keeps tests in separate nonroot (`1000:1000`) read-only sandboxes.
- **Turn vs request tracking (`orchestrator/native_transport.py`):** Tracks OpenClaw `agent_turns` separately from Ollama `model_requests`, `completed_model_requests`, `rejected_requests`, tokens, and `cloud_fallbacks` (`0`).

## 4. Actual live SDLC acceptance run (`temp-range-01`)

- **Submitted via:** Live dashboard API (`POST /api/intake` SHA-256 `3e95de60047a802902dd2798963203b60a26a632ee16960c6f7ff9825b6f848c`, `POST /api/control` task SHA-256 `954f90f50f380f5d2002e171d9677091853d838a2683bdae6a670ae5c91684f3`).
- **Model:** `nemotron-3.5-lightning:30b-a3b-q4_K_M` (`cloud_fallbacks: 0`).
- **Business logic authorship:** Codex wrote zero application code for `temp_range.py` (only the independent operator fixture `tests/temp_range_acceptance_fixture.py` outside `state/native_openclaw/`).
- **Observed Virtual Office activity:** `Main Orchestrator` moved live to the **Planning & Architecture** zone (`Planning`, elapsed timer ticking), transitioned through real `Reading` states (native `read` tool calls on requests 2–7), then `Planning` (requests 8–16), while the other 7 avatars remained calmly idle.
- **Stage outcomes:**

| Stage | Status | Agent turns / Ollama reqs | Outcome |
| --- | --- | --- | --- |
| `main` (Orchestrator) | `RECONCILIATION_REQUIRED` | `1 turn / 16 reqs` (5 rejected by 16-req cap) | Timed out after 110s (`83,203` prompt tokens, `1,056` output tokens, `0` cloud fallbacks). Preserved and displayed in dashboard. |
| `requirements` through `release` | `BLOCKED` | `0 / 0` | Did not run; worker safely halted scheduling pending reconciliation. |

**Full eight-role live acceptance has NOT passed.** The Orchestrator turn failure is preserved without entering a new recovery cycle.

- **Evidence:** `state/native_openclaw/evidence/LIVE_SDLC_TEMP_RANGE_01.json`, `state/native_openclaw/temp-range-01/turns/main/1/inference.json`

## 5. Remaining blockers and readiness status

1. **Active reconciliation gate on `temp-range-01`:** One read-only sandbox container (`asrlab-sdlc-3754f6b-workspace-fb248c819e39dab8ac7f99a501d03fc8`) remained running after the 110s CLI timeout, and `temp-range-01:native_sdlc/main` is in `RECONCILIATION_REQUIRED`, blocking new job dispatch until reconciled.
2. **Model turn-loop behavior on `nemotron-3.5-lightning:30b-a3b-q4_K_M`:** In the live Orchestrator turn, the model looped across 16 Ollama chat requests (consuming 110s) rather than emitting its final Markdown plan within budget. Testing another installed model (e.g. `qwen2.5-coder:14b`) or tightening the Orchestrator prompt / container cleanup on timeout is a follow-up item once reconciled.
3. **24-hour endurance readiness:** Harness implemented (`orchestrator/native_endurance.py`), bounded journal logging active, disk headroom healthy (**17.43 GiB free**, ~2.43 GiB over the 15 GiB reserve). Ready to start under separate authorization **after** reconciling `temp-range-01` and stopping its leftover sandbox container. Human approval gates remain strictly manual during endurance runs.
4. **Future authorized remote access:** Not enabled (strict loopback on `11434`, `18789`, `19001`). Prerequisite before any remote exposure: reverse-proxy TLS + strong auth/VPN/Tailscale boundary and explicit authorization.

## 6. Concise operator instructions

- **Dashboard URL:** `http://127.0.0.1:19001` (unlock key: `state/native_openclaw/dashboard.key`, mode `0600`).
- **Service status & bounded logs:**
  ```bash
  systemctl --user status asrlab-docker-rootless asrlab-openclaw-phase04 asrlab-native-worker asrlab-native-dashboard
  journalctl --user -u asrlab-native-worker -n 50 --no-pager
  ```
- **Reconcile `temp-range-01` when ready (stop leftover container first, confirm Ollama idle):**
  ```bash
  DOCKER_HOST="unix:///run/user/$(id -u)/asrlab-docker/docker.sock" ~/.local/share/asrlab-docker/bin/docker stop asrlab-sdlc-3754f6b-workspace-fb248c819e39dab8ac7f99a501d03fc8
  python3 -B -m orchestrator.native_worker reconcile temp-range-01 main --reviewer BKANBER --evidence "Stopped timed-out sandbox and confirmed Ollama idle"
  ```
- **Independent Developer verification (before approving Developer stage):**
  ```bash
  python3 -B -m orchestrator.native_worker verify <PROJECT> <CANDIDATE_SHA256> /path/to/operator_tests.py --reviewer BKANBER
  ```
- **Separately authorized 24-hour endurance run (do not start until authorized & queue reconciled):**
  ```bash
  python3 -B -m orchestrator.native_endurance run --hours 24 --interval 60 --authorized-by BKANBER
  ```
