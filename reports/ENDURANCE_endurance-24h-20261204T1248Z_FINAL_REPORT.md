# ASRLab 24-Hour Autonomous Endurance Report (`endurance-24h-20261204T1248Z`)

## 1. Executive Summary
- **Final Assessment:** **`FAIL`**
- **Infrastructure Stability Verdict:** `FAIL`
- **Autonomous Workload Verdict:** `FAIL`
- **Rationale:** One or more infrastructure acceptance criteria failed: completed_planned_window
- **Stop Reason:** `signal_15`

## 2. Test Configuration
- **Run ID:** `endurance-24h-20261204T1248Z`
- **Authorized By:** `BKANBER`
- **Primary Model:** `qwen4:35b-a3b-q4_K_M`
- **Planned Duration:** `24.0` hours (`60`s telemetry interval)
- **Workloads Config:** `/home/matisse/ASRLab-AI-SDLC-Ubuntu/configs/endurance_24h_workloads.json`
- **Evidence Directory:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z`
- **Human Production Gate:** Enforced (`human_review_auto_approval_enabled: false`)

## 3. Actual Start and End Timestamps
- **Started (UTC):** `2026-12-04T13:29:27Z`
- **Expected End (UTC):** `2026-12-05T13:29:27Z`
- **Actual End (UTC):** `2026-12-04T14:34:57Z`
- **Elapsed:** `1.092h` (`3929.9s`, `4.55%` of planned window)
- **Telemetry Samples Recorded:** `66`

## 4. Infrastructure Acceptance & Service Availability
| Criterion | Result |
| :--- | :---: |
| `completed_planned_window` | FAIL |
| `no_unhandled_oom_events` | PASS |
| `no_data_corruption` | PASS |
| `no_unresolved_orphaned_containers` | PASS |
| `no_duplicate_workers` | PASS |
| `no_overlapping_inference` | PASS |
| `no_cloud_fallback` | PASS |
| `root_disk_reserve_preserved` | PASS |
| `persistent_services_healthy` | PASS |

| Service Unit | Active Samples | Availability | Baseline Restarts | Restart Delta |
| :--- | :---: | :---: | :---: | :---: |
| `asrlab-docker-rootless.service` | `66/66` | `100.0%` | `0` | `0` |
| `asrlab-openclaw-phase04.service` | `66/66` | `100.0%` | `0` | `0` |
| `asrlab-native-worker.service` | `66/66` | `100.0%` | `0` | `0` |
| `asrlab-native-dashboard.service` | `66/66` | `100.0%` | `0` | `0` |
| `ollama.service` | `66/66` | `100.0%` | `0` | `0` |
| `ssh.service` | `66/66` | `100.0%` | `0` | `0` |
| `rustdesk.service` | `66/66` | `100.0%` | `0` | `0` |

- **Ollama Loopback Reachability:** `100.0%`
- **Dashboard `/health` Availability:** `100.0%`
- **Final SQLite Integrity (`PRAGMA integrity_check`):** `ok`

## 5. Resource Usage, Temperature & Memory Observations
- **CPU Utilization:** min `0.8%` / avg `3.79%` / max `25.4%`
- **GPU Utilization:** min `2.0%` / avg `10.15%` / max `86.0%`
- **CPU Package Temperature:** min `39.0°C` / avg `42.95°C` / max `61.0°C`
- **GPU Temperature:** min `42.0°C` / avg `49.38°C` / max `57.0°C`
- **NVMe SSD Temperature:** min `30.9°C` / avg `36.31°C` / max `38.9°C`
- **RAM Used:** min `4.54 GiB` / avg `5.46 GiB` / max `7.38 GiB`
- **VRAM Used:** min `0.58 GiB` / avg `1.8 GiB` / max `7.06 GiB`
- **Swap Used:** min `2.2 GiB` / avg `2.29 GiB` / max `2.33 GiB`
- **Root Filesystem (`/`) Free:** baseline `17.49 GiB`, min `17.43 GiB`, final `17.43 GiB` (delta `-56.14 MiB`; 15 GiB floor preserved: `True`)
- **Model Storage (`/srv/asrlab-data`) Free:** baseline `505.62 GiB`, min `505.61 GiB`, final `505.61 GiB`
- **Max Queue Depth / Running Containers / Orphaned Containers:** `1` / `0` / `0`
- **OOM Events / Service Journal Errors / Overlapping Inference Samples:** `0` / `0` / `0`

## 6. Autonomous Workload Completion & Token Metrics
- **Scheduled / Submitted / Completed / Failed / Incomplete / Unsubmitted:** `6` / `1` / `0` / `0` / `1` / `5`
- **Completion Rate (Completed / Submitted):** `0.0%`
- **Total Local LLM Requests:** `6`
- **Total Tokens:** `28511` (`15186` prompt + `13325` output)
- **Total Retries / Automatic Repairs Succeeded / Auto-Reconciliations:** `1` / `0` / `0`
- **Model Switches / Cloud Fallbacks:** `0` / `0`

| Project ID | Title | Kind | Status | Duration (s) | Requests | Tokens | Retries | Switches | Tests | Release |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `e24-t1248z-01-metadata` | Research Metadata Manager | `new_project` | `PAUSED` | `—` | `6` | `28511` | `1` | `0` | `N/A` | `NO` |
| `e24-t1248z-02-summarizer` | Experiment Results Summarizer | `new_project` | `PENDING_DISPATCH` | `—` | `0` | `0` | `0` | `0` | `N/A` | `NO` |
| `e24-t1248z-03-inventory` | Local Laboratory Inventory CLI | `new_project` | `PENDING_DISPATCH` | `—` | `0` | `0` | `0` | `0` | `N/A` | `NO` |
| `e24-t1248z-04-stats` | Offline Dataset Statistics Utility | `new_project` | `PENDING_DISPATCH` | `—` | `0` | `0` | `0` | `0` | `N/A` | `NO` |
| `e24-t1248z-05-report` | Research Report Generator | `new_project` | `PENDING_DISPATCH` | `—` | `0` | `0` | `0` | `0` | `N/A` | `NO` |
| `e24-t1248z-06-repair` | Synthetic Calibration Repository Bug Repair | `existing_repo_repair` | `PENDING_DISPATCH` | `—` | `0` | `0` | `0` | `0` | `N/A` | `NO` |

## 7. Automatic Recovery & Failure Analysis
- **`e24-t1248z-01-metadata` (`PAUSED`):** PAUSED

## 8. Evidence File Paths
- **evidence_dir:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z`
- **authorization:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/AUTHORIZATION.json`
- **preflight:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/PREFLIGHT.json`
- **samples:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/samples.jsonl`
- **workload_events:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/workload_events.jsonl`
- **summary:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/SUMMARY.json`
- **workload_results:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/WORKLOAD_RESULTS.json`
- **final_report_json:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/FINAL_REPORT.json`
- **final_report_md:** `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-24h-20261204T1248Z/FINAL_REPORT.md`

## 9. Recommendations for Reliable 24/7 Operation
1. Endurance run stopped early (signal_15, 1.09h/24.0h); rerun for a full uninterrupted 24h observation window.
