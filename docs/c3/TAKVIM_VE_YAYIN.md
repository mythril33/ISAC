# C3: yeni takvim tahmini ve yalnızca benzetimle yayın adayları

**Durum:** Tahminler ve değerlendirmeler 24 Aralık 2026'nın hâliyle duruyor. 25 Aralık 2026'da adayın dört yanıtı
karara bağlandı (DEC-51); A.7 ve B.4 bu kararları ve açık kalanları gösterir. Alfabe kontrolünün bütün hedeflerdeki
sonucu (DEC-53) B.1 ve B.3'e işlendi; puanlar değiştirilmedi. Bölüm A iki ayrı tahmine (ikincisi
birincisini inceleyerek yazıldı), Bölüm B beş aday çözümlemesine, üç ayrı değerlendirmeye ve onlardan sonra biten
simge alfabesi kontrolüne (DEC-48) dayanıyor. **Saat, hafta, olasılık ve puanların hepsi yargıdır, ölçüm değildir.**
Terimler: `OKUMA_REHBERI.md`.

**Kararlar (DEC-51, 25 Aralık 2026)**

- Kapsam daraltıldı; danışmanla kesinleşecek. Aday dört hafta saat tutacak, plan ölçülen değere göre ölçeklenecek
  (`SAAT_KAYDI.md`).
- C1, C3'ün ilk yükselteç süpürmesine kadar ara verdi.
- Yalnızca benzetime dayanan bir makale, tezin tesliminden önce denenecek. Kapı hesaplandı: G1 tuttu, G2 ve
  G3 tutmadı (DEC-56, B.4).
- QPSK, iki ana durumun bütün hedeflerine ekleniyor; ana durum Gauss simgelerle kalıyor. Koşu bitti (DEC-53; B.3).
- Daraltılmış kapsam ile makalenin süresi düz toplamla yaklaşık 82–84 hafta (haftada 10 saat; A.7). Bu yeni bir
  benzetim değildir.
- Kararlaştırılmayanlar: deneyin iki kapısının tarihleri, makalenin adayı, gönderileceği yer.

**Özet (24 Aralık 2026)**

- Birleşik tezin teslimine kadar birinci tahmin 562 saat, ikinci tahmin yaklaşık 670 saat veriyor. Haftada 10 saatle
  olası teslim sırasıyla Mart 2028 sonu ve Ağustos 2028 sonu.
- `OZGUNLUK.md` içindeki 24–29 hafta, olası değerin yaklaşık yarısıdır (A.3).
- Üç değerlendirme de o gün hiçbir adayı ayrı makale olarak seçmemeyi öneriyordu.
- (a) adayının merkezindeki tespit iddiası bugünkü hâliyle yalnızca Gauss dağılımlı kullanıcı simgeleriyle geçerli;
  QPSK ile tutmuyor (B.3, DEC-48, DEC-53).
- Önce kalan dönem sayısı ve son teslim tarihi sorulmalı.

## A. Takvim

### A.1 İş blokları (birinci tahmin, yalnızca adayın saatleri)

| Blok | Düşük | Olası | Yüksek |
|---|---|---|---|
| 1. Benzetimi dondurma | 13 | 27 | 54 |
| 2. Okuma, sonuçları kontrol, kuramı öğrenme | 86 | 154 | 254 |
| 3. Deneysel çekirdek | 69 | 153 | 316 |
| 6a. Teslime kadar yazım, seminer, danışman turları | 129 | 228 | 374 |
| **Çekirdek tez, teslime kadar** | **297** | **562** | **998** |
| 6b. Teslimden sonra (savunma, düzeltme) | 18 | 33 | 65 |
| 5. C1, literatür kapısına kadar | 38 | 60 | 88 |
| 4. Yalnızca benzetimle yayın | 44 | 87 | 168 |
| **Hepsi** | **397** | **742** | **1319** |
| Yedek: deneysiz benzetim tezi (blok 1, 2, 6a; ölçülmüş eğriyle tekrar ve deney bölümü hariç) | 210 | 378 | 630 |
| İsteğe bağlı: 3GPP tablosu ve E4 (toplamların dışında) | 14 | 30 | 55 |
| C1, kapıdan sonrası (toplamların dışında) | 90 | 125 | 180 |

Toplamlar görev satırlarından yeniden hesaplandı; tahmininkilerle fark yok. Düşük ve yüksek toplamlar uç
durumlardır; çekirdeğin planlama aralığı yaklaşık 440–740, ortalaması yaklaşık 590 saattir. Olası 562 saatin 382'si
okuma ve yazımdır; daha hızlı kod bunu kısaltmaz.

### A.2 Haftalar ve tarihler

**Birinci tahmin.** Sayım 28 Aralık 2026'da başlar; haftaların yaklaşık %13'ünün kaybolduğu varsayılır; bekleme
süreleri eklenmemiştir. Takvim haftası, düşük / olası / yüksek (parantezde olası tarih):

| Kapsam | 10 saat/hafta | 15 saat/hafta | 20 saat/hafta |
|---|---|---|---|
| Çekirdek tez | 34 / 65 / 115 (Mart 2028 sonu) | 23 / 43 / 76 (Ekim 2027 sonu) | 17 / 32 / 57 (Ağustos 2027 başı) |
| Çekirdek + C1 kapısı | 39 / 72 / 125 (Mayıs 2028) | 26 / 48 / 83 (Kasım 2027 sonu) | 19 / 36 / 62 (Eylül 2027 başı) |
| Hepsi | 46 / 85 / 152 (Ağustos 2028) | 30 / 57 / 101 (Ocak 2028 sonu) | 23 / 43 / 76 (Ekim 2027 sonu) |
| Deneysiz yedek | 24 / 43 / 72 (Ekim 2027 sonu) | 16 / 29 / 48 (Temmuz 2027) | 12 / 22 / 36 (Mayıs 2027 sonu) |

15 ve 20 saatte tahmin yalnızca çekirdeğin 43 ve 32 haftasını veriyor; ötekiler aynı dönüşümle burada hesaplandı.

**İkinci tahmin.** Sayım T0'dan (9 Aralık 2026) başlar; beklemeler içindedir. Değerler küçük bir benzetimin %10 /
%50 / %90 noktalarıdır, ama girdileri yargıdır (–: tahminde verilmedi):

| Kapsam | 10 saat/hafta | 15 saat/hafta | 20 saat/hafta |
|---|---|---|---|
| Tam birleşik tez, C1 ve yayın yok | 68 / 89 / 115 (Ağustos 2028 sonu) | – | – |
| Aynısı + C1 kapısı | 74 / 96 / 123 (Ekim 2028) | – | – |
| Hepsi (jüri ve hakem beklemesi hariç) | 88 / 111 / 138 (Ocak 2029) | – | – |
| Daraltılmış birleşik tez | 57 / 73 / 94 (Mayıs 2028 başı) | 41 / 52 / 66 (Aralık 2027 başı) | 33 / 42 / 53 (Eylül 2027 sonu) |
| Yalnızca benzetim tezi | 44 / 56 / 72 (Ocak 2028 başı) | 31 / 40 / 51 (Eylül 2027 ortası) | – |

