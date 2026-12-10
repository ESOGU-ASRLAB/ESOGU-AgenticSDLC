# ASRLab Yönetim Paneli — Kısa Operatör Rehberi

## 1. Panele erişim ve kilit açma
1. Yerel tarayıcıdan şu adresi açın (yalnızca loopback):
   `http://127.0.0.1:19001`
2. Erişim anahtarını yerel makineden okuyun (`0600` izinli, paylaşılmaz):
   ```bash
   cat /home/matisse/ASRLab-AI-SDLC-Ubuntu/state/native_openclaw/dashboard.key
   ```
3. Sağ paneldeki **Local access key** alanına anahtarı girip **Unlock controls** düğmesine basın. Anahtar bellekte tutulur ve form alanı hemen temizlenir.

## 2. Yeni proje oluşturma veya mevcut depo içe aktarma
1. **Create or import a project** bölümünü açın.
2. **Project ID** (ör. `ornek-arac-01`, küçük harf/rakam/tire), **Title** ve **Project brief** alanlarını doldurun.
3. **Local model (specialist roles)** listesinden kurulu bir yerel model seçin (`nemotron-3.5-lightning:30b-a3b-q4_K_M`, `qwen2.5-coder:14b` veya `qwen2.5-coder:7b`).
4. **Orchestration mode** (`Deterministic` varsayılan / `LLM-assisted` isteğe bağlı) ve **Execution mode** (`Supervised` aşama başı insan onayı / `Autonomous` politika doğrulamalı ilerleme) seçimlerini ayrı ayrı yapın.
5. **Otonom modda elle `unittest` kodu yazmanız gerekmez:** Developer başlamadan önce **QA Engineer** rolü doğrulanmış Gereksinimler ve Mimari üzerinden bağımsız kabul testlerini otomatik üretir; kontrolcü bunları sözdizimi/güvenlik/kırmızı-faz (boş kodla başarısızlık) testinden geçirip SHA-256 ile `policy/independent_test.py` (`0400`) olarak dondurur. İsterseniz isteğe bağlı **Optional operator unittest override** alanıyla kendi testinizi de bağlayabilirsiniz.
6. İsteğe bağlı repo içe aktarımı için dosyaları önce `state/native_openclaw/imports/<klasor>` altına yerleştirin, ardından **Staged repository folder** açılır listesinden seçin.
7. **Create project** düğmesine basın.

## 2b. Mevcut bir projeyi Otonom Moda geçirme (ör. `asrlab-data-validator-02`)
1. Projeyi seçin ve sağ panelde **Execution mode & independent test policy** bölümünü açın.
2. (Önerilen) Önce bağımsız Python `unittest` spesifikasyonunu **Bind independent test spec** ile bağlayın.
3. **Switch execution mode** açılır menüsünden **Autonomous** seçip operatör adınızı girin ve **Apply execution mode** düğmesine basın.
4. Bekleyen onaylanmamış çıktı sessizce onaylanmaz; politika doğrulayıcı + uzman çapraz inceleme tarafından yeniden doğrulanır ve yalnızca geçerse `POLICY_VALIDATED` kaydıyla bir sonraki aşamaya ilerler. Üretim dağıtımı, harici yayın, yetki yükseltme ve güvenlik politikası değişiklikleri her zaman zorunlu insan onayında kalır.

## 3. Görev başlatma, duraklatma ve iptal etme
- Proje seçiliyken **Natural-language task** alanına görev detayını yazıp **Start workflow with task** ile (veya doğrudan **Start now** ile) akışı başlatın.
- **Pause:** Yeni aşama dağıtımını durdurur (çalışan tur varsa temiz şekilde tamamlanır).
- **Resume:** Duraklatılmış projeyi devam ettirir.
- **Cancel:** Kuyruktaki işi iptal eder (çalışan tur terfi ettirilmeden sonlanır).

## 4. Sanal Ofis ve kaynak izleme
- Üstteki **Virtual office** ekranı, 8 OpenClaw rolünü (`Orchestrator`, `Requirements Engineer`, `Software Architect`, `Developer`, `QA Engineer`, `Security Reviewer`, `DevOps Engineer`, `Documentation Agent`) yalnızca gerçek kontrolcü olaylarına göre hareket ettirir (yapay etkinlik yoktur).
- Canlı üst şerit aktif rolü, projeyi, aşamayı, geçen süreyi ve modeli gösterir.
- Alt şerit CPU, RAM, GPU, VRAM, yerleşik model ve boş disk alanını (15 GiB rezerv üzerindeki payıyla birlikte) gösterir.

## 5. Çıktı inceleme, bağımsız test ve SHA-256 onayı
- `Orchestrator` başarılı olunca otomatik olarak `Requirements Engineer` aşamasına geçer.
- `Requirements`, `Architect`, `Developer`, `QA`, `Security`, `DevOps` ve `Release` aşamaları **Waiting for approval** durumunda durur.
- Tablodaki **Review & Approve** düğmesine basarak:
  - Tam paket JSON'unu ve SHA-256 özetini,
  - `Developer` aşamasında taban sürüme göre unified diff değişikliklerini ve dosya önizlemesini,
  - Bağımsız test sonuçlarını inceleyin.
- `Developer` onayı öncesinde, incelediğiniz aday kodu için çalışma alanı dışındaki operatör testini çalıştırın:
  ```bash
  python3 -B -m orchestrator.native_worker verify <PROJECT> <CANDIDATE_SHA256> /path/to/operator_tests.py --reviewer BKANBER
  ```
- Oluşan başarılı doğrulama özetini (veya dialogdaki **Use this passing receipt SHA-256** düğmesini) kullanarak **Declared reviewer** adıyla **Approve exact SHA-256** onayı verin.
- Çıktıları indirmek için inceleme penceresindeki **Download project deliverable** düğmesini kullanın.

## 6. Servis yönetimi, uzlaştırma ve 24 saatlik dayanıklılık testi
- **Servis durumları ve sınırlı loglar:**
  ```bash
  systemctl --user status asrlab-docker-rootless asrlab-openclaw-phase04 asrlab-native-worker asrlab-native-dashboard
  journalctl --user -u asrlab-native-worker -n 50 --no-pager
  ```
- **Zaman aşımı / belirsiz yürütme uzlaştırması (`RECONCILIATION_REQUIRED`):**
  1. İlgili sandbox konteynerinin ve Ollama isteğinin (`curl -s http://127.0.0.1:11434/api/ps`) bittiğini doğrulayın.
  2. Uzlaştırın (yeniden çalıştırmak istemiyorsanız `--resume` vermeyin):
     ```bash
     python3 -B -m orchestrator.native_worker reconcile <PROJECT> <ROLE> --reviewer BKANBER --evidence "<gözlem>"
     ```
- **Ayrı yetkilendirmeli 24 saatlik dayanıklılık izlemesi (hazır, onay olmadan başlatılmaz):**
  ```bash
  python3 -B -m orchestrator.native_endurance run --hours 24 --interval 60 --authorized-by BKANBER
  ```
