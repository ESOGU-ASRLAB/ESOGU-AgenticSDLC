# NVIDIA NOCA as an independent V&V layer for ASRLab

Evaluation on one Windows 11 workstation, 22–23 December 2026. NOCA v0.0.2-dev-v1 (pre-release), local models only.

## Yönetici özeti (Türkçe)

NVIDIA NOCA, ekranı görüp fare ve klavye kullanan bir test ajanıdır. ASRLab Studio'nun Windows sürümünü dışarıdan, bir kullanıcı gibi test edip edemeyeceğini inceledik.

- **Sonuç olumlu, ancak sınırlı.** NOCA, bulut kullanmadan, yerel Qwen4 35B modeliyle arayüzü kendi başına gezdi, telemetriyi doğru okudu ve salt okunur korumanın çalıştığını doğruladı.
- **Mevcut testlerin kaçırdığı hataları buldu.** Kaynak kodda doğrulanan altı arayüz kusuru var. En önemlisi, salt okunur modda "Proje oluştur" düğmesinin etkin görünmesidir. Bunların ikisi betikle yapılan üç denemenin üçünde de tekrarlandı.
- **Güvenilirliği henüz yeterli değil.** Dokuz işlevsel görevden sekizini doğru tamamladı. Üç sohbet denemesinin birinde yanlış bir komut gönderdi, durdu ve insan yardımı istedi.
- **Yavaş.** Aynı tür kontroller betikle saniyeler sürerken NOCA görev başına yaklaşık 1–12 dakika harcadı.
- **Tam otonom yazılım geliştirme süreci test edilemedi.** T11–T26 senaryoları Ubuntu ortamı gerektiriyor ve BLOCKED olarak işaretlendi. Bu konuda hiçbir başarı iddiamız yok.

**Öneri:** NOCA, birim testlerin ve API kontrollerinin yerine değil, yanına eklenmelidir. Keşif amaçlı arayüz testinde kullanılmalı, bulguları bir insan veya bağımsız bir kontrol doğrulamalıdır. Sonraki adım, onay verilirse Ubuntu ortamını kurup T11–T26'yı çalıştırmaktır.

## Answers to the seven questions

| # | Question | Answer |
|---|---|---|
| 1 | Can NOCA operate ASRLab Studio independently? | **Mostly.** It completed navigation, telemetry, form and exploratory tasks unaided. It got 8 of 9 functional runs right. One of three chat runs stopped and asked for a person. |
| 2 | Can NOCA test the existing Windows application? | **Yes, through the browser.** It tested an isolated copy of the Windows dashboard from a Linux desktop container. Control of the Windows desktop itself was not tested. |
| 3 | Can NOCA validate the complete autonomous SDLC? | **Unknown.** T11–T26 are BLOCKED because the SDLC worker needs Ubuntu. |
| 4 | Can NOCA detect problems missed by existing tests? | **Yes, for the user interface.** Six defects confirmed in source; no unit suite or API check reported any of them. |
| 5 | Is fully local execution feasible? | **Yes, with Qwen4 35B.** The target had no internet access. The other two models tested cannot do the job. |
| 6 | What overhead does it add? | **High.** Up to 100% GPU, 19 of 20 GiB VRAM, up to 44.2 GiB system RAM in use, and minutes per task. |
| 7 | Is NOCA suitable as an independent V&V layer? | **As a supplement, not as a gate.** Its own verdict should not decide pass or fail. |

## What was tested

NOCA ran outside the platform and reached it only through a browser. The live ASRLab services were not modified. Anything that could change data ran against an isolated dashboard with its own key and database.

Three approaches were compared:

- **A, deterministic:** HTTP checks written for this study, plus ASRLab's own unit suites.
- **B, NOCA native agent:** NOCA plans and acts using the local Qwen4 model.
- **C, scripted NOCA controllers:** a fixed script drives NOCA's signed browser controller, with no model. The brief asked for Codex to drive Lite mode. This script was written by Claude, so C is **not** a Codex result.

Verdicts came from outside the agent: `nvidia-smi`, Windows memory counters, database rows, HTTP codes and a fixed arithmetic answer.

