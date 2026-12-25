# PLAN.md — ISAC yüksek lisans tezi çalışma planı

**Sürüm:** 0.6 (çalışılan yön C3; aşağıdaki kilometre taşları C1'i anlatır, C1'e ara verildi) · **Tarih:** 25 Aralık 2026 · **T0:** 9 Aralık 2026 · **Takip:** [Issues](https://github.com/mythril33/ISAC/issues) ve [Milestones](https://github.com/mythril33/ISAC/milestones)

Karar kayıtları `docs/thesis-audit/DECISION_LOG.md` dosyasının 4. bölümündedir (DEC-01 … DEC-53).

## 0. Çalışılan yön: C3 (DEC-24, DEC-25)

- **19 Aralık 2026, danışman görüşmesi (DEC-24):** yön seçilmedi; üç aday (C3, C1, C13) ve ölçüt "yenilik ve yapılabilirlik birlikte".
- **22 Aralık 2026 (DEC-25):** aday, danışmanın ilk tercihi olan C3'ün tam çalışmasını istedi. C3 çalışılan yön oldu; C1 kodu ve raporları olduğu gibi duruyor. DEC-32'de paralel sürmesi seçilen C1'e DEC-51 ile ara verildi. **Bölüm 1–7'deki kilometre taşları, kapılar ve tarihler C1'i anlatır, C3'ü anlatmaz.**
- **C3'ün durumu:** tanım (`docs/c3/FORMULATION.md` v1.2), kod (`src/satisac`), testler, deneyler (`results/c3/`), belgeler ve makale taslağı (`docs/c3/paper/`) yazıldı. Deneyler bugünkü senaryoyla (S bandı ana durum, Ku bandı ikinci durum) baştan koşturuldu ve 24 Aralık 2026'da bitti; sonuçlar ayrıca kontrol edildi, bulgular işlendi (DEC-45 … DEC-47). Tespitte D3 ile D4'ün sırası kullanıcı simgelerinin alfabesine bağlı çıktı (DEC-48, DEC-49; bütün hedeflerde DEC-53). Yeniden üretilen metinlerin son tutarlılık okuması bitti ve bulguları işlendi (DEC-50). Aday ve danışman henüz kontrol etmedi; literatür kapısı C3 için geçilmedi.
- **C3 için kapı K1 yanıtlandı (22 Aralık 2026, DEC-32):** birleşik tez: deneysel çekirdek, düzeltilmiş çalışma (benzetim bölümü) ve isteğe bağlı küçük bir 3GPP sınır tablosu. Buradaki K1, `docs/c3/QUESTIONS.md` içindeki sorudur; Bölüm 3'teki K1 kapısı C1'indir. Açık sorular aynı dosyanın 2. bölümünde.
- **25 Aralık 2026 kararları (DEC-51):**
  - *Kapsam ve saat.* Daraltılmış kapsam: bir küçük yükselteç, iki ana deney, kısa bir yankı bölümü, yaklaşık 25 kaynak. Danışmanla kesinleşir. Aday dört hafta boyunca çalıştığı saati yazar; plan ölçülen değere göre ölçeklenir (`docs/c3/SAAT_KAYDI.md`).
  - *C1.* C3'ün ilk yükselteç süpürmesine kadar ara verildi.
  - *Yayın.* Yalnızca benzetime dayanan bir makale, tezin tesliminden önce denenecek. Değeri: ölçümü beklemeyen bir katkı (K8). Maliyeti: 87–110 saat, haftada 10 saatle 9–11 hafta. Karşılığında: kapsam daraltıldı ve C1'e ara verildi. Aday ve gönderileceği yer danışmanla seçilecek.
  - *Simge alfabesi.* QPSK iki ana durumun 12 hedefinin hepsine ekleniyor; Gauss simgeler ana durum olarak kalıyor. Koşu bitti: S bandında 11, Ku bandında 10 hedef karşılaştırıldı (DEC-53, `results/c3/alphabet/ALPHABET.md`).
- **Yayın kapısı (DEC-51).** Üç koşul var; G1 ve G2 hesaptan önce sabitlendi, G3'ün tutmadığı saklanan sonuçlardan biliniyordu. G1 (daha güçlü bir rakip tasarım) tuttu; G2 (aynı hata hesabı) ve G3 (Ku bandında eşit DC güç, yani yükselteçlerin kaynaktan çektiği güç) tutmadı (DEC-56). Makalenin konusu ve yeri danışmanla seçilecek: `docs/danisman/MAKALE_SECIM_NOTU.md`. Ayrıntı: `docs/c3/TAKVIM_VE_YAYIN.md`, B.4. Bu G1–G3, Bölüm 2 ve 3'teki C1 boşluk hipotezleri G1–G3 değildir.
- **C3'ün süre tahmini.** Daraltılmış kapsam 73 hafta (T0'dan, haftada 10 saat); makaleyle birlikte düz toplam yaklaşık 82–84 hafta. Bu yeni bir benzetim değildir ve plan tarihi değildir (`docs/c3/TAKVIM_VE_YAYIN.md`, A.7). Saat kaydı, danışmanın teslim tarihi ve deneyin iki kapısının tarihleri gelince bu plan C3 için yeniden yazılır; o zamana kadar C3 için tarih verilmez.
- **C3 deneysel ayağı (DEC-28, 22 Aralık 2026):** planlandı, ölçülmedi. Kablolu, tek zincirli ölçüm; plan `docs/c3/EXPERIMENT_PLAN.md`, analiz kodu `src/satisac/bench.py`, donanımsız kuru prova `results/c3/bench_dryrun.md` (24 Aralık'ta bugünkü senaryoyla yenilendi; 102 denetimin 102'si geçti). Parça listesi önerisi `docs/c3/PARTS_LIST.md` (DEC-29): aşamalı alım; parça değerleri arama özetlerinden, veri sayfaları açılmadı. Ölçüm adayın donanım yanıtlarını (plan Bölüm 13) ve danışmanın onayını bekliyor; takvim parçalar geldiğinde başlar.

