# C3: devam notu

Çalışma yarıda kesilirse buradan sürdürülür. Kararların tam metni `docs/thesis-audit/DECISION_LOG.md`
içinde (bu nottakiler: DEC-36 … DEC-59). Adayın bakacağı sorular ve kontrol listesi `QUESTIONS.md` içinde.

## Durum (1 Ocak 2027, DEC-59 sonrası)

- **Yükselteç eğrisi varsayımı sınandı (DEC-58, DEC-59).** D3'ün Ku'daki üstünlüğü daha yumuşak iki eğride de sürüyor (Rapp s = 1 ve faz
  kaydıran GaN eğrisi): beş yerleşimin ortancası, en iyi rakibe göre, her hedefte en az +1,62 dB; kural 0,5 dB idi. S bandında hiçbir hedef 0,5 dB'den
  çok değişmiyor (tek yerleşim). Ana durum değişmedi. Raporlar: `results/c3/PA_SENSITIVITY.md`, `results/c3/CURVE_DESIGNS.md`.
  - Yumuşak eğrilerde "DC yükü en çok 0,60" eşit güç demek değildir; rapor D3'ü D2'nin gerçek yükünde de verir.
  - "Eğri yumuşadıkça kazanç büyür" bir bulgu olarak sunulmaz: yön başka düzenlerde yayımlanmış, bizde de yalnızca Ku'da görülüyor.
  - Michev 2023, Akca 2024 ve Tsinos 2020'nin okuma kayıtları yazıldı; adayın okumasının yerine geçmez.
- **Radyo yazılımı seçildi (DEC-57): UHD ve Python.** B210 için kayıt betiği yazıldı (`scripts/c3_bench_capture.py`,
  plan sürüm 0.8). Yalnızca benzetilmiş radyoyla sınandı; ilk çalıştırma yükselteçsiz, en düşük kazançta, 40 dB
  zayıflatmayla yapılır. Pluto desteği B210 denendikten sonra eklenir.
- **Dört karar verildi (DEC-51, 25 Aralık).**
  - *Kapsam:* daraltılmış birleşik tez; danışmanla kesinleşecek. Aday dört hafta saat tutacak, plan ölçülen değere göre
    ölçeklenecek (`SAAT_KAYDI.md`). Ölçülmüş bir değer henüz yok.
  - *C1* (terminal konumlama; önceki yön): C3'ün ilk yükselteç süpürmesine kadar ara verildi.
  - *Yayın:* yalnızca benzetime dayanan makale teslimden önce denenecek; aday ve yer danışmanla seçilecek.
  - *Simge alfabesi:* Gauss ana durum, QPSK iki ana durumun 12 hedefinin hepsinde.
- **Yayın kapısı hesaplandı (DEC-56).** Beş kullanıcı yerleşimi, ana Ku durumunun üç orta hedefi, Gauss simgeleri.
  - *G1 tuttu.* D3, kendisine en yakın rakibi (denenen rakiplerin en iyisi) ortanca +1,50 / +1,32 /
    +1,14 dB geçiyor; 15 noktanın hepsinde +0,97 ile +2,17 dB arasında. Ek serbestlik D2'yi en çok 0,09 dB iyileştiriyor.
  - *G2 tutmadı.* D4'ün dizi kazancı kaybının işareti yerleşimle değişiyor. "Sabit zarf dizi kazancı kaybettirir"
    yazılmaz. (e) adayı yayılan güç terimine indi; o terim de yerleşime ve simgeye bağlı.
  - Betikler `scripts/c3_gate_baselines.py` ve `c3_gate_accounting.py`; sonuç `results/c3/gate/`.
- **G3 tutmadı.** Saklanan cephelerde, ana Ku bandı durumunun üç orta hedefinde D3 − D2, DC yükü en çok 0,60 iken 0,01 /
  0,00 / 0,00 dB; sınır yokken 1,25 / 1,16 / 1,00 dB. Ku bandında eşit DC güçte kazanç iddiası yazılmaz.