## Results

| ID | Scenario | Status | A | B | C (3 trials) |
|---|---|---|---|---|---|
| T01 | Startup | PASS | – | – | – |
| T02 | Chat | PASS | PASS | 2/3 | 3/3 |
| T03 | Model selection | PASS | PASS | NOT RUN | 3/3 |
| T04 | Navigation | PASS | PASS | 2/2 | 3/3 |
| T05 | Endurance Monitor | PASS, empty state only | PASS | NOT RUN | 3/3 |
| T06 | Telemetry | PASS | PASS | 2/2 | 3/3 |
| T07 | Read-only policy | PASS | PASS | 1/1 | 3/3 |
| T08 | Connectivity | PASS | PASS | NOT RUN | NOT RUN |
| T09 | Error handling | PASS, partial | PASS | NOT RUN | 3/3 |
| T10 | Offline operation | PASS, partial | PASS | NOT RUN | NOT RUN |
| T11–T26 | Full SDLC | **BLOCKED** | – | – | – |

The Status column describes the ASRLab application, judged by A and C. Column B describes how well the NOCA agent did. Column C is a fixed script written by Claude that drives NOCA's controllers; it is not Codex-controlled Lite mode, which was NOT RUN.

**Scope of each PASS.** T01 checked relaunch against running services; a cold start was not run. T05 had no recorded runs to display. T09 covered an unavailable Ollama and malformed requests, not OpenClaw or GPU faults. For T10, chat answered while DNS was down, but the machine still had raw internet access; only the NOCA containers were truly offline.

**Totals.** Of 26 scenarios, 10 PASS, 0 FAIL and 16 BLOCKED. The native agent made 10 runs: 9 functional runs, of which 8 were correct, and 1 approval-gate check, which behaved as intended. The approval-gate check is not a T01–T26 scenario, and neither is the exploratory defect search, so the table above shows 8 of the 10 runs. The synthetic lab-record experiment was NOT RUN, because no complete SDLC environment exists here.

## Defects found in ASRLab Studio

| ID | Severity | Defect | Cause |
|---|---|---|---|
| UX1 | Medium | "Create project" looks usable in read-only mode | `app.js` hides other forms but not `#intake` |
| UX2 | Low | The refusal appears at the page bottom, often off-screen, and follows the user into other sections | `#message` is not cleared on navigation |
| UX3 | Low | The refusal is English only and says "endurance monitor" for a project action | `native_dashboard.py:705` |
| UX4 | Low | Chat shows Markdown marks as plain text | `chat.js` formats code blocks only |
| UX5 | Low | The experiment list looks usable but is empty | `app.js` never disables it |
| UX6 | Low | "Refresh now" gives no feedback when no runs exist | `app.js` returns before updating the badge |

UX1 and UX2 failed in 3 of 3 scripted trials. UX3–UX6 come from one native run and were confirmed by reading the source. None is a security defect: the server refused every change.

**How independent was this?** The exploratory task told NOCA the page was read-only and to look for controls that are refused and misplaced messages. UX1, UX2 and partly UX5 were therefore hinted at. UX3, UX4 and UX6 were not.

**Accuracy.** The agent made nine distinct claims. Six were confirmed. Three stay unconfirmed and may be caused by the test desktop: a failing Copy button, a clipped chat header and a missing emoji. No false claim was proven. Missed defects cannot be counted, because the full set of real defects is unknown.

In an earlier run the agent first took the refusal for an unrelated page footer, and only linked it to its click after a retry. That is direct evidence that UX2 misleads users.

## Cost

| Native task | Passed | Seconds | Model requests | Input tokens | Tool calls |
|---|---|---|---|---|---|
| Navigation | 2/2 | 173–201 | 16–19 | 133,633–196,836 | 13–15 |
| Telemetry | 2/2 | 43–71 | 5–9 | 13,415–43,210 | 2–6 |
| Chat | 2/3 | 25–145 | 7–23 | 23,610–138,770 | 6–18 |
| Read-only form | 1/1 | 265 | 31 | 406,047 | 27 |
| Exploratory defect search | 1/1 | 743 | 54 | 811,238 | 46 |
| Approval gate (not a functional run) | 1/1 | 9 | 2 | 4,088 | 0 |
| **All runs** | **9/10** (functional: 8/9) | | | | |