## 1. Bu planın durumu

> **C1'e ara verildi (DEC-51, 25 Aralık 2026).** Ara, C3'ün ilk yükselteç süpürmesine kadar sürer. Bölüm 1–7'nin metni olduğu gibi bırakıldı. Oradaki tarihler artık geçerli değildir; C1 yeniden başlarsa yeniden yazılmaları gerekir. #3 (takvim ve yönetmelik bilgisi) C3 için de gereklidir ve açık kalıyor.

- **Yön koşullu olarak onaylandı (DEC-01).** DEC-01'de birincil yön D (C1), yedek yön H idi (`THESIS_TOPIC_SELECTION.md`). Danışman görüşmesi 19 Aralık 2026'da yapıldı (DEC-24): danışman ilk tercih olarak C3'ü gösterdi, C1'i önemli buldu ve boşluğunun iyi araştırılmasını istedi. C1 artık birincil yön değil (DEC-25) ve ona ara verildi (DEC-51). C1 yönünün kesinleşmesi literatür kapısına (K2, #10) ve PD-2'nin açık kalan bölümüne (#2) bağlı. Biri olumsuz çıkarsa M3–M5 yazılı kararla yeniden yazılır; M2'nin yönden bağımsız çıktıları kalır (Bölüm 7).
- **T0 = 9 Aralık 2026** (DEC-01). Seminer ve teslim tarihleri bilinmiyor (OI-01, #3). Aşağıdaki tarihler T0'dan hesaplanmış tahminlerdir.
- **Süreler tahmindir** ve haftada yaklaşık 10 saat çalışma varsayımına dayanır (DEC-03). Asgari tezin süresi tek sayı değil, 24–30 hafta aralığıdır (DEC-11; Bölüm 2). Gerçek değer #3 ile gelince yeniden ölçeklenecek.
- **Kod tabanı sıfırdan, testlerle kurulur (DEC-02).** Başlangıç betiği, 27 Ekim tarihli `leopnt` deposu ve 23 Ekim tarihli harness kullanılmaz. Denetim kayıtlarındaki sayılar (`audit_evidence/`) yeni kodun kabul hedefidir. #11 planlanmadı.
- **Katkı beyanı henüz yok; üç hedef var (DEC-09).** Koşullanma haritası, hibrit sınır ve uplink ön-düzeltme hatası; ana hedef üçüncüsü. İki olası genişleme (ağın terminal konumunu doğrulamasının sınırları; NTN sinyalleriyle GNSS aldatmasının tespiti) açık duruyor, planlanmadı.
- **Asgari tez H1 ve H4'ü sınar (DEC-10).** H2 ve H3, uydu saat artıklarını (N5 ve N4) gerektirir; bunların asgari teze girip girmeyeceği danışmana soruluyor.
- **H4 açık bir sorudur (DEC-13).** Tek anlık basit bir denemede sönümlenme ortak kaymada tam çıktı; uydudan uyduya bağımsız yatay hatalarda, servis uydusu en yakın uydu iken çıkmadı (`docs/danisman/h4_mekanizma_ciktisi.txt`; tez sonucu değildir; kabuller DEC-19'da). K2'den önce başka H4 analizi yapılmaz.
- Bu belge master prompt'un Faz 6 çıktılarının (`TECHNICAL_ROADMAP.md`, `VERIFICATION_AND_VALIDATION_PLAN.md`) yerine geçmez. Onlar #6 ile, danışmanın yanıtından sonra yazılacak.
- **Kural (DEC-04):** literatür kapısı (K2, #10) geçilmeden tez-özgü yörünge hatası modeli (N2 ve sonrası), hibrit sınır iddiası ve katkı beyanı yazılmaz. İstisna: yönden bağımsız altyapı (yörünge ve geometri, ölçüm üreteci, Fisher motoru, Monte Carlo düzeni), kusur düzeltmeleri (#13 saat modeli, #14 gürültü modeli) ve N0/N1 yeniden üretimi K2'yi beklemez. Bu altyapı yedek yönde de aynen kullanılır (Bölüm 7).

## 2. Kilometre taşları (C1; ara verildi, DEC-51)

| Taş | Hedef | Kabul ölçütü | Bağımlılık | Süre | Zaman (T0'a göre) | Tahmini tarih | Risk | Durum |
|---|---|---|---|---|---|---|---|---|
| [M0 — Kararlar ve girdiler](https://github.com/mythril33/ISAC/milestone/1) | Tez yönünü, çerçeveyi, takvimi ve tek kod tabanını kesinleştirmek. | PD-1, PD-2 ve PD-4 yazılı karara bağlandı; takvim ve yönetmelik bilgisi alındı; Faz 6 belgeleri yazıldı. | Yok (danışmana bağlı) | 1–2 hafta | T0 … T0 + 2 hafta | 9–23 Ara 2026 | Yüksek | **Ara verildi (DEC-51)**; öncesinde: devam ediyor: PD-1 koşullu (DEC-01), PD-4 kararlı (DEC-02); danışman görüşmesi 19 Aralık 2026'da yapıldı (DEC-24), PD-2 (#2) kısmen yanıtlandı; #2, #3 ve #6 açık |
| [M1 — Literatür kapısı](https://github.com/mythril33/ISAC/milestone/2) | Özgünlük riskini (R-01), tez-özgü model ve katkı iddiası yazılmadan önce karara bağlamak. | En az okuma listesinin sekiz kalemi tam metin okundu (DEC-20; `docs/literatur/on_okuma_2026-12.md`, Bölüm 9); G1–G3 hipotezleri makale ve sayfa göstererek karara bağlandı; katkı beyanı yazıldı. | M0 (PD-1) | 3 hafta | T0 … T0 + 3 hafta | 9–30 Ara 2026 | Yüksek | **Ara verildi (DEC-51)**; açık |
| [M2 — Kod tabanı ve model düzeltmeleri](https://github.com/mythril33/ISAC/milestone/3) | Temiz kurulum (DEC-02): sıfırdan kurulan, testli tek bir kod tabanında fiziksel olarak tutarlı ölçüm, saat, gürültü ve yörünge hatası modeli. | Tüm fizik testleri geçiyor; denetim kayıtlarındaki deterministik sayılar (P1, P2, P4, P5'teki CRB değerleri, P9, E1) tanımlı toleranslar içinde yeniden üretildi; N0 ve N1 aşamaları yeniden üretildi; eşleşen modelde RMSE/sınır oranının %95 aralığı 0,95–1,05 içinde; NEES, artık ve ortalama hata testleri tablo için Šidák düzeyinde; satır başına 4000 koşu (yörünge hatasını yok sayan kestiricide 2000 koşu, bant 0,90–1,10) (DEC-14, DEC-22). | PD-4 kararı (DEC-02); yörünge hatası modeli (N2 ve sonrası) için M1 (DEC-04) | 5–6 hafta | T0 … T0 + 6 hafta | 9 Ara 2026 – 20 Oca 2027 | Orta | **Ara verildi (DEC-51)**; öncesinde: devam ediyor: N0 çekirdeği, testler, CI ve deterministik yeniden üretim (49/49) tamam; kestirici, Monte Carlo ve baseline raporu tamam (`results/m2_baseline.md`, 46/46; kural DEC-14 ve DEC-22); tutarlı saat modeli kodlandı: eşleşen kestirici benzetimde kendi sınırıyla tutarlı, sabit-sapma kestiricisinin yanlılığı hesaplandı (kaynaklı olmayan 1 Hz / 3 m gürültüyle; #13, osilatör aralığının kaynağı açık); gürültü modelinin formül katmanı ve çift başına gürültü tamam (#14a, DEC-17), kaynaklı değerler (#14b) ve yörünge hatası modeli (#15) K2'den sonra |
| [M3 — Tanımlanabilirlik kapısı](https://github.com/mythril33/ISAC/milestone/4) | SQ1: konumun hangi koşullarda tanımlanabilir olduğunu belirlemek. | Tanımlanabilirlik haritası üretildi; H1 sınandı (H2 ve H3 yalnızca N4–N5 asgari teze girerse; DEC-10); kapı kararı kayıtlı. | M2 | 2–3 hafta | T0 + 6 … T0 + 9 hafta | 20 Oca – 10 Şub 2027 | Orta–yüksek | **Ara verildi (DEC-51)**; açık |
| [M4 — Hibrit sınır ve Monte Carlo doğrulama](https://github.com/mythril33/ISAC/milestone/5) | SQ2: hibrit CRB'yi hesaplamak ve model-farkında kestiricinin ona ulaştığını göstermek. | Limit testleri geçiyor; kestirici sınıra tanımlı tolerans içinde ulaşıyor; duyarlılık eğrileri üretildi. | M3 | 5 hafta | T0 + 9 … T0 + 14 hafta | 10 Şub – 17 Mar 2027 | Orta | **Ara verildi (DEC-51)**; açık |
| [M5 — Kapalı döngü ve destek analizleri](https://github.com/mythril33/ISAC/milestone/6) | SQ3: konum ve yörünge hatasının uplink ön-düzeltmesine etkisini gereksinimlerle karşılaştırmak. | S1 tablosu numeroloji başına üretildi; H4, öz-konumlayan terminal konumunu bilen terminalle karşılaştırılarak sınandı ve gecikme hatası saat terimi, uydurma artığı ve ölçüm gürültüsüne ayrıldı (DEC-13, DEC-19). S2 ve N4–N5 opsiyoneldir. | M4; 3GPP gereksinim değerleri | 3 hafta (opsiyoneller + 4–5 hafta) | T0 + 14 … T0 + 17 hafta | 17 Mar – 7 Nis 2027 | Düşük–orta | **Ara verildi (DEC-51)**; açık |
| [M6 — Ön seminer](https://github.com/mythril33/ISAC/milestone/7) | Faz 7: ön tez seminerini hazırlamak ve sunmak. | Seminer taslağı ve sunum hazır; temel türetimler yardımsız yapılabiliyor. | M1 zorunlu; M3 tercihen | 2 hafta hazırlık | Tarih TBD (OI-01) | Bilinmiyor (#3) | Orta | **Ara verildi (DEC-51)**; açık |
| [M7 — Tez yazımı ve nihai doğrulama](https://github.com/mythril33/ISAC/milestone/8) | Sonuçları dondurmak, tezi yazmak, yeniden üretilebilirliği kanıtlamak. | Tezdeki her sayı bir çalıştırmaya izlenebilir; temiz ortamda yeniden üretim başarılı; atıfların tamamı okunmuş. | M4, M5 (S1) | 6–8 hafta | T0 + 17 … T0 + 24 hafta | 7 Nis – 26 May 2027 | Orta | **Ara verildi (DEC-51)**; açık |

Toplam (DEC-11): asgari tez için T0'dan (9 Aralık 2026) itibaren 24–30 hafta; tahmini bitiş 26 Mayıs – 7 Temmuz 2027. Tablodaki tarihler 24 haftalık iyimser çizimdir: M0, M1 ve M2'nin ilk üç haftada paralel yürümesine dayanır ve bu, o haftalarda 10 saatten fazlasını ister. Kilometre taşlarının süreleri toplanınca 27–32 hafta eder; Bölüm 6'daki görev süreleri tek tek toplanınca 31–36 hafta eder (DEC-21). Fark M1 ve M7'den gelir: orada #8 ve #9, #7 ile; #29 ve #30, #28 ile paralel yürür ve bu, o haftalarda 10 saatten fazlasını ister. Danışman teslim tarihini verince plan o tarihe göre yeniden ölçeklenir. Opsiyonel işler bu toplamın dışındadır. Tarihler takvim haftasıdır; resmî tatiller ve sınav dönemleri hesaba katılmadı.

```mermaid
flowchart LR
  M0[M0 Kararlar] --> M1[M1 Literatür kapısı]
  M0 --> M2a[M2 Depo, saat ve gürültü modeli]
  M1 -->|K2| M2b[M2 Yörünge hatası modeli, baseline]
  M2a --> M2b
  M2b --> M3[M3 Tanımlanabilirlik]
  M3 -->|K3| M4[M4 Hibrit sınır, Monte Carlo]
  M4 --> M5[M5 Kapalı döngü S1]
  M5 --> M7[M7 Tez ve nihai doğrulama]
  M1 --> M6[M6 Ön seminer]
  M3 -.-> M6
  M6 -.-> M7
```

## 3. Kapılar (C1; ara verildi, DEC-51)

| Kapı | Issue | Soru | Olumsuz sonuçta |
|---|---|---|---|
| K1 | #1, #2, #4 | Yön, çerçeve ve kod tabanı kararlaştırıldı mı? | Plan başlamaz |
| K2 | #10 | G1 veya G2 boşluk hipotezi tam metin okumadan sonra ayakta mı? | EC3'e daralt; ikisi de kapalıysa yedek yön |
| K3 | #19 | Konum, gerçekçi nuisance kümesinde tanımlanabilir mi? | Tanımlanabilirlik sınırı sonuç olarak sunulur veya yedek yön |
| K4 | #29 | Her sayı yeniden üretilebiliyor mu? | Tez teslim edilmez |

**K1 durumu (10 Aralık 2026):** #1 koşullu olarak onaylandı (DEC-01) ve danışman yanıtına kadar açık kalıyor. #4 karara bağlandı (DEC-02). #2 açık; danışman paketi hazır (`docs/danisman/`; DEC-07, DEC-12), görüşme bekleniyor. Plan, DEC-04'teki kuralla koşullu olarak başladı. 11 Aralık 2026: danışman özetine D seçeneği ve Ek F eklendi; uydu dışındaki beş alan taranmamış seçenek olarak danışmana soruluyor (DEC-23). Birincil ve yedek yön değişmedi. 19 Aralık 2026: danışman görüşüldü; üç aday adlandırdı (faydalı yük kısıtlı uydu ISAC, mevcut birincil yön, SDR ile LEO alıcısı). Yön seçilmedi; üç adayın karşılaştırmalı ön taraması yapılacak, K2 tarihi seçime bağlı (DEC-24). 22 Aralık 2026: adayın talimatıyla C3 (faydalı yük kısıtlı uydu ISAC) üzerinde tam ölçekli çalışma başladı; C1 kodu donduruldu ve korunuyor. Bu belgedeki M3–M5 ve tarihler C1'i anlatır, etkin işi anlatmaz; C3 belgeleri `docs/c3/` altındadır (DEC-25).

## 4. Asgari tez ve opsiyoneller

**Asgari tez:** M0, M1, M2, M3, M4, M5 içinden yalnızca S1 (#23), M6 ve M7. Yörünge hatası aşamaları N0–N3; sınanan hipotezler H1 ve H4 (DEC-10).

**Opsiyonel:** S2 bistatik hedef analizi (#24), N4–N5 uydu saat artıkları ve yörünge verisi kalibrasyonu (#25). H2 ve H3 ancak N5 ve N4 ile sınanabilir. PD-2'nin yanıtı olumsuzsa #24 zorunlu hale gelir. Danışman N4–N5'i asgari tezde isterse 1–2 hafta eklenir (DEC-10).

**Planlanmayan olası genişlemeler (DEC-09):** ağın terminal konumunu doğrulamasının sınırları (TS 38.300 §16.14.10) ve NTN sinyalleriyle GNSS aldatmasının tespiti. Her biri 2–3 hafta tahmin ediliyor; özgünlükleri taranmadı. Biri eklenirse Bölüm 8'deki kural uygulanır.

**Süre yetmezse kesinti sırası:** önce #25, sonra #24, sonra #15'te N3 yerine N2'de durmak. Araştırma sorusu her üç durumda da aynı kalır.

## 5. Master prompt aşamalarıyla eşleme

| Aşama | Karşılığı | Durum |
|---|---|---|
| 1 Analitik fizibilite | Denetim sondaları (`PROJECT_AUDIT.md` Bölüm 5), #10 | Sadeleştirilmiş modelde yapıldı; kapı bekliyor |
| 2 Sadeleştirilmiş matematiksel model | #13, #14, #15 | Saat modeli yapıldı (#13); gürültünün formül katmanı yapıldı (#14a), kaynaklı değerleri açık (#14b); yörünge hatası açık |
| 3 Baseline algoritma | #16 | Yeni kodda yapıldı: Gauss-Newton, eşleşen ve kör kestirici (`results/m2_baseline.md`) |
| 4 Sayısal simülasyon | #12 (#11 planlanmadı, DEC-02) | Açık |
| 5 Monte Carlo doğrulama | #16 | N0/N1 için yapıldı (DEC-14 ve DEC-22 kurallarıyla, 4000 ve 2000 koşu); sonraki aşamalar için açık |
| 6 Duyarlılık analizi | #22 (baseline ve model-farkında kestirici için) | Açık |
| 7 Gerçekçi bozulma ve belirsizlik modeli | #15 (N2–N3), #17, #18, #19 | Açık |
| 8 Önerilen iyileştirme | #20, #21 | Açık |
| 9 Yerleşik yöntemlerle karşılaştırma | #21, #23 | Açık |
| 10 Yeniden üretilebilirlik ve nihai doğrulama | #29, #30 | Açık |

Bir aşamanın kabul ölçütü sağlanmadan sonrakine geçilmez. Aşama bazındaki ölçütler #6 ile `VERIFICATION_AND_VALIDATION_PLAN.md` dosyasına yazılacak; o zamana kadar her issue'nun kendi kabul ölçütü geçerlidir.

## 6. İş listesi (C1; ara verildi, DEC-51)

### M0 — Kararlar ve girdiler

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#1](https://github.com/mythril33/ISAC/issues/1) | [PD-1] Tez yönünü ve kapsamı onayla (kapsam dondurma). **Koşullu onay: DEC-01; açık.** | karar, kapı | 1 hafta | Yüksek |
| [#2](https://github.com/mythril33/ISAC/issues/2) | [PD-2] Danışmana çerçeve sorusu: haberleşme sinyalinden terminal konumlama ISAC tezi sayılır mı? **Görüşme 19 Aralık 2026'da yapıldı (DEC-24): NTN ve ISAC çerçevesi kabul edildi, soru kısmen yanıtlandı; açık.** | karar | 1–2 hafta (danışmana bağlı) | Yüksek |
| [#3](https://github.com/mythril33/ISAC/issues/3) | [OI-01/02/05] Takvim, yönetmelik, tez şablonu ve yapay zekâ kullanım politikası. **Çalışma varsayımı: DEC-03; danışmana sorulacak.** | karar | 1 hafta | Yüksek |
| [#4](https://github.com/mythril33/ISAC/issues/4) | [PD-4] leopnt deposu, harness ve 11 Ekim raporunu erişilebilir yap; tek kod tabanını seç. **Karar: temiz kurulum (DEC-02); kapatıldı.** | karar, kod | 1 hafta | Orta |
| [#5](https://github.com/mythril33/ISAC/issues/5) | Depo görünürlüğü ve yayın önceliği kararı. **Karar: şimdilik herkese açık (DEC-06); kapatıldı.** | karar | 1 gün | Orta |
| [#6](https://github.com/mythril33/ISAC/issues/6) | Faz 6 belgeleri: TECHNICAL_ROADMAP.md ve VERIFICATION_AND_VALIDATION_PLAN.md | yazım | 1 hafta | Düşük |

### M1 — Literatür kapısı

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#7](https://github.com/mythril33/ISAC/issues/7) | En az okuma listesinin sekiz kalemini tam metin oku ve çıkarım tablosunu doldur (DEC-20) | literatür | 3 hafta | Yüksek |
| [#8](https://github.com/mythril33/ISAC/issues/8) | Sistematik tarama: dokuz sorgu, kayıt ve eksik künyeler (#7 ile paralel; DEC-21) | literatür | 1 hafta | Orta |
| [#9](https://github.com/mythril33/ISAC/issues/9) | 3GPP girdileri: NTN UE zamanlama ve frekans gereksinimleri, Rel-20 GNSS-resilient sonucu, referans sinyal parametreleri (#7 ile paralel; DEC-21) | literatür | 1–2 hafta | Orta |
| [#10](https://github.com/mythril33/ISAC/issues/10) | [Kapı K2] Literatür kapısı: G1–G3 hipotezlerini karara bağla ve katkı beyanını yaz | kapı, karar | 2–3 gün | Yüksek |

K2 koşulu, ön okumanın önerdiği sekiz kalemlik en az okuma listesidir (DEC-20; `docs/literatur/on_okuma_2026-12.md`, Bölüm 9). Aynı bölümdeki üç yeni çalışma önerilen ek okumadır, koşul değildir. Denetimin "ilk on iki" listesi bu listeyle değiştirildi.

### M2 — Kod tabanı ve model düzeltmeleri

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#11](https://github.com/mythril33/ISAC/issues/11) | ~~leopnt deposunu aynı yöntemle denetle~~ **Planlanmadı (DEC-02); kapatıldı.** | kod | — | — |
| [#12](https://github.com/mythril33/ISAC/issues/12) | Tek kanonik depo: sabitlenmiş ortam, fizik testleri, deney başına bağımsız seed, CI | kod | 1 hafta | Düşük |
| [#13](https://github.com/mythril33/ISAC/issues/13) | Alıcı saat modelini düzelt: b(t) = b0 + d·(t − t0), tek işaret kuralı | model | 3–4 gün | Düşük |
| [#14](https://github.com/mythril33/ISAC/issues/14) | Ölçüm gürültüsünü sinyal modelinden türet (gecikme ve Doppler varyansı, eşik SNR) | model | 1–1,5 hafta | Orta |
| [#15](https://github.com/mythril33/ISAC/issues/15) | Yörünge hatası modeli: N0–N3 aşamaları (RTN çerçevesi, zamanla büyüyen along-track) | model | 1,5–2 hafta | Orta |
| [#16](https://github.com/mythril33/ISAC/issues/16) | Baseline doğrulama: N0/N1 yeniden üretim, NEES fazlasının çözümü, irtifa yardımının kaldırılması | analiz | 1 hafta | Düşük |

### M3 — Tanımlanabilirlik kapısı

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#17](https://github.com/mythril33/ISAC/issues/17) | Rank kararı için sayısal altyapı: durum ölçekleme, QR/SVD, tolerans | kod | 3–4 gün | Orta |
| [#18](https://github.com/mythril33/ISAC/issues/18) | Tanımlanabilirlik haritası (SQ1): uydu sayısı, düzlem sayısı, pencere, ölçüm seti, prior | analiz | 2 hafta | Orta–yüksek |
| [#19](https://github.com/mythril33/ISAC/issues/19) | [Kapı K3] Tanımlanabilirlik kapısı | kapı, karar | 2 gün | Orta–yüksek |

### M4 — Hibrit sınır ve Monte Carlo doğrulama

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#20](https://github.com/mythril33/ISAC/issues/20) | Hibrit CRB ve limit testleri | analiz | 1,5 hafta | Orta |
| [#21](https://github.com/mythril33/ISAC/issues/21) | Model-farkında MAP kestirici ve Monte Carlo doğrulama | analiz | 2 hafta | Orta |
| [#22](https://github.com/mythril33/ISAC/issues/22) | Duyarlılık analizi: bant, C/N0, yörünge hatası büyüklüğü, uydu sayısı | analiz | 1,5 hafta | Düşük–orta |

### M5 — Kapalı döngü ve destek analizleri

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#23](https://github.com/mythril33/ISAC/issues/23) | S1 — Uplink zamanlama ve frekans ön-düzeltme hatası; gereksinim karşılaştırması (SQ3, H4). Öz-konumlayan terminal, konumunu bilen terminalle karşılaştırılır (DEC-13). | analiz | 3 hafta | Orta |
| [#24](https://github.com/mythril33/ISAC/issues/24) | S2 — Bistatik hedef için aynı sınır, pfd-uyumlu EIRP ile (opsiyonel) | analiz, opsiyonel | 2 hafta | Orta |
| [#25](https://github.com/mythril33/ISAC/issues/25) | N4–N5 uydu saat artıkları ve kamuya açık yörünge verisiyle kalibrasyon (opsiyonel) | analiz, opsiyonel | 2–3 hafta | Orta |

### M6 — Ön seminer

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#26](https://github.com/mythril33/ISAC/issues/26) | Teori hazırlığı: temel türetimleri elle yap, Stage 1 kapısını yanıtla | yazım | 2 hafta (paralel) | Orta |
| [#27](https://github.com/mythril33/ISAC/issues/27) | PRELIMINARY_SEMINAR_OUTLINE.md ve seminer sunumu (Faz 7) | yazım | 2 hafta | Orta |

### M7 — Tez yazımı ve nihai doğrulama

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#28](https://github.com/mythril33/ISAC/issues/28) | Tez iskeleti ve bölüm taslakları | yazım | 6–8 hafta | Orta |
| [#29](https://github.com/mythril33/ISAC/issues/29) | [Kapı K4] Sonuçları dondur: izlenebilirlik, temiz ortamda yeniden üretim, sürüm etiketi (#28 ile paralel; DEC-21) | kapı, kod | 1 hafta | Düşük |
| [#30](https://github.com/mythril33/ISAC/issues/30) | Atıf ve akademik bütünlük kontrolü (#28 ile paralel; DEC-21) | yazım | 3–4 gün | Yüksek |

## 7. Yedek yöne geçiş tetikleyicileri

1. Tam metin okuma, G1 ve G2 hipotezlerinin ikisinin de aynı model sınıfı için yayımlanmış olduğunu gösterirse (#10).
2. Danışman veya bölüm, çekirdek olarak pasif hedef algılamayı şart koşarsa (#2).
3. Asgari tez kapsamındaki en ileri nuisance aşamasında (N3) konum hiçbir gerçekçi yapılandırma ve prior için tanımlanabilir değilse (#19). Bu durum geçişi zorunlu kılmaz; yazılı karar gerektirir.

Yedek yön aynı yörünge modelini, ölçüm üretecini, Fisher altyapısını ve Monte Carlo düzenini kullanır. M2'nin çıktıları her iki yönde de geçerlidir.

## 8. Planın güncellenmesi

- Kapsam, model veya baseline değişikliği önce `docs/thesis-audit/DECISION_LOG.md` dosyasına yeni kayıt olarak girer (DEC-05); sonra issue ve bu dosya güncellenir. Yeni kayıtlar `DEC-` önekiyle sırayla numaralanır.
- Yeni bir iş eklenirken değeri, hafta cinsinden maliyeti ve karşılığında çıkarılan iş yazılır (`RISK_REGISTER.md`, R-07).
- Her kapıda risk kaydı gözden geçirilir.

## 9. Sürüm geçmişi

| Sürüm | Tarih | Değişiklik |
|---|---|---|
| 0.1 | 8 Aralık 2026 | İlk sürüm; yön onayına bağlı. |
| 0.2 | 9 Aralık 2026 | DEC-01 … DEC-07 işlendi. T0 ve tahmini tarih sütunu eklendi. Bölüm 1'deki kural DEC-04'e göre yeniden yazıldı. M2 temiz kuruluma göre güncellendi; kabul ölçütüne denetim sayılarının yeniden üretimi eklendi. #4, #5 ve #11 kapatıldı. M1 ve M2 artık T0'da başlıyor (DEC-04). M3'ün zaman aralığı "T0 + 8 … T0 + 9" yazıyordu; 2–3 haftalık süresiyle ve M2'nin bitişiyle tutarlı olacak biçimde "T0 + 6 … T0 + 9" olarak düzeltildi. |
| 0.3 | 10 Aralık 2026 | DEC-08 … DEC-13 işlendi. Süre 24–30 hafta aralığı olarak yazıldı (DEC-11). Asgari tezin sınadığı hipotezler H1 ve H4 olarak belirtildi; M3 kabul ölçütü buna göre düzeltildi (DEC-10). M5 kabul ölçütüne konumunu bilen terminalle karşılaştırma eklendi; H4 açık soru olarak işaretlendi (DEC-13). M2 kabul ölçütünde Monte Carlo koşu sayısı kuralı açık yazıldı. Üç hedef ve iki olası genişleme eklendi (DEC-09). Danışman paketi hazır (DEC-12). |
| 0.3.1 | 10 Aralık 2026 | N0 incelemesinin belge düzeltmeleri (DEC-18, DEC-19): yön değişirse yeniden yazılacak kilometre taşları M3–M5 olarak düzeltildi; M2 durumu "Devam ediyor" oldu; H4 denemesinin iki kabulü ve gecikme hatasının üç terimli ayrıştırması yazıldı; M5'in opsiyonel süresi #24 ve #25'in toplamına (4–5 hafta) göre düzeltildi. Kapsam, kabul ölçütleri ve tarihler değişmedi. |
| 0.3.2 | 10 Aralık 2026 | Kontrol noktası B kararları: K2 koşulu sekiz kalemlik en az okuma listesi oldu (DEC-20); görev düzeyindeki süre toplamı (31–36 hafta) ve paralel yürüyen görevler yazıldı, aralık danışmanın vereceği tarihe göre ölçeklenecek (DEC-21). |
| 0.4 | 10 Aralık 2026 | Kod artışı 2: ölçüm katmanı (maske kuralı DEC-16, uydu alt kümesi, ayrı gürültü adımı), baseline raporu `results/m2_baseline.md` (denetimin Monte Carlo tabloları harfi harfine; F-15 incelemesi; tutarlı saatle yeni baseline; saat uyumsuzluğu yanlılığı; kör kestirici), geçme kuralları DEC-22, model sayfası `docs/model/OLCUM_MODELI.md`. M2 durumu ve aşama tablosu güncellendi. |
| 0.4.1 | 10 Aralık 2026 | Baseline aşamasının incelemesi işlendi (yeni testler; rapor metni: F-15 okuması yumuşatıldı, D tablosunda payda ve gürültü oranına bağımlılık yazıldı). Gürültü formül katmanı ve çift başına gürültü, yükseliş açısı, çift seçimi eklendi (#14a). Kapsam, kabul ölçütleri ve tarihler değişmedi. |
| 0.5 | 22 Aralık 2026 | Danışman görüşmesi (DEC-24) ve C3'ün çalışılan yön olması (DEC-25 … DEC-27) işlendi: Bölüm 0 eklendi. C1 kilometre taşları değiştirilmedi; C3 için tarih verilmedi (K1 kararını bekliyor). |
| 0.5.2 | 22 Aralık 2026 | C3 deneysel ayağı için parça listesi önerisi (DEC-29) Bölüm 0'a işlendi. Başka değişiklik yok. |
| 0.5.1 | 22 Aralık 2026 | C3 deneysel ayağının planı (DEC-28) Bölüm 0'a işlendi. Başka değişiklik yok. |
| 0.5.3 | 24 Aralık 2026 | Bölüm 0 bugünkü duruma getirildi: C3'ün K1 sorusu yanıtlandı (DEC-32), deneyler baştan koşturuldu ve kontrol edildi (DEC-45 … DEC-50). Danışman görüşmesinin yapıldığı (DEC-24) Bölüm 1, 2 ve 6'da yazıldı. Kilometre taşları, kapılar, kabul ölçütleri ve tarihler değişmedi. |
| 0.4.2 | 11 Aralık 2026 | Danışman özetine D seçeneği (uydu dışında bir alan) ve Ek F eklendi; kayıt formunun birinci sorusu buna göre genişledi (DEC-23). Beş alanın hiçbiri taranmadı. Yön, kapsam, kabul ölçütleri ve tarihler değişmedi. |
| 0.6 | 25 Aralık 2026 | DEC-51 işlendi: C3'ün kapsamı daraltıldı, dört haftalık saat kaydı eklendi (`docs/c3/SAAT_KAYDI.md`), yayın ve kapısı Bölüm 0'a yazıldı. C1'in kilometre taşları metin olarak kaldı ve "ara verildi" diye işaretlendi; tarihleri artık geçerli değil. C3 için tarih verilmedi. |
