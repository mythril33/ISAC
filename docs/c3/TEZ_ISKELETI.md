# Yüksek lisans tezi: iskelet ve kaynak listesi

**Ne için.** Bu dosya danışmanla konuşmak içindir. Tezin bölümlerini, her bölümün neye dayandığını ve neyin eksik
olduğunu gösterir. Kapsam, 25 Aralık 2026'da seçilen daraltılmış kapsamdır (karar kaydı DEC-51). Kapsam danışmanla
kesinleşir. Buradaki başlıklar, bölümler ve sayfa sayıları öneridir.

**Bugünkü durum.**

- Benzetim sonuçları depoda duruyor. Aday ve danışman bunları henüz kontrol etmedi. Bu yüzden bütün sayılar geçicidir.
- Hiçbir ölçüm yapılmadı. Hiçbir parça sipariş edilmedi. Hiçbir yükselteç veri sayfası açılmadı.
- **Aday, 6. bölümdeki kaynakların hiçbirini henüz okumadı.** Bir kaynak teze ancak aday onu okuduktan sonra girer.
- Tez metni yazılmaya başlanmadı.

**Dosya yolları.** `docs/` ve `results/` ile başlayan yollar deponun köküne göredir. Yalın dosya adları
`docs/c3/` klasöründedir.

## 0. Kısaltmalar ve adlar

| Kısaltma ya da ad | Anlamı |
|---|---|
| ISAC | Haberleşme ve algılamanın tek vericide birleşmesi (İng. integrated sensing and communication) |
| LEO | Alçak Dünya yörüngesi (İng. low Earth orbit) |
| 3GPP | Hücresel haberleşme standartlarını yazan kuruluş; TS teknik şartname, TR teknik rapordur |
| S bandı, Ku bandı | Bu çalışmada taşıyıcı frekansı sırasıyla 2 GHz ve 11 GHz olan iki durum |
| Sızıntı oranı | Kanal içindeki gücün komşu kanala sızan güce oranı (İng. ACLR). Büyük olması iyidir |
| Yayın maskesi | Kanal dışında her frekansta izin verilen en yüksek güç |
| EVM | Hata vektörü büyüklüğü: alınan simgenin olması gereken yerden sapması |
| SDR | Yararlı sinyal gücünün bozulma gücüne oranı |
| SINDR | Kullanıcıdaki yararlı gücün girişim, bozulma ve gürültü toplamına oranı |
| Hedef | Tasarımın her kullanıcıya vermesi istenen en düşük SINDR; dB ile yazılır |
| Ortak hız aralığı | Karşılaştırılan iki tasarımın ikisinin de ulaştığı kullanıcı hızları |
| Tespit oranı | Yerdeki alıcının yankıyı bildiği sinyalle ilişkilendirdikten sonraki sinyal-gürültü oranı |
| Referans anteni | Yerdeki alıcıda uyduya bakan ek anten; gönderilen sinyalin bir kopyasını kaydeder |
| Ön kodlama | Kullanıcı simgelerini elemanlara dağıtan ağırlıklar; bunu yapan kısma ön kodlayıcı denir |
| Aydınlatma | Dizinin algılama yönüne gönderdiği güç. Çalışmanın algılama ölçütü budur |
| DC güç | Yükselteçlerin güç kaynağından çektiği doğru akım gücü |
| DC yükü | Elemanların ortalama çıkış genliğinin doyum genliğine oranı |
| Gauss, QPSK, 16QAM | Kullanıcı simgesinin türü: Gauss dağılımlı, dört noktalı, on altı noktalı |
| OFDM | Veriyi çok sayıda alt taşıyıcıya bölen dalga biçimi; 3GPP aşağı bağlantısı bunu kullanır |
| dB, dBi | Oranların logaritmik birimi; dBi, anten kazancının her yöne eşit yayan antene göre değeridir |
| Darbe biçimlendirme | Simgeleri bant sınırlı gerçek dalga biçimine çeviren süzme |
| Simge hızında | Sonucun, simge başına tek örnekli tasarım modelindeki değeri |
| Darbe biçimlendirmeden sonra | Aynı sonucun, süzülüp yükselteçten geçirilmiş dalga biçiminde ölçülen değeri; asıl karşılaştırma budur |
| Geri çekme | Yükselteci doyumun altında çalıştırmak; doyum gücü ile ortalama çıkış gücü arasındaki fark, dB |
| Kırpma ve süzme | Sinyalin tepelerini kesmek, sonra kesmenin yaydığı bant dışı gücü süzmek |
| Ön bozma | Yükseltecin bozmasını önceden ters yönde ekleyerek azaltmak; bu tezde yapılmaz |
| Tohum | Rastgele sayı üretecinin başlangıç değeri; başka tohum, başka simgeler demektir |
| Kuru prova | Ölçüm zincirinin benzetilmiş kayıtlarla denenmesi; ölçüm değildir |
| Rapp modeli | Bellek içermeyen bir yükselteç doyma modeli; s, doymanın keskinliğidir |
| D0, D1 | Yalnızca toplam güç sınırı ve eleman başına güç sınırı olan ideal tasarımlar |
| D1c, D1g | Üst sınırlar; D1g yalnızca Gauss sinyalli doğrusal tasarımlar için geçerlidir |
| D2, D2c | Yükselteci bilmeyen, gücü en iyi biçimde geri çekilmiş tasarım; D2c buna kırpma ve süzme ekler |
| D3 | Yükselteç modelini hesaba katan doğrusal tasarım |
| D4 | Sabit zarflı tasarım: her eleman hep aynı genlikte yayar |
| E1, E2, E3 | Ölçümün üç sorusu (`EXPERIMENT_PLAN.md`, Bölüm 2) |
| G1, G2, G3 | Yalnızca benzetime dayanan makalenin üç kapısı (`TAKVIM_VE_YAYIN.md`, B.4) |
| DEC-n | `docs/thesis-audit/DECISION_LOG.md` içindeki karar kaydı |
| K3, K5, A11 | `QUESTIONS.md` içindeki soruların numaraları |
| S2 | Ölçüm ve yankı bölümünün dayandığı yön (`OZGUNLUK.md`, Bölüm 4) |
| T0 | Süre tahmininin başlangıcı: 9 Aralık 2026 |
| DOI, arXiv | Makalenin kalıcı numarası; ön baskı arşivi |
| Crossref, OpenAlex | Makale künyelerinin açık veri tabanları |

## 1. Başlık ve soru

**Çalışma başlığı.** Eleman Başına Doyan Yükselteçli LEO Uydu Dizilerinde Haberleşme ve Algılama: Yayın Sınırları
Altında Dalga Biçimlerinin Karşılaştırılması ve Tek Yükselteçle Kablolu Ölçüm

**Seçenek 1 (ölçüm öne çıkarsa).** Eşit Sızıntı Oranında Gauss Benzeri, Kırpılmış ve Sabit Zarflı Sinyallerin İzinli
Çıkış Gücü: Benzetim ve Kablolu Ölçüm

**Seçenek 2 (yalnızca benzetim kalırsa).** LEO Uydu Dizilerinde Haberleşme ve Algılama Ödünleşimi: Yükselteç Doyması
ve Yayın Sınırlarıyla Sayısal Bir İnceleme

**Soru.** Uydudaki dizinin her elemanında ayrı bir yükselteç var. Yükselteç doymaya yakın verimlidir, ama orada
bozulma üretir. Yayın kuralları bu bozulmayı sınırlar; dolayısıyla çıkış gücünü de sınırlar. Tez şunu soruyor: Aynı
yükselteçler ve aynı yayın kuralları altında, geri çekilmiş, kırpılmış, yükselteci hesaba katan ve sabit zarflı
sinyaller, kullanıcılara aynı hızı verirken algılama yönüne ne kadar güç gönderebilir? Sinyal ailelerinin eşit sızıntı
oranındaki izinli çıkış gücü, gerçek bir yükselteçte modelin önceden söylediği değerle uyuşuyor mu?

## 2. Bölümler

Sayfa sayıları yargıya dayalı tahmindir; enstitünün sınırları bilinmiyor (Bölüm 7).

