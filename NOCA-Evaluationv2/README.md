# NOCA evaluation for ASRLab

An independent trial of NVIDIA NOCA as a verification and validation layer for ASRLab Studio, run on 22–23 December 2026 on one Windows workstation with local models only.

**Start with [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md).** It opens with a Turkish executive summary.

| File | Contents |
|---|---|
| [ENVIRONMENT_AUDIT.md](ENVIRONMENT_AUDIT.md) | Hardware, services, repositories, what can run where |
| [COMPATIBILITY_REPORT.md](COMPATIBILITY_REPORT.md) | Which NOCA parts and local models work |
| [ARCHITECTURE.md](ARCHITECTURE.md) | What was deployed and how it differs from the request |
| [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) | Reproduce, run and remove |
| [DEFECT_NOTES.md](DEFECT_NOTES.md) | Proposed fixes for UX1–UX3, with the diffs in `patches/`; not applied |
| [SUPERVISOR_HANDOFF_TR.md](SUPERVISOR_HANDOFF_TR.md) | One-page Turkish summary and open decisions |
| [UBUNTU_LAB_T11_T26_PLAN.md](UBUNTU_LAB_T11_T26_PLAN.md) | Plan for T11–T26, OpenShell, repeated trials and seeded defects |
| [windows-trials/REPORT.md](windows-trials/REPORT.md) | 50 repeated trials with NOCA v0.0.2 stable, gate thresholds, UX1/UX2 before and after. Windows workstation data only |
| [GATE_DECISION_WINDOWS_TRIALS.md](GATE_DECISION_WINDOWS_TRIALS.md) | Gate decision from those 50 trials: not met |
| [SUPERVISOR_UPDATE_50_TRIALS_TR.md](SUPERVISOR_UPDATE_50_TRIALS_TR.md) | Turkish update for the supervisor, with the Ubuntu access items still needed |
| [TEST_PLAN.md](TEST_PLAN.md) | Scenarios, ground truth, scoring rules |
| `TEST_RESULTS.json`, `BENCHMARKS.csv` | Generated from `evidence/` by `scripts/build_results.py` |
| `evidence/`, `screenshots/` | Raw logs, NOCA audit events, images |

Native agent: 10 runs, made up of 9 functional runs (8 correct) and 1 approval-gate check. The scripted approach C was written by Claude; it is not Codex-controlled Lite mode, which was NOT RUN.

Results: T01–T10 are 10 PASS, with T01, T05, T09 and T10 covering only part of the scenario. T11–T26 are 16 BLOCKED.

The current sanitized bundle, `NOCA-evidence-bundle-v2-sanitized.zip`, is a masked copy made by `scripts/build_sanitized_bundle.py`. It leaves out `target/creds`, `isolated`, and third-party downloads and binaries.

`target/creds/` and `isolated/localappdata/` hold throwaway keys for the test instance. Do not publish them. The live ASRLab keys were never copied here.