- **Deneyler bitti.** Yeniden koşu (tohum 20261222, DEC-41 madde 1 sonrası kod) 24 Aralık 08:48 UTC'de
  "all stages done" ile tamamlandı: 14 cephe, sınır taraması, örüntü, dayanıklılık, eleman başına güç ve kırpma
  tabanı (D2c, 14 cephenin 10'unda ve sınır taramasında). Sonuçlar `results/c3/data/`, günlük
  `results/c3/data/rerun.log`. Tutarlılık denetimlerinde ihlal yok.
- **Bağımsız kontrol bitti (DEC-45) ve bulguları uygulandı (DEC-46).** Dokuz kontrol, her birinin ardından çürütme
  denemesi: 59 bulgu (45 doğrulandı, 13 kısmen, 1 çürütüldü) ve 51 ek madde. Saklanan kayıtlarda, D4'ün saklanan
  tasarımlarında ve DEC-42 okumasında hata bulunmadı. Düzeltilenler: sonuç raporu, tespit raporu ve modeli,
  `FORMULATION.md`, `PARAMETERS.md`, `VALIDATION.md`, `EXPERIMENT_PLAN.md` (sürüm 0.4), sorular ve makalenin elle
  yazılan bölümleri. Üretilen makale metni ve `RESULTS_NOTES.md` DEC-47 ile düzeltildi. Hiçbir raporlanan fark
  değişmedi.
- **Deney hazırlığı ilerledi (DEC-52).** `EXPERIMENT_PLAN.md` (yankı bölümü E6, daraltılmış kapsam),
  `SIPARIS_OZETI.md` ve `TEZ_ISKELETI.md` yazıldı. E6'nın işlevleri, öngörü ve değerlendirme betiği ve kuru
  provası da yazıldı (`results/c3/echo/ECHO_DRYRUN.md`; ölçüm değil). 26 Aralık'ta Adım 1 ve Adım 3'ün kayıtlarını
  işleyen betik eklendi (`scripts/c3_bench_steps.py`, plan sürüm 0.7; yalnızca benzetilmiş kayıtlarla sınandı). E6'nın ölçütleri onay bekliyor;
  ayrıca sayısal yankı denetimi için ilk kayıttan önce bir karar gerekiyor (plan, Bölüm 13, madde 6); iki kabul
  kuralının okunuşu da o zamana kadar seçilmeli (madde 7).
- **Yeniden üretilen metinlerin son tutarlılık okuması bitti (DEC-50).** Makale, sonuç metinleri, tespit raporu ve
  belgeler saklanan verilerle yeniden karşılaştırıldı; doğrulanan bulgular betiklere ve belgelere işlendi.
- **Simge alfabesi kontrolü iki ana durumun bütün hedeflerinde bitti (DEC-48, DEC-53) ve metinlere işlendi.** Betik
  `scripts/c3_alphabet_check.py`, sonuç `results/c3/alphabet/ALPHABET.md`: üçer tohum, kullanıcı simgeleri Gauss yerine
  QPSK. S bandında 11, Ku bandında 10 hedef karşılaştırıldı. S 7,01 dB ile Ku 10,94 ve 11,44 dB'de karşılaştırma yok,
  çünkü saklanan cephede orada D3 yok.
  - Tespit satırları, yalnızca kullanıcı verisini bilen ve referans anteni olmayan alıcı içindir. QPSK için, denenen D3
    seçeneklerinden hedefi ve kuralı tutanların en iyisi alındı. Önde: en az 0,5 dB.
  - Ana S durumu: D3'ün D4'e üstünlüğü uyduya doğru 0 dBi'de 11 hedefin hiçbirinde kalmıyor. 3,21 ve 4,21 dB'de D4
    yalnızca 0,2–0,3 dB önde; ikisi ayırt edilemiyor. 10 dBi'de D3'ün üstünlüğü 1,71 dB ve üstündeki altı hedefte daha
    küçük kalıyor, alttaki beş hedefte kalmıyor.
  - Ku bandı: Gauss simgelerle tek üstünlük −9,56 dB hedefindeydi; QPSK ile 0,5 dB'nin altına iniyor.
  - Aydınlatma, D4 − D3, QPSK ve D3'ün en çok aydınlatan seçeneği: S +0,8 ile +2,1 dB, Ku −0,5 ile +0,7 dB.
  - Ku 7,44 dB'de D3'ün araması sonuca ilk bakıştan sonra genişletildi. Bu D3'ün lehinedir; başka hedef değişmedi.
  - Kapsam dışı: öbür 12 cephe, D2c, 16QAM, baştan QPSK için tasarlanmış D3, OFDM.
  - Saklanan cepheler ve senaryo değişmedi. Tespitte D3 ile D4'ü karşılaştıran her cümle "Gauss kullanıcı simgeleriyle"
    koşulunu ve QPSK sonucunu taşımalı.
- **Cephelerin okunması değişti (DEC-44).** Cepheler sorulan en düşük hızdan başlıyor; D2c de D2, D3 ve D4 gibi
  okunuyor ve uygun D2 tasarımlarını da alabiliyor. D2 ya da D2c içeren farkların düşük hız ucu değişti: ana durumda
  D3 − D2 (simge hızında) +0,41 → +1,06 dB, D4 − D2c (darbe biçimlendirmeden sonra) +2,05 → +1,52 dB. DEC-46 bu
  kararın iki cümlesini düzeltti: D2c beş hedefte D2'nin 0,02–0,15 dB altında okunuyor (oradaki D2 tasarımı sızıntı
  oranında kısa okunduğu için alınmıyor); başlangıç hızı yaklaşık 0,01 bit/s/Hz'e kadar tutuyor.