| No | Bölüm | Sayfa | Bugün eldeki malzeme |
|---|---|---|---|
| 1 | Giriş | 6 | Var; Türkçe metin yok |
| 2 | Kuramsal temel ve önceki çalışmalar | 14 | Okuma kayıtları var; aday okumadı |
| 3 | Sistem modeli | 11 | Var |
| 4 | Tasarımlar ve üst sınırlar | 9 | Var |
| 5 | Benzetim sonuçları | 16 | Var |
| 6 | Ölçüm düzeneği ve yöntem | 9 | Plan ve kuru prova var; düzenek yok |
| 7 | Ölçüm sonuçları | 9 | Yok |
| 8 | Yankı bölümü | 5 | Plan, önerilen kabul kuralı, kod ve kuru prova var (E6); onay ve kayıt yok |
| 9 | Tartışma ve sınırlılıklar | 5 | Benzetim yarısı var |
| 10 | Sonuç | 2 | Yok |
| | **Toplam** | **86** | |
| | Ekler | 12 | Kanıt, parametreler ve ek şekiller var |

Bütün bölümler için ortak iş: metni aday yazar. Depodaki belgeler malzemedir, tez metni değildir.

### Bölüm 1. Giriş (6 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 1.1 Konu ve neden (2) | Uydu sinyali algılamada da kullanılabilir. İdeal yükselteç varsayımı sorunun hangi yanını gizler? | `FORMULATION.md` Bölüm 1; `OKUMA_REHBERI.md` Bölüm 1–2; `docs/c3/paper/sections_intro.md` | Türkçe metin | Aday kaynak 23–26'yı okur |
| 1.2 Soru ve alt sorular (1) | Bölüm 1'deki soru; benzetim ve ölçüm soruları ayrı ayrı | `FORMULATION.md` Bölüm 2; `EXPERIMENT_PLAN.md` Bölüm 1–2 | Danışmanın onayı | Aday ve danışman |
| 1.3 Kapsam (1) | Neyin yapıldığı ve neyin yapılmadığı | `EXPERIMENT_PLAN.md` Bölüm 1; `FORMULATION.md` Bölüm 8 | Kesin kapsam (DEC-51) | Danışman onaylar |
| 1.4 Katkılar (1) | Tezin içeriği; yenilik sözü verilmez | `OZGUNLUK.md` Bölüm 3; bu dosyanın 3. bölümü | Beş çalışmanın okunması | Aday kaynak 1–5'i okur |
| 1.5 Tezin düzeni (1) | Bölümlerin sırası | Bu dosya | – | Aday en son yazar |

### Bölüm 2. Kuramsal temel ve önceki çalışmalar (14 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 2.1 Dizi, ön kodlama ve ISAC ödünleşimi (3) | Hız ile aydınlatma arasındaki ödünleşim nasıl tanımlanır? | `OKUMA_REHBERI.md` Bölüm 2; `FORMULATION.md` 3.1, 3.4, 3.5 | Kuram metni | Aday kaynak 23 ve 24'ü okur |
| 2.2 Doyan yükselteç ve bozulma (3) | Rapp modeli; çıkışı yararlı sinyal ve ilişkisiz bozulma diye ayırmak | `FORMULATION.md` 3.2, 3.3; `docs/c3/literature/L3_pa_nonlinearity_bussgang_arrays.md` | Elle türetim | Aday kaynak 7 ve 28'i okur, türetimi kendisi yapar |
| 2.3 Yayın kuralları (2) | Sızıntı oranı, maske ve EVM ne ister, neyi sınırlar? | `PARAMETERS.md` Bölüm 1, 4; `docs/c3/literature/L5_parameters_and_standards.md` | Tabloların aday tarafından açılması | Aday kaynak 6'yı okur |
| 2.4 Tepe gücü düşük sinyaller (2) | Kırpma ve sabit zarf neden daha çok güce izin verir, ne kaybettirir? | `docs/c3/literature/L2_isac_papc_constant_modulus.md`; `docs/c3/paper/sections_related.md` | – | Aday kaynak 8, 14, 15, 18, 19 ve 20'yi okur |
| 2.5 En yakın çalışmalar (4) | Karşılaştırma tablosu: yükselteç var mı, neyi eşit tutuyor, ölçüm var mı? | `LITERATURE.md` Bölüm 3, 5; `OZGUNLUK.md` Bölüm 3; `docs/c3/literature/records/` | Tablo, adayın okuma notlarından yeniden kurulmalı | Aday kaynak 1–5, 11–13, 15–17, 21, 22 ve 26'yı okur |

### Bölüm 3. Sistem modeli (11 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 3.1 Dizi, kullanıcılar, algılama yönü (2) | Geometri ve kanal | `FORMULATION.md` 3.1; `docs/c3/paper/sections_model.md` 2.1 | Geometri şekli | Aday şekli çizer |
| 3.2 Yükselteç, sürüş sınırı, DC güç (3) | Eleman başına doyum; sızıntı ve maskeden çıkan sürüş sınırı; DC güç yasası | `FORMULATION.md` 3.2; `docs/c3/paper/sections_model.md` 2.2; `PARAMETERS.md` 1.3 | DC yasası varsayımdır, öyle yazılır. s = 2 de varsayımdır; kaynağı yok | Aday bir noktayı elle hesaplar |
| 3.3 Ölçütler (2) | SINDR, hız ve aydınlatma | `FORMULATION.md` 3.3–3.5 | – | Aday bağıntıları türetir |
| 3.4 Darbe biçimlendirme sonrası (2) | Tasarım simge hızında yapılır, sonuç dalga biçiminde ölçülür | `FORMULATION.md` 3.6 | – | Aday `VALIDATION.md` Bölüm 1'i inceler |
| 3.5 İki durum ve parametreler (2) | S bandı: 20 MHz, en az 24 dB. Ku bandı: 100 MHz, en az 16 dB | `PARAMETERS.md` Bölüm 1–3; `docs/c3/paper/sections_model.md` 2.7 | Kontrol listesi doldurulmadı (`PARAMETERS.md` Bölüm 5) | Aday S bandını kaynak 6 ve 25, Ku bandını kaynak 6 ve 27 ile karşılaştırır. Yol geometrisini elle hesaplar; alıntı gerekirse TR 38.811 (yedek) |

### Bölüm 4. Tasarımlar ve üst sınırlar (9 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 4.1 D0, D1, D2 ve D2c (3) | İdeal tasarımlardan geri çekilmiş ve kırpılmış tasarıma | `FORMULATION.md` Bölüm 4; `docs/c3/paper/sections_designs.md` | – (D2'nin gücü sınandı: denenen ek serbestlikler onu en çok 0,09 dB iyileştirdi; bu bir üst sınır değildir, `results/c3/gate/G1.md`) | Aday sonucu inceler |
| 4.2 D3 ve D4 (3) | Yükselteci hesaba katan ve sabit zarflı tasarımlar; aramanın sınırları | `FORMULATION.md` Bölüm 4, 8 | – (iki tasarımda aynı EVM tanımıyla karşılaştırma: `results/c3/gate/G2.md`) | Aday kaynak 17, 18 ve 19'u okur |
| 4.3 Üst sınırlar (2) | D1c ve D1g neyi sınırlar, neyi sınırlamaz? | `FORMULATION.md` Bölüm 4; `docs/c3/paper/sections_designs.md` | Kanıtın adayca izlenmesi | Aday kanıtı adım adım kontrol eder |
| 4.4 Doğrulama (1) | Hangi iddiayı hangi test sınıyor? | `VALIDATION.md` Bölüm 1–5 | Adayın kendi koşusu | Aday testleri bir kez çalıştırır |

### Bölüm 5. Benzetim sonuçları (16 sayfa)

