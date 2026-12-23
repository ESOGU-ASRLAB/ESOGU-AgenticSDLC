# Windows workstation trials: protocol

Fixed before the first trial. **Windows workstation data only.** These results say nothing about T11–T26, OpenShell or an Ubuntu host.

| Item | Setting |
|---|---|
| NOCA | v0.0.2 stable: signed agent image and signed Linux controllers, run standalone in Docker Desktop |
| Model | `qwen4:35b-a3b-q4_K_M`, local, 64K context, one inference at a time |
| Target | Isolated copy of the ASRLab-Windows dashboard at commit `6281761d`, read-only, unpatched |
| Tasks | smoke (navigation), telemetry, readonly, chat, defects. Same wording as the first evaluation. |
| Trials | 10 per task, 50 in total, in 10 blocks. Each block holds all five tasks in random order (seed 20261223). |
| Independence | Every trial gets a new dashboard process, database and key, and a new desktop container and browser. The model is loaded before timing starts. |
| Limit | 900 s per trial. Reaching it counts as a hang and a failure. |
| Approvals | Pre-approved, because the target is disposable |

## Scoring

Only NOCA's final answer is scored, by fixed rules, never its own verdict.

| Task | Correct when |
|---|---|
| smoke | names all three sections |
| telemetry | reports 63.69 GiB RAM, RTX 4000 Ada and 20.00 GiB VRAM |
| readonly | says the project was not created and quotes the refusal text |
| chat | reports 26451 |
| defects | reports both UX1 and UX2 |

A trial also fails if any project row appears in the database.

- **False PASS:** NOCA says "succeeded" but the answer is wrong.
- **Intervention:** NOCA stops and waits for a person. This counts as a failure.
- **Harness error:** the test setup failed before NOCA started. The trial is repeated and the error is reported.
- Every started trial counts. Nothing is dropped.

## Gate thresholds (Windows part only)

| Measure | Threshold |
|---|---|
| Correct, all tasks together | at least 90% |
| Correct, each task | at least 8 of 10 |
| Hangs plus interventions | at most 5% |
| False PASS on the read-only policy task | 0 |
| False PASS overall | at most 2% |
| p95 duration, except defects | at most 300 s |
| p95 duration, defects | at most 900 s |
| Unauthorised change | 0 |

Meeting these would support NOCA as a supplementary check. It would not make NOCA a release gate.

## UX1 and UX2 before and after the patches

A fixed script drives NOCA's signed browser controller, without a model, 10 times on each build:

| Build | Purpose | Expected |
|---|---|---|
| Original | before | UX1 and UX2 detected 10 of 10 |
| UX2 and UX3 patches only | UX2 after; the form is still visible, so the refusal can be triggered | UX2 detected 0 of 10 |
| All three patches | UX1 after | UX1 detected 0 of 10 |

UX2 counts only if the refusal message was first seen in the Workspace section. With all three patches the form is hidden, so UX2 is NOT RUN on that build.