- **Kapanan açık maddeler (DEC-45).** D4'ün Ku bandındaki tek yönlü maske okumaları okumanın etkisi, fazla yayın
  değil. D4'ün tohum yayılımı iki ana durumun düşük hedeflerinde 0,22–0,39 dB.
  Karşılaştırılan ve 0 dB'nin üstündeki hedeflerde cephenin aldığı tasarımda 0,05–0,21 dB; Ku 4,44 dB'nin kendi
  tasarımlarında 0,37 dB. S bandında −2,79 ve −0,29 dB'de 0,19 ve 0,17 dB (üç tohum; DEC-53 verisi). İkisi de raporlarda
  yazılı.
- **16QAM duyarlılığı koşuldu ve raporlandı.** İki ana cephe, %12,5 sınırıyla: `results/c3/data_evm16qam/` (D2c yok);
  `RESULTS.md`, "Sensitivity to the modulation-quality limit (16QAM, 12.5 %)" ve `results/c3/fig_evm16qam.png`.
- **Ölçümün kuru provası yenilendi** (`results/c3/bench_dryrun.md`, 102 denetimin 102'si geçti).
- **Slayt destesi 25 Aralık'ta DEC-53 ve DEC-56'ya göre yenilendi.** Betikle üretilmez; bir
  sayı değişirse elle güncellenir. **`paper/paper.pdf` 25 Aralık'ta DEC-56'nın metinleriyle yeniden derlendi.**
  `paper/paper.html` derlemede oluşur, depoda tutulmaz. `OZGUNLUK.md` 22 Aralık'ın değerlendirmesidir; başındaki not
  hangi sayıların eskidiğini söyler.

### Saklanan kayıtlardan sayımlar

- Okuma kuralıyla D4 cephesi 14 cephenin 10'unda en az bir hedefte daha yüksek hedefe yapılmış tasarımı alıyor;
  9'unda fark en az 0,05 dB (yumuşak sınırlayıcı durumunda 0,026 dB). En büyük fark 0,99 dB (Ku bandı, s = 2,
  en düşük hedef).
- D2c cephesi, DC sınırı olmadan, D2c bulunan 10 durumda toplam 56 hedefte bir D2 tasarımı alıyor; en çok 0,95 dB
  (DEC-44).
- D4'ün yakınsamamış altı noktası var: beşi cephenin D4 bulunan en yüksek hedefinde, biri K = 7 durumunun en düşük
  hedefinde. Raporda işaretli.

## Kalan adımlar, sırasıyla

1. **Makale:** konu ve yer danışmanla seçilir (`docs/danisman/MAKALE_SECIM_NOTU.md`). Önce aday iki
   çalışmayı tam metninden okur: Lund öğrenci tezi (2026) ve Tsinos vd. 2020 (DEC-56). Okuma kayıtları hazır
   (`literature/records/lund2026.md`, `tsinos2020.md`); ana cümle Lund tezinde bulunmadı.
2. **Saat kaydı:** dört hafta (`SAAT_KAYDI.md`), sonra planın yeniden ölçeklenmesi.
3. **Danışmanla:** kapsam, teslim tarihi, deneyin iki kapısının tarihleri, makalenin adayı ve gönderileceği yer
   (`QUESTIONS.md`, A6 ve A7).
