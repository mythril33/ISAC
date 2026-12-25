# C3 okuma rehberi: çalışma sıfırdan, sırayla

Bu rehber C3 çalışmasını hiç bilmeyen birine anlatır ve diğer dosyaların hangi sırayla, ne için okunacağını
söyler. Sayıların kendisi burada tekrarlanmaz; `results/c3/RESULTS.md` (üretilen tablolar),
`results/c3/RESULTS_NOTES.md` (yorum) ve `results/c3/detection/DETECTION.md` (tespit) dosyalarındadır.

**Durum (25 Aralık 2026).** Deneyler bugünkü senaryoyla baştan koşturuldu ve 24 Aralık 2026'da bitti: iki bantta
14 cephe. Sonuç raporu, tespit raporu, yorum ve makale taslağının metni (`paper.md`) bu verilerden yeniden üretildi.
Kararlar DEC-56'ya kadar geliyor. Bu sonuçlar ve raporlar bağımsız olarak kontrol edildi (DEC-45): saklanan
kayıtlarda hata bulunmadı, cephelerin düşük hız ucundaki okuma değişti (DEC-44). Bulgular raporlara, model
belgelerine, ölçüm planına ve makalenin elle yazılan bölümlerine (DEC-46), ardından üretilen makale metnine ve yoruma
(DEC-47) işlendi. Yeniden üretilen metinlerin son tutarlılık okuması da bitti (DEC-50). Slaytlar 25 Aralık'ta DEC-53 ve
DEC-56'ya göre yenilendi. `paper/paper.pdf` 25 Aralık'ta DEC-56'nın metinleriyle yeniden derlendi. 25 Aralık'ta dört soru yanıtlandı (DEC-51):

