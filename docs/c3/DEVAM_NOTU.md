# C3: devam notu

Çalışma yarıda kesilirse buradan sürdürülür. Kararların tam metni `docs/thesis-audit/DECISION_LOG.md`
içinde (bu nottakiler: DEC-36 … DEC-46). Adayın bakacağı sorular ve kontrol listesi `QUESTIONS.md` içinde.

## Durum (24 Aralık 2026, DEC-46 sonrası)

- **Deneyler bitti.** Yeniden koşu (tohum 20261222, DEC-41 madde 1 sonrası kod) 24 Aralık 08:48 UTC'de
  "all stages done" ile tamamlandı: 14 cephe, sınır taraması, örüntü, dayanıklılık, eleman başına güç ve kırpma
  tabanı (D2c, 14 cephenin 10'unda ve sınır taramasında). Sonuçlar `results/c3/data/`, günlük
  `results/c3/data/rerun.log`. Tutarlılık denetimlerinde ihlal yok.
- **Bağımsız kontrol bitti (DEC-45) ve bulguları uygulandı (DEC-46).** Dokuz kontrol, her birinin ardından çürütme
  denemesi: 59 bulgu (45 doğrulandı, 13 kısmen, 1 çürütüldü) ve 51 ek madde. Saklanan kayıtlarda, D4'ün saklanan
  tasarımlarında ve DEC-42 okumasında hata bulunmadı. Düzeltilenler: sonuç raporu, tespit raporu ve modeli,
  `FORMULATION.md`, `PARAMETERS.md`, `VALIDATION.md`, `EXPERIMENT_PLAN.md` (sürüm 0.4), sorular ve makalenin elle
  yazılan bölümleri. Hiçbir raporlanan fark değişmedi.
- **Cephelerin okunması değişti (DEC-44).** Cepheler sorulan en düşük hızdan başlıyor; D2c de D2, D3 ve D4 gibi
  okunuyor ve uygun D2 tasarımlarını da alabiliyor. D2 ya da D2c içeren farkların düşük hız ucu değişti: ana durumda
  D3 − D2 (simge hızında) +0,41 → +1,06 dB, D4 − D2c (darbe biçimlendirmeden sonra) +2,05 → +1,52 dB. DEC-46 bu
  kararın iki cümlesini düzeltti: D2c beş hedefte D2'nin 0,02–0,15 dB altında okunuyor (oradaki D2 tasarımı sızıntı
  oranında kısa okunduğu için alınmıyor); başlangıç hızı yaklaşık 0,01 bit/s/Hz'e kadar tutuyor.
- **Kapanan açık maddeler (DEC-45).** D4'ün Ku bandındaki tek yönlü maske okumaları okumanın etkisi, fazla yayın
  değil. D4'ün tohum yayılımı iki ana durumun düşük hedeflerinde 0,22–0,39 dB. İkisi de raporlarda yazılı.
- **16QAM duyarlılığı koşuldu ve raporlandı.** İki ana cephe, %12,5 sınırıyla: `results/c3/data_evm16qam/` (D2c yok);
  `RESULTS.md`, "Sensitivity to the modulation-quality limit (16QAM, 12.5 %)" ve `results/c3/fig_evm16qam.png`.
- **Ölçümün kuru provası yenilendi** (`results/c3/bench_dryrun.md`, 102 denetimin 102'si geçti).
- **Hâlâ eski senaryoyu anlatanlar:** slayt destesinin metni (yenileniyor) ve `paper/paper.pdf` (22 Aralık derlemesi).
  `OZGUNLUK.md` 22 Aralık'ın değerlendirmesidir; başındaki not hangi sayıların eskidiğini söyler.

### Saklanan kayıtlardan sayımlar

- Okuma kuralıyla D4 cephesi 14 cephenin 10'unda en az bir hedefte daha yüksek hedefe yapılmış tasarımı alıyor;
  9'unda fark en az 0,05 dB (yumuşak sınırlayıcı durumunda 0,026 dB). En büyük fark 0,99 dB (Ku bandı, s = 2,
  en düşük hedef).
- D2c cephesi, DC sınırı olmadan, D2c bulunan 10 durumda toplam 56 hedefte bir D2 tasarımı alıyor; en çok 0,95 dB
  (DEC-44).
- D4'ün yakınsamamış altı noktası var: beşi cephenin D4 bulunan en yüksek hedefinde, biri K = 7 durumunun en düşük
  hedefinde. Raporda işaretli.

## Kalan adımlar, sırasıyla