Daraltılmış kapsam: E1 ve E2, E3 için tek ek örnekleme hızı, kısa bir yankı bölümü, yaklaşık 25 kaynak; teslimden
önce C1 ve yayın yok. Seçilen plan budur, ama makale teslimden önceye alındı; onun süresi bu satırda yok (A.7).
Teslimden sonra yaklaşık 4–10 hafta, jüri düzeltme isterse üç aya kadar daha eklenir.

**İki tahmin neden ayrılıyor?**

- *Başlangıç:* T0, 28 Aralık'tan 2,7 hafta önce. Birincinin 65 haftası T0'dan sayılınca yaklaşık 68. haftadır; bu,
  ikinci tahminin %10 noktasına yakındır.
- *Beklemeler:* ikinci tahmin okumayla doldurulamayan 2 / 6 / 14 hafta ekliyor.
- *Etkin saat:* 10 saatlik haftada 6,5 / 8,7 / 10,5 saat alıyor. Olası değer birinci tahminle aynıdır (10 × 0,87 =
  8,7); fark yalnızca aralığın uçlarındadır. Gerçek saatler hiç kaydedilmedi; kayıt için `SAAT_KAYDI.md`.
- *Toplama biçimi:* 562 saat, en olası görev değerlerinin toplamı; 670 saat, toplamın %50 noktasıdır. Görev hataları
  yukarı eğimli olduğundan ikincisi daha yüksektir (birinci tahminin ortalaması 590; aynı satırların üçgen dağılımla
  okunuşu 619).
- *Eksik görevler:* okuma bir iddiayı değiştirirse yeniden iş (0 / 35 / 120 saat), ikinci ölçüm turu (0 / 20 / 60),
  laboratuvara gidiş ve kurulum (10 / 25 / 50), yeni belgeleri okuma (10 / 25 / 60) ve altı küçük satır. On satırın
  olası toplamı 151 saat, iki tahminin farkı yaklaşık 108 saat; kaynak bu uyumsuzluğu açıklamıyor.

**İkinci tahminin olasılıkları (yargı).** T0'dan sayılan hafta içinde teslim, yaklaşık:

| Kapsam ve saat | 40 hafta | 52 hafta | 65 hafta | 78 hafta |
|---|---|---|---|---|
| Tam, 10 saat | %1'in altında | %1–3 | %5–10 | %25–30 |
| Daraltılmış, 10 saat | – | %5 | %25–30 | %60 |
| Daraltılmış, 15 saat | %10 | %50 | %85–90 | – |
| Daraltılmış, 20 saat | %40 | %85–90 | – | – |
| Yalnızca benzetim, 10 saat | %5 | %35 | %75 | – |
| Yalnızca benzetim, 15 saat | %50 | %90 | – | – |

Tam kapsam 104 hafta içinde %75–80. Bir ölçüm turunun yinelenmesi yaklaşık %70, okumanın ya da danışmanın bir ana
iddiayı yeniden yazdırması yaklaşık %50–60.

### A.3 Eski sayı

24–29 hafta, birinci tahminin olası değerinin (56 çalışma haftası) yaklaşık yarısı; en düşük toplamının (30) bile
altında.

### A.4 Deneyin iki kapısı

İki tahminde de eski kapılar (8. ve 14. hafta) olası duruma sığmıyor. Yenileri öneridir; değişiklik karar kaydı
ister. **Yeni tarihler DEC-51'de kararlaştırılmadı.**