- Kullanıcı simgeleri: bütün sonuçlar Gauss dağılımlı simgelerledir. QPSK ile yapılan kontrol, tespitte D3 ile D4'ün
  sırasının buna bağlı olduğunu gösterdi (DEC-48; Bölüm 4'ün sonu). Karar: Gauss ana durum olarak kalıyor, QPSK iki ana
  durumun bütün hedeflerine ekleniyor. O koşu bitti (DEC-53; `QUESTIONS.md`, A12).
- Kapsam daraltıldı ve dört hafta saat tutulacak (`SAAT_KAYDI.md`). C1'e ilk yükselteç süpürmesine kadar ara verildi.
- Yalnızca benzetime dayanan bir makale teslimden önce denenecek. Bunun için konan kapı hesaplandı (DEC-56): G1
  tuttu, G2 ve G3 tutmadı. Makalenin konusu ve gönderileceği yer danışmanla seçilecek (`TAKVIM_VE_YAYIN.md`, B.4;
  `../danisman/MAKALE_SECIM_NOTU.md`).

Bütün açık sorular ve neye bakılacağı: `QUESTIONS.md` Bölüm 2.

Buradaki hiçbir şeyi aday ya da danışman henüz kontrol etmedi. Her özgünlük ifadesi geçicidir (DEC-25);
iddiaların tek tek değerlendirmesi `OZGUNLUK.md` dosyasında.

## 1. Sorun

Alçak yörüngedeki bir uydu, yerdeki kullanıcılara çok elemanlı bir antenle (dizi) hizmet veriyor. Aynı
sinyalle bir yönü "aydınlatmak" da istiyoruz: o yöndeki bir hedeften dönen yankıyı yerdeki bir alıcı
algılama için kullanabilir. Buna haberleşme ve algılamanın birleşimi (ISAC) deniyor.

Yayımlanmış uydu ISAC tasarımlarının çoğu vericiyi ideal sayıyor: tek bir toplam güç bütçesi ve kusursuz
yükselteçler. Gerçek bir dizide durum farklı:

1. **Her elemanın kendi yükselteci var.** Güç sınırı toplamda değil, eleman başınadır.
2. **Yükselteç doyar.** Verimli çalışması için doyuma yakın sürülmesi gerekir; orada sinyali bozar.
3. **Bozulma komşu kanala taşar.** Yükseltecin ne kadar sert sürülebileceğini bant dışı yayın sınırları belirler.
4. **Bozulma kullanıcının sinyalini de kirletir.** Standart, gönderilen sinyalin kalitesine ayrı bir sınır koyar.

Soru: bu kısıtlar varken, kullanıcı hızı ile algılama yönüne gönderilen güç arasındaki ödünleşim nasıl
değişir ve hangi verici tasarımı kullanılmalıdır?

İki durum inceleniyor (DEC-32, DEC-35, DEC-36):

| | Ana durum | İkinci durum |
|---|---|---|
| Bant ve taşıyıcı | S bandı, 2 GHz | Ku bandı, 11 GHz |
| Kanal genişliği | 20 MHz | 100 MHz |
| Kullanıcı terminali | Elde taşınır | 60 cm çanak |
| Sızıntı oranı en az | 24 dB | 16 dB |
| Yayın maskesi | var | var |
| Hata vektörü büyüklüğü en çok | %17,5 | %17,5 |

## 2. Temel kavramlar

- **Dizi ve hüzme.** Elemanların sinyalleri uygun fazlarla beslenince güç bir yöne toplanır. `N` elemanlı
  dizide hepsi doyumdayken tek hüzmenin gücü `N² P_sat` ile orantılıdır; bütün sonuçlar buna göre dB olarak
  verilir (0 dB = bütün elemanlar doyumda, tek hüzme).
- **Aydınlatma (`G_s`).** Algılama yönüne giden güç. Tasarımlar bunu en büyük yapar; cephelerin düşey ekseni budur.
- **Tespit.** Tasarımların saklanan sinyalleriyle ayrıca hesaplanır: hedefin yakınındaki bir yer alıcısı uydudan
  gelen doğrudan sinyali bastırır ve yankıyı elindeki referansla ilişkilendirir. Referans gönderilen sinyali
  ne kadar iyi açıklıyorsa yankıdan o kadar çok yararlanılır. Tanım `DETECTION_MODEL.md`, sonuçlar
  `results/c3/detection/DETECTION.md` dosyasında. Konum kestirimi modellenmedi.
- **SINDR.** Kullanıcıdaki sinyalin, girişim + bozulma + gürültüye oranı. Hız `log2(1 + SINDR)`.
- **Doyum ve geri çekme (back-off).** Yükselteci doyumun altında sürmek bozulmayı azaltır ama çıkış gücünü
  ve verimi düşürür. "Çıkış geri çekmesi 3 dB" = çıkış gücü doyum gücünün yarısı.
- **Sızıntı oranı (ACLR).** Kanal içindeki gücün komşu kanala taşan güce oranı. 3GPP, LEO uydular için S bandında
  3–20 MHz kanallarda en az 24 dB, Ku bandında 10–100 MHz kanallarda en az 16 dB ister (TS 38.108).
- **Yayın maskesi.** Kanal dışındaki yayının frekansa göre aşmaması gereken eğri (TS 38.108). Sızıntı oranıyla
  birlikte yükseltecin ne kadar sürülebileceğini belirler.
- **Hata vektörü büyüklüğü (EVM).** Kullanıcının aldığı sinyale vericinin eklediği hatanın, istenen sinyale göre
  büyüklüğü. En çok %17,5 (QPSK sınırı). Bu kural tasarımları doğrudan sınırlar.
- **Simge alfabesi.** Kullanıcıya gönderilen simgelerin alabileceği değerler. QPSK'de dört değer var, hepsi aynı
  genlikte. Bu çalışmada simgeler Gauss dağılımlıdır: genlikleri de rastgeledir. Yukarıdaki %17,5 ise QPSK'nin sınırı.
- **Zarf.** Sinyalin anlık genliği. Doğrusal ön kodlamanın ürettiği sinyalin zarfı çok oynar (Gauss benzeri);
  sabit zarflı sinyalin genliği hep aynıdır, yalnızca fazı değişir. Zarfı az oynayan sinyal aynı sızıntı
  sınırında daha sert sürülebilir.
- **DC güç.** Yükseltecin güneş panelinden çektiği güç. Kullandığımız model (B sınıfı): çekilen akım çıkış
  zarfının ortalamasıyla orantılıdır.

## 3. Karşılaştırılan tasarımlar

| Ad | Ne | Ne işe yarıyor |
|---|---|---|
| D0 | İdeal yükselteç, toplam güç sınırı | Eleman başına sınırın bedelini görmek için referans |
| D1 | İdeal yükselteç, eleman başına `P_sat` | Her şey için üst sınır |
| D1c | D1, sızıntı oranı ve maskenin izin verdiği en büyük çıkış gücünde | Yayın sınırı altında üst sınır |
| D1g | D1, Gauss sinyalin izin verilen çıkış gücünde | Doğrusal ön kodlama için üst sınır |
| D2 | Bozulmayı bilmeyen tasarım, en iyi geri çekmeyle | Bugünkü pratik |
| D2c | D2 + kırpma ve süzme (tepe azaltma) | Bugünkü pratiğin iyileştirilmiş hâli |
| D3 | Yükselteç modeli optimizasyonun içinde | "Bozulmayı bilen" tasarım |
| D4 | Sabit zarflı bloklar | Doyuma yakın çalışan alternatif |

Üst sınırlar (D1, D1c, D1g) birer ispata dayanır (Önerme 1): çıkış gücü eleman başına `P` ile sınırlı olan
hiçbir şema, ideal yükselteçli ve aynı sınırlı tasarımı geçemez. Bu sayede "bozulmayı bilen bir tasarım en
çok ne kadar kazanabilir?" sorusu, hiçbir bozulma-farkında tasarım yazmadan yanıtlanabiliyor: ikisinin de
ulaştığı hızlarda D2 ile D1g arasındaki fark, kazancın tavanıdır. D1c ve D1g EVM kuralını bilmez; kuralın bağladığı
yerde bu fark kuralın bedelini de içerir, yani tavan gevşektir.

## 4. Sonuçları nasıl okumalı

Her tasarım için bir "cephe" çizilir: yatay eksen en kötü kullanıcının hızı, düşey eksen aydınlatma.
Cephesi daha yukarıda ve sağda olan tasarım daha iyidir. Sonuçlar iki düzeyde verilir:

- **Sembol hızında:** tasarımların yapıldığı model. Bütün bozulma bant içinde sayılır.
- **Darbe biçimlendirmeden sonra:** sinyal gerçek bir dalga biçimine çevrilir, yükselteçten geçirilir ve
  ölçülür. Asıl karşılaştırma budur, çünkü sızıntı oranı ve sabit zarfın bozulması ancak burada görünür.

Üç okuma kuralı:

- **Ayarlama (DEC-38).** D2, D3 ve D4, darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerleri koşulları
  tutana kadar ayarlanır.
- **Cephe "en az bu hız" sorusunu yanıtlar (DEC-41, DEC-42, DEC-44).** Yüksek bir hedef için yapılmış tasarım düşük
  hedefe de hizmet eder. D2, D2c, D3 ve D4 cepheleri bu yüzden her hedefte, o hedef ve daha yüksek hedefler için
  yapılmış uygun tasarımlar içinde en çok aydınlatanı alır ve sorulan en düşük hızdan başlar. D2c'nin cephesi
  kırpmasız D2 tasarımlarını da alabilir; sızıntı oranında ya da maskede kısa okunan bir D2 tasarımını almaz. Bu
  yüzden beş hedefte D2'nin biraz altında okunur (en çok 0,15 dB; DEC-46). Durum tabloları her tasarımı kendi
  hedefinde gösterir.
- **Tespit raporu "tam bu SINDR" sorusunu yanıtlar (DEC-43).** Orada aynı hedef için yapılmış tasarımlar
  karşılaştırılır. Bazı hedeflerde, en belirgin olarak en düşüklerinde, iki rapor D4 ve D2c için farklı tasarımlar
  gösterebilir; rapor bunu notla söyler.

**Tespit sonucunun koşulu (DEC-48, DEC-53).** Tespit raporunda, yalnızca kullanıcı verisini bilen ve referans anteni
olmayan bir yer alıcısı ana S durumunda D3 ile D4'ten daha iyi tespit ediyor. Bu, Gauss dağılımlı kullanıcı simgeleri
içindir. Önde sayılmak için en az 0,5 dB gerekir. QPSK için, denenen D3 seçeneklerinden SINDR hedefini ve EVM kuralını
tutanların en iyisi alındı:

- Ana S durumu, uyduya doğru 0 dBi: D3 karşılaştırılan 11 hedefin hiçbirinde önde değil. 3,21 ve 4,21 dB'de D4 yalnızca
  0,2–0,3 dB önde, yani ikisi ayırt edilemiyor.
- Ana S durumu, 10 dBi: D3 1,71 dB ve üstündeki altı hedefte önde, ama daha az. Alttaki beş hedefte önde değil.
- Ana Ku durumu: D3 Gauss simgelerle yalnızca en düşük hedefte önde, QPSK ile 10 hedefin hiçbirinde önde değil.

Neden: kullanıcı verisi, D4'ün dalga biçimini QPSK ile neredeyse bütünüyle açıklıyor (algılama yönünde 0,98–0,99; Gauss
simgelerle 0,82–0,89). Çok taşıyıcılı sinyalin zaman örnekleri Gauss dağılımına yakındır; QPSK değerleri ona taşınamaz.
Tablolar: `results/c3/alphabet/ALPHABET.md`.