4. **Diğer kararlar ve kontrol listesi:** aşağıda "Adayın kararını bekleyenler" ve `QUESTIONS.md`, Bölüm 3 ve 4.
5. **Sonuç değiştirmeyen iki küçük madde:**
   - Sınır taramasındaki kısa okumalar tespit raporunda ve `RESULTS.md`'de var (sızıntı sınırı ya da maske
     altındaki 54 tasarımın 15'i ikisinden birinde kısa okunuyor); makale ve notlar yalnızca cepheleri sayıyor.
   - D3 − D2 farkının ortak simgelerle blok saçılması ikinci bir okumada ölçüldü (S bandında 0,04 dB, Ku bandında
     0,06 dB; 40 blok, ana durumların en düşük hedefi). Ölçüm yinelenmedi ve metinlerde kullanılmıyor (DEC-46).

Bir metin değişecekse düzeltme üretilen dosyada değil betikte yapılır (`scripts/c3_report.py`,
`scripts/c3_detection.py`, `scripts/c3_notes.py`, `scripts/c3_paper.py`). `paper.md` değişirse `paper.pdf` yeniden
derlenir (aşağıdaki sıra); bir sayı değişirse slayt da düzeltilir.

Kapananlar: DEC-44'ün "Open" maddesi (okumanın ikinci kontrolü; DEC-47), metin bulguları (DEC-46, DEC-47), yeniden
üretilen metinlerin son tutarlılık okuması (DEC-50), simge alfabesi kontrolü (DEC-48, DEC-49, DEC-53), kasıtlı hata denemesi
(`scripts/c3_mutation_trial.py`; 24 Aralık'ta bugünkü kodla bütün liste, 154 hatanın 154'ü yakalandı; DEC-49,
`VALIDATION.md`, Bölüm 5). `src/satisac` ya da testleri değişirse deneme yinelenir; birkaç saat sürer.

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
uv run python scripts/c3_alphabet_check.py --render   # results/c3/alphabet/ALPHABET.md, alphabet.json içinden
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

Her birinin ayrıntısı `QUESTIONS.md` içinde. Simge alfabesi, C1, kapsam ve yayının zamanı DEC-51 ile yanıtlandı.

- Dalın `main`'e birleştirilmesi: DEC-56'ya kadar olan bölümü aday 25 Aralık'ta birleştirdi. Sonraki işler için her
  seferinde ayrıca sorulur (A7).
- Eski sayı taşıyan anlatım malzemesinin güncellenip güncellenmeyeceği: `docs/c3/seminar/` (slayt ve video),
  `docs/anlatim/` ve `docs/c3/ARASTIRMA_SORULARI_MATEMATIK.html`. Üçü de 24 Aralık'taki yeniden koşudan önceki 30 MHz
  senaryosunun sayılarını veriyor; örneğin "D3, D2'nin üstünde değil" ve "izinli güç farkı 2,37 dB". Bugünkü değerler
  `RESULTS.md` içinde: D3 − D2 ana durumda +1,06 / +0,22 / +0,20 dB, izinli güç oranı 1,84 dB. O zamana kadar bu
  dosyalar kimseye gösterilmemeli.
- Yeni sonuçların birleşik tez kararına etkisi (A2).
- Laboratuvar donanımı ve deney planının 13. bölümü (A4); tam metin okunacak çalışmalar (A5).
- Danışmanla: daraltılmış kapsamın kesinleşmesi, teslim tarihi, deneyin iki kapısının tarihleri (A7).
- Danışmanla: makalenin adayı ve gönderileceği yer, kapının sonucu belli (DEC-56; A6).
- 16QAM duyarlılığının makalede ne kadar yer alacağı (A8).
- Tespit raporundaki 0,5 dB ayırma kuralının D4'ün tohum yayılımı karşısında yeterli olup olmadığı (A9).
- Tespit bağlantısındaki 5 dB kaybın türü (A3).
- Kurumun kullanılan araçlar için bir beyan isteyip istemediği (A11).
- Enstitüye sorulacak 11 soru (ertelendi, 26 Aralık 2026; `QUESTIONS.md`, "Enstitü").
