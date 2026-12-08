# PLAN.md — ISAC yüksek lisans tezi çalışma planı

**Sürüm:** 0.1 (koşullu) · **Tarih:** 8 Aralık 2026 · **Takip:** [Issues](https://github.com/mythril33/ISAC/issues) ve [Milestones](https://github.com/mythril33/ISAC/milestones)

## 1. Bu planın durumu

- **Yön henüz onaylanmadı.** Plan, `THESIS_TOPIC_SELECTION.md` içindeki önerinin (birincil yön D, yedek yön H) PD-1 ile onaylandığını varsayar. Karar farklı çıkarsa M2–M5 yeniden yazılır.
- **T0**, PD-1'in onaylandığı tarihtir. Seminer ve teslim tarihleri bilinmediği için (OI-01) tüm tarihler T0'a göredir.
- **Süreler tahmindir** ve haftada yaklaşık 10 saat çalışma varsayımına dayanır. Gerçek değer #3 ile gelince yeniden ölçeklenecek.
- Bu belge master prompt'un Faz 6 çıktılarının (`TECHNICAL_ROADMAP.md`, `VERIFICATION_AND_VALIDATION_PLAN.md`) yerine geçmez. Onlar #6 ile yazılacak.
- **Kural:** literatür kapısı (#10) geçilmeden yeni simülasyon kodu yazılmaz. İstisna: her sonuçta gerekli olan kusur düzeltmeleri (#13 saat modeli, #14 gürültü modeli) M1 ile paralel yapılabilir.

## 2. Kilometre taşları

| Taş | Hedef | Kabul ölçütü | Bağımlılık | Süre | Zaman | Risk | Durum |
|---|---|---|---|---|---|---|---|
| [M0 — Kararlar ve girdiler](https://github.com/mythril33/ISAC/milestone/1) | Tez yönünü, çerçeveyi, takvimi ve tek kod tabanını kesinleştirmek. | PD-1, PD-2 ve PD-4 yazılı karara bağlandı; takvim ve yönetmelik bilgisi alındı; Faz 6 belgeleri yazıldı. | Yok (danışmana bağlı) | 1–2 hafta | T0'a kadar | Yüksek | Açık |
| [M1 — Literatür kapısı](https://github.com/mythril33/ISAC/milestone/2) | Özgünlük riskini (R-01) yeni kod yazmadan önce karara bağlamak. | 12 öncelikli makale tam metin okundu; G1–G3 hipotezleri makale ve sayfa göstererek karara bağlandı; katkı beyanı yazıldı. | M0 (PD-1) | 3 hafta | T0 + 3 hafta | Yüksek | Açık |
| [M2 — Kod tabanı ve model düzeltmeleri](https://github.com/mythril33/ISAC/milestone/3) | Tek, testli bir kod tabanında fiziksel olarak tutarlı ölçüm, saat, gürültü ve yörünge hatası modeli. | Tüm fizik testleri geçiyor; N0 ve N1 aşamaları yeniden üretildi; eşleşen modelde RMSE/CRB 0,95–1,05 ve NEES %95 güven aralığında. | M0 (PD-4); yörünge hatası modeli için M1 | 5–6 hafta | T0 + 1 … T0 + 6 hafta | Orta | Açık |
| [M3 — Tanımlanabilirlik kapısı](https://github.com/mythril33/ISAC/milestone/4) | SQ1: konumun hangi koşullarda tanımlanabilir olduğunu belirlemek. | Tanımlanabilirlik haritası üretildi; H1–H3 sınandı; kapı kararı kayıtlı. | M2 | 2–3 hafta | T0 + 8 … T0 + 9 hafta | Orta–yüksek | Açık |
| [M4 — Hibrit sınır ve Monte Carlo doğrulama](https://github.com/mythril33/ISAC/milestone/5) | SQ2: hibrit CRB'yi hesaplamak ve model-farkında kestiricinin ona ulaştığını göstermek. | Limit testleri geçiyor; kestirici sınıra tanımlı tolerans içinde ulaşıyor; duyarlılık eğrileri üretildi. | M3 | 5 hafta | T0 + 9 … T0 + 14 hafta | Orta | Açık |
| [M5 — Kapalı döngü ve destek analizleri](https://github.com/mythril33/ISAC/milestone/6) | SQ3: konum ve yörünge hatasının uplink ön-düzeltmesine etkisini gereksinimlerle karşılaştırmak. | S1 tablosu numeroloji başına üretildi; H4 sınandı. S2 ve N4–N5 opsiyoneldir. | M4; 3GPP gereksinim değerleri | 3 hafta (opsiyoneller + 2–3 hafta) | T0 + 14 … T0 + 17 hafta | Düşük–orta | Açık |
| [M6 — Ön seminer](https://github.com/mythril33/ISAC/milestone/7) | Faz 7: ön tez seminerini hazırlamak ve sunmak. | Seminer taslağı ve sunum hazır; temel türetimler yardımsız yapılabiliyor. | M1 zorunlu; M3 tercihen | 2 hafta hazırlık | Tarih TBD (OI-01) | Orta | Açık |
| [M7 — Tez yazımı ve nihai doğrulama](https://github.com/mythril33/ISAC/milestone/8) | Sonuçları dondurmak, tezi yazmak, yeniden üretilebilirliği kanıtlamak. | Tezdeki her sayı bir çalıştırmaya izlenebilir; temiz ortamda yeniden üretim başarılı; atıfların tamamı okunmuş. | M4, M5 (S1) | 6–8 hafta | T0 + 17 … T0 + 24 hafta | Orta | Açık |

Toplam: T0'dan itibaren yaklaşık 24 hafta. Opsiyonel işler bu toplamın dışındadır.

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

## 3. Kapılar

| Kapı | Issue | Soru | Olumsuz sonuçta |
|---|---|---|---|
| K1 | #1, #2, #4 | Yön, çerçeve ve kod tabanı kararlaştırıldı mı? | Plan başlamaz |
| K2 | #10 | G1 veya G2 boşluk hipotezi tam metin okumadan sonra ayakta mı? | EC3'e daralt; ikisi de kapalıysa yedek yön |
| K3 | #19 | Konum, gerçekçi nuisance kümesinde tanımlanabilir mi? | Tanımlanabilirlik sınırı sonuç olarak sunulur veya yedek yön |
| K4 | #29 | Her sayı yeniden üretilebiliyor mu? | Tez teslim edilmez |

## 4. Asgari tez ve opsiyoneller

**Asgari tez:** M0, M1, M2, M3, M4, M5 içinden yalnızca S1 (#23), M6 ve M7.

**Opsiyonel:** S2 bistatik hedef analizi (#24), N4–N5 uydu saat artıkları ve yörünge verisi kalibrasyonu (#25). PD-2'nin yanıtı olumsuzsa #24 zorunlu hale gelir.

**Süre yetmezse kesinti sırası:** önce #25, sonra #24, sonra #15'te N3 yerine N2'de durmak. Araştırma sorusu her üç durumda da aynı kalır.

## 5. Master prompt aşamalarıyla eşleme

| Aşama | Karşılığı | Durum |
|---|---|---|
| 1 Analitik fizibilite | Denetim sondaları (`PROJECT_AUDIT.md` Bölüm 5), #10 | Sadeleştirilmiş modelde yapıldı; kapı bekliyor |
| 2 Sadeleştirilmiş matematiksel model | #13, #14, #15 | Açık |
| 3 Baseline algoritma | #16 | Eşleşen model için denetimde doğrulandı; yeni modelde açık |
| 4 Sayısal simülasyon | #11, #12 | Açık |
| 5 Monte Carlo doğrulama | #16 | Açık |
| 6 Duyarlılık analizi | #22 (baseline ve model-farkında kestirici için) | Açık |
| 7 Gerçekçi bozulma ve belirsizlik modeli | #15 (N2–N3), #17, #18, #19 | Açık |
| 8 Önerilen iyileştirme | #20, #21 | Açık |
| 9 Yerleşik yöntemlerle karşılaştırma | #21, #23 | Açık |
| 10 Yeniden üretilebilirlik ve nihai doğrulama | #29, #30 | Açık |

Bir aşamanın kabul ölçütü sağlanmadan sonrakine geçilmez. Aşama bazındaki ölçütler #6 ile `VERIFICATION_AND_VALIDATION_PLAN.md` dosyasına yazılacak; o zamana kadar her issue'nun kendi kabul ölçütü geçerlidir.

## 6. İş listesi

### M0 — Kararlar ve girdiler

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#1](https://github.com/mythril33/ISAC/issues/1) | [PD-1] Tez yönünü ve kapsamı onayla (kapsam dondurma) | karar, kapı | 1 hafta | Yüksek |
| [#2](https://github.com/mythril33/ISAC/issues/2) | [PD-2] Danışmana çerçeve sorusu: haberleşme sinyalinden terminal konumlama ISAC tezi sayılır mı? | karar | 1–2 hafta (danışmana bağlı) | Yüksek |
| [#3](https://github.com/mythril33/ISAC/issues/3) | [OI-01/02/05] Takvim, yönetmelik, tez şablonu ve yapay zekâ kullanım politikası | karar | 1 hafta | Yüksek |
| [#4](https://github.com/mythril33/ISAC/issues/4) | [PD-4] leopnt deposu, harness ve 11 Ekim raporunu erişilebilir yap; tek kod tabanını seç | karar, kod | 1 hafta | Orta |
| [#5](https://github.com/mythril33/ISAC/issues/5) | Depo görünürlüğü ve yayın önceliği kararı | karar | 1 gün | Orta |
| [#6](https://github.com/mythril33/ISAC/issues/6) | Faz 6 belgeleri: TECHNICAL_ROADMAP.md ve VERIFICATION_AND_VALIDATION_PLAN.md | yazım | 1 hafta | Düşük |

### M1 — Literatür kapısı

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#7](https://github.com/mythril33/ISAC/issues/7) | 12 öncelikli makaleyi tam metin oku ve çıkarım tablosunu doldur | literatür | 3 hafta | Yüksek |
| [#8](https://github.com/mythril33/ISAC/issues/8) | Sistematik tarama: dokuz sorgu, kayıt ve eksik künyeler | literatür | 1 hafta | Orta |
| [#9](https://github.com/mythril33/ISAC/issues/9) | 3GPP girdileri: NTN UE zamanlama ve frekans gereksinimleri, Rel-20 GNSS-resilient sonucu, referans sinyal parametreleri | literatür | 1–2 hafta | Orta |
| [#10](https://github.com/mythril33/ISAC/issues/10) | [Kapı K2] Literatür kapısı: G1–G3 hipotezlerini karara bağla ve katkı beyanını yaz | kapı, karar | 2–3 gün | Yüksek |

### M2 — Kod tabanı ve model düzeltmeleri

| # | İş | Etiket | Süre | Risk |
|---|---|---|---|---|
| [#11](https://github.com/mythril33/ISAC/issues/11) | leopnt deposunu aynı yöntemle denetle | kod | 1 hafta | Orta |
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
| [#23](https://github.com/mythril33/ISAC/issues/23) | S1 — Uplink zamanlama ve frekans ön-düzeltme hatası; gereksinim karşılaştırması (SQ3, H4) | analiz | 3 hafta | Orta |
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
| [#29](https://github.com/mythril33/ISAC/issues/29) | [Kapı K4] Sonuçları dondur: izlenebilirlik, temiz ortamda yeniden üretim, sürüm etiketi | kapı, kod | 1 hafta | Düşük |
| [#30](https://github.com/mythril33/ISAC/issues/30) | Atıf ve akademik bütünlük kontrolü | yazım | 3–4 gün | Yüksek |

## 7. Yedek yöne geçiş tetikleyicileri

1. Tam metin okuma, G1 ve G2 hipotezlerinin ikisinin de aynı model sınıfı için yayımlanmış olduğunu gösterirse (#10).
2. Danışman veya bölüm, çekirdek olarak pasif hedef algılamayı şart koşarsa (#2).
3. Asgari tez kapsamındaki en ileri nuisance aşamasında (N3) konum hiçbir gerçekçi yapılandırma ve prior için tanımlanabilir değilse (#19). Bu durum geçişi zorunlu kılmaz; yazılı karar gerektirir.

Yedek yön aynı yörünge modelini, ölçüm üretecini, Fisher altyapısını ve Monte Carlo düzenini kullanır. M2'nin çıktıları her iki yönde de geçerlidir.

## 8. Planın güncellenmesi

- Kapsam, model veya baseline değişikliği önce `docs/thesis-audit/DECISION_LOG.md` dosyasına yeni kayıt olarak girer; sonra issue ve bu dosya güncellenir.
- Yeni bir iş eklenirken değeri, hafta cinsinden maliyeti ve karşılığında çıkarılan iş yazılır (`RISK_REGISTER.md`, R-07).
- Her kapıda risk kaydı gözden geçirilir.
