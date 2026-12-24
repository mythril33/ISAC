# C3: devam notu

Çalışma yarıda kesilirse buradan sürdürülür. Kararların tam metni `docs/thesis-audit/DECISION_LOG.md`
içinde (bu nottakiler: DEC-36 … DEC-45). Adayın bakacağı sorular ve kontrol listesi `QUESTIONS.md` içinde.

## Durum (24 Aralık 2026, DEC-45 sonrası)

- **Deneyler bitti.** Yeniden koşu (tohum 20261222, DEC-41 madde 1 sonrası kod) 24 Aralık 08:48 UTC'de
  "all stages done" ile tamamlandı: 14 cephe, sınır taraması, örüntü, dayanıklılık, eleman başına güç ve kırpma
  tabanı (D2c, 14 cephenin 10'unda ve sınır taramasında). Sonuçlar `results/c3/data/`, günlük
  `results/c3/data/rerun.log`. Tutarlılık denetimlerinde ihlal yok.
- **Bağımsız kontrol bitti (DEC-45).** Dokuz kontrol, her birinin ardından çürütme denemesi: 59 bulgu (45
  doğrulandı, 13 kısmen, 1 çürütüldü) ve 51 ek madde. Saklanan kayıtlarda, D4'ün saklanan tasarımlarında ve
  DEC-42 okumasında hata bulunmadı. Bulguların çoğu metinlerle ilgili.
- **Cephelerin okunması değişti (DEC-44).** Cepheler sorulan en düşük hızdan başlıyor; D2c de D2, D3 ve D4 gibi
  okunuyor ve D2 tasarımlarını içeriyor. D2 ya da D2c içeren farkların düşük hız ucu değişti: ana durumda D3 − D2
  +0,41 → +1,06 dB, D4 − D2c +2,05 → +1,52 dB. Bu değişikliğe ikinci bir kontrol **yapılmadı**.
- **Kapanan açık maddeler (DEC-45).** D4'ün Ku bandındaki tek yönlü maske okumaları okumanın etkisi, fazla yayın
  değil. D4'ün tohum yayılımı iki ana durumun düşük hedeflerinde 0,22–0,39 dB.
- **16QAM duyarlılığı koşuldu.** İki ana cephe, %12,5 sınırıyla: `results/c3/data_evm16qam/` (D2c yok). Hiçbir
  rapora ya da makaleye konmadı.
- **Ölçümün kuru provası yenilendi** (`results/c3/bench_dryrun.md`, 102 denetimin 102'si geçti).
- **Hâlâ eski senaryoyu anlatanlar:** slayt destesinin metni, `paper/paper.pdf` (22 Aralık derlemesi) ve
  `EXPERIMENT_PLAN.md` ile `VALIDATION.md`'nin 22 Aralık sürümleri.

### Saklanan kayıtlardan sayımlar

- Okuma kuralıyla D4 cephesi 14 cephenin 10'unda en az bir hedefte daha yüksek hedefe yapılmış tasarımı alıyor;
  9'unda fark en az 0,05 dB (yumuşak sınırlayıcı durumunda 0,026 dB). En büyük fark 0,99 dB (Ku bandı, s = 2,
  en düşük hedef).
- D2c cephesi, DC sınırı olmadan, D2c bulunan 10 durumda toplam 56 hedefte bir D2 tasarımı alıyor; en çok 0,95 dB
  (DEC-44).
- D4'ün yakınsamamış altı noktası var: beşi cephenin D4 bulunan en yüksek hedefinde, biri K = 7 durumunun en düşük
  hedefinde. Raporda işaretli.

## Kalan adımlar, sırasıyla

1. **Metin düzeltmeleri.** Kontrolün metinlerle ilgili bulguları: bir cümlenin hangi durumları kapsadığı, verinin
   desteklemediği nedenler, kapsamı yazılmamış sayımlar, eski senaryodan kalanlar. Üretilen metinlerde düzeltme
   dosyada değil betikte yapılır: `scripts/c3_report.py`, `scripts/c3_detection.py`, `scripts/c3_notes.py`,
   `scripts/c3_paper.py` ve `docs/c3/paper/` altındaki bölüm dosyaları. Tespit raporunda Ku bandının en düşük
   hedefindeki "D3 önde" okumasının yalnızca saklanan tohum için geçerli olduğu yazılacak (DEC-45).
   Beşinci turdan kalan ve sonuç değiştirmeyen maddeler (24 Aralık'ta bu dalda hâlâ açık):
   - `c3_report.py`, sızıntı anahtarı (`shaped.aclr_db`) eksik bir kayıtta duruyor (`KeyError`, `_front_tables`).
     Saklanan kayıtlarda böyle bir eksik yok.
   - `RESULTS.md`'deki %3 penceresi cümlesi (`_resolution_note`): kural bağladığında EVM en çok %3 altta biter,
     deniyor; Ku 10,94 dB hedefindeki D4 %12,9 ile sınırın %26 altında. Cümle, sınırın saklanan tasarımda etkili
     olduğu noktalarla sınırlanmalı.
   - Sınır taramasındaki kısa okumalar yalnızca tespit raporunda işaretli; `RESULTS.md`'nin okuma tablosu, makale ve
     notlar yalnızca cepheleri sayıyor.
   - D4'ün genlik notu (`_amplitude_note`): aramanın erken bitmesi için tasarımların hedefe 0,1 dB'den fazla
     yaklaşmamış olması da gerekir; bu yazmıyor.
   - "Yayın sınırlı durumlar" ifadesi makale ve notlarda S bandının 24 dB durumlarıyla sınırlanmalı (Ku durumları da
     yayın sınırlı, ama o sayıma girmiyor).
   - Eksik mutasyon testleri: beşinci turda denenen tek hatalardan testlerin yakalamadıkları, çoğu yayın okumalarının
     sayımı ve yazımında. O günden sonra yeniden sayılmadı (8. adımla birlikte).
2. **DEC-44'ün ikinci kontrolü.** Kural karar metninden bağımsız olarak yeniden yazılıp cepheler ve farklar
   karşılaştırılır.
3. **Belgeler:** `EXPERIMENT_PLAN.md`, `VALIDATION.md`, `OZGUNLUK.md` (eski sayılar) ve `DETECTION_MODEL.md`
   (sürüm notu) bugünkü senaryoya ve kararlara getirilir.
4. **Raporların yeniden üretilmesi** (aşağıdaki sıra) ve `paper.pdf`'in derlenmesi.
5. **Slaytlar:** destenin metni ve sayıları; şekiller `results/c3/slides/` altında yeni verilerle hazır.
6. **Takvim:** 24–29 hafta tahmini artık düşük; yeniden tahmin edilip adaya bildirilecek.
7. **Yayın adayları (K8):** ölçümsüz yayın katkısının dört adayı yeni sayılarla değerlendirilip adayın önüne
   konacak (`QUESTIONS.md`, A6).
8. **Kasıtlı hata denemesi** (`scripts/c3_mutation_trial.py`, 154 hata) bugünkü kodla bütün olarak yinelenmedi;
   birkaç saat sürer.

Yeni bir deney koşusu gerektirdiği için sınırlılık olarak bırakılanlar: D2c aramasının 12 dB'de biten geri çekme
payı ızgarası (DEC-44) ve D4'ün genlik aramasının sınırları (DEC-45).

## Raporları yeniden üretmek

Saklanan sonuçlardan, bu sırayla (her adım bir öncekinin yazdığını ya da saklanan verileri okur):

```bash
uv run python scripts/c3_report.py          # results/c3/RESULTS.md, summary.json, şekiller
uv run python scripts/c3_detection.py       # results/c3/detection/
uv run python scripts/c3_notes.py           # results/c3/RESULTS_NOTES.md
uv run python scripts/c3_paper.py           # docs/c3/paper/paper.md
docs/c3/paper/build.sh                      # paper.html, paper.pdf (pandoc ve Chromium ister)
uv run python scripts/c3_slide_figures.py   # results/c3/slides/*.png
```

`results/c3/data/pattern.json` (5,6 MB) depoda tutulmaz. Yeni bir kopyada önce
`uv run python scripts/c3_experiments.py pattern` çalıştırılır (yaklaşık 10 dakika); yoksa bozulmanın yönü bölümü
raporda çıkmaz. Üretilen dosyalar elle düzeltilmez.

## Deneyleri yeniden koşmak gerekirse

Bulut oturumunun makinesi oturum boşta kalınca uyutulur ve arka plandaki süreçler ölür (dosyalar
kalır). Bu yüzden koşu `nohup` ile değil, oturumun izlediği bir arka plan işi olarak başlatılır;
böyle bir iş en çok 2 saat sürer, bitince yeniden başlatılır (son koşu, tek nokta bitiren bir ilk
başlatmadan sonra dört dilimde bitti):

```bash
scripts/c3_rerun.sh
```

Betik ayrı bir klasöre (`results/c3/data_rerun/`) yazar, biten her noktayı on dakikada bir depoya işler ve
**gönderir** (`PUSH=0`: yalnızca işler) ve biten noktaları atlar; toplam yaklaşık 17 CPU saati. Günlüğün son
satırı "all stages done" ise koşu bitmiştir; bir aşamanın "exit 0" ile bitmesi tek başına kanıt değildir.
Biten koşunun dosyaları sonra `results/c3/data` yerine konur; `points/` önbelleği depoda tutulmaz. Ayarlar,
`src/satisac` altındaki kod (`post/` dışında) ya da `scripts/c3_experiments.py` içindeki iş işlevleri değişirse
önbellek geçersizleşir; yalnız D4 değiştiyse
`scripts/c3_experiments.py redo --designs D4 --trust-others` kullanılır.

## Adayın kararını bekleyenler

Her birinin ayrıntısı `QUESTIONS.md` içinde:

- Dalın `main`'e birleştirilmesi (her seferinde ayrıca sorulur; A7).
- Laboratuvar donanımı ve deney planının 13. bölümü (A4); tam metin okunacak çalışmalar (A5).
- 16QAM duyarlılığının makaleye girip girmeyeceği (A8).
- Tespit raporundaki 0,5 dB ayırma kuralının D4'ün tohum yayılımı karşısında yeterli olup olmadığı (A9).
- Tespit bağlantısındaki 5 dB kaybın türü (A3) ve yayın adayının seçimi (A6).