Her tablo ve cümle simge türünü yazar. Aksi yazılmadıkça simgeler Gauss dağılımlıdır.

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 5.1 İzinli çıkış gücü (2) | Aynı yayın kuralı iki sinyal ailesine farklı güç bırakır | `results/c3/RESULTS.md`, "Output power that the emission rules permit"; `results/c3/RESULTS_NOTES.md` B1 | – | Aday bir değeri yeniden hesaplar |
| 5.2 Yükselteci hesaba katmanın kazancı (3) | D3 ile D2'nin farkı, iki bantta | `results/c3/RESULTS.md`; `results/c3/fig_fronts_shaped.png`; `results/c3/fig_ku.png`; `results/c3/gate/G1.md` | – | Aday sonucu inceler |
| 5.3 Sabit zarf, geri çekme ve kırpma (3) | D4, D3 ve D2c'nin farkları, iki bantta | `results/c3/RESULTS_NOTES.md` B3, B4, B7; `results/c3/fig_variants.png`; `results/c3/gate/G2.md` | – | Aday sonucu inceler |
| 5.4 Eşit DC güç (2) | Sıralama değişir; iki tanım yan yana verilir | `results/c3/fig_dc.png`; `results/c3/fig_ku_dc.png`; `results/c3/RESULTS_NOTES.md` B5 | – | Aday iki tanımın farkını kendi cümlesiyle yazar |
| 5.5 Duyarlılık (2) | Sızıntı sınırı, doyum gücü, 16QAM sınırı ve QPSK | `results/c3/fig_limits_shaped.png`; `results/c3/fig_evm16qam.png`; `results/c3/RESULTS_NOTES.md` B6, B8, B9; `results/c3/alphabet/ALPHABET.md` | – | Aday sonucu inceler |
| 5.6 Yerdeki alıcıda tespit (3) | Aydınlatma farkı tespite aynen geçmez; sonuç simgeye, kullanıcı sayısına, alıcının uyduya doğru kazancına ve referans antenine bağlıdır | `DETECTION_MODEL.md`; `results/c3/detection/DETECTION.md`; `results/c3/alphabet/ALPHABET.md` | OFDM hesaplanmadı | Aday kaynak 5 ve 10'u okur |
| 5.7 Özet tablo (1) | Hangi cümle hangi koşulda geçerli? | Bu dosyanın 3. bölümü | – | Aday yazar |

### Bölüm 6. Ölçüm düzeneği ve yöntem (9 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 6.1 Sorular ve kabul kuralları (2) | Kurallar ölçümden önce yazıldı ve sonra değişmez | `EXPERIMENT_PLAN.md` Bölüm 2 | Danışmanın onayı | Danışman ölçümden önce onaylar |
| 6.2 Düzenek ve güvenlik (3) | Radyo, zayıflatıcılar, tek küçük yükselteç; kablolu, yayın yok | `EXPERIMENT_PLAN.md` Bölüm 4, 5; `PARTS_LIST.md` | Yükselteç seçimi, veri sayfaları, fotoğraf | Aday veri sayfalarını okur, düzeneği kurar; danışman siparişi onaylar |
| 6.3 Sinyaller ve işlem zinciri (2) | Üç sinyal ailesi, hizalama, sızıntı oranının hesabı | `EXPERIMENT_PLAN.md` Bölüm 3; `src/satisac/bench.py` | – | Aday kodu benzetilmiş kayıtta çalıştırır |
| 6.4 Radyonun tabanı ve belirsizlik (2) | Radyo tek başına en az 34 dB vermeli | `EXPERIMENT_PLAN.md` Bölüm 7; `results/c3/bench_dryrun.md` A–G | Gerçek radyonun değeri | Aday ölçer |

### Bölüm 7. Ölçüm sonuçları (9 sayfa)

Bu bölümün bugün hiçbir sonucu yok. Beklenen değerler kuru provadandır (`results/c3/bench_dryrun.md`).

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 7.1 Yükseltecin eğrisi (2) | Genlik ve faz eğrisi; Rapp modeline uyuyor mu? | `EXPERIMENT_PLAN.md` Bölüm 6, Adım 3 | Ölçüm | Aday ölçer |
| 7.2 E1: izinli güç oranı (2) | Sabit zarflı sinyal 24 dB'de kaç dB fazla güç kullanıyor? | `EXPERIMENT_PLAN.md` Bölüm 2, E1 | Ölçüm | Aday ölçer |
| 7.3 E2: kırpma (2) | Kırpılmış sinyal aynı gücü veriyor mu, kalitesi ne oluyor? | `EXPERIMENT_PLAN.md` Bölüm 2, E2 | Ölçüm | Aday ölçer |
| 7.4 E3: tek ek örnekleme hızı (1) | Belleksiz model ikinci hızda da öngörebiliyor mu? | `EXPERIMENT_PLAN.md` Bölüm 2, E3 | Hangi hız olduğu; tek hızın kabul kuralıyla ilişkisi | Aday danışmanla ölçümden önce seçer, sonra ölçer |
| 7.5 Ölçülen eğriyle benzetim (2) | Tasarımların sırası bu eğriyle değişiyor mu? (DEC-32, K5) | `src/satisac/bench.py` (`table_chain`) | Ölçülen eğri, yeni hesap; süresi takvimde ayrı bir satır değil | Aday sonucu inceler |

### Bölüm 8. Yankı bölümü (5 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 8.1 Soru ve kurulum (2) | Yankı, kaydedilen yükselteç çıkışına sayısal olarak eklenir. Alıcı üç referanstan birini kullanır: ideal dalga biçimi, uydurulmuş yükselteç modeli, kaydedilen çıkış | `EXPERIMENT_PLAN.md` Bölüm 2, E6; `OZGUNLUK.md` Bölüm 4, S2; `DETECTION_MODEL.md` Bölüm 4, 5 | Kuralın onayı, ilk ölçümden önce. İşlevler ve kuru prova var (`EXPERIMENT_PLAN.md` Ek C, `results/c3/echo/ECHO_DRYRUN.md`) | Aday kaynak 1–5, 9 ve 10'u okur; danışman kuralı onaylar |
| 8.2 Öngörü ve sonuç (2) | Tespit oranı üç sayıdan öngörülebiliyor mu: bant içi çıkış gücü, bant içi bozulma, alıcı gürültüsü? | Yok | Kayıtlar | Aday Bölüm 7'nin kayıtlarını kullanır |
| 8.3 Sınırlar (1) | Gerçek hedef, dizi, anten ve kullanıcı yok | `OZGUNLUK.md` Bölüm 4 | – | Aday yazar |

### Bölüm 9 ve 10. Tartışma, sınırlılıklar ve sonuç (7 sayfa)

| Kesim | Ne söyler | Dayanak | Eksik | Kim ne yapar |
|---|---|---|---|---|
| 9.1 Benzetim ve ölçüm birlikte (2) | Tek yükselteçte ölçülen, diziye ne kadar taşınır? | `EXPERIMENT_PLAN.md` Bölüm 1 | Ölçüm | Aday yazar |
| 9.2 Önceki çalışmalarla karşılaştırma (1) | Hangi sonuç zaten biliniyordu? | `OZGUNLUK.md` Bölüm 3; `LITERATURE.md` | Okuma | Aday okuma notlarını kullanır |
| 9.3 Sınırlılıklar (2) | Model, arama, simge ve düzenek sınırları | `FORMULATION.md` Bölüm 8; `docs/c3/paper/sections_limits.md`; `DETECTION_MODEL.md` Bölüm 11 | – | Aday seçer ve yazar |
| 10 Sonuç (2) | Soruya yanıt ve sonraki iş | Bütün bölümler | – | Aday en son yazar |

### Ekler (12 sayfa)

| Ek | Sayfa | Dayanak |
|---|---|---|
| A. Üst sınırın kanıtı | 3 | `docs/c3/paper/sections_designs.md`; `FORMULATION.md` Bölüm 4 |
| B. Parametre tablosu ve kaynakları | 3 | `PARAMETERS.md`; kaynak 6, 25, 27, 28; gerekirse yedeklerden TR 38.811 ve R1-167297 |
| C. Öbür S ve Ku durumlarının şekilleri | 4 | `results/c3/RESULTS.md`; s = 3 durumları konursa kaynağı R1-167297 (yedek) |
| D. Kodun, verinin ve ölçüm kayıtlarının yeri | 2 | `README.md`; `EXPERIMENT_PLAN.md` Bölüm 8 |

## 3. Tez ne diyebilir, ne diyemez