Bulguların özeti ve yorumu `results/c3/RESULTS_NOTES.md` dosyasındadır. Önce onu, sonra `RESULTS.md`
içindeki şekilleri okuyun; tespit için `DETECTION.md` dosyasına geçin.

## 5. Okuma sırası

| Adım | Dosya | Ne için | Süre |
|---|---|---|---|
| 1 | Bu rehber | Genel resim | 15 dk |
| 2 | `results/c3/RESULTS_NOTES.md` | Ne bulundu, ne kadar güvenilir | 20 dk |
| 3 | `QUESTIONS.md` | K1–K10 soruları ve yanıtları, A1–A12 soruları (dördü yanıtlandı) ve kontrol listesi | 30 dk |
| 3a | `TAKVIM_VE_YAYIN.md` | Takvim tahmini, yalnızca benzetime dayanan makalenin adayları ve kapısı | 30 dk |
| 4 | `FORMULATION.md` | Tam tanım: model, tasarımlar, sınır, deneyler, sınırlılıklar | 1–2 saat |
| 5 | `results/c3/RESULTS.md` | Bütün tablolar ve şekiller, 16QAM duyarlılığı dahil | 1 saat |
| 5a | `DETECTION_MODEL.md`, `results/c3/detection/DETECTION.md` | Tespit modeli ve sonuçları | 1 saat |
| 5b | `results/c3/alphabet/ALPHABET.md`, "Answer" | Tespit sırası QPSK simgelerle nasıl değişiyor | 15 dk |
| 6 | `LITERATURE.md`, Bölüm 3 ve 5 | En yakın çalışmalar ve okuma listesi | 30 dk |
| 7 | `PARAMETERS.md` | Her sayının kaynağı ve durumu | 30 dk |
| 8 | `VALIDATION.md` | Neyin hangi testle doğrulandığı, neyin doğrulanmadığı | 20 dk |
| 9 | `paper/paper.md` | Makale taslağı (derlemesi `paper.pdf`, 25 Aralık) | 1 saat |