| Kapı | Eski tarih (T0'dan) | Birinci tahmin | İkinci tahmin |
|---|---|---|---|
| Radyo tabanı: 34 dB sızıntı oranı ve yeterli yalıtım | 3 Şubat 2027 (`OZGUNLUK.md` tarihinden: 16 Şubat) | olası 8 Mart; öneri sipariş + 10 hafta, en geç 15 Mart | olası Mart ortası–Nisan ortası; öneri 15 Nisan |
| İlk yükselteç süpürmesi | 17 Mart 2027 (`OZGUNLUK.md` tarihinden: 30 Mart) | olası Mayıs başı; öneri sipariş + 18 hafta, en geç 15 Mayıs | olası Haziran–Temmuz; öneri 30 Haziran |

İlk parça siparişi birincide Ocak başında, ikincide Ocak ortasına kadar verilmiş olmalı; gecikirse ikinci tahmin iki
kapıyı bir kez, aynı miktarda taşıyor. 30 Haziran'a yetişme olasılığı yaklaşık %50–60 (yargı). Radyo yetmezse iki
radyo, süpürme yoksa benzetim tezi; bu değişmiyor.

İki ek kapı: yükselteç alınmadan beş çalışmanın okunması ve özgünlük kararı; ilk ölçümden önce yankı tespitinin
planı ve kabul kuralı. Plan ve önerilen kural 25 Aralık'ta yazıldı (`EXPERIMENT_PLAN.md`, E6), hesap
işlevleri ve kuru provası da yazıldı; adayın ve danışmanın onayı bekliyor.

### A.5 Önce ne kesilir (birinci tahminin sırası)

DEC-51'den sonra: 1. madde uygulandı (C1 ara verdi). 2. madde uygulanmadı: makale teslimden önce denenecek. 4. ve 5.
maddelerin karşılığı daraltılmış kapsamın içinde.

1. C1'in kapıdan sonrası (125 saat), sonra kapıya kadarı (60 saat).
2. Yayın (87 saat): teslimden sonraya.
3. Seçenekler: E4 (20 saat), 3GPP tablosu (10 saat), E5 ve AB sınıfı yükselteç (tahmin edilmedi).
4. E3'te üç yerine tek ek örnekleme hızı ve ikinci radyoyla tek süpürme: 8–12 saat; bellek etkisi sözü zayıflar.
5. Kaynak listesini kısaltmak: en çok yaklaşık 15 saat. Okunmamış kaynak yazılmaz.
6. En son deneyin kendisi: kapı tutmazsa ya da yaklaşık 50 takvim haftasından az kaldıysa.

**Kesilmemeli:** beş çalışma, kabul kuralları, güvenlik, sizin kontrolünüz, danışman turları.

### A.6 Bilinmeyenler

- Azami süre, kalan dönem, seminer ve teslim tarihleri. İkinci tahmine göre ulusal yönetmelikte sınır altı dönem
  (metnin tamamı değil, arama özetleri okundu). Üniversitenin kuralları bilinmiyor.
- Laboratuvarda ne var: yükselteç, zayıflatıcı, DC kaynak, güç ölçer, spektrum çözümleyici.
- Teslimat, gümrük ve fiyat; hiçbir veri sayfası açılmadı.
- Tek radyonun yalıtımının ve sızıntı tabanının yetip yetmeyeceği.
- Özetinden bilinen beş çalışmadan (`QUESTIONS.md`, A5, 1. grup) birinin çekirdek sonucu içerip içermediği.

### A.7 Kararlar

Son iki sütun DEC-51'e göredir (25 Aralık 2026). İkinci sütun ve öneri 24 Aralık'ta yazıldığı gibi duruyor.

| Soru | Seçenekler ve sonuçları | Öneri (24 Aralık) | Karar | Açık kalan |
|---|---|---|---|---|
| **1. Haftada gerçekten kaç saat?** (siz) | Daraltılmış kapsam 10 / 15 / 20 saatte 73 / 52 / 42 hafta (ikinci tahmin, T0'dan). Tam kapsam 10 saatte 89 hafta; 15 ve 20 saat için ikinci tahmin değer vermiyor | Dört hafta saat tutup planı yeniden ölçeklemek | **Öyle yapılacak:** `SAAT_KAYDI.md` | Ölçülen değer; o zamana kadar haftada 10 saat varsayılıyor |
| **2. Tam mı, daraltılmış kapsam mı?** (danışmanla) | Tam: 89 hafta. Daraltılmış: 73 hafta. Fark 16 hafta (ikinci tahmin, 10 saat). Birinci tahminde yakın kesintiler en çok yaklaşık 27 saat (8–12 + en çok 15; burada toplandı, yankı bölümünün kısalması hariç) | Daraltılmış kapsamı şimdi seçmek | **Daraltılmış kapsam:** bir küçük yükselteç, iki ana deney, kısa bir yankı bölümü, yaklaşık 25 kaynak | Danışmanla kesinleşir |
| **3. C1 dursun mu?** (siz; DEC-32'yi değiştirir) | Sürerse: 60–65 saat, 6–7 hafta gecikme. Durursa: C1 kapısının sonucu bekler | İlk yükselteç süpürmesine kadar durdurmak | **Durdu**, ilk yükselteç süpürmesine kadar. Kod, raporlar ve okuma listesi depoda kalıyor | Süpürmeden sonra sürüp sürmeyeceği |
| **4. Yayın ne zaman?** (danışmanla; K8 yanıtınıza dokunur) | Önce: 87 saat (birinci) ya da 110 saat (ikinci), yani 10 saatle 9–11 çalışma haftası. Sonra: teslime kadar 0 saat, ama K8'deki isteğiniz ertelenir | Teslimden sonraya bırakmak ya da benzetim bölümünün yan ürünü saymak | **Teslimden önce denenecek** (öneriden farklı) | Aday ve gönderileceği yer, danışmanla. Kapının sonucu belli (DEC-56, B.4) |
| **5. Yeni kapı tarihleri?** (danışmanla) | 15 Mart / 15 Mayıs: ikinci tahmine göre çoğunlukla zaman yetmediği için kapanır. 15 Nisan / 30 Haziran: yaklaşık 4 ve 6–7 hafta geç uyarır | İkinci tarihler; sipariş Ocak ortasına kadar | Karar yok | Hepsi; o zamana kadar eski tarihler geçerli (A.4) |

**Daraltılmış kapsam ve makale birlikte: yaklaşık 82–84 hafta (düz toplam, haftada 10 saat).** Yeni bir benzetim
yapılmadı. Hesap: daraltılmış kapsamın olası değeri 73 hafta (T0'dan, A.2); makale 87–110 saat, 10 saate bölününce
9–11 hafta; 73 + 9 = 82, 73 + 11 = 84. T0'dan sayılınca 5–19 Temmuz 2028 eder. Dikkat edilecekler:

- 73 hafta bir aralığın ortasıdır (57–94 hafta, %10 ve %90). Toplam için böyle bir aralık hesaplanmadı.
- 9–11 hafta, hiç hafta kaybolmazsa geçerlidir. A.2'deki etkin saatle (haftada 8,7) aynı iş 10,0–12,6 hafta sürer ve
  toplam yaklaşık 83–86 hafta olur.
- QPSK'nin iki ana duruma eklenmesi ve kapının hesabı için tahminlerde ayrı satır yok.

**Bu hafta sorulacaklar (öneri)**

- *Enstitüye:* Kaç dönemim kaldı, son teslim tarihi ne? Başlık, yayın ya da araç beyanı kuralı var mı?
  (Ertelendi, 26 Aralık 2026; bütün liste `QUESTIONS.md`, "Enstitü".)
- *Danışmana:* Düzenek olmazsa benzetim tezi kabul edilir mi? (Özgünlüğü `OZGUNLUK.md` içinde zayıf.) Bütçe ve
  laboratuvar donanımı ne? Taslaklara dönüş ne kadar sürer?

## B. Yalnızca benzetimle yayın adayları

Tasarımlar: D2 yükselteci hesaba katmayan, D3 hesaba katan doğrusal ön kodlayıcı; D2c kırpmalı D2; D4 sabit zarflı
bloklar. EVM kuralı kullanıcıda %17,5'tir; bu, QPSK'nin sınırıdır. Kullanıcı simgeleri ise **Gauss dağılımlıdır**;
aksi yazılmadıkça aşağıdaki sayıların hepsi Gauss simgelerledir. QPSK ile neyin değiştiği B.3'te.
Okuma düzeyleri okuma kayıtlarına ve notlara aittir; bu çalışmaların hiçbirini siz henüz okumadınız. Bütün özgünlük
ifadeleri geçicidir. Hafta değerleri haftada 10 saat içindir.

### B.1 Beş aday

**(a) Tespit haritası.**
- *İddia (değerlendirildiği hâliyle):* S bandında D4, en düşük hedefler dışında daha çok aydınlatır, ama yalnızca
  kullanıcı verisini bilen ve referans anteni olmayan alıcı D3 ile daha iyi tespit eder.
- *Tutan (Gauss simgelerle):* Ana S durumunda, uyduya doğru 0 dBi'de D4 on bir hedefte 1,5–4,0 dB geride. Yayın
  sınırlı on S durumunda (hepsinde aynı göreli kullanıcı yerleşimi) 75 hedefin 71'inde en az 0,5 dB geride. İki kullanıcılı
  durumda (`s8_nadir_p2_k2`) 3,70 ve 8,00 dB hedeflerinde sıra terstir: D4 4,8 ve 7,0 dB önde, çünkü doğrusal
  tasarımların algılama akışlarını kullanıcı verisi açıklamaz (`DETECTION_MODEL.md`, Bölüm 9). Ana S durumunda, −9,79 dB ve
  üstündeki hedeflerde 1,5–4 dBi'lik referans anteni ya da yükselteç girişlerinin bilinmesi D4'ü yeniden öne
  geçirir; en düşük hedefte (−14,79 dB) anten bunu sağlamaz.
- *Tutmayan:* **İddianın merkezi QPSK ile hiçbir hedefte tutmuyor (DEC-53, B.3).** Ana S durumunda, uyduya doğru 0
  dBi'de, karşılaştırılan 11 hedefin hiçbirinde D3 önde değil (önde: en az 0,5 dB). 10 dBi'de D3 yalnızca 1,71 dB ve
  üstündeki altı hedefte önde kalıyor, ama +7,5 … +8,9 dB yerine +1,5 … +3,3 dB ile. İddia bugünkü hâliyle bu yüzden
  yalnızca Gauss simgeler için yazılabilir.
- *Ayrıca:* Dört tasarımın haritası değil, doğrusal ile sabit zarfın karşılaştırmasıdır. En düşük hedeflerde
  kazanan, D4'ün tohumuna ya da "eşit"in "en az" okunmasına bağlı. Ku bandında Gauss simgelerle de benzer bir dönüş
  yok.
- *En zayıf nokta:* Sonuç kullanıcı simgelerinin alfabesine bağlı. Alıcı da yapay görünebilir: veriyi biliyor, ama
  birkaç dBi'lik anteni yok.
- *En yakın çalışma:* Searle vd. 2024; Liu, Li, Himed 2015 (ikisi de yalnızca özet).
- *Ek iş:* 9–12 hafta (konferans ya da kısa makale). Tahmin alfabe kontrolünden önce yapıldı; iddianın yeniden
  yazılması içinde değil.

**(b) Hangi verici kuralı bağlıyor?**
- *İddia:* EVM kuralı bağladığında yükselteci hesaba katmak aydınlatma kazandırır; aynı hedeflerde kural olmayınca
  kazanç neredeyse yoktur.
- *Tutan:* D3 − D2, kuralın bağladığı hedeflerde ana Ku durumunda 0,25–1,40 dB, ana S durumunda 0,20–1,06 dB. Kural
  olmadan, bağladığı hedeflerde en çok 0,17 dB (iki Ku durumu) ve 0,03 dB (on S durumu); bu eşleşme Ku'da tam değil,
  ölçülen SINDR 0,53 dB'ye kadar ayrılıyor.
- *Tutmayan:* "S'de sızıntı, Ku'da EVM" ayrımı yanlış; EVM, S'de de D2'yi 11 hedefin 6'sında durduruyor. Ku'da 1 dB
  kazanç yalnızca 5,94 dB hedefine kadar var. İki kullanıcılı S durumunun bir hedefinde kural bağlamadan da 1,73 dB
  var.
- *En zayıf nokta:* Kazanç, D2'nin zayıflığını ve D3'ün daha çok yükselteç gücü kullanmasını ölçüyor olabilir
  (G1: denenen güçlendirmeler D2'yi en çok 0,09 dB iyileştirdi). DC yükü 0,60'ta sınırlanınca ana Ku durumunda (s = 2)
  en çok 0,43 dB kalıyor; bu değer D2'nin yükünün 0,58'de kaldığı en düşük hedeftedir. D2'nin gerçek
  yükünde kapının üç hedefinde ortanca 0,02 / 0,00 / 0,00 dB (DEC-59).
- *En yakın çalışma:* Mollén vd. 2016, Kant vd. 2022, Qureshi vd. 2026 (ön baskıların tam metni); Aghdam vd. 2020
  (tam metin). Bir değerlendirme atlanmış bir çalışma ekledi: Lund öğrenci tezi, 2026 (metni
  okundu, şekiller görülmedi; ana cümle orada yok; kayıt: `literature/records/lund2026.md`; öğrenci henüz okumadı,
  gönderimden önce okumalı).
- *QPSK ile (B.3):* Ku'da düşük ve orta hedeflerde kazanç kalıyor: kapının üç hedefinde (2,44 / 4,44 / 5,94 dB) en az
  2,17 / 1,05 / 1,09 dB. Daha yüksek Ku hedeflerinde düzenli değil. S'de 1,71 dB ve üstünde kazanç yok.
- *Kapı (DEC-51, DEC-56):* G1 tuttu, G3 tutmadı (B.4). Aday, dar bir örnek çalışma olarak ayakta kaldı.
- *Ek iş:* 10–14 hafta; bir değerlendirme 12–16 diyor.

**(c) Kullanıcıdaki EVM kuralı, algılama yönündeki hatayı sınırlamıyor.**
- *İddia:* D4 her kullanıcıda kurala uyarken, algılama yönünde verinin açıklayamadığı pay büyük kalır.
- *Tutan:* Gauss simgelerle, 12 durumun 92 kaydında hata en az %36,4, ortanca %41,5.
- *Tutmayan:* Genel hâli. Alfabe kontrolünde (B.3) QPSK ile hata, iki ana durumun karşılaştırılan 21 hedefinin
  hepsinde ve üç tohumda %9,1–15,4, yani sınırın altında; aynı noktalarda Gauss simgelerle %35,9–46,9. Çözümlemenin kendi tek seferlik denemesinde, algılama
  yönüne yakın kullanıcı olmayan dört rastgele yerleşimde ise QPSK ile de hata %22–80 (yinelenmedi). Gauss simgelerle
  D3 de Ku bandında kullanıcı EVM'sini aşıyor. 10 dBi referans anteniyle tespit kaybı 0,4 dB'ye iniyor.
- *En zayıf nokta:* Sayı, Gauss simge ile QPSK sınırının birleşimine bağlı; QPSK simge ile QPSK sınırı birlikte
  alınınca, kontrol edilen yerleşimde iddia hiçbir hedefte tutmuyor.
- *En yakın çalışma:* Su vd. 2022 (kısmen okundu, depoda okuma kaydı yok); Larsson ve Van der Perre 2018 (tam
  metin).
- *Ek iş:* Ayrı makale 9–12 hafta; (a) ya da (d) içinde bölüm olarak 3–4 hafta.

**(d) Çare olarak algılama yönünde dalga biçimi sadakati kısıtı.**
- *İddia:* D4'e böyle bir taban konursa veriyi bilen alıcıda en iyi doğrusal ya da kırpmalı tasarımı en az 0,5 dB
  geçer.
- *Tutan:* Taban, D4'ün kaybının çoğunu geri alıyor (3,21 dB hedefinde 3,6 dB'nin yaklaşık 2,6'sını).
- *Tutmayan:* Asıl iddia. Denenen noktalarda D4 S bandında 1,0, yaklaşık 0,5 ve 1,4 dB geride kaldı; Ku'da kısıt
  0,47 dB kaybettirdi. Bu bir ön denemedir: tek yerleşim, tek tohum.
- *En zayıf nokta:* D3'ü kullanmak ya da alıcıya hüzme sinyalini vermek daha iyi.
- *En yakın çalışma:* Tang ve Stoica 2022 (kısmen okundu); Zhang, Zhao, Liu 2024 (yalnızca özet). İkisinin de depoda
  okuma kaydı yok.
- *Ek iş:* Ayrı makale 12–18 hafta (önerilmiyor); olumsuz sonuç bölümü 3–5 hafta.

**(e) İzinli güç oranı, sabit zarfın üstünlüğünü ne zaman öngörmüyor? (yeni aday)**
- *İddia:* EVM kuralı bağladığında D4 − D3 farkı, izin verilen çıkış güçlerinin oranını izlemez; yayılan güç ile
  dizi kazancı farkının toplamıdır.
- *Tutan:* İzinli oran S'de 1,84, Ku'da 0,26 dB; darbe biçimlendirmeden sonraki fark ise düşük ve orta hızda S'de
  +0,53 / +0,94, Ku'da +0,40 / +0,73 dB. Bu, çalışmanın kendi eski iddiasını (D) düzeltir.
- *Tutmayan:* İki terime ayırma tanım gereği doğrudur, tek başına bulgu değildir (üç değerlendirme de belirtiyor);
  içerik, terimlerin nasıl değiştiğindedir. "İki bantta aynı üstünlük" de sonuç değil: aradaki fark düşük hızda
  0,13 dB, orta hızda 0,22 dB. Düşük hızdaki, D4'ün düşük hedeflerdeki tohum yayılımının (0,22–0,39 dB) içinde. Orta hızdaki
  0,22 dB de yayılımdan belirgin büyük değil: orta hıza en yakın hedeflerde D4'ün yayılımı S'de (1,71 dB) 0,16 dB,
  Ku'da (4,44 dB) cephenin aldığı tasarımda 0,21 dB, o hedefin kendi tasarımlarında 0,37 dB (B.3). Dizi kazancı kaybının nedeni gösterilmedi.
- *QPSK ile (B.3):* Aynı SINDR hedefinde D4 − D3, D3'ün QPSK için denenen en parlak çeşidine karşı, S bandında 11
  hedefin hepsinde +0,8 … +2,1 dB. Ku bandında en düşük üç hedefte negatif (−0,5 … −0,2 dB), 2,44 ve 4,44 dB'de +0,1 …
  +0,2 dB, 5,94 dB'den başlayarak +0,5 … +0,7 dB. Bu değerler şu sınırlarla okunmalı:
  - Karşılaştırma eşit SINDR hedefindedir, eşit hızda değil. QPSK cephesi hesaplanmadı.
  - D3 yalnızca Ku bandında, beş hedefte ayrıca yeniden arandı; S bandında aranmadı.
  - 4,44 dB'deki +0,2 dB bu aramanın D3'üyledir; yalnızca yeniden ayarlanan D3 ile fark +0,9 dB. −4,56 dB'deki negatif
    işaret de bu aramadan geliyor: yalnızca yeniden ayarlanan D3 ile −0,2 … +0,1 dB. 2,44 dB'de ek arama yok; küçük fark
    (+0,1 dB) orada da var.
  - Sonuç: bu D3 seçenekleriyle ve aynı hedefte iki bant farklı görünüyor. QPSK'li doğrusal sinyallerin izinli güç oranı
    hesaplanmadı; iddia QPSK için sınanmış değil.
- *En zayıf nokta:* D4'ün EVM'si kullanıcılar arası girişimi sayıyor, doğrusal tasarımlarınki saymıyor. Sayılar
  simge alfabesine bağlı.
- *En yakın çalışma:* Mollén vd. 2016 (ön baskının tam metni); Brihuega vd. 2018 (arXiv tam metni); Tsinos vd. 2020
  (yalnızca özet ve bir derlemeden bölümler).
- *Kapı (DEC-51, DEC-56):* G2 tutmadı (B.4). Aday yayılan güç terimine indi ve tek başına makale taşımıyor. Yukarıdaki
  "dizi kazancı kaybı" saklanan yerleşime özgüdür.
- *Ek iş:* 9–13 hafta; (b) yapılırsa ikisi tek makale olmalı.

### B.2 Üç değerlendirme

Puanlar sırayla I / II / III; yüksek olan iyi, ölçek kaynakta tanımlı değil. Hepsi alfabe kontrolü bitmeden verildi
ve değiştirilmedi.

| Aday | Özgünlük | Savunulabilirlik | Yapılabilirlik | Teze değeri |
|---|---|---|---|---|
| (a) | 4 / 4 / 3,5 | 3,5 / 5,5 / 4 | 6 / 6,5 / 6 | 6 / 7,5 / 5,5 |
| (b) | 4 / 4 / 4 | 6 / 5 / 5,5 | 6,5 / 4,5 / 7 | 7 / 6,5 / 7 |
| (c) | 3 / 4 / 2,5 | 3,5 / 5 / 4 | 7 / 6 / 6,5 | 4,5 / 6 / 4,5 |
| (d) | 2 / 2,5 / 1,5 | 2 / 3 / 2,5 | 4 / 4,5 / 5 | 2,5 / 3,5 / 2 |
| (e) | 3,5 / 3,5 / 4 | 3,5 / 4 / 5 | 6 / 5 / 6,5 | 5,5 / 5,5 / 7 |

| Değerlendirme | Sıralama |
|---|---|
| I | (b), (a), (e), (c), (d) |
| II | (a) [(c) açıklaması, (d) olumsuz sonucu olarak], (b), (c), (e), (d) |
| III | (b) + (e) birlikte, (e), (a), (c), (d) |

**Anlaştıkları:** özgünlük hiçbirinde 4'ün üstünde değil; (d) sonda. **Ayrıldıkları:** I ve III (b)'yi, II (a)'yı
öne koyuyor. II, (b)'yi yeni çözücü işi yüzünden pahalı, III ise kodunu hazır buluyor. Alfabenin etkisinde de
ayrılıyorlardı; kontrolün sonucu B.3'te.

### B.3 Simge alfabesi: kontrolün sonucu ve değerlendirmelerin kendi denemeleri

**Kontrol bitti (DEC-48, DEC-53; `results/c3/alphabet/ALPHABET.md`).** İki ana durum, üçer tohum; S bandında 11, Ku
bandında 10 hedef. S 7,01 dB ile Ku 10,94 ve 11,44 dB karşılaştırılamadı, çünkü saklanan cephede orada D3 yok. D4 QPSK
simgelerle, saklanan cepheleri üreten işlevle yeniden tasarlandı. D2 ve D3 QPSK akışlarıyla sürüldü: önce değişmeden,
sonra yeniden ayarlanarak. Ku bandında beş hedefte D3 ayrıca yeniden arandı. Bunların birinde, 7,44 dB'de, arama sonuca
ilk bakıştan sonra genişletildi; bu D3'ün lehinedir ve başka hedefi değiştirmedi. Aynı yol Gauss simgelerle saklanan
kayıtları 0,00002 dB içinde veriyor.

Yalnızca kullanıcı verisini bilen ve referans anteni olmayan alıcı, tespit oranında D3 − D4 [dB], üç tohumun aralığı.
QPSK sütunu D3'ün denenen, hedefi ve kuralı tutan en iyi çeşidiyledir. 0,5 dB'den küçük fark ayırt edilmiş sayılmaz. Ku
bandında 10 dBi aynı sonucu veriyor.

| Durum, uyduya doğru kazanç | Hedef [dB] | Gauss simgeler | QPSK | Sonuç |
|---|---|---|---|---|
| S bandı, 0 dBi | 11 hedefin hepsi | +1,4 … +4,0 | −1,3 … −0,2 | D3 hiçbirinde önde değil |
| S bandı, 10 dBi | 1,71 ve üstü (6 hedef) | +7,5 … +8,9 | +1,5 … +3,3 | D3 hepsinde önde |
| S bandı, 10 dBi | −0,29 ve altı (5 hedef) | +6,2 … +8,2 | −1,0 … +0,4 | D3 hiçbirinde önde değil |
| Ku bandı, 0 dBi | −9,56 | +0,6 … +1,0 | +0,3 … +0,5 | ayırt edilmiyor |
| Ku bandı, 0 dBi | öbür 9 hedef | −1,3 … +0,4 | −0,7 … +0,4 | D3 iki alfabede de önde değil |

- **Kesin olan** D3'ün QPSK ile 0 dBi'de önde olmadığıdır. D4'ün üstünlüğü S bandında beş hedefte (−14,79; −9,79; 1,71;
  5,21; 6,01 dB), Ku bandında 5,94 dB ve üstündeki beş hedefte 0,5 dB sınırına yakın; D4'ün önde olduğu orada kesin
  değil. S bandında 3,21 ve 4,21 dB'de D4 yalnızca 0,2–0,3 dB önde; iki tasarım orada ayırt edilemiyor.
- **Verideki neden.** Kullanıcı verisi, D4'ün algılama yönündeki dalga biçiminin Gauss simgelerle 0,82–0,89'unu,
  QPSK ile 0,98–0,99'unu açıklıyor.
- **(a) için anlamı.** Merkezdeki iddia bugünkü hâliyle yalnızca Gauss simgelerle geçerli. QPSK ile kalan: güçlü
  doğrudan yolda (10 dBi), S bandında 1,71 dB ve üstündeki altı hedefte D3'ün daha küçük bir üstünlüğü. Bu bir eşik
  gibi duruyor: altındaki beş hedefin hiçbirinde kalmıyor. Bunun ayrı bir iddia olup olamayacağı değerlendirilmedi.
- **(c) ve (e) için anlamı.** B.1'de, kendi maddelerinde.
- **(b) için.** D3 − D2 aydınlatma farkı da alfabeyle değişiyor (darbe biçimlendirmeden sonra; ikisi de QPSK için
  yeniden ayarlı; `alphabet.json` içinden hesaplandı).
  - *S bandı.* Beş düşük hedefte 0,4 … 1,1 dB yerine 0,2 … 0,9 dB. 1,71 dB ve üstünde 0,0 dB (Gauss ile en çok 0,2).
  - *Ku bandı, 5,94 dB'ye kadar altı hedef.* Kalıyor ya da büyüyor: Gauss ile 0,90 … 1,44 dB, QPSK ile 1,05 … 2,95 dB.
    Kapının üç orta hedefi bunların içinde.
  - *Ku bandı, üstü.* Düzenli değil: 7,44 / 8,44 / 9,44 / 10,24 dB'de Gauss ile 0,7 / 0,5 / 0,2 / 0,0, QPSK ile 0,0 / 0,5 /
    −0,1 / +0,8 dB. 7,44 dB'deki 0,0'ın nedeni, orada D3'ün de hedefi 1,8 dB aşması; genişletilen aramanın D3'üyle +0,7.
  - *Uyarı.* Bunlar aynı hedefteki değerlerdir, eşit hızdaki ya da eşit SINDR'daki değil. D2 her bandın en düşük
    hedefini 9 dB'den fazla aşıyor. QPSK ile 0,3 dB'den büyük öbür aşmalar:
    - Ku −4,56 dB'de 4,9; −0,56 ve 2,44 dB'de 0,7; 7,44 dB'de 1,9; 8,44 dB'de 0,4; 10,24 dB'de 0,7 dB.
    - S −9,79 dB'de 8,7; −5,79 dB'de 4,5; −2,79 dB'de 1,9; −0,29 dB'de 0,5 dB.

    Ku'da beş hedefte yalnızca D3 ayrıca yeniden arandı; 7,44 dB için ayrıca verilen değer dışında o arama bu sayılarda
    yok.
- **D4'ün tohum yayılımı.** Kontrol D4'ü Gauss simgelerle her hedefte üç tohumla da yaptı. Karşılaştırılan ve
  0 dB'nin üstündeki hedeflerde, cephenin aldığı tasarımda yayılım S'de 0,07–0,16, Ku'da 0,05–0,21 dB; Ku 4,44 dB'nin
  kendi tasarımlarında 0,37 dB. S −2,79 ve −0,29 dB'de 0,19 ve 0,17 dB. (e)'nin iki bant arasındaki orta
  hız farkı (0,22 dB) bununla aynı büyüklükte.
- **Kapsam dışı.** Öbür 12 cephe, başka yerleşimler, 16QAM, D2c, baştan QPSK için tasarlanmış bir D3 ve çok taşıyıcılı sinyal. OFDM'in
  zaman örnekleri Gauss dağılımına yakındır; QPSK değerleri bir OFDM aşağı bağlantısına taşınamaz. QPSK'nin taşıdığı
  hız çalışmanın `log2(1 + SINDR)` hızının altındadır ve 2 bit/s/Hz'i geçemez.

**Değerlendirmelerin kendi denemeleri.** Aşağıdakiler kontrolden önce yapılmış tek seferlik denemelerdir, çalışmanın
sonucu değildir: tek tohum, 256 simgelik tek blok, yeniden ayarlama yok. Kontrolün yinelediği yerde kontrolün değeri
yazılıdır; ötekiler yinelenmedi.

- **Tespit sırası (I ve III).** Ana S yerleşimi, 1,71 dB hedefi, yalnızca veriyi bilen alıcı, 0 dBi, yalnızca D4'te
  QPSK: D4 − D3 yaklaşık −3,8 dB'den +1,6 dB'ye geçti. Kontrol bu karşılaştırmada aynı değeri buldu (+1,6 … +1,7
  dB); D3 de QPSK ile sürülünce +0,6 … +0,9 dB'ye iniyor.
- **Yerleşim (I).** Altı yerleşimin ikisinde D4, yalnızca D4'te QPSK ile de geride kaldı. Yinelenmedi.
- **OFDM karşı görüşü (II).** QPSK'yi OFDM benzeri bir dalga biçimiyle (çevrimsel önek yok) taşıyan denemede
  algılama yönündeki hata %39,9 (Gauss %41,3), kullanıcı EVM'si %17,7 ile sınırın biraz üstünde. II bu yüzden standart
  için Gauss durumunu geçerli sayıyor; tespit hesaplanmadı. Yinelenmedi.
- **(b) için QPSK (I).** Yeniden tasarlamadan ölçeklenen D2 ve D3'te fark Ku'da (2,44 dB hedefi) yaklaşık 2 dB, S'de
  (−5,79 dB hedefi) yaklaşık 1,2 dB. Eleman başına sürüş sınırı uygulanmadığı için Ku değeri iyimser. Bu iki hedef
  artık kontrolde: ikisi de QPSK için yeniden ayarlanınca fark Ku'da +2,2 … +2,3, S'de +0,7 dB.
- **(e) için QPSK (I ve III).** Ana S yerleşiminde, 1,71 dB hedefinde D4 QPSK ile Gauss simgelere göre yaklaşık 0,9
  dB daha çok aydınlattı; kontrolde aynı hedefte +0,7 … +0,8 dB. I'e göre hedefe yakın kullanıcısı olan bir başka
  yerleşimde artış 1,1 dB, düşük korelasyonlu dört yerleşimde 0,1 dB içinde (yinelenmedi).

Tespit sırası hakkındaki her cümle "Gauss kullanıcı simgeleriyle, bu yerleşimde" koşulunu ve QPSK sonucunu taşımalı
(DEC-48). **Karar (DEC-51):** Gauss simgeler ana durum olarak kalıyor; QPSK iki ana duruma eklendi (`QUESTIONS.md`,
A12). Koşu bitti ve yukarıdaki tablo karşılaştırılan bütün hedefleri gösterir (DEC-53).

**Bütün hedeflerle adaylar nasıl okunuyor?** Üç hedefin sonucuna göre değişen:

| Aday | Değişen |
|---|---|
| (a) | Daha zayıf: merkezdeki iddia QPSK ile S bandındaki 11 hedefin hiçbirinde tutmuyor. Kalan bölüm artık sınırlı ve belirli: S bandında, 10 dBi'de, 1,71 dB ve üstü |
| (b) | Ku'da kapının üç hedefinde kazanç QPSK ile de var. S'de 1,71 dB ve üstünde yok. Ku'da 7,44 dB ve üstünde düzenli değil. Eşit DC güç sonucu (G3) aynı kalıyor |
| (c) | Daha zayıf: QPSK ile hata 21 hedefin hepsinde sınırın altında |
| (e) | Daha zayıf. Değerler aynı hedeftedir, eşit hızda değil. Ku'da 4,44 dB'de D4'ün üstünlüğü, ayrıca yeniden aranan D3'e karşı +0,2 dB, yalnızca yeniden ayarlanana karşı +0,9 dB; 2,44 dB'de ek arama olmadan +0,1 dB. En düşük üç Ku hedefinde D4 geride (Gauss ile yalnızca en düşüğünde); −4,56 dB'de bu, ayrıca yeniden aranan D3'e karşıdır. S'de +0,8 … +2,1 dB kalıyor; orada D3 ayrıca aranmadı. QPSK ile, bu D3 seçenekleriyle ve aynı hedefte iki bant farklı görünüyor; QPSK cephesi hesaplanmadı |

### B.4 Karar, kapı ve o günkü seçenekler

**Karar (DEC-51, 25 Aralık 2026).** Yalnızca benzetime dayanan bir makale, tezin tesliminden önce denenecek. Hangi
adayın geliştirileceği ve nereye gönderileceği danışmanla seçilecek. Aşağıdaki 4. seçenekteki kapı açıldı; (b) ve (e)
için geçerlidir.

**Kapı.** Koşullar hesaptan önce yazıldı ve sonuç görüldükten sonra değiştirilmez.

- *Nerede:* ana Ku bandı durumunun üç orta hedefi: 2,437, 4,437 ve 5,937 dB SINDR (kullanıcıdaki sinyalin girişim,
  bozulma ve gürültü toplamına oranı).
- *Yerleşim:* beş kullanıcı yerleşimi: saklanan yerleşim ve önceden sabitlenen tek bir tohumdan çekilen dört yerleşim.
- *Simge:* kararı Gauss simgeler verir; QPSK sonucu yanında yazılır.

| Koşul | Ne sınanıyor | Ne zaman tutar | Durum |
|---|---|---|---|
| G1 | D2 yeterince güçlü bir rakip miydi? D2'ye kullanıcı başına güç ayarı, elemanlara eşit olmayan sürüş ve yalnızca tek bir bozulma düzeyi bilen bir çeşit ekleniyor | D3'ün bunların en iyisine göre aydınlatma üstünlüğü, yerleşimler üzerinden ortanca olarak, üç hedefin her birinde en az 0,5 dB ise (yükselteçler verilmiş, DC güç sınırı yok) | **Tuttu:** +1,50 / +1,32 / +1,14 dB |
| G2 | D4'ün kaybı yalnızca hata hesabının farkından mı geliyor? D3 ve D4 aynı biçimde tanımlanmış hata vektörü büyüklüğüyle (EVM) karşılaştırılıyor | D4, orta hedeflerde D3'e göre hâlâ en az 0,5 dB dizi kazancı (eleman sinyallerinin hedef yönünde eşevreli toplanmasından gelen kazanç) kaybediyorsa | **Tutmadı:** ortanca kayıp, girişim hata sayılınca 0,06 / −0,15 / −0,11 dB, sayılmayınca −0,16 / −0,05 / −0,27 dB |
| G3 | D3'ün üstünlüğü eşit DC güçte (yükselteçlerin kaynaktan çektiği güç) kalıyor mu? | – | **Tutmadı.** Saklanan cephelerden biliniyordu |

G3'ün sayıları (ana Ku durumu, D3 − D2 aydınlatma farkı, simge hızında, aynı hedefte; saklanan kayıtlardan burada
yeniden hesaplandı). DC yükü, elemanların ortalama çıkış genliğinin doyum genliğine oranıdır:

| Hedef [dB] | DC sınırı yok | DC yükü en çok 0,60 |
|---|---|---|
| 2,437 | 1,25 dB | 0,01 dB |
| 4,437 | 1,16 dB | 0,00 dB |
| 5,937 | 1,00 dB | 0,00 dB |

Bu sınırla ana Ku durumunun hiçbir hedefinde fark 0,43 dB'yi geçmiyor (en büyüğü en düşük hedefte, −9,563 dB). Öbür Ku
durumu (s = 3) DC sınırıyla koşulmadı.

**G3'ün sonucu.** Hiçbir metin, Ku bandında eşit DC güçte yükselteci hesaba katan tasarımın kazandırdığını söyleyemez.
Kalabilecek tek cümle, verilmiş yükselteçler ve DC sınırı olmadan yazılandır; o cümleyi G1 destekliyor.

Bu sonuç %17,5'lik EVM sınırı içindir. %12,5'lik sınırla (16QAM) aynı DC sınırında fark üç orta hedefte 0,89 / 0,68 /
0,44 dB'dir, ama orada D2 daha az güç çeker (DC yükü 0,53–0,56; D3'te 0,60). Eşit yük için yapılan ara değer tahmini
farkı en çok yaklaşık 0,2 dB veriyor; kesin sayı için D3'ün D2'nin yüküyle yeniden koşulması gerekir.

**G1 ve G2'nin sonucu (DEC-56).** Betikler `scripts/c3_gate_baselines.py` ve `scripts/c3_gate_accounting.py`; raporlar
`results/c3/gate/G1.md` ve `G2.md`. Aralık olarak verilmeyen sayılar, üç hedefte (2,437 / 4,437 / 5,937 dB) beş
yerleşimin ortancasıdır; G1 simge hızında, G2 darbe biçimlendirmeden sonradır.

- *G1 tuttu.* D3, denenen D2 çeşitlerinin en iyisinden +1,50 / +1,32 / +1,14 dB daha çok aydınlatıyor. 15 noktanın
  hepsinde fark +0,97 ile +2,17 dB arasında. Eklenen serbestlikler D2'yi en çok 0,09 dB iyileştirdi. Koşulları:
  yükselteçler verilmiş, DC gücüne sınır yok, Gauss simgeler, %17,5 EVM sınırı, ana Ku durumunun üç orta hedefi. D3 %23–46 daha çok DC gücü çekiyor; birim DC gücü başına
  kazanç +0,17 / +0,10 / +0,09 dB. QPSK ile, tasarımlar QPSK'ye göre yenilenmeden: +1,64 / +1,29 / +1,04 dB.
- *G2 tutmadı.* D4'ün dizi kazancı kaybı, girişim iki tasarımda da hata sayılınca 0,06 / −0,15 / −0,11 dB, ikisinde de
  sayılmayınca −0,16 / −0,05 / −0,27 dB. İşaret yerleşimle değişiyor: 15 noktanın 8'inde (öbür tanımla 9'unda) dizi
  kazancı D4'te daha yüksek. Hiçbir metin sabit zarfın dizi kazancı kaybettirdiğini söyleyemez.
- *Kalan güç terimi de sabit değil.* D4, D3'ten yerleşime ve hedefe göre +0,36 ile +1,74 dB daha çok güç yayıyor
  (Gauss). QPSK ile, beş yerleşimde, fark −0,33 ile +0,70 dB arasında. QPSK ile dizi kazancı her yerleşimde ve
  hedefte D4'te daha yüksek (0,14–0,74 dB); bu okuma karara girmiyor.
- *Yan sonuç.* Üç hedefte ve beş yerleşimde aydınlatma sırası değişmedi: D4, D3'ten +0,58 ile +2,17 dB (çalışmanın kendi
  tanımlarıyla), D3 de D2'den +1,0 ile +2,2 dB önde (Gauss).