### 3.1 Bugün söylenebilecekler (hepsi geçici)

Bu cümleler benzetime aittir. Her biri "bu modelde", "saklanan durumlarda" ve "Gauss simgelerle" koşuluyla yazılır.
Farklar eşit kullanıcı hızında, yükselteçler verilmişken ve DC sınırı yokken okunur; başka bir koşul varsa yanında
yazılıdır. Üç değer sırasıyla ortak hız aralığının başı, ortası ve sonudur. **Tespit satırları başka okunur:** onlar
eşit hızda değil, aynı kullanıcı SINDR hedefi için yapılmış tasarımları karşılaştırır (DEC-43).

| Cümle | Sayı | Yer |
|---|---|---|
| Ana S durumunda aynı sızıntı ve maske kuralları sabit zarflı sinyale daha çok ortalama çıkış gücü bırakıyor | 1,84 dB; Ku'da 0,26 dB. Yalnızca sızıntı oranı ve maske uygulanır; EVM kuralı bu iki deneme sinyaline uygulanmaz (Ku'daki Gauss deneme sinyali %35 ile onu aşar) | `results/c3/summary.json`, `permitted_power`; `PARAMETERS.md` 1.3 |
| Ana S durumunda yükselteci hesaba katmak orta ve yüksek hızda az kazandırıyor | D3 − D2 simge hızında: +1,06 / +0,22 / +0,20 dB | `results/c3/RESULTS.md` |
| Ku'da aynı fark başta ve ortada daha büyük | +1,40 / +1,17 / +0,16 dB | `results/c3/RESULTS.md` |
| Ku'nun üç orta hedefinde bu fark, D2'nin denenen güçlendirilmiş çeşitlerine karşı ve beş kullanıcı yerleşiminde de kalıyor. "Denenen rakiplerin en iyisine göre" ve "DC sınırı yok" koşuluyla yazılır (G1, DEC-56) | Aynı SINDR hedefinde, simge hızında, Gauss; hedef 2,44 / 4,44 / 5,94 dB: ortanca +1,50 / +1,32 / +1,14 dB; 15 noktada +0,97 … +2,17 dB. D3 bunun için %23–46 daha çok DC gücü çekiyor | `results/c3/gate/G1.md` |
| Sabit zarflı tasarım, darbe biçimlendirmeden sonra D3'ten daha çok aydınlatıyor | D4 − D3: S'de +0,53 / +0,94 / +2,66 dB; Ku'da +0,40 / +0,73 / +2,02 dB. EVM iki tasarımda farklı tanımlı: D4'ünki kullanıcılar arası girişimi de sayar. Tanım eşitlenince de Ku'nun üç orta hedefinde ve beş yerleşimde D4 aynı SINDR hedefinde daha çok aydınlatıyor (Gauss, darbe biçimlendirmeden sonra: +0,75 … +2,18 dB; QPSK ile 0,00 … +1,44 dB; `results/c3/gate/G2.md`) | `results/c3/RESULTS.md` |
| Kırpma ve süzme S'de farkın bir bölümünü yüksek hızda kapatıyor | D4 − D2c: S'de +1,52 / +1,14 / +0,52 dB; Ku'da +1,70 / +1,79 / +2,12 dB. Yalnızca S'deki son değer kırpılmış bir sinyalle karşılaştırır; öbürlerinde D2c kırpmasızdır. Kırpma Ku'da hiçbir hızda kazandırmıyor | `results/c3/RESULTS.md`; `results/c3/RESULTS_NOTES.md` B4, B7 |
| Eşit DC güçte sıra değişiyor: ana S durumunda düşük ve orta hızda D4, D3'ün gerisinde. İki tanım yan yana verilir; hiçbiri ana tanım değildir (DEC-32, K3) | D4 − D3, darbe biçimlendirmeden sonra, düşük / orta hız. Yükselteçler aynı, DC yükü en çok 0,60: −1,77 / −2,26 dB. Yükselteçler dalga biçimine göre boyutlanırsa iki kestirim var: birim DC güç başına −0,65 / −0,19 dB, gürültüyle sınırlı bağlantıda −0,65 / −0,47 dB. −0,19 dB'nin işareti kesin değil. Yüksek hızda ikinci tanım için ne değer ne işaret yazılır | `results/c3/RESULTS.md`; `results/c3/RESULTS_NOTES.md` B5; DC yasası varsayımdır |
| Yerdeki alıcıda tespit sırası aydınlatma sırasından ayrılabiliyor. Sıra simgeye, kullanıcı sayısına, alıcının uyduya doğru kazancına ve referans antenine bağlı | Aşağıdaki dört satır. Sayılar tespit oranının farkıdır, aynı SINDR hedefinde. Alıcı yalnızca kullanıcı verisini bilir, referans anteni yoktur. 0,5 dB'den küçük fark ayırt edilmez | `DETECTION_MODEL.md` Bölüm 9, 10; `results/c3/alphabet/ALPHABET.md` |
| – S bandı, uyduya doğru 0 dBi, karşılaştırılan 11 hedef (−14,79 … 6,61 dB) | Gauss ile D3 hepsinde önde (1,4–4,0 dB); QPSK ile D3 hiçbirinde önde değil (D3 − D4: −1,3 … −0,2 dB). 3,21 ve 4,21 dB'de D4 yalnızca 0,2–0,3 dB önde, ikisi ayırt edilemiyor | DEC-53 |
| – S bandı, uyduya doğru 10 dBi, aynı 11 hedef | Gauss ile D3 hepsinde önde (6,2–8,9 dB). QPSK ile D3 1,71 dB ve üstündeki altı hedefte önde (1,5–3,3 dB); alttaki beş hedefte önde değil (−1,0 … +0,4 dB) | DEC-53 |
| – Ku bandı, 0 ve 10 dBi, karşılaştırılan 10 hedef (−9,56 … 10,24 dB) | Sıra neredeyse hiç dönmüyor: D3 yalnızca Gauss ile ve en düşük hedefte önde (0,6–1,0 dB); QPSK ile hiçbirinde önde değil (−0,7 … +0,5 dB) | DEC-53 |
| – İki kullanıcılı S durumu, 0 dBi (3,70 ve 8,00 dB hedefleri) | Gauss ile de D4 önde: 4,8 ve 7,0 dB; QPSK ile bakılmadı | `DETECTION_MODEL.md` Bölüm 9 |

Referans anteni eklenince sıra yeniden değişebilir. Bunun için yeterli tek bir kazanç değeri yazılmaz; rapor onu her
hedef için ayrı verir (`results/c3/detection/DETECTION.md`).

**Tohum etkisi** de yazılır (DEC-45, DEC-49, DEC-53). Aksi yazılmadıkça değerler darbe biçimlendirmeden sonraki
aydınlatma içindir. Yalnızca iki ana durumda ve birkaç tohumla bakıldı:

- **D4, düşük hedefler:** değer tohumdan tohuma 0,22–0,39 dB oynuyor.
- **D4, S bandında −2,79 ve −0,29 dB:** 0,19 ve 0,17 dB.
- **D4, karşılaştırılan ve 0 dB'nin üstündeki hedefler:** cephenin aldığı tasarımda S'de 0,07–0,16 dB, Ku'da
  0,05–0,21 dB. Ku 4,44 dB'nin kendi tasarımlarında 0,37 dB.
- **D3:** tasarım tohumla neredeyse değişmiyor (simge hızında 0,02 dB). Ölçülen değeri bloktan bloğa 0,04–0,05 dB
  oynuyor (standart sapma).

D4'ü içeren bir fark, yakınındaki hedefte görülen yayılımdan küçükse ya da ona yakınsa işareti kesin sayılmaz. Bu
kural D4'ü içermeyen farklara (D3 − D2 gibi) ve izinli güç oranına uygulanmaz.

### 3.2 Söylenemeyecekler

