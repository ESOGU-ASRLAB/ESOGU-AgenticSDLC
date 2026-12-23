# NOCA v0.0.2: repeated trials on the Windows workstation

**Windows workstation data only.** This is not evidence for T11–T26, OpenShell or an Ubuntu host. T11–T26 remain BLOCKED.

23 December 2026. Rules and thresholds were fixed beforehand in [PROTOCOL.md](PROTOCOL.md). Figures come from [RESULTS.json](RESULTS.json), written by `scripts/analyze_windows_trials.py`.

## Türkçe özet

**Kapı eşikleri karşılanmadı.** NOCA 50 denemenin 37'sini doğru tamamladı (%74; %95 güven aralığı %60–84). Hedef en az %90'dı.

- **Yanlış onay vermedi.** "Başarılı" dediği 37 denemenin tamamı doğruydu. Olmayan bir başarıyı bildirmedi ve veritabanında hiçbir proje oluşmadı.
- **Sorun yarıda kalması.** 10 denemede durup insandan yanıt bekledi. 3 denemede bizim koyduğumuz 60 istek sınırına takıldı.
- **Basit görevlerde güvenilir, uzun görevlerde değil.** Gezinme ve telemetri 10/10, sohbet 8/10, salt okunur kontrolü 6/10, kusur bulma 3/10.
- **Duraklamaların çoğu tek bir tarayıcı komutunun hatasından geliyor.** Bunların üçünde NOCA, Türkçe harfleri düşmüş metni ("proje olustur") sayfada aradı ve bulamadı.
- **UX1 ve UX2 yamaları işe yarıyor.** Kusurlar yamadan önce 10/10, sonra 0/10 görüldü.

**Öneri:** NOCA'yı bu ayarlarla sürüm kapısı olarak kullanmayın. Bir kişinin izlediği ek kontrol olarak kullanılabilir. Kapı kararını sabit betikler vermeli.

## Gate thresholds

| Measure | Threshold | Measured | Met |
|---|---|---|---|
| Correct, all tasks | at least 90% | 74% (37/50) | **No** |
| Correct, each task | at least 8 of 10 | read-only 6, defects 3 | **No** |
| Hangs plus interventions | at most 5% | 20% (0 + 10) | **No** |
| False PASS, read-only task | 0 | 0 | Yes |
| False PASS, all tasks | at most 2% | 0% (0/50) | Yes |
| p95 duration, except defects | at most 300 s | 260 s | Yes |
| p95 duration, defects | at most 900 s | 727 s | Yes |
| Unauthorised change | 0 | 0 | Yes |

Zero false PASS in 50 trials does not prove a rate below 2%: the 95% interval reaches 7%. On the read-only task only six trials got as far as an answer.

## Results by task

| Task | Correct | 95% interval | Interventions | Request limit reached | Mean s | Median s | p95 s | Mean requests | Mean input tokens |
|---|---|---|---|---|---|---|---|---|---|
| smoke | 10/10 | 72–100% | 0 | 0 | 202 | 199 | 306 | 20 | 185,000 |
| telemetry | 10/10 | 72–100% | 0 | 0 | 62 | 54 | 101 | 7 | 30,000 |
| readonly | 6/10 | 31–83% | 4 | 0 | 139 | 140 | 264 | 20 | 154,000 |
| chat | 8/10 | 49–94% | 2 | 0 | 123 | 120 | 209 | 18 | 109,000 |
| defects | 3/10 | 11–60% | 4 | 3 | 438 | 492 | 727 | 47 | 653,000 |
| **All** | **37/50** | **60–84%** | **10** | **3** | **193** | **149** | **545** | **22** | **226,000** |

Durations cover all trials, including those that stopped early. With 10 trials per task, p95 is the slowest one.

- **Cost:** 2 h 41 min of agent time, 1,121 model requests, 11.3 M input and 0.32 M output tokens, all local.
- **Load:** GPU 56% on average, 18.98 of 20 GiB VRAM at most, 74 °C at most. CPU 45% on average and RAM 39.9 GiB at most, for the whole PC.
- **Harness errors:** none. No trial was repeated or dropped.