**Sınanan altıncı aday (f): elendi.** İddia şuydu: "Yükselteci hesaba katmak eşit DC güçte bir şey kazandırmaz;
yalnızca kurulu gücün daha çoğunu kullanmayı sağlar." Saklanan sonuçlarla sınandı, ardından ayrı bir çürütme denemesi
yapıldı. Ayrı makale olmamasının nedenleri:

- *Büyük ölçüde modelin kendisinden geliyor.* Görüş hattında, B sınıfı yükselteçte hem DC yükü hem aydınlatma eleman
  genliklerinin toplamına bağlıdır. EVM kuralının D2'yi durdurmadığı 38 noktanın 16'sında kazanılabilecek pay zaten
  0,1 dB'nin altında.
- *Genel olarak doğru değil.* Ana S durumunda düşük hedeflerde eşit DC yükünde 0,55 dB'ye, 50 derecelik hücrede 1,41 dB'ye
  varan üstünlük kalıyor. Bu istisna zaten (b)'nin konusudur.
- *Özü yayımlanmış görünüyor.* Peschiera ve Rottenberg (arXiv 2206.03936, 2022) görüş hattında güç tüketimi kazancının
  yaklaşık 1, yani "kazanç yok" olduğunu bildiriyor (yalnızca ilgili bölümleri okundu; aday okumadan alıntılanmaz).