| Yazılmayacak | Neden |
|---|---|
| Herhangi bir öncelik ya da yenilik sözü | Sekiz iddianın hiçbiri tek başına katkı taşımıyor; yedisi büyük ölçüde yapılmış, sınır küçük bir adım (`OZGUNLUK.md` Bölüm 3) |
| Ku'da, eşit DC güçte yükselteci hesaba katan tasarım kazandırır | Üç orta hedefte (2,437 / 4,437 / 5,937 dB) fark 0,01 / 0,00 / 0,00 dB; hiçbir Ku hedefinde 0,43 dB'yi geçmiyor. G3 tutmadı (DEC-51) |
| D3, D4'ten iyi tespit eder (koşulsuz) | Sıra simgeye, kullanıcı sayısına, alıcının uyduya doğru kazancına ve referans antenine bağlı (DEC-48, DEC-50). Cümle "Gauss simgelerle", "yalnızca kullanıcı verisini bilen alıcı" ve "referans anteni yok" koşullarını taşımalı; kazancı (0 ya da 10 dBi), QPSK sonucunu, iki kullanıcılı istisnayı ve Ku'da sıranın neredeyse dönmediğini de yazmalı |
| QPSK sonucu 3GPP aşağı bağlantısı için de geçerlidir | O bağlantı OFDM'dir; zaman örnekleri Gauss'a yakındır. OFDM için tespit hesaplanmadı (`DETECTION_MODEL.md` Bölüm 11) |
| Yayın sınırı altında kazanılacak bir şey kalmıyor | Kazanç görülüyor. Ana S durumunda D3, D2'ye 0,20–1,06 dB ekliyor; kırpma aralığın sonunda 2,28 dB ekliyor (`results/c3/RESULTS_NOTES.md` B2, B4). Üst sınıra kalan uzaklık da bütünüyle kazanılabilir sayılmaz: bir bölümü EVM kuralının bedelidir, sınırlar bu kuralı bilmez |
| Yükselteç yayın sınırında neredeyse doğrusaldır | Ana durumda sıkışma ve bozulma belirgin (`OZGUNLUK.md` Bölüm 3) |
| Sonucu ön kodlayıcı değil yayın sınırı belirler (yeni bulgu gibi) | Benzer sonuç Mollén vd. 2016'da var (kaynak 14) |
| Bozulma baskın değilken yükselteci hesaba katmak gereksizdir (kendi bulgumuz gibi) | Benzer sonuç Aghdam vd. 2020'de var (kaynak 17) |
| D1g her iletim biçimi için geçerlidir | Yalnızca Gauss sinyalli doğrusal tasarımlar için geçerlidir |
| Sabit zarfın üstünlüğü 2,4 dB'dir | Eski senaryonun sayısıdır. `OZGUNLUK.md` içindeki C–F sayıları kullanılmaz |
| D4 ile D3'ün farkı izinli güç farkına eşittir | Eşit değil; EVM kuralı ve dizi kazancı da etkiler |
| Sabit zarf dizi kazancı kaybettirir | Kayıp yalnızca saklanan yerleşimde belirgin; beş yerleşimde işareti değişiyor, QPSK ile hiç kayıp yok. G2 tutmadı (DEC-56) |
| Zhang vd. 2026 ve You vd. 2022, az kazanç bulgusunu destekler | Koşulları farklı; `OZGUNLUK.md` Bölüm 3 bu kullanımı dışarıda bırakıyor; Zhang vd. için ayrıca `docs/c3/literature/records/zhang2026.check.md` |
| Ölçüm modeli doğruladı | Ölçüm yok |
| Uydu yükselteci, eleman bağlaşımı, yükselteçler arası fark ya da yayılan örüntü ölçüldü | Düzenek tek küçük yükselteçle ve kabloyla çalışır; bunları ölçemez (`EXPERIMENT_PLAN.md` Bölüm 1) |
| Konumlama ya da kestirim doğruluğu | Ölçüt aydınlatma ve tespittir; kestirim yapılmadı |

### 3.3 Yalnızca ölçümden sonra söylenebilecekler

Eşikler `EXPERIMENT_PLAN.md` Bölüm 2'deki sabit eşiklerdir; burada yalnızca özetlenir.

| Cümle | Koşul |
|---|---|
| Bu yükselteçte sabit zarflı sinyal 24 dB'de belirgin biçimde fazla güç kullanır | E1a: sekiz çiftin ortalaması eksi iki standart hata en az 1,5 dB |
| Model bu yükseltecin oranını öngörüyor | E1b: ölçülen ile öngörülen arasındaki fark en çok 0,3 dB |
| Modelin kırpma öngörüsü tutuyor | E2: fark öngörünün ±0,2 dB içinde |
| Belleksiz model bu bant genişliğinde yeterli | E3'ün kabul kuralı; radyo kendi tabanında yeterince iyiyse |
| Yankı tespiti üç sayıdan öngörülebilir | E6a, E6b ve E6c (`EXPERIMENT_PLAN.md` Bölüm 2). Bunlar öneridir; ilk ölçümden önce aday ve danışman onaylamalı |

E1a çürütülürse bu da sonuçtur ve öyle yazılır. Eşik sonradan değişmez.

## 4. Ölçüm olmazsa tez nasıl okunur

İki kapı var (`TAKVIM_VE_YAYIN.md`, A.4): radyonun tabanı ve ilk yükselteç süpürmesi. Eski tarihler 3 Şubat ve
17 Mart 2027'dir; yenileri kararlaştırılmadı.

| Ne olur | Tez ne olur |
|---|---|
| Okunan beş çalışmadan (Blok 1) biri çekirdek sonucu zaten içeriyor | Yükselteç sipariş edilmez. Ölçümün sorusu danışmanla yeniden seçilir; seçilemezse yalnızca benzetim tezi (aşağıda). Bu bir öneridir; dayanağı `OZGUNLUK.md` Bölüm 4'teki S2 durdurma ölçütleridir |
| Radyo tek başına 34 dB vermez ya da yalıtım yetmez | İki radyo denenir, ama bu hazır bir yol değildir. İki radyonun saatleri ayrıdır; ortak bir 10 MHz referans ya da analizde iki saat düzeltmesi gerekir. Düzeltmeler henüz yazılmadı; biri tamamlanmadan ölçülmez (`EXPERIMENT_PLAN.md` 4.5). Kapı tarihine kadar bu da yetmezse yalnızca benzetim tezi |
| Süpürme var, E1a çürür ya da "kısmi" çıkar | İskelet değişmez. Bölüm 7 bunu yazar, Bölüm 9 nedenini tartışır |
| E1a tek tekrardan sonra da "belirsiz" | Üçüncü koşu yapılmaz. Bölüm 7 "belirsiz" yazar; sorunun ikinci cümlesi yanıtsız kalır ve Bölüm 10 bunu söyler |
| E1b tutmaz: ölçülen oran öngörüden 0,3 dB'den çok ayrılır | Model bu yükselteç için yanlış öngörüyor. Bölüm 7 bunu yazar. 7.5 ölçülen eğriyi kullanır. 9.1 benzetimin geçerlilik cümlesini daraltır |
| E2 tutmaz | Güç farkı öngörünün dışındaysa kırpma öngörüsü bu yükselteçte tutmamıştır; yazılır. Kalite farkı 10 dB'den küçükse yükselteç hakkında bir şey söylenmez; önce zincirdeki yankı ve hata aranır |
| E3 sınırı aşılır | Bu bir bulgudur: belleksiz model o bant genişliğinde eksiktir. 7.5'in ölçülen eğrisi de belleksizdir; bu sınırla okunur ve 9.1 bunu yazar |
| E1 ve E2 var, yankı bölümü yetişmez | Bölüm 8 çıkar; tespit yalnızca 5.6'da kalır |
| Kapı tarihinde yükselteç süpürmesi yok | Yalnızca benzetim tezi (aşağıda) |

**Yalnızca benzetim tezi.** Başlık Seçenek 2 olur. Sorunun ölçümle ilgili ikinci cümlesi çıkar. Bölüm 1–5 kalır.

