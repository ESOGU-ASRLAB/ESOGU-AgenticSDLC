# NOCA güncellemesi: 50 denemenin sonucu

23 Aralık 2026 · Önceki özet: `SUPERVISOR_HANDOFF_TR.md` · Ayrıntılar: `GATE_DECISION_WINDOWS_TRIALS.md`

## Sonuç

**NOCA v0.0.2 sürüm kapısı eşiklerini karşılamadı.** 50 denemenin 37'sini doğru tamamladı (%74, %95 güven aralığı %60–84). Eşik en az %90'dı.

| Ölçüt | Eşik | Ölçülen | Sonuç |
|---|---|---|---|
| Doğru sonuç, toplam | ≥ %90 | %74 | **Karşılanmadı** |
| Doğru sonuç, her görev | ≥ 8/10 | gezinme 10, telemetri 10, sohbet 8, salt okunur 6, kusur bulma 3 | **Karşılanmadı** |
| Takılma ve insan müdahalesi | ≤ %5 | %20 | **Karşılanmadı** |
| Yanlış onay (sahte PASS) | ≤ %2, salt okunur görevinde 0 | 0 | Karşılandı |
| Süre (p95) | ≤ 300 sn, kusur bulmada ≤ 900 sn | 260 sn ve 727 sn | Karşılandı |
| Yetkisiz değişiklik | 0 | 0 | Karşılandı |

- **Yanlış onay vermedi, ama sık sık yarıda kaldı.** 10 denemede durup insandan yanıt bekledi, 3 denemede bizim koyduğumuz 60 istek sınırına takıldı. Bu üçü başarılı olsaydı sonuç %80 olurdu ve aynı üç eşik yine karşılanmazdı.
- **Türkçe arayüz sorun çıkarıyor.** NOCA sayfa metnini okurken Türkçe harfleri kaybedebiliyor. Harfleri eksik 3 aramanın üçü de başarısız oldu, doğru yazılan 14 aramanın hepsi çalıştı.
- **UX1 ve UX2 yamaları işe yarıyor.** İki kusur da yamadan önce 10/10, sonra 0/10 görüldü. Yamalar ASRLab depolarına uygulanmadı.

## Öneri

NOCA yalnızca bir kişinin izlediği **ek kontrol** olarak kullanılsın. Sürüm kararını sabit, tekrarlanabilir testler ve insan onayı versin.

## Sonuçların sınırı

- Veriler tek bir Windows bilgisayarından geliyor. T11–T26 senaryolarının 16'sı da hâlâ **BLOCKED**.
- 50 deneme, yanlış onay oranının %2'nin altında olduğunu kanıtlamaz. Bunun için yanlış onaysız yaklaşık 190 deneme gerekir.
- Bu kez NVIDIA'nın imzalı NOCA imajı kullanıldı ve imzası doğrulandı. OpenShell ve Codex ile yönetilen Lite modu hâlâ denenmedi.

## Ubuntu aşaması için gerekenler

Aşağıdakilerin hiçbiri henüz elimizde yok. İlk dördü olmadan çalışma başlayamaz.

| # | Gereken | Netleşmesi gereken |
|---|---|---|
| 1 | Sunucu adresi | IP adresi veya tam alan adı (FQDN), SSH portu ve sunucu anahtarının parmak izi |
| 2 | Kullanıcı | Bu çalışmaya ayrılmış hesap ve SSH anahtarıyla giriş; parola paylaşılmasın |
| 3 | Ağ erişimi | Gereken VPN veya VLAN, erişimi açacak kişi |
| 4 | Yalıtım ve yedek | Canlı servislerden ayrı makine veya ortam, başlamadan önce anlık görüntü (snapshot), geri dönüş sorumlusu, dokunulmayacak servislerin listesi |
| 5 | `sudo` onayı | Her `sudo` işlemini, kurulumu ve yeniden başlatmayı tek tek onaylayacak kişi |
| 6 | Ekran kartı planı | NOCA için ikinci ekran kartı ya da sırayla kullanım. Tek kartta T24 ve canlı gözlem yapılamaz |
| 7 | Lite modu politikası | Yalnızca yerel model kuralının onayı. Codex şu an bulut hesabıyla çalışıyor ve ekran görüntülerini dışarı gönderir. Yerel modele geçirilmezse Lite testi NOT RUN kalır |

NVIDIA belgelerine göre NOCA'nın komut satırı aracı, Linux'tan Linux hedefe kurulumu henüz tamamlayamıyor. OpenShell testinin bu nedenle ayrıca engellenmesi olası.

## Paylaşım paketi

Güncel paket `NOCA-evidence-bundle-v2-sanitized.zip`; SHA-256 özeti yanındaki `.sha256` dosyasında. Eski `NOCA-evidence-bundle.zip` Windows kullanıcı adını içerir ve **paylaşılmamalıdır**.