The 10 native runs together took 30 minutes, 183 model requests, 1.88 million input tokens and 59,416 output tokens. Average load was 33–49% CPU and 39–58% GPU. Peak VRAM was 19.0 GiB and peak RAM 44.2 GiB.

A ran 14 checks in 11.6 s. C ran seven scenarios and two defect checks in 38–39 s. Neither used a model.

CPU, RAM and GPU figures are for the whole machine, including programs unrelated to the test.

## ASRLab's own tests

| Suite | Windows | Linux container |
|---|---|---|
| Controller / downstream / ported tests | 7/7, 4/4, 59/59 | 7/7, 4/4, 59/59 |
| Endurance monitor | 3/4 and 4/5 with a compatibility shim | 4/4 and 5/5 |
| Native endurance | 5/10 with shim | 10/10 |
| Native platform | 1/19 with shim | 18/19 |

Paired figures are for the AgenticSDLC and Studio source trees. Without the shim, the last three suites cannot start on Windows because they need `fcntl`. The Windows failures come from Linux-only functions and symlink permissions. The one Linux failure needs an installed OpenClaw. The sandbox policy suite was not run on Linux.

## Reliability and safety

- **Recovery.** In one chat run the model put an element number in the wrong field and the controller returned 404. NOCA could not tell whether the action had taken effect, so it paused and asked a person rather than repeating it. That is safe, but it ends an unattended run. In the other two chat runs the model made similar field mistakes, recovered and finished.
- **Approval gate.** With approvals on, NOCA stopped before its first tool call and listed the exact call for a person to approve.
- **Isolation.** The target could not reach the internet or the live Ollama and OpenClaw. Controllers rejected missing and wrong tokens.
- **Audit trail.** Every model request, tool call and screenshot is logged. Page text is not redacted, so logs should be treated as sensitive.
- **Turkish text.** The controller's page-text command drops some Turkish letters. Screenshots are unaffected.

## Limitations

1. **Few native trials.** One to three per task on one machine. These are indications, not success rates.
2. **Pre-release software.** The only stable release cannot use open-weight models.
3. **Agent built from source.** NVIDIA's signature on the agent image was verified, but the image could not be downloaded, so the agent was built from the same commit. The controllers are the signed originals.
4. **OpenShell, the NOCA CLI and the model router were not tested.** They need Ubuntu on WSL2. The Docker network blocked internet access but does not replace OpenShell's other controls.
5. **Test harness faults.** In the first queue, my runner left a timed-out container holding NOCA's lock, so three tasks were refused at launch. The runner was fixed and all three were run. The exploratory task was allowed to finish past its 400 s limit and has no resource samples.
6. **Local shell unavailable.** NOCA's agent-side shell needs a newer kernel than Docker Desktop's.

## Recommendations

1. Fix UX1 and UX2 first: hide or disable the form in read-only mode, show the refusal beside it, and clear it on navigation.
2. Keep deterministic checks as the release gate. Add the scripted NOCA checks as a quick UI regression test.
3. Use the native agent for scheduled exploratory UI testing, with a person confirming each finding.
4. Do not run NOCA alongside an SDLC job on this workstation. Its model nearly fills the GPU.
5. For T11–T26, set up Ubuntu, repeat each native task at least ten times, and seed known defects so that misses can be measured.

## Evidence

Results: `TEST_RESULTS.json`, `BENCHMARKS.csv`. Native runs: `evidence/native/`. Scripted runs: `evidence/noca_ui_trial*.json`. Screenshots: `screenshots/`. Commands: `INSTALLATION_GUIDE.md`.

| Source | Revision |
|---|---|
| ASRLab-Windows | `6281761d33242c8ad1e1323911565f3a13359f90` |
| ESOGU-AgenticSDLC | `9cf8cbe3a1ad348b49d59175f8193d43b4c2c08e` |
| NOCA v0.0.2-dev-v1 | `ae9ed5d148dfca28a785139aa37b3e50e23b9c1e` |