| Bölüm | Değişiklik | Sayfa |
|---|---|---|
| 1–4 | Aynı; ölçüm sorusu çıkar | 40 |
| 5 Benzetim sonuçları | Tespit kesimi ayrı bölüme taşınır | 13 |
| 6 (yeni) Yerdeki alıcıda tespit | `DETECTION_MODEL.md` ve `results/c3/detection/DETECTION.md` ayrıntısıyla; QPSK sonucu | 8 |
| 7 (yeni) Yükselteç eğrisine duyarlılık | Rapp s = 2 ve 3 (s = 3 için kaynak: R1-167297, yedeklerde); doyum gücü. Faz kayması yalnızca izinli güç oranı için var (kuru prova) | 4 |
| 8 (yeni) Önerilen ölçüm | Plan ve kuru prova. "Yapılmadı" diye açıkça yazılır | 5 |
| 9–10 Tartışma ve sonuç | Ölçüm eksikliği ana sınırlılık olur | 7 |
| **Toplam** | | **77** |

Metin farkları şunlardır:

- "Ölçtük", "doğrulandı", "gerçek yükselteçte" yazılmaz. Kuru provanın sayıları ölçüm gibi sunulmaz.
- Katkı, ortak bir modelle yapılmış dikkatli ve yinelenebilir bir karşılaştırmadır. Özgünlüğü zayıftır
  (`OZGUNLUK.md` Bölüm 6). Danışmanın bunu yeterli bulup bulmayacağı bilinmiyor; şimdi sorulmalı.
- G1 ve G2'nin sonuçları (DEC-56) daha çok önem kazanır, çünkü 5.2 ve 5.3 onlara dayanır.
- Süre tahmini: haftada 10 saatle 44 / 56 / 72 hafta (%10 / %50 / %90). Daraltılmış kapsamda bu değer 57 / 73 / 94
  haftadır. İkisi de T0'dan (9 Aralık 2026) sayılır ve yargıya dayanır (`TAKVIM_VE_YAYIN.md`, A.2).
- **Bu haftaların içinde makale yok.** Makale teslimden önce denenecek (DEC-51) ve 87–110 saat, yani haftada 10 saatle
  9–11 hafta ekler. Daraltılmış kapsam düz toplamla yaklaşık 82–84 hafta olur; bu toplam için aralık hesaplanmadı
  (`TAKVIM_VE_YAYIN.md`, A.7). Makale korunursa yalnızca benzetim tezine de aynı 9–11 hafta eklenir.

Bu yüzden Bölüm 3, 4 ve 5 her iki yolda da gereklidir. Ölçüm beklenirken yazılabilirler.

## 5. Yazım sırası (öneri)

1. Bölüm 3 ve 4: malzemesi hazır, ölçüme bağlı değil.
2. Bölüm 6: ölçümden önce yazılır; planda sabitlenmiş kabul kurallarını aktarır. Yankı bölümünün kuralı (E6)
   önerildi, henüz onaylanmadı.
3. Bölüm 5: malzemesi hazır (QPSK: DEC-53; G1 ve G2: DEC-56).
4. Bölüm 2: okuma notları biriktikçe, 1. bloktan başlayarak.
5. Bölüm 7 ve 8: ölçümden sonra.
6. Bölüm 9, 1 ve 10: en son.

Teslimden önce denenecek makale, Bölüm 3–5'in bir parçasını kullanır. Hangi parça olduğu danışmanla seçilecek.

## 6. Tezi taşıyan 28 kaynak

**Okuma durumu.** Aday bu kaynakların hiçbirini henüz okumadı. Tablodaki okuma düzeyi, depodaki kayıtların neye
dayandığını söyler; adayın okuması değildir. **Bir kaynak ancak aday okuduktan sonra alıntılanır.** Okunmayan kaynak
tezden çıkar.

DEC-51 yaklaşık 25 kaynak diyor. 28'in dördü 3GPP belgesidir (6, 25, 27, 28); bunların yalnızca kullanılan
tabloları ve ekleri okunur. Kesin sayı danışmanla seçilir.

- **Tam:** açık metnin tamamı kayda geçti. "Ön baskı" yazıyorsa okunan arXiv sürümüdür; sayfa ve bağıntı numaraları
  dergi sürümünde farklı olabilir.
- **Kısmen:** yalnızca sayılan maddeler okundu ya da metnin tamamı okundu ama tablolar veya şekiller görülmedi
  (2, 3 ve 15). Hangisi olduğu satırda yazar.
- **Özet:** yalnızca özet okundu. Çalışmanın ne yaptığı kesin değildir.

Künyeler `docs/c3/literature/` altındaki kayıtlardan ve kaynakça dosyalarından alındı. 4, 5 ve 10 numaranın orada
kaydı yok: tanıtıcıları `OZGUNLUK.md`, `QUESTIONS.md` ve `DETECTION_MODEL.md` içinde, başlık, cilt ve sayfaları Crossref
kaydındandır (25 Aralık 2026). Aşağıdaki bölüm numaraları bu
iskeletin bölümleridir.

### Blok 1. Yükselteç alınmadan önce (5 kaynak)

Bu blok bir kapıdır: beşi okunmadan ve özgünlük kararı verilmeden yükselteç sipariş edilmez (`TAKVIM_VE_YAYIN.md`, A.4).
Biri çekirdek sonucu içeriyorsa ne olacağı bu dosyanın 4. bölümündeki tablodadır.

| No | Künye | Tanıtıcı | Düzey | Bölüm | Okurken yanıtlanacak tek soru |
|---|---|---|---|---|---|
| 1 | Akca, Memişoğlu, Çırpan, Arslan, "Integrated Sensing and Communication with Power Amplifier Impairment", ICCSPA 2024, s. 1–6 | DOI 10.1109/iccspa61559.2024.10794378 | Özet | 2.5, 8 | Alıcının referansına yükselteç modelini koymanın tespitteki kazancı hangi çıkış gücünde ve hangi sızıntıda veriliyor? |
| 2 | Akca, "Güç yükselteci destekli ISAC", tez, İstanbul Teknik Üniversitesi, 2024 | hdl.handle.net/11527/27367 (DOI yok) | Kısmen (metnin tamamı; şekiller görülmedi) | 2.5, 8 | Sinyaller eşit sızıntı oranında karşılaştırılıyor mu, ölçüm var mı? *Kayıttaki yanıt, aday okurken doğrular:* ikisi de yok. Tek dalga biçimi (CP-OFDM) var, sızıntı hesaplanmıyor; ikinci çalışma ortalama çıkış gücünü eşitliyor (s. 37). Yalnızca benzetim; Saleh modeli alıcıda biliniyor sayılıyor (s. 29). Birinci çalışmada verilen sinyal aynı, yalnızca alıcının referansı değişiyor; kazanç yaklaşık 1,1 dB (s. 45), sürüş yazmıyor. Kayıt: `literature/records/akca2024tez.md` |
| 3 | Michev, Sridhar, Hasch, Waldschmidt, "Enhancing the Dynamic Range of OFDM Radars Using Non-Linear Operation and Symbol-Based Equalization", IEEE Journal of Microwaves 3(2), 614–624, 2023 | DOI 10.1109/jmw.2023.3247128 | Kısmen (metnin tamamı; Tablo 1–4 ve şekiller görülmedi) | 2.5, 7, 8 | Sıkışmış yükselteçle ölçülen kazanç, eşit sızıntıda mı yoksa yalnızca daha yüksek güçte mi veriliyor? *Kayıttaki yanıt, aday okurken doğrular:* bildirilen kazanç daha yüksek güçte. Girişte 0 dB geri çekme 10 dB ile karşılaştırılıyor; bozulmayı içeren referansla durağan hedeflerde en az yaklaşık 5,8 dB (Bölüm V-C). Aynı sürüşte (0 dB) aynı ham veri iki referansla da işleniyor: hareketli hedef 14,02 dB'den 19 dB'nin üstüne çıkıyor (Bölüm V-B ve V-C). Verilen sinyal aynı olduğu için sızıntı da aynıdır, ama ölçülmüyor. Farklı sinyaller karşılaştırılmıyor; bant dışı bilerek kapsam dışı (Bölüm IV). Kayıt: `literature/records/michev2023.md` |
| 4 | Michev, Shu, Werbunat, Hasch, Waldschmidt, "Adaptive Compensation of Hardware Impairments in Digitally Modulated Radars Using ML-Based Behavioral Models", IEEE Trans. Microwave Theory and Techniques 72(1), 421–434, 2024 | DOI 10.1109/tmtt.2023.3285438 | Özet | 2.5, 8 | Verici ve alıcı düzeltmesi geri çekmeyle hangi koşul eşitken karşılaştırılıyor? |
| 5 | Searle, Lechner, Doğançay, "Clutter Cancellation in Passive Bistatic Radar With Transmitter Nonlinearity", IEEE Trans. Radar Systems 2, 979–990, 2024 | DOI 10.1109/trs.2024.3462471 | Özet | 5.6, 8 | Vericinin bozulması modellenmeyince bastırma ne kadar kötüleşiyor ve bunu hangi modelle öngörüyorlar? |