Tezde koşullu bir paragraf olarak kullanılabilir.

**Önceden yazılan sonuçlar.** G1 tutmazsa (b) tezin bir bölümü olarak kalacaktı; tuttu. G2 tutmazsa (e), yayılan güç
terimine inecekti; tutmadı ve indi. Tutmayan koşul olduğu gibi yazılır.

**Göndermenin koşulları.** Aday, alıntılanan çalışmaları tam metin okumuş olmalı. Danışman, seçilen makale
konusunu, iddiayı ve yeri onaylamalı. Yayının yazar kuralları (araç beyanı dahil) okunup uygulanmalı. Bunların hiçbiri henüz yapılmadı.

**Karardan önceki öneriler (24 Aralık).** Üç öneri alfabe kontrolü bitmeden yazıldı:

- **I:** Şimdi hiçbiri; ileride erken bir kapının ardından (e) destekli (b). (a) bugünkü hâliyle seçilmemeli.
- **II:** Ayrı makaleye bağlanmamalı; (a) üzerine kurulu, (c) ve (d)'yi içeren tek bir tespit çalışması, erken durma
  noktasıyla.
- **III:** Şimdi hiçbiri. (b) + (e) benzetim bölümünün ana çizgisi olsun; makale kararı kısa bir kapıdan sonra
  verilsin.

