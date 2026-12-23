# NOCA değerlendirmesi: danışman özeti

23 Aralık 2026 · Ayrıntılar: `FINAL_RESEARCH_REPORT.md`

## Sonuç

NVIDIA NOCA, ASRLab Studio'yu bulut kullanmadan, bir kullanıcı gibi test edebiliyor ve mevcut testlerin görmediği arayüz hatalarını buluyor. Ancak tek başına "geçti/kaldı" kararı verecek kadar güvenilir değil. **Mevcut testlerin yerine değil, yanına eklenmesini öneriyoruz.**

| Konu | Sonuç |
|---|---|
| T01–T10 (Windows uygulaması) | 10 PASS; T01, T05, T09 ve T10 yalnızca kısmi kapsamda |
| T11–T26 (tam otonom SDLC) | 16 BLOCKED; Ubuntu ortamı gerekiyor |
| NOCA'nın kendi başına çalışması | 10 çalıştırma: 9 işlevsel (8'i doğru) ve 1 onay kapısı kontrolü |
| Betikle yönetilen NOCA denetleyicileri | 7 senaryonun tümü 3 denemenin 3'ünde geçti |
| Bulunan arayüz hataları | Kaynak kodda doğrulanan 6 hata; hiçbiri güvenlik açığı değil |

## Dikkat edilmesi gerekenler

- **Deneme sayısı az.** Her görev 1–3 kez çalıştırıldı. Sonuçlar başarı oranı değil, ön bulgudur.
- **SDLC hakkında sonuç yok.** T11–T26 hiç çalıştırılmadı.
- **Bazı hatalar için ipucu verildi.** Görev metni, reddedilen düğmelere ve yanlış yerdeki mesajlara bakmasını söylüyordu. UX3, UX4 ve UX6 için ipucu yoktu.
- **Betiği Claude yazdı.** Codex ile yönetilen Lite modu denenmedi (NOT RUN).
- **NOCA ajanı kaynak koddan derlendi.** NVIDIA'nın imzalı imajı bu ağdan indirilemedi. OpenShell ve NOCA CLI denenmedi.
- **Maliyet yüksek.** Görev başına yaklaşık 1–12 dakika sürüyor ve ekran kartı belleğinin neredeyse tamamını kullanıyor.

## Paylaşım paketi

`NOCA-evidence-bundle-sanitized.zip`; kullanıcı adı, anahtar ve erişim bilgisi içermiyor. Özeti (SHA-256) yanındaki `.sha256` dosyasında. Eski `NOCA-evidence-bundle.zip` Windows kullanıcı adını içerir, **paylaşılmamalıdır**.

## Karar bekleyen konular

1. **Yamalar:** UX1, UX2 ve UX3 için hazırlanan yamalar ASRLab depolarına uygulansın mı? Şu an hiçbiri uygulanmadı.
2. **Ubuntu makinesi:** T11–T26 için hangi laboratuvar makinesi kullanılacak? NOCA modeli için ikinci bir ekran kartı ayrılabilir mi?
3. **Yetkiler:** Ubuntu tarafındaki `sudo` işlemlerini ve kurulumları kim onaylayacak?
4. **Kapsam:** En az 10 tekrar ve yerleştirilmiş hatalarla ölçüm için zaman ayrılsın mı?

Plan: `UBUNTU_LAB_T11_T26_PLAN.md`