Erişim: OpenAlex kaydına göre 3 numara açık erişimlidir, 2 ve 5 numaranın kurum arşivinde açık kopyası vardır
(25 Aralık 2026'da bakıldı). 2 ve 3 numaranın metni 31 Aralık 2026'da web sürümünden kayda geçti; 5 numaranın
dosyası açılmadı. 1 ve 4 için üniversite kütüphanesi gerekiyor.

### Blok 2. İlk ölçümden ve yankı planından önce (5 kaynak)

| No | Künye | Tanıtıcı | Düzey | Bölüm | Okurken yanıtlanacak tek soru |
|---|---|---|---|---|---|
| 6 | 3GPP, "NR; Satellite Access Node radio transmission and reception", TS 38.108. Kod V19.3.0'ı izler; künyesi kayıtlı sürüm V20.0.0 (2026) | 3GPP TS 38.108 | Kısmen (V20.0.0 maddeleri `docs/c3/literature/L5.bib`, V19.3.0 tabloları `PARAMETERS.md` Bölüm 6 içinde) | 2.3, 3.5, 6 | 24 dB, 16 dB ve %17,5 değerleri hangi tabloda, hangi bant genişliği ve uydu sınıfı için yazıyor? V19.3.0 kontrol edilir, V20.0.0'da fark varsa not edilir |
| 7 | Demir, Björnson, "The Bussgang Decomposition of Nonlinear Systems: Basic Theory and MIMO Extensions", IEEE Signal Processing Magazine 38(1), 131–136, 2021 | DOI 10.1109/MSP.2020.3025538; arXiv 2005.01597 | Tam (ön baskı) | 2.2, 3.3, 7.1 | Bozulmanın girişle ilişkisiz olması için hangi varsayım gerekiyor, sabit zarflı sinyalde ne değişiyor? |
| 8 | Duan, Fan, Yi, Yang, Xu, Wang, You, "Transfer Learning-Enabled Distortion Compensation for Amplitude-Phase-Time Block Modulation-Based Nonlinear Single-Carrier Wireless Communications", ön baskı, 2026 | arXiv 2608.08554 | Tam | 2.4, 7.3 | Ölçülen yükselteçte kırpma tek başına, ön bozma olmadan, eşit sızıntıda kaç dB kazandırıyor? |
| 9 | Gourar, Medjahdi, Clavier, Gizzini, Sondi, "On the Ambiguity Function of OFDM-based ISAC Signals Under Non-Ideal Power Amplifiers", ön baskı, 2025 | arXiv 2512.09803 | Tam | 8 | Bozulma tespitte ne zaman gürültü gibi davranıyor, alıcı neyi bilirse bu değişir? |
| 10 | Liu, Li, Himed, "Analysis of cross-correlation detector for passive radar applications", IEEE Radar Conference 2015 | DOI 10.1109/radar.2015.7131100 | Özet | 5.6, 8 | Gürültülü referansın ve doğrudan yolun tespit kaybı hangi bağıntıyla veriliyor? |

### Blok 3. Benzetim bölümünün en yakın çalışmaları (11 kaynak)

| No | Künye | Tanıtıcı | Düzey | Bölüm | Okurken yanıtlanacak tek soru |
|---|---|---|---|---|---|
| 11 | Z. Zhang, Xiu, Yeoh, Liu, Wu, Wei, "Distortion-Aware Hybrid Beamforming for Integrated Sensing and Communication", IEEE Communications Letters 30, 682–686, 2026 | DOI 10.1109/lcomm.2025.3649126; arXiv 2507.14018 | Tam (ön baskı) | 2.5, 5.2 | Güç sınırı yalnızca toplam güç mü; dergi sürümü eleman sınırı ya da geri çekme ekliyor mu? |
| 12 | Chukkapalli, Sankar, Chepuri, "Distortion-Aware Transmit Precoding for Integrated Sensing and Communication Systems", IEEE Wireless Communications Letters 14(5), 1336–1340, 2025 | DOI 10.1109/LWC.2025.3541966 | Özet | 2.5, 5.2 | Bozulma modeli eklenen bir gürültü mü, yoksa bir yükselteçten mi türetiliyor? |
| 13 | M. Zhang, Huang, Reissland, Maiwald, Franchi, Weigel, "PA-Aware Partially-Connected Hybrid Beamforming Design for Wideband Integrated Sensing and Communication", IEEE Journal of Microwaves 6(5), 1285–1298, 2026 | DOI 10.1109/jmw.2026.3728101 | Özet | 2.5, 5.2 | Çalışma bölgesi kısıtı her yükseltece ayrı bir sürüş sınırı mı koyuyor? |
| 14 | Mollén, Larsson, Eriksson, "Waveforms for the Massive MIMO Downlink: Amplifier Efficiency, Distortion, and Performance", IEEE Trans. Communications 64(12), 5050–5063, 2016 | DOI 10.1109/tcomm.2016.2557781; arXiv 1510.01397 | Tam (ön baskı) | 2.4, 5.3, 5.4 | Sabit zarf ile doğrusal ön kodlama neyi eşit tutarak karşılaştırılıyor? |
| 15 | Tsinos, Arora, Ottersten, "Constant-Envelope Precoding for Satellite Systems", ICASSP 2020, 8807–8811 | DOI 10.1109/icassp40776.2020.9053717 | Kısmen (yazar sürümünün bütün metni; şekildeki eğriler görülmedi) | 2.4, 2.5 | Bir yükselteç modeli var mı, doğrusal rakip geri çekiliyor mu? *Kayıttaki yanıt, aday okurken doğrular:* belleksiz Saleh tüp modeli var, ama yalnızca benzetimde; tasarımın içinde değil. Doğrusal MMSE, sabit zarfla aynı 10 dB giriş geri çekmesinde; kendi en iyi değeri aranmıyor, eşit sızıntı yok (Bölüm 4). Kayıt: `literature/records/tsinos2020.md` |
| 16 | Qureshi, Adam, Ha, Ntontin, Chatzinotas, "Physics-Driven Framework for QoS-Constrained Satellite System with Non-Linear PA Distortion", ön baskı, 2026 | arXiv 2610.26153 | Tam | 2.5, 3.2, 5.2 | Sürüşü sınırlayan bir yayın kuralı var mı, kıyas tasarımı bizim D2'mize denk mi? |
| 17 | Aghdam, Jacobsson, Gustavsson, Durisi, Studer, Eriksson, "Distortion-Aware Linear Precoding for Massive MIMO Downlink Systems with Nonlinear Power Amplifiers", ön baskı, 2020 | arXiv 2012.13337 | Tam | 2.5, 4.2, 5.2 | Rakip tasarım gücünü kendisi seçebilince kazanç ne kadar küçülüyor? |
| 18 | R. Liu, Li, Q. Liu, Swindlehurst, "Dual-Functional Radar-Communication Waveform Design: A Symbol-Level Precoding Approach", IEEE J. Selected Topics in Signal Processing 15(6), 1316–1331, 2021 | DOI 10.1109/JSTSP.2021.3111438; arXiv 2108.05043 | Tam (ön baskı) | 2.4, 4.2 | Karşılaştırmada bir yükselteç ya da geri çekme var mı, yoksa güçler anma değerinde mi eşit? |
| 19 | Mohammed, Larsson, "Per-Antenna Constant Envelope Precoding for Large Multi-User MIMO Systems", IEEE Trans. Communications 61(3), 1059–1071, 2013 | DOI 10.1109/tcomm.2013.012913.110827; arXiv 1201.1634 | Tam (ön baskı) | 2.4, 4.2 | Sabit zarfın bedeli kaç dB; verim kazancı hesaplanıyor mu, varsayılıyor mu? |
| 20 | Brihuega, Anttila, Valkama, "Performance Comparison of Constant Envelope and Zero-Forcing Precoders in Multiuser Massive MIMO", WCNC 2018 | DOI 10.1109/wcnc.2018.8377384; arXiv 1804.02224 | Tam (ön baskı) | 2.4, 5.3 | Yükselteçten geçince sabit zarfın üstünlüğü hangi koşulda kalıyor? |
| 21 | Larsson, Van der Perre, "Out-of-Band Radiation From Antenna Arrays Clarified", IEEE Wireless Communications Letters 7(4), 610–613, 2018 | DOI 10.1109/LWC.2018.2802519; arXiv 1802.02475 | Tam (ön baskı) | 2.5, 5.1 | Bozulma hangi durumda kullanıcı yönüne toplanır, hangi durumda dağılır? |

### Blok 4. Giriş, arka plan ve parametreler (7 kaynak)

| No | Künye | Tanıtıcı | Düzey | Bölüm | Okurken yanıtlanacak tek soru |
|---|---|---|---|---|---|
| 22 | You, Qiang, Li, Tsinos, Wang, Gao, Ottersten, "Massive MIMO Hybrid Precoding for LEO Satellite Communications With Twin-Resolution Phase Shifters and Nonlinear Power Amplifiers", IEEE Trans. Communications 70(8), 5543–5557, 2022 | DOI 10.1109/TCOMM.2022.3182757; arXiv 2206.04250 | Tam (ön baskı) | 2.5 | Yükselteç modeli tasarımın içinde mi, yayın kuralı var mı? |
| 23 | X. Liu, Huang, Shlezinger, Y. Liu, Zhou, Eldar, "Joint Transmit Beamforming for Multiuser MIMO Communications and MIMO Radar", IEEE Trans. Signal Processing 68, 3929–3944, 2020 | DOI 10.1109/TSP.2020.3004739; arXiv 1912.03420 | Tam (ön baskı) | 1.1, 2.1 | Haberleşme ve algılama akışları birlikte nasıl tasarlanıyor, kısıt neden gevşetilebiliyor? |
| 24 | Yin, Clerckx, "Rate-Splitting Multiple Access for Dual-Functional Radar-Communication Satellite Systems", WCNC 2022 | DOI 10.1109/wcnc51071.2022.9771644; arXiv 2203.14067 | Tam (ön baskı) | 1.1, 2.1 | Eleman başına güç kısıtı eşitlik mi eşitsizlik mi, neden konmuş? |
| 25 | 3GPP, "Solutions for NR to support non-terrestrial networks (NTN)", TR 38.821 V16.2.0, 2023 | 3GPP TR 38.821 | Kısmen (maddeler `docs/c3/literature/L5.bib` içinde) | 1.1, 3.5 | Bağlantı bütçesindeki uydu gücü ve alıcı değerleri hangi tablodan geliyor? |
| 26 | B. Li vd., "Hardware Impairments in ISAC Systems: A Comprehensive Survey", IEEE Communications Surveys & Tutorials 28, 7315–7353, 2026 | DOI 10.1109/comst.2026.3733082 | Özet | 1.1, 2.5 | Yükselteç doğrusalsızlığı olan bir uydu ISAC tasarımı sayıyor mu? |
| 27 | 3GPP, "Solutions for NR to support non-terrestrial networks (NTN): Non-terrestrial networks (NTN) related RF and co-existence aspects", TR 38.863 V20.0.0, 2026 | 3GPP TR 38.863 | Kısmen (maddeler `docs/c3/literature/L5.bib` içinde) | 3.5, Ek B | Ku bandının uydu güç yoğunluğu (7 dBW/MHz), terminal kazancı (34,3 dBi) ve gürültü sayısı (2,5 dB) hangi tabloda yazıyor? |
| 28 | 3GPP, "Study on new radio access technology: Radio Frequency (RF) and co-existence aspects", TR 38.803 V14.5.0, 2026 | 3GPP TR 38.803 | Kısmen (Ek A, Rapp, Saleh ve Ghorbani modelleri) | 2.2, 3.2 | Rapp bağıntısı nasıl yazılıyor; belge bir s değeri veriyor mu, modelin sınırları için ne diyor? |

Depodaki düzeylerin dökümü: 14 tam, 7 kısmen, 7 özet.

28 numara modelin biçimini verir, sayısını vermez: depodaki kayda göre metinde sayısal Rapp katsayısı yok
(`docs/c3/literature/L5_parameters_and_standards.md`). Ana durumun s = 2 değeri bu yüzden kaynaksız bir varsayımdır.

### Yedekler

Bunlar listeye girmedi. Danışman isterse ya da metin gerektirirse eklenir. Aday bunları da okumadı.

| Çalışma | Tanıtıcı | Düzey | Ne zaman gerekir |
|---|---|---|---|
| 3GPP, "Study on New Radio (NR) to support non-terrestrial networks", TR 38.811 V15.4.0, 2020 | 3GPP TR 38.811; künye `docs/c3/literature/L5.bib` | Kısmen | Yol uzunluğu ve yol kaybı elle türetilmez, alıntılanırsa |
| Nokia ve Alcatel-Lucent Shanghai Bell, "PA assumptions for NR; Email discussion summary", 2016 | 3GPP R1-167297; künye `docs/c3/literature/L5.bib` | Tam | Tezde s = 3 ile bir sonuç kalırsa (Ek C ya da yalnızca benzetim tezinin 7. bölümü): 3 değeri yerdeki bir baz istasyonu için oradadır |
| Rapp 1991 (modelin özgün yayını) | DOI yok; künye `docs/c3/literature/L3.bib` | Metin açılmadı | 28 numaranın yanında özgün yayın da anılacaksa |
| Dong, Akan 2026, "Distortion is Not Noise", IEEE Wireless Communications Letters | DOI 10.1109/lwc.2026.3697114; arXiv 2603.10958 | Tam (ön baskı) | Yankı bölümü bilinen bozulmayı tartışırsa |
| Mollén, Gustavsson, Eriksson, Larsson 2018, IEEE Trans. Wireless Communications | DOI 10.1109/twc.2018.2861872; arXiv 1711.02439 | Tam (ön baskı) | Bozulmanın yönü ayrı bir kesim olursa |
| Jee, Kwon, Park 2020, IEEE Trans. Vehicular Technology | DOI 10.1109/tvt.2020.3026752 | Özet | Savunma hazırlığında |
| Pang, Zhou, Zhang 2022 ve Gökçeli vd. 2020 | Depoda tanıtıcı yok | Özet | Savunma hazırlığında; önce künyeleri bulunmalı |

## 7. Bilinmeyenler

### Enstitüye sorulacaklar

Enstitünün kuralları bilinmiyor ve bu dosyada varsayılmadı. Sorular tek yerde: `QUESTIONS.md`, "Enstitü" (şablon, dil,
sayfa sınırı, kaynak biçimi, başlık, süre, seminer, yayın koşulu, benzerlik sınırı, araç beyanı, izinler). Sorulması
26 Aralık 2026'da ertelendi.

### Danışmana sorulacaklar

- [ ] Başlık ve soru uygun mu? Ölçüm mü, benzetim mi öne çıksın?
- [ ] Daraltılmış kapsam yeterli mi? Ölçüm olmazsa yalnızca benzetim tezi kabul edilir mi?
- [ ] İki kapının yeni tarihleri ne olsun?
- [ ] 7.5 (ölçülen eğriyle benzetimi yinelemek) daraltılmış kapsamda kalsın mı?
- [ ] Yankı bölümünün önerilen kabul kuralı ve iki doğrudan yol düzeyi uygun mu (`EXPERIMENT_PLAN.md` Bölüm 13, madde 5)?
- [ ] 28 kaynaktan çıkarılacak ya da eklenecek olan var mı?