Slaytların şekilleri `results/c3/slides/` altında; destenin bağlantısı `docs/c3/README.md` içinde.
Kararların kendisi `docs/thesis-audit/DECISION_LOG.md` dosyasında (C3 için DEC-25 … DEC-53); kalan işler
`DEVAM_NOTU.md` dosyasında.

`REVIEW_RESPONSE.md` ve `review/` klasörü, çalışma tanımının 22 Aralık'taki üç incelemesini ve bulgulara verilen
yanıtları içerir (eski senaryo). Neyin nasıl kontrol edildiği sorulursa oraya, sonuçların kontrolü için DEC-45 …
DEC-50'ye, özet için `VALIDATION.md` Bölüm 3'e bakın. İddiaların özgünlüğü ve C3 için düşünülen yönler
`OZGUNLUK.md` içindedir (22 Aralık'ın sayılarıyla; başındaki nota bakın). Ölçümün planı `EXPERIMENT_PLAN.md`, parça
listesi `PARTS_LIST.md` dosyasındadır.

## 6. Kodu çalıştırmak

```bash
uv sync
```

```bash
uv run pytest
```

```bash
uv run python scripts/c3_experiments.py all --quick
```

```bash
uv run python scripts/c3_report.py --data results/c3/data/quick --out /tmp/c3_quick_report
```

İlk komut ortamı kurar, ikincisi bütün testleri (yaklaşık 20 dakika), üçüncüsü küçük bir deneme koşusunu
yapar, dördüncüsü onun raporunu üretir. Tam koşu yaklaşık 17 CPU saati sürer ve
`scripts/c3_rerun.sh` ile yapılır; betik durdurulup yeniden başlatılabilir (son koşu dört dilimde bitti).
Dikkat: betik sonuçları depoya işler ve uzak depoya gönderir; göndermemesi için `PUSH=0` ile başlatın.

Saklanan sonuçlardan raporları yeniden üretmek için deneyleri baştan koşturmak gerekmez; yalnızca depoda tutulmayan
ışıma haritaları önce hesaplanır (`scripts/c3_experiments.py pattern`, yaklaşık 10 dakika). Sırası: `scripts/c3_report.py`,
`scripts/c3_detection.py`, `scripts/c3_notes.py`, `scripts/c3_paper.py`, `docs/c3/paper/build.sh`,
`scripts/c3_slide_figures.py`. Ayrıntılar ve süreler `README.md` içinde.

Kodu okumaya `src/satisac/study.py` içindeki `point` işlevinden başlayın: bir çalışma noktasında bütün
tasarımları sırayla çağırır. Yükselteç istatistikleri `pa.py`, tasarımlar `designs/`, dalga biçimi düzeyindeki
ölçüm `waveform.py`, saklanan sonuçların okunması (cepheler, yayın okumaları, tespit) `post/` içindedir.

## 7. Bu çalışmanın yapmadıkları

- Algılama alıcısı tasarımın içinde değil: tasarımlar yalnızca aydınlatmayı en büyük yapar, tespit sonradan
  hesaplanır. Mesafe, hız ya da konum kestirimi yok; tespit modelinin sınırları `DETECTION_MODEL.md` içinde.
- Ölçüm yok, yalnızca planı var (`EXPERIMENT_PLAN.md`): grubun SDR donanımı (USRP B210, ADALM-Pluto) bu çalışmada
  kullanılmadı.
- Yükselteç parametreleri bir uydu yükseltecinden alınmadı; DC güç yasası ders kitabı modelidir. Doyma gücü bir
  varsayımdan (5 dB referans geri çekilme) gelir; 3 ve 7 dB ile duyarlılığı hesaplandı.
- Ku bandındaki 8 × 8 dizi, 3GPP çalışmasındaki daha yüksek kazançlı uydunun yerine geçer; o uydunun kendisi değildir.
- EVM kuralı bir modeldir, standardın CP-OFDM üzerindeki ölçümü değildir.
- Dalga biçimi tek taşıyıcılıdır; 3GPP aşağı bağlantısı CP-OFDM kullanır.
- En yakın çalışmaların hiçbirini aday henüz tam metin okumadı.

Tam liste `FORMULATION.md` Bölüm 8 ve `VALIDATION.md` Bölüm 4'te.