1. **Üretilen makale ve notlardaki metin bulguları** (DEC-46, "Open after this entry"; paralel olarak düzeltiliyor).
   Düzeltme dosyada değil betikte yapılır: `scripts/c3_paper.py`, `scripts/c3_notes.py`. Bitince şunlara bakılır:
   - Notlardaki arama sağlığı sayımı: 22 kaydın 16'sı yeni türden (D2 ya da D3'ün noktası varken D4'ünki yok; 15'i DC
     sınırı altında, biri sınırsız: K = 2 durumu, 9,00 dB); bunlar için "aramadan gelir" denemez.
   - D4'te denenen bir sonraki büyük genliğin uzaklığı: bir Ku hedefinde 0,47 dB.
   - D3 başlangıçları hakkındaki cümle ve ortak hız aralığının tanımı.
   - "Yayın sınırlı durumlar" ifadesi: makalede ve notlarda (Bölüm 1, B2, B4 ve 3) S bandının 24 dB durumlarıyla
     sınırlanmalı (Ku durumları da yayın sınırlı, ama o sayıma girmiyor).
   - Notların 5. bölümü "alıcı, parazit yankı, tespit ya da kestirim yok" diyor; tespit artık ayrı bir raporda var
     (`results/c3/detection/DETECTION.md`).
   - Makale taslağının tarihi (22 Aralık 2026), özetinde Ku bandı için bir cümlenin olmaması ve tartışma bölümünün
     alıcı modelli bir algılama ölçütünü gelecek iş sayması (Bölüm 2.5'te bir model var).
2. **Raporların yeniden üretilmesi** (aşağıdaki sıra) ve `paper.html` ile `paper.pdf`'in derlenmesi.
3. **Slaytlar:** destenin metni ve sayıları yenileniyor; şekiller `results/c3/slides/` altında.
4. **Takvim ve yayın adayları (K8):** tahmin ve adaylar `TAKVIM_VE_YAYIN.md` içinde; kararlar adayın ve danışmanın
   (`QUESTIONS.md`, A6, A7 ve A10).
5. **Kasıtlı hata denemesi** (`scripts/c3_mutation_trial.py`, 154 hata) bugünkü kodla bütün olarak yinelenmedi;
   birkaç saat sürer. Yayın okumalarının sayımı ve yazımı için eksik testler de o zaman sayılır.
6. **Sonuç değiştirmeyen dört küçük madde:**
   - `c3_report.py`, sızıntı okuması (`shaped.aclr_db`) olmayan bir kayıtta duruyor. Saklanan kayıtlarda böyle bir
     eksik yok (DEC-46).
   - Sınır taramasındaki kısa okumalar yalnızca tespit raporunda işaretli; `RESULTS.md`'nin okuma tabloları, makale ve
     notlar yalnızca cepheleri sayıyor.
   - `RESULTS.md`'deki D4 genlik notu (`_amplitude_note`): aramanın erken bitmesi için hiçbir tasarımın hedefe
     0,1 dB'den yakın ölçülmemiş olması da gerekir (DEC-40 madde 1); not bunu söylemiyor.
   - D3 − D2 farkının ortak simgelerle blok saçılması ikinci bir okumada ölçüldü (S bandında 0,04 dB, Ku bandında
     0,06 dB; 40 blok, ana durumların en düşük hedefi). Ölçüm yinelenmedi ve metinlerde kullanılmıyor (DEC-46).
7. **DEC-44'ün "Open" maddesi (ikinci kontrol).** Okuma saklanan kayıtlardan ayrı bir hesapla yinelendi (24 Aralık);
   alınan tasarımlar ve darbe biçimlendirmeden sonraki D4 − D2c'nin en düşük hızdaki değeri aynı çıktı. Kuraldan
   bulunan sapma, DEC-46'daki beş hedef. Karar kaydına maddeyi kapatan satır eklenmedi.
8. **Simge alfabesi kontrolü** sürüyor: tespit sırası Gauss dağılımlı kullanıcı simgelerine bağlı mı?
   (`TAKVIM_VE_YAYIN.md`, B.3). Sonucu gelince tespit hakkındaki cümleler ve `QUESTIONS.md`, A1 ile A6 gözden geçirilir.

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

Son koşunun yapıldığı bulut makinesi boşta kalınca uyutulur ve arka plandaki süreçler ölür (dosyalar
kalır). Bu yüzden koşu orada `nohup` ile değil, izlenen bir arka plan işi olarak başlatılır;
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
- Yeni sonuçların birleşik tez kararına etkisi (A2).
- Laboratuvar donanımı ve deney planının 13. bölümü (A4); tam metin okunacak çalışmalar (A5).
- Takvim ve deneyin iki kapısının tarihleri (A7), yayın adayı ve zamanı (A6): `TAKVIM_VE_YAYIN.md`.
- C1'in ara verip vermeyeceği (A10).
- 16QAM duyarlılığının makalede ne kadar yer alacağı (A8).
- Tespit raporundaki 0,5 dB ayırma kuralının D4'ün tohum yayılımı karşısında yeterli olup olmadığı (A9).
- Tespit bağlantısındaki 5 dB kaybın türü (A3).
- Kurumun kullanılan araçlar için bir beyan isteyip istemediği (A11).