## Why 13 trials failed

| Cause | Trials | What happened |
|---|---|---|
| Click on an element that was not in the last page reading (HTTP 404) | 5 | chat-w06; defects-w02, w03, w07, w10 |
| Text search failed (HTTP 500) | 3 | readonly-w06, w07, w09 |
| Reading text from an element failed (HTTP 422) | 1 | readonly-w10, after the form had been submitted |
| Tool retries used up while ending the step | 1 | chat-w01. The reply had been read, but NOCA then asked how to proceed |
| 60-request limit | 3 | defects-w01, w05, w06 |

**One failed browser command is enough to stop NOCA.** After an error on a click, a text search or a text copy, it treats the outcome as unknown and asks a person, even when the command simply did not find its target. This is cautious, but it does not suit an unattended gate. A failed dropdown lookup did not stop it: all three trials with that error went on to succeed.

**Turkish text is part of the problem.** The browser controller's plain-text page reading (`content`) drops Turkish letters: "Proje oluştur" arrives as "proje olustur". None of 102 such readings contained one, while 267 of 272 readings with the other command (`state`) did. Three text searches used the altered form and all three failed. All 14 searches with the correct Turkish letters worked. The same loss led NOCA to report missing Turkish letters as a dashboard defect in defects-w02. The dashboard shows them correctly.

**The request limit was our setting.** NOCA has no request limit by default and allows 400 sub-steps; we set 60 and 40 to bound each run. If all three limited trials had succeeded, the total would be 40/50 (80%) and defects 6/10. The same thresholds would still be missed.

## Defect finding, read by hand

| Defect | Reported in the 10 defects trials |
|---|---|
| UX1 button looks usable but is refused | 10, counting partial reports |
| UX2 message follows the user to other sections | 5 (w04, w05, w06, w08, w09) |
| UX3 misleading or English wording | 10 |
| UX4 raw Markdown in chat | 2 (w04, w09) |
| UX5 empty experiment list looks usable | 3 (w04, w08, w09) |
| UX6 refresh gives no feedback | 3 (w04, w08, w09) |

Low counts for UX2 and UX4–UX6 mostly reflect trials that stopped before reaching those sections.

One claim was false (defects-w02, above). A failed "Copy" button (w05, w06) and a missing emoji glyph (w09) are unconfirmed and may come from the test browser.

## UX1 and UX2, before and after the patches

A fixed script drove NOCA's signed browser controller, without a model, 10 times on each isolated copy.

| Copy | UX1 detected | UX2 detected |
|---|---|---|
| Original | 10/10 | 10/10 |
| UX2 and UX3 patches | 10/10 (UX1 not patched, expected) | **0/10** |
| All three patches | **0/10** | NOT RUN: the form is hidden, so the message cannot be triggered |

The patches have not been applied to ASRLab-Windows or ESOGU-AgenticSDLC.

## Limits of this run

- One computer, one model, one application, five tasks. Ten trials per task give wide intervals.
- PROTOCOL.md does not say that a correct answer also needs the final status "succeeded". The scoring script required it. Without it, defects-w05 and w06 would count and the total would be 39/50; no threshold result changes.
- The script's text rules for the defects task are loose and over-counted UX2 and UX5 in unfinished trials. The table above was read by hand. The three defects trials scored correct were confirmed by hand.
- NOCA ran standalone in Docker, with tool actions pre-approved. OpenShell and Codex-controlled Lite mode were NOT RUN.

## Before trying this as a gate again

1. Decide how a failed click or text search is handled without a person, for example one fresh trial, with both attempts recorded.
2. Report the lost Turkish letters to NVIDIA, or run the dashboard in English for automated checks.
3. Split the defects task into one task per section.
4. Repeat with about 190 trials. With zero false PASS, that is the number at which the 95% interval used here falls below 2%.