| Seçenek | Bedeli (haftada 10 saat) | Ne getirir, ne götürür |
|---|---|---|
| 1. Şimdi hiçbirini seçmemek | Ek süre yok | Ölçüme zaman kalır; K8 açık kalır |
| 2. (b) + (e), benzetim bölümünün ana çizgisi | Bölüm takvimde var (olası 28 saat); ek süre verilmedi | Ölçülen izinli gücü sistem sonucuna bağlar; makale sözü vermez |
| 3. (a) üzerine birleşik tespit çalışması | Tez için yaklaşık 5 hafta; konferans makalesi için 5–7 hafta daha (kontrolden önceki tahmin) | Ölçümün yankı bölümüne öngörü verir; 2. haftanın sonunda okumayla durabilir. (a)'nın iddiası önce yeniden yazılmalı: QPSK ile tutmuyor |
| 4. Söz vermeden önce kapı | III: 2–3 hafta. I: (b) kapısı yaklaşık 2 hafta (ondan önce istediği alfabe kontrolü, 1–2 hafta, yapıldı) | Daha güçlü D2 karşısında Ku'da orta hedeflerde 0,5 dB'den azı kalırsa (b) tez bölümü olarak kalır |

Bu haftalar çekirdek tezin süresinden gider.

**O günkü öneri (24 Aralık).** 1 ve 2'yi birlikte seçmek; (a)'yı bugünkü hâliyle aday saymamak ve tespit
sonucunu benzetim bölümünde Gauss koşulu ve QPSK sonucuyla birlikte vermek; 4'ün kapısını yalnızca ölçüm takvimi izin
verirse açmak. DEC-51 bundan ayrıldı: makale teslimden önce denenecek ve kapı hesaplandı. (b) ve (e)'nin
B.1'deki sayıları Gauss simgelerledir (B.3).
