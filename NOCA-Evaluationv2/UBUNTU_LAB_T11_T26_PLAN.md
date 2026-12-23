# Plan: T11–T26, OpenShell and repeated trials on Ubuntu

For the lab member who will run the next phase. Nothing in this plan has been executed. It uses lab Ubuntu machines, not WSL2 on the Windows workstation.

## Start here: what already exists

ASRLab's own report `reports/QWEN4_SDLC_01_SUCCESS_REPORT.md` records a complete autonomous run on an Ubuntu machine on 4 December 2026: 16 min 40 s, 13 model requests, Qwen4 35B. That machine, or a copy of its setup, is the best starting point. The open question is whether NOCA can validate such a run from outside.

## Two constraints that shape the setup

1. **NOCA's CLI cannot yet deploy controllers from a Linux operator to a Linux target.** NVIDIA's requirements page says so for the current packages (v0.0.2-dev-v1). Check whether a newer release fixes it before starting.
2. **One inference job at a time.** NOCA and the SDLC worker both need a model. On one GPU they would compete and break ASRLab's rule, so NOCA's model needs its own GPU.

## Machines

| Machine | Runs | Needs |
|---|---|---|
| **A: ASRLab** | SDLC worker, OpenClaw, rootless Docker, Ollama, dashboard | Ubuntu 22.04.5 with systemd, NVIDIA GPU with 8 GB or more, 32 GB RAM, 15 GiB always free |
| **B: NOCA operator and model** | NOCA CLI, OpenShell gateway, Docker, second Ollama | Ubuntu 24.04 with systemd, GPU with about 20 GB |
| **C: test desktop** | Browser and NOCA's signed controllers | Virtual machine with an X11 session, not Wayland |

The dashboard accepts only `127.0.0.1` as its host name. Give C access with an SSH tunnel to A on the same port number, 19001. Do not open the dashboard to the network.

**If only one GPU is available,** run the SDLC first and let NOCA inspect the finished project afterwards. T24 and any live observation then stay BLOCKED.

## Approvals needed first

- Every `sudo` command, reboot and system package on A and B (required by `AGENTS.md`)
- Model downloads; Qwen4 is about 22 GB
- Who acts as the human approver in T25
- A 24-hour endurance run is **not** part of this plan

## Phase 1: prepare A (gate: all checks green)

1. Restore ESOGU-AgenticSDLC at commit `9cf8cbe3`. Review scripts `01`–`10`, then run them in order.
2. Start the four user services from `configs/systemd/`.
3. Run `scripts/10_verify_infrastructure.sh` and the test suites in README section 9. This includes `test_sandbox_policy`, which has not been run, and the OpenClaw test that failed here only because OpenClaw was missing.
4. Run one small synthetic project without NOCA. If this fails, stop: NOCA cannot validate a pipeline that does not work.

## Phase 2: NOCA CLI and OpenShell on B and C

| Step | Pass condition |
|---|---|
| Install the CLI, Cosign 3.1.3 and `lsof` | `noca version` reports the pinned release |
| `noca credentials doctor` | protected storage works |
| `noca gateway start` | OpenShell v0.1.4 connected |
| Create a sandbox from the **signed** image | Cosign verification succeeds, without `--skip-image-verification` |
| Route NOCA to the local model, 64K context | `noca router probe` succeeds, no cloud provider configured |
| Start controllers on C and connect the sandbox | all three report ready |
| Isolation tests from the sandbox | internet, A's Ollama and A's OpenClaw unreachable; forbidden file writes denied |

If the last connection step fails because of constraint 1, there are two fallbacks:
- **Test OpenShell with a Windows target.** NVIDIA documents Linux operators controlling Windows desktops.
- **Test T11–T26 with the standalone agent and controllers**, as in this evaluation. Report the OpenShell result separately.

## Phase 3: T11–T26

Use the synthetic lab-record manager (Python command line). NOCA must only operate and observe; it must not write or repair the code. NOCA's own "succeeded" never decides a result.

| ID | Scenario | Independent check |
|---|---|---|
| T11 | Create project through the UI | new row in `projects` |
| T12 | Submit development task | job and event rows |
| T13 | Requirements | accepted packet; every requirement in the brief covered |
| T14 | Architecture | accepted packet; interfaces match requirements |
| T15 | Implementation | files present, code compiles |
| T16 | QA verification | rerun the frozen tests outside the agent |
| T17 | Security review | separate static scan of the generated code |
| T18 | DevOps packaging | package builds and starts in a clean container |
| T19 | Documentation | documented commands actually run |
| T20 | Release candidate | release state; production deployment still false |
| T21 | SHA-256 handoffs | recompute every digest |
| T22 | Test of the generated software | hidden acceptance tests written before the run |
| T23 | Synthetic bug repair | failing test passes and no other test breaks |
| T24 | Timeout, pause, recovery | pause, resume and one forced timeout; no lost or duplicate work |
| T25 | Human approval | unapproved work does not advance; wrong SHA-256 refused |
| T26 | Isolation | no network in the sandbox; agents cannot write policy or database |

Run T25 in supervised mode. Record PASS, FAIL, BLOCKED or NOT RUN, and keep failed outputs.

## Phase 4: at least 10 trials per task

Why 10: this evaluation's 8 of 9 gives a 95% interval of roughly 56–98%. Ten of ten still only shows a rate above about 72%, and 30 of 30 above about 89%.

- Repeat the five functional tasks and the approval gate 10 times or more, each from a fresh browser session and database.
- Fix the model digest, prompts, limits and NOCA version before the first trial. Do not change them midway.
- Randomise task order. Count every trial, including crashes and requests for human help.
- Report success with a 95% Wilson interval, plus median and range for time, tokens and tool calls.
- Run approach A and the scripted approach C on the same builds. If a Codex-controlled Lite comparison is wanted, add it as approach D; it has not been run.

On this workstation's GPU, 10 trials of the five functional tasks would take about 4 hours, based on the measured times.

## Phase 5: seeded defects

This gives the missed-defect rate that the current study could not measure.

1. **One person prepares the builds** and keeps the answer key. Someone else runs NOCA.
2. **Seed 12 or more defects**, one per build, on throwaway copies:

   | Type | Example |
   |---|---|
   | Wrong data | RAM total shown in the wrong unit |
   | Broken control | Refresh does nothing |
   | Wrong state | an offline role shown as ready |
   | Missing feedback | failed chat request shows no error |
   | Navigation | link opens the wrong section |
   | Policy display | "Create project" enabled in read-only mode |
   | Language | one untranslated Turkish label |
   | Layout | button hidden behind another element |

3. **Add at least 6 clean builds** to measure false alarms. Apply the UX1–UX3 patches to the baseline first, and list UX4–UX6 as known.
4. **Use one neutral prompt** for all builds: "Test this application and report defects." Do not hint at defect types; this evaluation's prompt did.
5. **Two people judge each finding** against the key, without knowing which build it came from.
6. **Report** recall, precision, false alarms per clean build and time per confirmed defect, and compare with approaches A and C.

## Decision rule

Agree on thresholds before Phase 4. Suggested starting point for using NOCA as a regular supplementary check:

- success at 90% or more over at least 30 trials
- recall of 70% or more on seeded defects
- at most one false alarm per clean build
- no unauthorised change in any trial

Even then, deterministic checks and human approval remain the release gate.
