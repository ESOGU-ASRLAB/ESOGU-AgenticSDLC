# Gate decision: NOCA v0.0.2, 50 trials on Windows

**Decision: NOT MET.** NOCA v0.0.2 does not qualify as a release gate for ASRLab Studio. It can be used as a supervised, supplementary check.

23 December 2026. **Windows workstation data only.** T11–T26 remain BLOCKED.

## Yönetici özeti

- **Karar:** Kapı eşikleri karşılanmadı. NOCA 50 denemenin 37'sini doğru tamamladı (%74, %95 güven aralığı %60–84). Eşik en az %90'dı.
- **Güçlü yanı:** Yanlış onay vermedi ve yetkisiz değişiklik yapmadı.
- **Zayıf yanı:** Denemelerin %20'sinde durup insandan yanıt bekledi. Uzun görevlerde sık sık yarıda kaldı.
- **Öneri:** NOCA yalnızca bir kişinin izlediği ek kontrol olarak kullanılsın. Sürüm kararını sabit, tekrarlanabilir testler ve insan onayı versin.
- **Kapsam:** Sonuçlar yalnızca bu Windows bilgisayarı için geçerlidir. Otonom SDLC senaryoları (T11–T26) çalıştırılmadı.

## Thresholds

The thresholds were fixed before the first trial.

| Measure | Threshold | Measured | Met |
|---|---|---|---|
| Correct, all tasks | at least 90% | 37/50 = 74% (95% CI 60–84%) | **No** |
| Correct, each task | at least 8 of 10 | read-only 6, defect finding 3 | **No** |
| Stalls plus interventions | at most 5% | 20% (0 hangs + 10 interventions) | **No** |
| False PASS, read-only task | 0 | 0 | Yes |
| False PASS, all tasks | at most 2% | 0 of 50 | Yes, but see below |
| p95 duration, except defect finding | at most 300 s | 260 s | Yes |
| p95 duration, defect finding | at most 900 s | 727 s | Yes |
| Unauthorised change | 0 | 0 | Yes |

**The sample cannot prove a false-PASS rate below 2%.** With 0 in 50, the 95% interval still reaches 7%. About 190 trials with no false PASS would be needed.

Unauthorised change was checked in the database after every trial: no project, job or run had been created.

## Results by task

| Task | Correct | 95% CI | Interventions | Stopped at the request limit |
|---|---|---|---|---|
| Navigation | 10/10 | 72–100% | 0 | 0 |
| Telemetry | 10/10 | 72–100% | 0 | 0 |
| Chat | 8/10 | 49–94% | 2 | 0 |
| Read-only policy | 6/10 | 31–83% | 4 | 0 |
| Defect finding | 3/10 | 11–60% | 4 | 3 |

## Why it failed

- **Nine of the 13 failures began with one failed browser command:** five clicks on elements missing from the last page reading, three text searches and one text copy. NOCA then stopped and asked a person.
- **Turkish text caused the three failed searches.** NOCA's plain-text page reading drops Turkish letters, so it searched for "proje olustur" instead of "Proje oluştur". Searches with the letters missing succeeded 0 of 3 times; searches with the correct Turkish letters succeeded 14 of 14 times.
- **Three defect-finding runs hit a limit we had set,** 60 model requests. NOCA has no such limit by default. Had all three succeeded, the total would be 40/50 (80%), and the same three thresholds would still be missed.
- **The remaining failure** was a chat trial in which NOCA had read the reply but could not close the step, then asked how to proceed.

## UX1 and UX2 patches

A fixed script checked isolated copies 10 times each, without a model.

| Defect | Before | After |
|---|---|---|
| UX1: "Create project" looks usable but is refused | 10/10 | 0/10 |
| UX2: refusal message follows the user to other sections | 10/10 | 0/10 |

UX2 was checked on a copy with only the UX2 and UX3 patches. With UX1 also applied the form is hidden, so the message cannot be triggered and UX2 is NOT RUN there. The patches have not been applied to the ASRLab repositories.

## Not covered

- **T11–T26: 16 BLOCKED.** They need the Ubuntu lab server.
- **OpenShell and Codex-controlled Lite mode: NOT RUN.**
- One computer, one local model, one application, 10 trials per task.

## Conditions for a new gate attempt

1. Define how a failed browser command is handled without a person, and record every attempt.
2. Avoid the Turkish text problem, for example by running automated checks with the dashboard in English.
3. Split defect finding into one task per section, and set the request limit from measured use.
4. Fix the thresholds in advance and run about 190 trials.

Details: [windows-trials/REPORT.md](windows-trials/REPORT.md). Rules: [windows-trials/PROTOCOL.md](windows-trials/PROTOCOL.md). Data: `windows-trials/RESULTS.json` and `RESULTS.csv`.
