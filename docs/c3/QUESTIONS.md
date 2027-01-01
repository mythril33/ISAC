# C3 — Sorular, kararlar ve kontrol listesi

Durum: 25 Aralık 2026 (DEC-53). Bu dosya adaya ve danışmana yöneliktir. Beş bölümü var: yanıtlanan sorular K1–K10
(Bölüm 1), A1–A12 soruları (Bölüm 2; A6, A7, A10 ve A12 yanıtlandı), yeni sonuçlarda neye bakılacağı (Bölüm 3), genel kontrol
listesi (Bölüm 4) ve bilinen zayıf noktalar (Bölüm 5). Kararların tam metni karar kaydındadır:
`docs/thesis-audit/DECISION_LOG.md`.

Sonuçlar 24 Aralık 2026'da biten tam koşudandır (tohum 20261222). Burada yalnızca bir kararı anlamak için
gereken sayılar yazılıdır; tamamı `results/c3/RESULTS_NOTES.md` (yorum) ve `results/c3/RESULTS.md` (tablolar)
içindedir.

**Sayıların durumu.** Koşunun ve ondan üretilen raporların bağımsız kontrolü 24 Aralık'ta bitti (DEC-45): dokuz
kontrol, her birinin ardından bulguları çürütmeye çalışan ikinci bir kontrol; 59 bulgunun 45'i doğrulandı, 13'ü
kısmen doğrulandı, 1'i çürütüldü, ikinci kontroller 51 madde daha buldu. Saklanan kayıtlarda hata bulunmadı.
Cephelerin düşük hız ucundaki okuma değişti (DEC-44). Bulgular raporlara ve belgelere uygulandı; bu sırada hiçbir
raporlanan fark değişmedi, karar kaydının birkaç cümlesi düzeltildi (DEC-46). Üretilen makale metni ile
`RESULTS_NOTES.md` da düzeltildi (DEC-47). Ayrı bir kontrol, tespitte D3 ile D4'ün sırasının kullanıcı simgelerinin
alfabesine bağlı olduğunu gösterdi (DEC-48, DEC-49; iki ana durumun bütün hedeflerinde DEC-53; A12). Yeniden üretilen metinlerin son tutarlılık okuması bitti ve
bulguları işlendi (DEC-50). 25 Aralık'ta kapsam, C1, yayın ve simge alfabesi hakkındaki dört soru yanıtlandı (DEC-51);
bu, saklanan hiçbir sayıyı değiştirmedi. **Sayılar yine de geçicidir:** hiçbirini siz ya da danışman henüz kontrol etmedi.

## 1. Yanıtlanan sorular (K1–K10)

| Soru | Yanıt | Karar kaydı | Bundan kalan |
|---|---|---|---|
| K1 | Birleşik tez: deneysel çekirdek + düzeltilmiş çalışma (benzetim bölümü) + isteğe bağlı 3GPP sınır tablosu | DEC-32 | Yeni sayılar kararı değiştiriyor mu (A2) |
| K2 | Benzetime tespit modeli eklendi; karşılaştırma eşit kullanıcı SINDR'ında | DEC-32, DEC-43 | Kayıpların türü (A3); 0,5 dB ayırma kuralı (A9); simge alfabesi: yanıtlandı (A12) |
| K3 | İki "eşit DC güç" tanımı yan yana raporlanıyor, hiçbiri asıl ilan edilmiyor | DEC-32 | Faydalı yükte hangisinin geçerli olduğu (isteğe bağlı görüş) |
| K4 | Ana durum S bandı, 20 MHz, 24 dB; ikinci durum Ku bandı, 100 MHz, 16 dB. Yayın maskesi ve EVM sınırı da kural | DEC-32, DEC-34, DEC-36 | 16QAM duyarlılığı makalede ne kadar yer alsın (A8) |
| K5 | Rapp modeli (s = 2 ve s = 3) örnek model olarak kalıyor; daha yumuşak iki eğriyle sınandı, ölçülen yükselteç eğrisiyle yinelenecek | DEC-32, DEC-58, DEC-59 | Ölçüme bağlı (A4) |
| K6 | 5 dB referans geri çekme varsayım olarak kalıyor; 3 ve 7 dB duyarlılık noktaları koşuldu | DEC-32 | — |
| K7 | Deneysel ayak tezin çekirdeği; ölçüm planlandı, yapılmadı | DEC-28, DEC-32 | Donanım ve plan soruları (A4) |
| K8 | Ölçümü beklemeyen, yalnızca benzetime dayanan bir makale, tezin tesliminden önce denenecek | DEC-32, DEC-51 | Kapının sonucu, aday ve gönderileceği yer (A6; `TAKVIM_VE_YAYIN.md`) |
| K9 | Metinlere beyan eklenmeyecek; okuma düzeyi etiketleri kalıyor | DEC-33 | Kurumun kuralı (A11) |
| K10 | C1, C3'ün ilk yükselteç süpürmesine kadar ara verdi (DEC-32'deki "paralel" yanıtının yerini aldı); issue 7 sekiz kalemlik listeye göre güncellendi; 13 ve 16 açık; PR 32 değiştirilmedi | DEC-33, DEC-51 | Süpürmeden sonra C1 (A10) |

### K1. C3 tez konusu olarak nasıl sürsün? (yanıtlandı, DEC-32)

- **Soru.** Benzetimin bulgusu beklenenden zayıftı; konu bu hâliyle mi sürsün, genişlesin mi, deneysel ayak mı
  eklensin?
- **Yanıt.** Birleşik tez: (1) üç sinyal ailesinin tek bir gerçek yükselteçte, aynı ölçülmüş sızıntı oranında
  izinli gücü ve yankı tespiti; öngörü ölçümden önce yazılır; (2) düzeltilmiş çalışma, benzetim bölümü olarak;
  (3) isteğe bağlı olarak TS 38.108'den bir gereksinim tablosu. Gerekçe ve seçenekler: `OZGUNLUK.md`.
- **Dikkat.** Karar eski senaryonun sayılarıyla verildi. Yeni koşuda ne değiştiği A2'de.
- **Kapsam (DEC-51).** Birleşik tez daraltılmış kapsamla yapılacak: bir küçük yükselteç, iki ana deney, kısa bir yankı
  bölümü, yaklaşık 25 kaynak. Danışmanla kesinleşir (A7).

### K2. Algılama ölçütü "aydınlatma" olarak kalsın mı? (yanıtlandı, DEC-32 ve DEC-43)

- **Yanıt.** Aydınlatma ana ölçüt olarak kalıyor, yanına bir tespit modeli eklendi: hedefin yakınında,
  yerde, işbirliği yapan bir alıcı; doğrudan yolu bastırıp eşevreli bir aralıkta ilişki alıyor. Tanım:
  `DETECTION_MODEL.md`; sonuçlar: `results/c3/detection/DETECTION.md`.
- **Eşit SINDR (DEC-43).** Tespit raporu aynı SINDR hedefi için yapılmış tasarımları karşılaştırır. Sonuç
  raporunun cepheleri ise "en az bu SINDR ile en çok aydınlatma" sorusunu yanıtlar. Bazı hedeflerde, en belirgin
  olarak en düşüklerinde, iki rapor D4 için farklı tasarım gösterebilir (Ku bandında 4,44 dB hedefinde de; fark
  orada 0,18 dB). Aynı şey D2c için de geçerlidir: cephesi düşük hedeflerde kırpmasız D2 tasarımını alır (DEC-44).
  Bu hedeflerdeki tespit değerini kullanan metin, karşılaştırmanın eşit kullanıcı SINDR'ında olduğunu yazmalı ve
  değeri "bu tasarım türünün yapabileceğinin en iyisi" diye sunmamalı.
- **Sıralama hakkında.** Aydınlatmadaki sıra tespitte her zaman korunmuyor: alıcının referansına ve
  doğrudan yolun düzeyine bağlı. Savunulabilir ifade bu iki eksen üzerindeki haritadır; "sabit zarf daha kötü
  algılar" ya da "sıralama tersine döner" denmez (`DETECTION_MODEL.md`, Bölüm 9).
- **Harita Gauss dağılımlı kullanıcı simgeleri içindir (DEC-48, DEC-53).** Yalnızca kullanıcı verisini bilen ve referans
  anteni olmayan alıcıda "D3 D4'ten iyi" sonucu QPSK simgelerle genel olarak tutmuyor. Ana S durumunda, uyduya doğru 0
  dBi'de, karşılaştırılan 11 hedefin hiçbirinde D3 önde değil. 10 dBi'de yalnızca 1,71 dB ve üstündeki altı hedefte önde
  (önde: en az 0,5 dB; QPSK'de D3'ün denenen, hedefi ve kuralı tutan en iyi çeşidiyle). Bu alıcı hakkındaki her cümle
  simge ve anten koşulunu ve QPSK sonucunu taşımalı (A12).
- Tek konumlu (monostatik) yankı hiçbir yerde varsayılmıyor.

### K3. "Eşit DC güç" hangi anlamda? (yanıtlandı, DEC-32)

- **Yanıt.** İki tanım yan yana: (i) yükselteçler aynı, ortalama DC tüketim eşit; (ii) yükselteçler dalga
  biçimine göre yeniden boyutlanır. (ii) için rapor iki kestirim verir; tasarım koşusu yapılmadı.
- **Yeni koşunun gösterdiği** (ana durum, D4 − D3, darbe biçimlendirmeden sonra). (i) altında D4 hesaplanan
  bütün hızlarda geride. (ii)'nin iki kestirimi düşük ve orta hızda da küçük eksi değer veriyor; yüksek hızda
  kestirimler birbirinden ayrılıyor ve orada ne değer ne işaret veriliyor. "İki tanım zıt işaret verir"
  cümlesi (DEC-27) bu koşuda düşük ve orta hız için **geçerli değil**. Bakılacak yer: `RESULTS_NOTES.md`, B5.
- **Kalan (yanıtı şart değil).** Hangi tanımın geçerli olduğu bir faydalı yük sorusudur: bir LEO dizisinde
  bağlayan, yükseltecin tepe gücü mü, ortalama DC güç mü (güneş paneli, ısıl bütçe), ikisi birden mi?
  Deneyiminizle bir yanıtınız varsa iletin.

### K4. Bant, taşıyıcı ve yayın kuralları (yanıtlandı, DEC-32, DEC-34, DEC-36)

- **Standart ne diyor.** Yüklenen TS 38.108 V19.3.0'da LEO sınıfı için komşu kanal sızıntı oranı sınırları:

  | Bant | Tablo | Kanal genişliği | Sınır |
  |---|---|---|---|
  | S bandı (10 GHz altı) | 6.6.3.2-2 | 3–20 MHz | 24 dB |
  | Ku bandı (n248/n247) | 9.7.3.2a-2 | 10–100 MHz | 16 dB |

  Eski senaryo (2 GHz, 30 MHz) bu tabloların hiçbirinde yoktu; 24 dB'yi 30 MHz'e uygulamak bir
  ekstrapolasyondu. O senaryo bırakıldı.
- **Yanıt.** Ana durum: S bandı (2 GHz), 20 MHz kanal, 24 dB. İkinci durum: Ku bandı (11 GHz), 100 MHz kanal,
  16 dB.
- **Eklenen iki kural.** Bant dışı yayın maskesi (Tablo 6.6.4.2-1; DEC-34) ve her kullanıcıda hata vektörü
  büyüklüğü (EVM) sınırı (Tablo 6.5.2.2-1, QPSK: %17,5; DEC-36). İkisi de her iki durumda geçerli.
- **Hangi kural bağlıyor.** Deneme sinyallerinin sürüşünü S bandında sızıntı oranı durduruyor; Ku bandında
  Gauss benzeri sinyali sızıntı oranı, sabit zarfı maske durduruyor. EVM kuralı sürüş sınırlarına girmez,
  tasarımları kullanıcıda sınırlar; iki bantta da birçok noktada bağlayan odur
  (`RESULTS.md`, "Which rule binds").
- **Ölçümün yeri.** Sızıntı oranı artık standardın süzgeç yerleşimiyle ölçülüyor (işgal edilen bant
  genişliğinde süzgeçler, bir kanal genişliği arayla; DEC-35). EVM standarttaki CP-OFDM ölçümünün değil, tek
  taşıyıcılı sinyalin değeridir; kuralın bir modelidir, uygunluk ölçümü değildir (DEC-36).

### K5. Yükselteç modeli (yanıtlandı, DEC-32)

- **Yanıt.** Rapp modeli (s = 2 ana, s = 3 değişke) kalıyor ve "örnek model" diye etiketleniyor; yumuşak
  sınırlayıcı da değişke olarak koşuldu. Ölçülen yükseltecin eğrisi elde edilince karşılaştırma yinelenecek.
  Ana durumda faz bozulması ve bellek yok; bütün elemanlar özdeş.
- **Sınandı (DEC-58, DEC-59).** Yayımlanmış bir GaN eğrisi (8 GHz, faz kaymalı) ve Rapp s = 1 ile iki duyarlılık hesabı yapıldı; ana
  durum değişmedi. Sabit zarfın S bandındaki güç üstünlüğü 1,84 dB yerine 2,14–2,22 dB. D3'ün Ku'daki üstünlüğü iki
  eğride de sürüyor (beş yerleşimin ortancası, üç hedef: en az +1,62 dB). Raporlar: `results/c3/PA_SENSITIVITY.md`, `CURVE_DESIGNS.md`.
  Kendi yükseltecimizde kazanç **ve faz** doyuma kadar ölçülmeli: fazsız eğri 30 dB'de 3,61, fazlı eğri 3,11 dB veriyor.
- **Yardımcı olur, şart değil.** S ya da Ku bandında bir katı hâl yükselteç için kamuya açık AM/AM ve AM/PM
  verisi biliyorsanız iletin. Gizli ya da işverene ait veri kullanmayın.

### K6. `P_sat` eşlemesi (yanıtlandı, DEC-32)

- **Yanıt.** Eleman başına doyum gücü, 3GPP EIRP yoğunluğunu tek hüzmeyle veren güç × 5 dB referans geri
  çekmedir ve varsayım olarak kalır. 5 dB, S bandı için TR 38.821 Set-1 tablosunun altında köşeli parantez içinde
  geçiyor; Ku bandı için aynı türden bir notun R4-2502315'te bulunduğu bildirildi, belge açılıp doğrulanmadı
  (DEC-35).
- **Duyarlılık koşuldu.** 3 ve 7 dB noktaları `RESULTS.md`, "Sensitivity to the saturation power" ve
  `RESULTS_NOTES.md`, B8'de. Düşük ve orta hızda tasarımlar arası farklar az değişiyor. 3 dB noktası kendi
  varsayımıyla 0,13 dB çelişiyor (notlarda yazılı).

### K7. Deneysel ayak (yanıtlandı, DEC-28 ve DEC-32)

- **Yanıt.** Deneysel ayak tezin çekirdeği. Kablolu ölçüm: bir radyo, bir yükselteç, zayıflatıcılar; hiçbir şey
  ışımaz. Tek yükselteç ve bir spektrum ölçümüyle sınanabilecek olan, darbe biçimlendirilmiş iki sinyalin
  izinli çıkış güçlerinin oranıdır.
- **Durum.** Planlandı, **ölçülmedi**, parça alınmadı. Plan: `EXPERIMENT_PLAN.md`; parça listesi önerisi:
  `PARTS_LIST.md` (DEC-29; değerler ve fiyatlar arama özetlerinden, veri sayfaları açılmadı); kabul ölçütleri
  ölçümden önce sıkılaştırıldı (DEC-31).
- **Hangi oran beklenmeli.** Tasarım değeri ile ölçülecek değer aynı değildir. S bandı durumunda (24 dB, Rapp
  s = 2) oran simge hızında 2,23 dB, darbe biçimlendirilmiş sinyallerde 1,84 dB. Eski ölçüm tanımıyla (bitişik
  komşu kanallar) aynı oranlar 2,37 ve 1,99 dB idi (DEC-35). Bir ölçüm hangi süzgeç yerleşimiyle yapılırsa
  öngörü de onunla hesaplanmalı.
- **Kuru provanın gösterdiği** (`results/c3/bench_dryrun.md`; 24 Aralık'ta bugünkü sonuçlarla yenilendi, 102
  denetimin 102'si geçti; benzetilmiş kayıtlar, donanım yok). 24 dB sınırında oran, faz kayması en çok 20° olan
  bütün yükselteç biçimlerinde 1,85–2,01 dB. −6 dB'de kırpılmış sinyal sabit zarftan yaklaşık 0,2 dB fazla güç
  çıkarıyor, ama bant içi kalitesi yaklaşık 16 dB daha kötü (7,6 dB'ye karşı 23,3 dB); bu yüzden ölçüm (güç, bant
  içi kalite) çiftini raporlar. Tek radyonun içindeki verici–alıcı yalıtımı yetmeyebilir; ilk ölçüm budur (DEC-29).
- **Kalan.** Donanım yanıtlarınız ve danışmanın onayı: A4. Onlar gelmeden ölçüme başlanmaz.

### K8. Yayın (yanıtlandı, DEC-32 ve DEC-51)

- **Yanıt.** Ölçümü beklemeyen bir katkı bulunacak; tez birleşik kalıyor, buna ek olarak yalnızca benzetimle
  yayımlanabilir bir katkı aranıyor. DEC-51: bu makale tezin tesliminden önce denenecek. Adayların değerlendirmesi:
  `TAKVIM_VE_YAYIN.md`; kapı ve açık kalan seçimler: A6. Aday da, hedef dergi ya da konferans da seçilmedi.
- Makale taslağındaki "ilgili çalışmalar" bölümü çoğu özet ya da kısmi metin düzeyinde okunmuş kaynaklara
  dayanıyor. Siz tam metin okumadan hiçbir yere gönderilmemeli (A5).

### K9. Beyan (yanıtlandı, DEC-33)

- **Yanıt.** Metinlere beyan eklenmeyecek. Kanıtla ilgili iki şey kalıyor: her literatür ifadesinin okuma
  düzeyi ve kaynağı sizin okuyup okumadığınız.
- Kurumun ya da hedef yayının kuralı araştırılmadı; bir beyan isterlerse o zaman eklenmesi gerekir (A11).

### K10. C1 dönemi soruları (yanıtlandı, DEC-32, DEC-33 ve DEC-51)

- DEC-32'de C1'in (kod, sekiz kalemlik okuma listesi, literatür kapısı) paralel sürmesi seçilmişti. **DEC-51 bunu
  değiştirdi: C1, C3'ün ilk yükselteç süpürmesine kadar ara verdi** (A10). Issue 7'nin başlığı ve listesi güncellendi;
  issue 13 ve 16 açık kalıyor; birleştirilmiş olan PR 32 değiştirilmedi.

## 2. Açık sorular

A6, A7, A10 ve A12 25 Aralık 2026'da yanıtlandı (DEC-51). Numaralar değişmedi; her birinin başında yanıt ve açık
kalan yazılı:

| Soru | Yanıt (DEC-51) | Açık kalan |
|---|---|---|
| A6 | Yalnızca benzetime dayanan makale, tezin tesliminden önce denenecek | Kapı hesaplandı (DEC-56): G1 tuttu, G2 ve G3 tutmadı. Konu ve gönderileceği yer (danışmanla) |
| A7 | Daraltılmış kapsam; dört hafta saat kaydı, sonra planın yeniden ölçeklenmesi | Kapsamın danışmanla kesinleşmesi, ölçülen saat, teslim tarihi, deneyin iki kapısının tarihleri |
| A10 | C1, ilk yükselteç süpürmesine kadar ara verdi | Süpürmeden sonra ne olacağı |
| A12 | Gauss ana durum olarak kalıyor; QPSK iki ana durumun 12 hedefinin hepsine ekleniyor | Koşu bitti (DEC-53); çok taşıyıcılı sinyal |

Öbürleri (A2–A5, A8, A9, A11) sizden yanıt, karar ya da okuma bekliyor; A1 bilgi içindir. Önce kararlaştırılması
gerekenler:

| Karar | Bölüm |
|---|---|
| Danışmanla: daraltılmış kapsam, teslim tarihi, deneyin iki kapısının yeni tarihleri | A7 |
| Danışmanla: makalenin adayı ve gönderileceği yer (kapının sonucu belli: DEC-56) | A6 |
| Laboratuvar donanımı ve deney planının 13. bölümü | A4 |
| Tespit raporunun 0,5 dB kuralı, D4'ün tohum yayılımı karşısında | A9 |
| Kurum, kullanılan araçlar için beyan istiyor mu | A11 |

### A1. DEC-41 … DEC-50: ne kapandı, ne açık (bilgi)

**Kapananlar:**

| Konu | Sonuç | Kayıt |
|---|---|---|
| Tespitte "eşit SINDR" mi, "en az SINDR" mi | Eşit SINDR | DEC-43 |
| D4'te en çok aydınlatan tasarımın saklanması (DEC-41 madde 1) ve cephelerin okunması (DEC-42): bağımsız kontrol | Yapıldı. Saklanan tasarımlar 165 uygun D4 kaydının hepsinde, okuma kuralı 475 girdinin hepsinde yeniden elde edildi | DEC-45 |
| D2 ve D2c ile karşılaştırmaların düşük hız ucu | Değişti: cepheler sorulan en düşük hızdan başlıyor; D2c de öbürleri gibi okunuyor ve sızıntı oranı ile maskeyi tutan D2 tasarımlarını da alıyor | DEC-44, DEC-46 |
| D2c hiçbir yerde D2'nin altında değil mi | Hayır: beş hedefte 0,02–0,15 dB altında okunuyor (ana durumda 3,21 dB hedefinde 0,13 dB), çünkü oradaki D2 tasarımı sızıntı oranında 24 dB'nin 0,04 dB'ye varan farkla altında okunduğu için alınmıyor. Hedefler arasında eşit hızda en çok 0,08 dB. Liste `RESULTS.md`, "Fronts" | DEC-46 |
| Ku bandında D4'ün maske okumalarının hep kısa olması (izinli genlikteki noktaların hepsinde: s = 2'de 11 noktanın 7'si, s = 3'te 5'in 3'ü) | Okumanın etkisi, fazla yayın değil: 200 pencerenin en küçüğü alınıyor, elemanların sinyalleri ilişkili, bütün hedefler aynı simge dizisini kullanıyor. On iki simge dizisinin ortalaması −0,04 dB (%95 aralık −0,22 … +0,16 dB). Tek dizide bedeli çıkış gücünde en çok 0,28 dB; iki tasarımı ayırmak için aranan 0,5 dB'nin altında | DEC-45 |
| D4'ün tohumdan tohuma yayılımı | Ölçüldü: cephelerin düşük uçta aldığı tasarımlarda 0,22 dB (dört tohum); en düşük hedeflerin kendisinde S bandında 0,34 dB, Ku bandında 0,39 dB (üç tohum); karşılaştırılan ve 0 dB'nin üstündeki hedeflerde cephenin aldığı tasarımda 0,05–0,21 dB, Ku 4,44 dB'nin kendi tasarımlarında 0,37 dB, S −2,79 ve −0,29 dB'de 0,19 ve 0,17 dB (üç tohum, DEC-53 verisi). D3'ün tasarımı 0,02 dB oynuyor. D4 − D3'ün en düşük ortak hızdaki işareti ve kaba büyüklüğü korunuyor (S en az +0,53 dB, Ku en az +0,40 dB), ikinci ondalık korunmuyor | DEC-45, DEC-49, DEC-53 |
| Okumanın dayanağı (DEC-44'ün "Open" maddesi, ikinci kontrol) | Kapandı. Cephe okuması ayrı hesaplarla yinelendi; kuraldan bulunan tek sapma yukarıdaki beş hedef. D2 ya da D2c içeren her farkın düşük hız ucu bu okumaya bağlı kalıyor | DEC-46, DEC-47 |
| Metin bulguları | Raporlara, model belgelerine, üretilen makale metnine ve `RESULTS_NOTES.md`'ye uygulandı; hiçbir raporlanan fark değişmedi | DEC-46, DEC-47 |
| Tespit sırası kullanıcı simgelerinin alfabesine bağlı mı | Evet. Yalnızca veriyi bilen ve referans anteni olmayan alıcıda D3'ün üstünlüğü ana S durumunda, 0 dBi'de QPSK ile karşılaştırılan 11 hedefin hiçbirinde kalmıyor; 10 dBi'de 1,71 dB ve üstündeki altı hedefte, daha küçük kalıyor. Bundan çıkan karar verildi: A12 | DEC-48, DEC-49, DEC-51, DEC-53 |
| Kasıtlı hata denemesi bugünkü kodla | Bütün liste koşuldu (24 Aralık): 154 hatanın 154'ünü testler yakaladı. Bu bir örneklemdir, kanıt değildir; rapor ve deney betiklerini kapsamaz | DEC-49; `VALIDATION.md`, Bölüm 5 |
| 16QAM duyarlılık koşusu ve kuru provanın tam koşusu | İkisi de yapıldı; 16QAM sonuç raporunda ve makalede birer bölüm (A8, K7) | DEC-45, DEC-46 (16QAM); `results/c3/bench_dryrun.md` (kuru prova) |
| Yeniden üretilen metinlerin son tutarlılık okuması, slaytlar ve makalenin derlemesi | Yapıldı. Doğrulanan bulgular betiklere ve belgelere işlendi; slayt destesi 25 Aralık'ta DEC-53 ve DEC-56'ya göre yenilendi; `paper.pdf` 25 Aralık'ta DEC-56'nın metinleriyle yeniden derlendi. Makale ya da notlarda sayısı yazılı ama hangi durum için olduğu yazılı olmayan bir cümle görürseniz iletin | DEC-50 |

**Açık kalanlar** ve sizin bakabileceğiniz yer:

| İş | Neden önemli | Ne kontrol edilmeli |
|---|---|---|
| D2c araması D2'nin aramasından zayıf | Geri çekme payı ızgarası 12 dB'de bitiyor; D2 ana durumun en düşük hedefinde 14,3 dB kullanıyor. Cephe bunu, beş hedef dışında, D2 tasarımını alarak örtüyor; arama yeniden koşulmadı | D2c hakkındaki cümleler "bu aramayla" diye mi yazılmış? Orta hızda kırpmanın hiç kazandırmaması beklediğiniz bir şey mi? |
| D4 aramasının sınırları | Daha düşük genlikler yalnızca izinli genlikte uygun tasarım bulunamayınca deneniyor; izinli genlikteki kayıt en parlak tasarım olmayabilir (Ku 4,44 dB hedefinde görüldü). Ku −4,56 dB hedefinde saklanan genlik denenenlerin en küçüğü ve aydınlatma hâlâ artıyordu; denenen bir sonraki büyük genlik 0,47 dB yukarıda (çıkış genliklerinin farkı; aydınlatma farkı değil) | D4 hakkındaki sonuçlar "en az bu kadar" diye mi okunuyor? |
| Cephe sonunda D4 | En yüksek hedeflere yakın bir D4 tasarımı doğrudan bir tasarımın 0,1–0,15 dB altında kalabilir (tek nokta denendi); 0,5 dB'nin altında | — |
| D2'nin düşük hedeflerdeki hızı | Cephelerin sorulan en düşük hızdan başlaması (DEC-44), D2'nin düşük hedef tasarımlarının daha düşük hızlar için de sayılmasına dayanıyor | `RESULTS.md`, "Tables of every case" → `s8_nadir_p2_k4`: ana durumda D2'nin en düşük dört hedefi aynı hızı (yaklaşık 0,89 bit/s/Hz) veriyor. Bu tasarımın daha düşük hızlar için de sayılması size doğru geliyor mu? |

### A2. Yeni sonuçlar K1 kararını değiştiriyor mu? (danışmanla)

- **Neden soruluyor.** K1 yanıtlandığında bulgu şuydu: D3, D2'ye göre düşük ve orta hızda ölçülebilir bir şey
  kazandırmıyor; D2c ana durumda D4'e yetişiyor. Yeni kurallar, düzeltilmiş aramalar ve ayarlamayla bu iki
  cümle değişti. Farklar eşit en küçük kullanıcı hızında, ortak hız aralığının en düşük / orta / son noktasındadır:
  - **D3 − D2** (simge hızında). Ana durumda +1,06 / +0,22 / +0,20 dB. 24 dB sınırlı ve 5 dB referans geri çekmeli
    sekiz S bandı durumunda düşük hızda 0,72 ile 1,42 dB, orta hızda 0,05 ile 0,50 dB arasında; aralığın tamamında en
    çok 1,54 dB (iki kullanıcılı durum, aralığın sonu). Düşük hızdaki en büyük değer (1,41 dB) tek bir durumundur:
    `s8_mid_p2_k4`, 0,006 bit/s/Hz. Bu, 50° yükseliş açısıyla görülen ve bağlantı bütçesinde 5,27 dB pay bulunan
    hücredir (bütün hüzmeyle SNR 8,2 dB); öbür yedi durum 85° açıyla ve paysızdır, düşük hızdaki değerleri en çok 1,07
    dB. Ku bandında (s = 2) +1,40 / +1,17 / +0,16 dB. Düşük uçtaki kazanç, EVM kuralı altında D2'nin düşük SINDR'lara
    inememesiyle uyumlu: iki ana durumda D2 en düşük hedefi 14 dB (S) ve 10 dB (Ku) aşıyor. Bütün yayın kurallarının
    kaldırıldığı koşu yalnızca iki S bandı durumunda var (nadir ve sabit terminal, K = 4); orada en düşük hızda D3 −
    D2 0,00 dB. Öbür durumlarda ve Ku bandında neden ayrıca sınanmadı. EVM kuralının bağladığı noktalarda D1g'ye
    uzaklık kuralın bedelini de içerir, "kazancın tavanı" gibi okunamaz.
  - **D4 − D3** (darbe biçimlendirmeden sonra). Ana durumda +0,53 / +0,94 / +2,66 dB; izinli güçlerin oranı 1,84 dB.
    Ku bandında +0,40 / +0,73 / +2,02 dB.
  - **D4 − D2c** (darbe biçimlendirmeden sonra). Ana durumda +1,52 / +1,14 / +0,52 dB, Ku bandında +1,70 / +1,79 /
    +2,12 dB. Kırpma, D2c'nin hesaplandığı yayın sınırlı durumlarda düşük ve orta hızda D2'ye göre bir şey
    kazandırmıyor; D2c'nin hesaplandığı beş 8 × 8 elde taşınır S bandı durumunda (K = 4, nadir) yalnızca yüksek hız
    ucunda +1,07 ile +2,28 dB kazandırıyor. Ku bandında ve yayın kurallı sabit terminalde aralığın hiçbir yerinde
    0,01 dB'den fazla kazandırmıyor.
- **Daha önce gördüğünüz sayılar.** 24 Aralık sabahındaki metinlerde ana durumda D3 − D2 orta hızda "yaklaşık
  sıfır", D4 − D2c en çok 2,05 dB idi. Tasarımlar aynı; cephelerin okunması değişti (DEC-44).
- **Ne kontrol edilmeli.** D3'ün kazancı en çok EVM kuralının bağladığı düşük hızlarda. Danışmanla: birleşik tezin
  benzetim bölümü bu bulguyu öne çıkarsın mı, yoksa K1'deki ağırlık (deneysel çekirdek) aynen kalsın mı?
- **Dikkat.** `OZGUNLUK.md`'deki C, D, E ve F değerlendirmeleri eski sayılara dayanıyor (başındaki nota bakın).
  Oradaki "yapılmış" kararları çalışmaların içeriğiyle ilgilidir; yeni sayılar tek başına özgünlük kanıtı değildir.
- **Şimdilik varsayılan.** DEC-32 geçerli; kapsamı DEC-51 daralttı (A7).

### A3. Tespit bağlantısındaki kayıplar yayılma kaybı mı, işleme kaybı mı?

- **Durum.** Model 5 dB kayıp varsayıyor ve bunu yayılma kaybı sayıyor: yankıyı da doğrudan yolu ve referans
  kaydını da düşürüyor. İşleme kaybı (pencereleme, hizalama, niceleme gibi) yalnızca yankının tespitini
  düşürür, doğrudan yolu düşürmez (DEC-37, "Open").
- **Ne değişir.** Yayılma kaybından düşülen her 1 dB, haritanın bütün noktalarını iki eksende 1 dB daha düşük
  kazançlara kaydırır; 5 dB'nin tamamı işleme kaybıysa kayma 5 dB'dir. Haritanın biçimi değişmez, ama belirli
  bir alıcının (örneğin uyduya doğru 0 dBi) haritadaki yeri değişir.
- **Sizden istenen.** Alıcı deneyiminizle: 5 dB'nin ne kadarı atmosfer, yönelme ve kutuplanma gibi yolda, ne
  kadarı işlemede olmalı? Bir kaynak biliyor musunuz?
- **Şimdilik varsayılan.** Hepsi yayılma kaybı.
- **Aynı yerde açık duran bir kontrol.** Gauss olmayan tabanla yanlış alarm oranının anma değerinde kalıp
  kalmadığı kesinleşmedi (DEC-37, "Open").

### A4. Laboratuvar donanımı ve deney planı (danışmanla)

`EXPERIMENT_PLAN.md` Bölüm 13'teki dört karar bekleniyor:

1. **Yükselteç.** Laboratuvarda kullanılabilecek bir yükselteç var mı (model)? Yoksa alım, radyonun tek başına
   ölçümünden (Adım 1) sonra.
2. **Yardımcı parçalar.** `PARTS_LIST.md` Bölüm 2'deki Aşama 0 listesi şimdi alınsın mı? Zayıflatıcı, kablo,
   sonlandırıcı, DC kaynağı, spektrum analizörü ya da güç ölçerden hangileri var?
3. **Yazılım.** *Yanıt (DEC-57):* UHD ve Python; bilgisayar Windows. Kurulum: `KURULUM_WINDOWS.md`.
4. **Kapsam.** Yalnızca E1–E3 mü, yoksa E4 (ve AB sınıfı yükselteçle E5) de mi? *DEC-51 bunu daraltılmış kapsamla
   yanıtladı:* bir küçük yükselteç, iki ana deney (E1 ve E2), E3 için tek ek örnekleme hızı, kısa bir yankı bölümü; E4 ve
   E5 bu kapsamda değil. Danışmanla kesinleşir (A7).

Danışmanla ilk ölçümden önce seçilecek kurallar da orada: E6'nın ölçütleri ve düzeyleri (madde 5), sayısal yankı denetimi
(madde 6) ve iki kabul kuralının okunuşu (madde 7).

Aynı bölümdeki kontrol listesini, özellikle Bölüm 2'deki kabul eşiklerini ölçümden önce okuyun: eşikler ilk
ölçümden sonra değiştirilmez (DEC-28). Siparişten önce `PARTS_LIST.md` Bölüm 8.

**Şimdilik varsayılan.** Parça alınmaz, ölçüm başlamaz.

### A5. Tam metinden okunacak çalışmalar

Hiçbirini henüz okumadınız; bu yüzden bütün özgünlük ifadeleri geçici. Okuma sırası:

1. **Deneysel çekirdeğin özgünlüğü bunlara bağlı** (`OZGUNLUK.md`, Bölüm 5; hepsi yalnızca özet düzeyinde
   biliniyor):
   - Akca vd., ICCSPA 2024, 10.1109/iccspa61559.2024.10794378
   - "Güç yükselteci destekli ISAC", tez, İTÜ, 2024, hdl.handle.net/11527/27367
   - Michev vd., IEEE Journal of Microwaves, 2023, 10.1109/jmw.2023.3247128
   - Michev vd., IEEE TMTT, 2023–2024, 10.1109/tmtt.2023.3285438
   - Searle vd., IEEE Trans. Radar Systems, 2024, 10.1109/trs.2024.3462471
2. **Tespit modelinin dayandıkları** (`DETECTION_MODEL.md`, Bölüm 12): Searle vd. 2024 (yukarıdaki) ile Liu, Li,
   Himed 2015, 10.1109/radar.2015.7131100, ve orada sayılan üç ön baskı (orada aksi yazılmadıkça yalnızca özet
   düzeyinde biliniyor).
3. **Benzetim bölümünün en yakın çalışmaları.** Sıra ve her biri için yanıtlanacak sorular: `LITERATURE.md`,
   Bölüm 5 (on iki kalem; `OKUMA_REHBERI.md` adım 6 da oraya gönderir). İlk altısı, parantezde bugünkü okuma
   düzeyiyle (`literature/records/` kayıtlarından): Zhang vd. 2026, arXiv 2507.14018 (ön baskının tam metni);
   Chukkapalli vd. 2025 (yalnızca özet); M. Zhang vd. 2026, J. Microwaves (yalnızca özet); Mollén, Larsson,
   Eriksson 2016, arXiv 1510.01397 (ön baskının tam metni); Tsinos vd. 2020 (yalnızca özet); Qureshi vd. 2026,
   arXiv 2610.26153 (tam metin). Bu metinlerin hiçbirini siz henüz okumadınız.
4. **Savunma için ayrıca** (`OZGUNLUK.md`, Bölüm 5): Pang, Zhou, Zhang 2022 (IEEE TWC); Jee, Kwon, Park 2020
   (10.1109/tvt.2020.3026752); Gökçeli vd. 2020 (IEEE Access). Üçü de yalnızca özet düzeyinde biliniyor.

Her çalışma için tek soru yeter: "C3'ün yaptığını yapıyor mu, nerede ayrılıyor?" Yayıncı sitelerindeki metinler
için üniversite kütüphanesi gerekiyor. **Şimdilik varsayılan:** hiçbir özgünlük iddiası yazılmaz, taslak hiçbir
yere gönderilmez.

### A6. Ölçümsüz yayın katkısı: hangi aday? (zamanı yanıtlandı, DEC-51; aday danışmanla)

- **Yanıt (DEC-51).** Yalnızca benzetime dayanan makale, tezin **tesliminden önce** denenecek. Ek iş 87–110 saat, haftada
  10 saatle 9–11 hafta.
- **Kapı.** (b) ve (e) adayları için üç koşul, hesaptan önce sabitlendi (`TAKVIM_VE_YAYIN.md`, B.4):
  - G1: D3'ün üstünlüğü daha güçlü bir D2'ye karşı kalıyor mu? **Tuttu.** Beş yerleşimin ortancası, üç orta Ku
    hedefinde +1,50 / +1,32 / +1,14 dB (sınır 0,5 dB; `results/c3/gate/G1.md`).
  - G2: D4'ün dizi kazancı kaybı aynı hata hesabıyla kalıyor mu? **Tutmadı.** Ortanca kayıp iki hesapta da en çok
    0,06 dB ve işareti yerleşimle değişiyor (`results/c3/gate/G2.md`).
  - G3: D3'ün üstünlüğü eşit DC güçte (yükselteçlerin kaynaktan çektiği güç) kalıyor mu? **Tutmadı.** Ku bandının üç orta
    hedefinde D3 − D2, DC yükü en çok 0,60 iken 0,01 / 0,00 / 0,00 dB; sınır yokken 1,25 / 1,16 / 1,00 dB.
- **Açık kalan (danışmanla).** Hangi aday, ya da hiçbiri; hangi dergi ya da konferans. Seçenekler ve öneri tek sayfada:
  `docs/danisman/MAKALE_SECIM_NOTU.md`.
- **Göndermenin koşulları.** Alıntılanan çalışmaları tam metin okumanız (A5); danışmanın aday, iddia ve yer için onayı;
  yayının yazar kurallarının okunması (A11).

Aşağıdaki metin sorunun sorulduğu hâlidir (24 Aralık).

DEC-35'te daraltılmış hâliyle sürdürülebilir bulunan dört aday vardı; hepsi "kısmen yapılmış", hiçbiri seçilmedi:

- (a) eşit sızıntı sınırında ve eşit kullanıcı SINDR'ında tespit haritası (bugünkü hâliyle merkezindeki iddia
  yalnızca Gauss dağılımlı kullanıcı simgeleriyle geçerli; DEC-48);
- (b) her bantta çalışma noktasını hangi verici kuralının belirlediği ve EVM kuralı bağlayınca
  yükselteç-farkında ön kodlayıcının kazandırıp kazandırmadığı (yazıldığında bir varsayımdı; yeni koşunun değerleri
  A2'de);
- (c) kullanıcılardaki EVM kuralının, sabit zarflı dalga biçiminde veriyi bilen bir algılama alıcısının
  açıklayamadığı payı sınırlamaması (iki ana durumun karşılaştırılan 21 hedefinin hepsinde QPSK simgelerle bu pay sınırın
  altında kalıyor);
- (d) buna çare olarak algılama yönünde bir dalga biçimi sadakati kısıtı (aracın kendisi yayımlanmış; yeni
  olabilecek olan yalnızca bu amaçla kullanımıdır, o da doğrulanmadı).

Bu dördü yeni koşudan önce yazıldı. `TAKVIM_VE_YAYIN.md`, Bölüm B onları bugünkü sayılarla değerlendiriyor ve beşinci
bir aday ekliyor: (e) izinli güç oranının sabit zarfın üstünlüğünü ne zaman öngörmediği. **Sizden istenen, onu okuyup
danışmanla iki şeye karar vermek:**

- hangi aday, ya da hiçbiri (açık);
- yayın ne zaman: tezin tesliminden önce mi, sonra mı (yanıtlandı: önce).

Adayların hepsinin sayıları Gauss simgelerledir; QPSK ile (a), (b), (c) ve (e) için neyin değiştiği aynı dosyada, B.3'te.
A12'deki karar verildi: Gauss ana durum, QPSK yanında.

Her adayın en yakın çalışmaları ve okuma düzeyleri aynı dosyanın B.1 bölümünde. (a) için belirleyici olanlar yalnızca
özet düzeyinde okundu (Searle vd. 2024; Liu, Li, Himed 2015).

**Şimdilik varsayılan.** Hiçbir aday seçilmiş sayılmaz; makale taslağı bugünkü kapsamıyla kalır.

### A7. Takvim ve dalın birleştirilmesi (kapsam ve saat yanıtlandı, DEC-51)

- **Yanıt (DEC-51).** *Kapsam:* daraltılmış (K1). *Saat:* dört hafta boyunca gerçekten çalışılan saati yazacaksınız; plan
  ölçülen haftalık ortalamaya göre yeniden ölçeklenecek (`SAAT_KAYDI.md`). Ölçülmüş bir değer henüz yok.
- **Bugünkü tahmin.** Daraltılmış kapsam 73 hafta (T0'dan, 9 Aralık 2026; haftada 10 saat); teslimden önceki makaleyle
  birlikte yaklaşık 82–84 hafta. İkincisi düz toplamdır, yeni bir benzetim değildir (`TAKVIM_VE_YAYIN.md`, A.7).
- **Açık kalan.** Kapsamın danışmanla kesinleşmesi, danışmanın istediği teslim tarihi, deneyin iki kapısının tarihleri.

Sorunun 24 Aralık'taki metni ve değişmeyen maddeler:

- **Takvim (danışmanla).** `OZGUNLUK.md` ve DEC-32'deki 24–29 haftalık toplamın yerini `TAKVIM_VE_YAYIN.md` içindeki
  tahmin aldı: eski toplam, tespit modeli ile Ku durumu eklenmeden önce verilmişti. Sizden istenen: tahminin dayandığı haftalık
  çalışma süresi sizin için doğru mu (saat kaydı gösterecek), danışmanın istediği teslim tarihi ne (açık), süre yetmezse
  kapsamdan ne çıkar (kapsam daraltıldı)?
- **Deneyin iki kapısı (danışmanla).** Radyo tabanı ve ilk yükselteç süpürmesi için `OZGUNLUK.md`'deki tarihler yeni
  tahmine sığmıyor. Yeni tarih önerileri `TAKVIM_VE_YAYIN.md`, A.4'te; değişiklik karar kaydı ister. DEC-51 bu
  tarihleri kararlaştırmadı. **Şimdilik varsayılan:** eski tarihler değişmedi.
- **Dal.** Çalışma dalının `main`'e birleştirilmesi her seferinde ayrıca sorulur; onayınız olmadan yapılmaz.

### A8. 16QAM duyarlılığı makalede ne kadar yer alsın? (danışmanla)

- **Durum.** İki ana cephe, EVM sınırı %17,5 (QPSK) yerine %12,5 (16QAM) alınarak ayrıca koşuldu (DEC-36, DEC-45;
  aynı tohum ve kod; D2, D3, D4 ve sınırlar, D2c yok). Kayıtlar `results/c3/data_evm16qam/` içinde. Sonuç
  raporunda bir bölümü ve şekli var (`RESULTS.md`, "Sensitivity to the modulation-quality limit (16QAM, 12.5 %)";
  DEC-46). Makalede kendi bölümü ve tablosu var ("Sensitivity to the error-vector magnitude limit"; DEC-47);
  sınırlılıklarda da birkaç cümleyle anılıyor.
- **Sonuç.** Farklar en düşük / orta / son ortak hızda, dB:

  | Durum | Fark | %17,5 (QPSK) | %12,5 (16QAM) |
  |---|---|---|---|
  | S bandı | D3 − D2, simge hızı | +1,06 / +0,22 / +0,20 | +1,43 / +0,61 / +0,20 |
  | S bandı | D4 − D3, darbe biçimlendirmeden sonra | +0,53 / +0,94 / +2,66 | +0,58 / +1,33 / +1,63 |
  | Ku bandı | D3 − D2, simge hızı | +1,40 / +1,17 / +0,16 | +1,55 / +1,27 / +0,19 |
  | Ku bandı | D4 − D3, darbe biçimlendirmeden sonra | +0,40 / +0,73 / +2,02 | +0,44 / +0,92 / +3,14 |

  En düşük hızda D2, D3 ve D4 cepheleri 0,7–1,1 dB aşağıda. DC sınırı olmadan ve aynı boyutta yükselteçlerle, eşit
  hızdaki aydınlatma farklarının işareti değişmiyor. Rapordaki 76 değerin üçü işaret değiştiriyor (birim DC güç başına
  D4 − D3, S bandı, orta hız; DC yükü 0,45'te D3 − D2, iki bantta düşük hız). Her birinde iki değerden en az biri,
  aramanın açık bıraktığından ya da D4'ün tohum yayılımından büyük değil; bu yayılım iki ana
  durumda, yalnızca %17,5 sınırıyla ölçüldü. Bu değişiklikler başka bir sıra göstermiyor (DEC-46).
  S bandında D4'ün bir hedefi eksik, bu yüzden "son" sütunu iki kural arasında karşılaştırılamaz.
- **Ne kontrol edilmeli.** (i) Hangi kiplenimin sınırı bu senaryoda gerçekçi: hedefler çoğu yerde QPSK'nin SINDR
  aralığında mı kalıyor? (ii) Makaledeki bölüm ve tablo kalsın mı, yoksa sınırlılıklarda birkaç cümleye mi insin? Tabloda
  D2c yok, çünkü bu sınırla koşulmadı; sabit zarfın kırpmalı baseline'a göre durumu %12,5 için bilinmiyor. Bu
  karşılaştırma istenirse ana durum için D2c'nin de aynı sınırla koşulması gerekir.
- **Şimdilik varsayılan.** Bugünkü hâli: raporda bölüm, makalede tablolu bir bölüm ve sınırlılıklarda birkaç cümle.

### A9. Tespit raporunda "farklı" demek için 0,5 dB yeterli mi? (danışmanla)

- **Durum.** `results/c3/detection/DETECTION.md` iki tasarımı, aralarındaki fark gereken farka ulaşıyorsa ayrı sayıyor.
  Gereken fark şu ikisinin büyüğü: 0,5 dB; ölçülen iki SINDR'ın farkı × tespit oranının ölçülen SINDR'a göre yerel eğimi
  (DEC-39 madde 6; karşılaştırmanın kendisi DEC-35). Bağımsız kontrol D4'ün düşük hedeflerde yalnızca tohumla 0,22–0,39
  dB oynadığını gösterdi (A1): 0,5 dB'nin altında, ama aynı büyüklükte. Karşılaştırılan ve 0 dB'nin üstündeki hedeflerde
  cephenin aldığı tasarım 0,05–0,21 dB, Ku 4,44 dB'nin kendi tasarımları 0,37 dB oynuyor (DEC-53 verisi). Kural
  değiştirilmedi; değiştirmek DEC-35'i değiştiren yeni bir karar ister ve açık bırakıldı (DEC-45). Rapor şimdi 0,5
  dB'nin ölçülmüş bir belirsizlik değil bir kural olduğunu yazıyor ve yanına ölçülen yayılımı koyuyor.
- **Ne kontrol edilmeli.** İki ayrı tür satır var:
  - **Tohuma duyarlı satır:** Ku bandı ana durumu, −9,56 dB hedefi. Farkı sınıra yakın değil: uyduya doğru 0 dBi'de D3,
    D4'ün 0,60 dB (kusursuz referans), 0,99 dB (kullanıcı verisi ve 0 dBi referans anteni) ve 1,20 dB (yalnızca o
    antenin kaydı) önünde. Rapor D3'ü kullanıcı verisini bilen ve yalnızca kaydı olan alıcı için haritanın %100'ünde
    önde gösteriyor; bu yalnızca saklanan tohum için geçerli (rapor bunu orada yazıyor). D3 ve D4 iki yeni tohumla
    yeniden tasarlanınca D3'ün önde olduğu pay, yalnızca kaydı olan alıcıda %93 ve %55, kullanıcı verisini bilen alıcıda
    %98 ve %95; kusursuz referansla ikisi ayrılmıyor. D4 hiçbirinde öne geçmiyor. Bu değerler Gauss kullanıcı
    simgeleriyledir. QPSK ile, 0 dBi'de, yalnızca kullanıcı verisini bilen ve referans anteni olmayan alıcıda D3 − D4,
    üç tohumda +0,6 … +1,0 dB'den +0,3 … +0,5 dB'ye iniyor ve ayırt edilmiyor (D3'ün denenen en iyi çeşidiyle; DEC-48,
    DEC-53, A12). Harita QPSK ile hesaplanmadı.
  - **Sınırın 0,05 dB yakınındaki satırlar** (uyduya doğru 0 dBi, Gauss kullanıcı simgeleriyle): liste raporun "Margins
    of the orders" bölümünde. Ana durumlardan ikisi orada: S bandında 6,61 dB hedefi (D4, D2c'nin 0,50 ve 0,55 dB, D2
    ise D4'ün 0,52 dB önünde; alıcıya göre) ve Ku bandında 5,94 dB hedefi (D4, D3'ün 0,51 dB önünde).
- **Seçenekler.** (a) 0,5 dB kalır, düşük hedeflerdeki satırlara tohum yayılımı yazılır; (b) D4 içeren
  karşılaştırmalarda sınır, ölçülen yayılım kadar genişletilir; (c) o hedefler birkaç tohumla koşulup ortalama ve
  aralık verilir (en doğru, ek koşu ister).
- **Şimdilik varsayılan.** (a).

### A10. C1 ara versin mi? (yanıtlandı, DEC-51)

- **Yanıt.** Evet: C1, C3'ün **ilk yükselteç süpürmesine kadar** ara verdi (aşağıdaki (b) seçeneği). Kod, raporlar ve
  okuma listesi depoda kalıyor. Bu, DEC-32'deki "paralel sürer" maddesinin yerini aldı.
- **Açık kalan.** Süpürmeden sonra C1'in sürüp sürmeyeceği; süpürmenin yeni tarihi de kararlaştırılmadı (A7).
- **Soru sorulduğunda durum.** C1 (terminal konumlama: kod, sekiz kalemlik okuma listesi, literatür kapısı) DEC-32'ye
  göre C3'e paralel sürüyordu. İkisi aynı haftalık çalışma süresini paylaşıyordu. Danışman C3'ü ilk
  sıraya koydu, C1'i önemli buldu ama literatürünün ne kadar doymuş olduğundan emin değildi (DEC-24).
- **Seçenekler.** (a) C1 paralel sürer; (b) C1, C3'ün belirli bir aşamasına kadar ara verir, kodu ve raporları olduğu
  gibi durur; (c) yalnızca C1'in sekiz kalemlik okuması sürer. Takvime etkisi için `TAKVIM_VE_YAYIN.md` dosyasına bakın.

### A11. Kurum, kullanılan araçlar hakkında bir beyan istiyor mu?

- **Durum.** DEC-33 ile metinlere beyan eklenmiyor. Kurumun, enstitünün ya da hedef yayının kuralı araştırılmadı;
  isterlerse eklenmesi gerekir. Bunu öğrenmek ve karar vermek size kaldı.
- **Sizden istenen.** Enstitünün tez yazım kurallarına ve A6'da seçilecek yayının yazar kurallarına bakın; gerekirse
  danışmana sorun. Tezin teslim edilecek ilk bölümünden ve ilk gönderimden önce yanıtlanmalı.
- **Yayın için (DEC-51).** Gönderimden önce yayının araç beyanı hakkındaki yazar kuralları okunur ve uygulanır. DEC-33
  yalnızca depodaki metinler içindir, bir yayıncının kurallarının yerini tutmaz.
- **Şimdilik varsayılan.** Depodaki metinler için DEC-33 geçerli.

### A12. Kullanıcı simgeleri: Gauss mu, QPSK mi? (yanıtlandı, DEC-51)

- **Yanıt.** Aşağıdaki (c) seçeneği: Gauss simgeler ana durum olarak kalıyor, QPSK iki ana durumun **12 hedefinin
  hepsine** ekleniyor. Saklanan cepheler geçerli kalıyor; öbür 12 cephe QPSK sonucu almıyor.
- **Sonuç (DEC-53).** Koşu 25 Aralık'ta bitti (`results/c3/alphabet/ALPHABET.md`; aynı üç tohum, toplam 10,3 CPU saati).
  S bandında 11, Ku bandında 10 hedef karşılaştırıldı. Yalnızca kullanıcı verisini bilen ve referans anteni olmayan
  alıcı, tespit oranında D3 − D4, QPSK'de D3'ün denenen, hedefi ve kuralı tutan en iyi çeşidiyle ("önde": en az 0,5 dB):

  | Durum | Gauss simgeler | QPSK |
  |---|---|---|
  | S bandı, 0 dBi | +1,4 … +4,0 dB; D3 11 hedefin hepsinde önde | −1,3 … −0,2 dB; D3 hiçbirinde önde değil. 3,21 ve 4,21 dB'de D4 yalnızca 0,2–0,3 dB önde, ikisi ayırt edilemiyor |
  | S bandı, 10 dBi, 1,71 dB ve üstü (6 hedef) | +7,5 … +8,9 dB | +1,5 … +3,3 dB; D3 hepsinde önde |
  | S bandı, 10 dBi, −0,29 dB ve altı (5 hedef) | +6,2 … +8,2 dB | −1,0 … +0,4 dB; D3 hiçbirinde önde değil |
  | Ku bandı, 0 ve 10 dBi (10 hedef) | D3 yalnızca −9,56 dB'de önde (+0,6 … +1,0 dB) | −0,7 … +0,5 dB; D3 hiçbirinde önde değil |

  Aydınlatmada D4 − D3 (QPSK'de D3'ün en çok aydınlatan çeşidiyle) S bandında +0,8 … +2,1 dB, Ku bandında −0,5 … +0,7 dB;
  Gauss simgelerle −0,2 … +2,5 ve −0,6 … +2,0 dB.
- **Karşılaştırma olmayan üç hedef.** S 7,01 dB; Ku 10,94 ve 11,44 dB. Saklanan cephede orada D3 yok. QPSK ile D4 üçünde de
  tasarım buluyor; QPSK için ayarlanan D3 ilk ikisinde buluyor.
- **Sonradan genişletilen arama.** Ku 7,44 dB'de D3'ün QPSK için araması sonuca ilk bakıştan sonra genişletildi. Bu D3'ün
  lehinedir: D3 − D4 −1,3 yerine −0,65 dB. Başka hedef değişmedi.
- **Açık kalan.** Öbür 12 cephe, öbür kullanıcı yerleşimleri, D2c, 16QAM ve baştan QPSK için tasarlanmış D3 kapsam dışı.
  Çok taşıyıcılı (OFDM) sinyalin denetimi de bu kararın içinde değil; sınırlılık olarak kalıyor.

Aşağıdaki metin sorunun sorulduğu hâlidir (24 Aralık); oradaki sayılar üçer hedefin sonucudur.

- **Neden soruluyor.** Çalışma Gauss dağılımlı kullanıcı simgeleri kullanıyor, ama hata vektörü büyüklüğü sınırı
  (%17,5) standardın QPSK için verdiği değer. Kontrol (DEC-48; `results/c3/alphabet/ALPHABET.md`; iki ana durum, üçer
  hedef, üçer tohum) bunun yalnızca bir ayrıntı olmadığını gösterdi. Yalnızca kullanıcı verisini bilen alıcı, tespit
  oranında D3 − D4, QPSK'de D3'ün denenen en iyi çeşidiyle:

  | Durum | Gauss simgeler | QPSK |
  |---|---|---|
  | S bandı, 0 dBi, üç hedef | +1,4 … +3,9 dB, D3 dokuzda dokuz önde | −1,3 … −0,5 dB, D3 hiçbirinde önde değil |
  | S bandı, 10 dBi, 1,71 ve 6,61 dB | +7,54 … +8,43 dB | +1,55 … +2,44 dB, D3 önde |
  | S bandı, 10 dBi, −14,79 dB | +6,2 … +7,0 dB | −0,2 … +0,4 dB, ayırt edilmiyor |
  | Ku bandı, −9,56 dB | +0,6 … +1,0 dB | +0,3 … +0,5 dB, ayırt edilmiyor |

  Ku bandının iki yüksek hedefinde D3 iki alfabede de önde değil. Aydınlatma farkları da değişiyor
  (`TAKVIM_VE_YAYIN.md`, B.3).
- **Çok taşıyıcılı sinyal neden önemli.** 3GPP aşağı bağlantısı CP-OFDM'dir. Çok sayıda alt taşıyıcının toplamı olduğu
  için zaman örnekleri, alt taşıyıcılar QPSK taşısa da Gauss dağılımına yakındır. Yükselteç zaman örneklerini görür: bu
  bakımdan Gauss simgeler, doğrusal tasarımlar için OFDM'e tek taşıyıcılı QPSK'den daha yakın bir modeldir. Yani
  "QPSK daha gerçekçi" kendiliğinden doğru değil; hangi sistemin anlatıldığına bağlı. Öte yandan Gauss simgeler de OFDM'in
  yerini tutmaz: sabit zarf CP-OFDM ile bağdaşmaz, %17,5 sınırı alt taşıyıcıların kiplenimine aittir ve bu çalışmada
  OFDM ile hiçbir cephe ya da tespit sonucu hesaplanmadı (OFDM benzeri bir dalga biçimiyle yinelenmemiş tek bir deneme
  `TAKVIM_VE_YAYIN.md`, B.3'te).
- **Seçenekler.**

  | Seçenek | Sonuçlar için anlamı | İş |
  |---|---|---|
  | (a) Gauss kalır, sınır yazılır | Hiçbir sayı değişmez. Tespitte D3 ile D4 hakkındaki her cümle "Gauss kullanıcı simgeleriyle" koşulunu ve QPSK sonucunu taşır. Simge ile EVM sınırı arasındaki uyumsuzluk sınırlılık olarak kalır; hakem sorabilir | Yeni koşu yok; metinlerin koşulu taşıdığı kontrol edilir |
  | (b) Çalışma QPSK'ye geçer | Bütün cepheler, farklar ve tespit tabloları değişir; bugünkü sayıların hiçbiri taşınamaz. Simge ile sınır uyumlu olur. Ama D3'ün içindeki yükselteç modeli, sürüş sınırları ve D1g üst sınırı Gauss sinyal için kurulu; `log2(1 + SINDR)` hızı QPSK'nin taşıdığı hız değil ve QPSK 2 bit/s/Hz'i geçemez, oysa ana cephelerin üst hedefleri bunun üstünde. Bunlar için yeni bir tanım gerekir | Tanım ve kod değişikliği, testler, bütün deneylerin baştan koşulması, rapor, not, makale, slayt ve belgelerin yeniden üretilmesi ve yeniden kontrolü. `src/satisac` değişince saklanan bütün noktalar geçersiz olur |
  | (c) Gauss ana durum kalır, QPSK iki ana duruma eklenir | Bugünkü sayılar kalır; iki ana durumda alfabenin etkisi bütün hedeflerde görünür. Öbür 12 cephe, sınır taraması ve D2c hakkında QPSK için bir şey söylenemez. (b)'deki hız ve model uyarıları QPSK satırları için de geçerli | İki ana cephenin kalan hedefleri: her birinde 12 hedefin üçü yapıldı. Kontrol betiği `src/satisac` değişmeden çalışıyor, yani saklanan sonuçlar geçerli kalır; raporlara bir bölüm eklenir |

- **Süre hakkında bilinenler.** Son tam koşu, Gauss simgelerle, yaklaşık 17 CPU saati sürdü (`README.md`); günlüğüne göre
  (`results/c3/data/rerun.log`) 24 Aralık'ta 01.59'da başladı, 08.48'de bitti (UTC, üç süreçle). Alfabe kontrolü iki
  durum, üçer hedef ve üçer tohumla, Gauss kontrolü içinde olmak üzere 3,8 CPU saati sürdü. QPSK ile bir cephenin ya da
  tam koşunun süresi ölçülmedi. (b) ve (c)'nin çalışma saati tahmin edilmedi; `TAKVIM_VE_YAYIN.md` içindeki iki tahminde
  bunun için ayrı bir satır yok.
- **Ne kontrol edilmeli.** Anlatılmak istenen sistem tek taşıyıcılı mı, OFDM mi? Tek taşıyıcılı ve QPSK ise (b) ya da
  (c) daha savunulabilir; OFDM ise asıl eksik olan QPSK değil, çok taşıyıcılı bir denetimdir ve o üç seçeneğin
  hiçbirinde yok. Tespit bölümü tezde ne kadar ağırlık taşıyacak?

### Enstitü (ertelendi, 26 Aralık 2026)

- **Durum.** Bu sorular enstitüye sorulacak; aday şimdilik araştırma ve geliştirmenin sürmesini, soruların daha sonra
  yeniden açılmasını istedi. Yanıtlar gelene kadar hiçbir belgede bir enstitü kuralı varsayılmaz.
- **Önce yanıtlanması gerekenler.** Teslim tarihi (1) ve yayın koşulu (5): süre 82–84 haftadan kısaysa ilk çıkarılacak iş
  makaledir (yaklaşık 73 hafta kalır); yayın mezuniyet koşuluysa makale çıkarılamaz, kapsam başka yerden daralır.
- **En geç ne zaman.** 1–5, danışmanla kapsam ve kapı tarihleri kesinleşmeden (A7); 7–10, tezin ilk bölümü yazılmadan;
  11, ilk ölçümden önce.

| ✓ | No | Soru | Neyi belirler |
|---|---|---|---|
| [ ] | 1 | Azami süre ne, kaç dönem kaldı, tez en geç hangi tarihte teslim edilir? | Takvim ve kapsam (A7) |
| [ ] | 2 | Ek süre alınabilir mi, koşulu ne? | Takvim |
| [ ] | 3 | Tez önerisi ya da başlık için resmî onay gerekiyor mu, son tarihi ne? Başlık sonradan değişebilir mi? | Başlık |
| [ ] | 4 | Seminer zorunlu mu, ne zaman verilmeli? | Takvim |
| [ ] | 5 | Mezuniyet için yayın şart mı? Gönderilmiş olması yeter mi, kabul mü gerekir? Teze giren makale için kural var mı? | Makalenin kapsamda kalması (A6) |
| [ ] | 6 | Teslimden savunmaya ne kadar geçer? Son tarih teslimi mi, savunmayı mı kapsar? | Takvim |
| [ ] | 7 | Tez dili ne? Türkçe yazılırsa geniş bir İngilizce özet isteniyor mu, uzunluğu ne? | Yazım |
| [ ] | 8 | Zorunlu şablon (Word, LaTeX), sayfa sınırı (ekler ve kaynakça sayılıyor mu) ve kaynak gösterme biçimi ne? | Yazım |
| [ ] | 9 | Benzerlik oranı sınırı ne? Herkese açık bir depodaki metnin tezde yer alması sorun olur mu? | Yazım, depo |
| [ ] | 10 | Yapay zekâ araçları dahil, araç kullanımı için kural ya da beyan var mı? | A11 |
| [ ] | 11 | Laboratuvar ölçümü ya da veri paylaşımı için izin gerekiyor mu? | A4 |

## 3. Yeni sonuçlarda neye bakmalı

Önce `RESULTS_NOTES.md` Bölüm 1 ve 3'ü okuyun, sonra bu sırayla kontrol edin. "RESULTS" sütunu
`results/c3/RESULTS.md` içindeki bölüm başlığıdır, "NOTES" sütunu `results/c3/RESULTS_NOTES.md` içindeki bölüm.

| ✓ | Ne | RESULTS | NOTES | Sorulacak soru |
|---|---|---|---|---|
| [ ] | Tutarlılık | "Consistency checks over all stored operating points" | 4 | Bütün satırlarda ihlal sıfır mı? Son satır, çözücünün çözdüğünü bildirdiği D3 başlangıçlarından ortak değerlendiricinin reddettiklerini sayar (750'de 0; yalnızca son ayarlama denemesi saklı). Tablonun altındaki cümle: 217 D3 kaydının 39'unda tasarım yok (25'inde yapıldı ama hedefi ölçüde tutmadı, 14'ünde hiç yapılamadı) |
| [ ] | Bulunamayan noktalar | "Search health"; "Targets above the last point of a design" | 4 | `n.f.`, `EVM` ve `SINDR` "imkânsız" değil "bütçe içinde bulunamadı" demek; çizgi (–) bir üst sınırın hedefi dışladığını ya da noktanın koşulmadığını gösterir. Arama sağlığı listesinde 22 kayıt var; 16'sında D2 ya da D3'ün noktası varken D4'ünki yok (15'i DC sınırı altında, biri sınırsız: K = 2, 9,00 dB) ve bu D4'ün gerçek sınırı olabilir. Metin böyle mi okuyor? |
| [ ] | İzinli güç oranı | "Output power that the emission rules permit" | B1 | Simge hızı ile darbe biçimlendirilmiş oran karıştırılmamış mı? |
| [ ] | Bağlayan kural | "Which rule binds" | B1, B7 | Sürüşü durduran kural ile tasarımı durduran kural (EVM) ayrı mı anlatılıyor? |
| [ ] | Kısa okunan noktalar | "Emission rules on the pulse-shaped points" | 4 | En büyük eksik ve bedeli kabul edilebilir mi? Ku bandında D4'ün maske eksiklerinin tek yönlü olması açıklandı (A1, DEC-45) |
| [ ] | Ayarlama | "Calibration of D2, D3 and D4" | B1 | EVM kuralı altında D2 düşük hedefleri çok aşıyor; karşılaştırma bu yüzden eşit hızda |
| [ ] | Cephelerin okunması | "Fronts — minimum user rate against illumination", ilk tablo | Bölüm 1'den önceki "Cephelerin okunması" | D4'ün daha yüksek hedefe yapılmış tasarımı aldığı hedefler ve 0,99 dB'ye varan fark makul mü? D2c'nin 0,95 dB'ye varan farkla (ana durumda en çok 0,54 dB) D2 tasarımını alması makul mü? Cephelerin sorulan en düşük hızdan başlaması (DEC-44) doğru mu? |
| [ ] | D3'ün kazancı | "Differences in illumination at equal minimum rate", D3 − D2 ve D1g − D2 satırları | B2, 3 | Kazanç hangi hızda ve bantta? D1g uzaklığının EVM kuralının bedelini içerdiği yazılı mı? |
| [ ] | Sabit zarf | aynı bölüm, D4 − D3 ve D1c − D4 satırları | B3 | Simge hızı ile "shaped" satırlarını ayrı okuyun; aralığın sonundaki değerler durumlar arasında karşılaştırılamaz |
| [ ] | D2c | aynı bölüm, D4 − D2c; "Tables of every case" → `s8_nadir_p2_k4` → "Operating points chosen for D2c" | B4 | Ana durumda arama 1,71 dB hedefine kadar hiç kırpma seçmiyor (orada cephe D2 tasarımını alıyor), 3,21 dB'den başlayarak 6, 6, 4, 3 ve 3 dB kırpma düzeyini seçiyor. 3,21 dB'de D2c, D2'nin 0,13 dB altında okunuyor (A1). Beklediğiniz bu mu? |
| [ ] | Eşit DC güç | aynı bölüm, `at DC`, `per unit DC power` ve `resized` satırları | B5 | Üç satır türü birbirine karıştırılmamış mı; yüksek hızda işaret iddiası var mı? |
| [ ] | Sızıntı sınırının taranması | "Sweep of the emission limit" | B6 | Sınır sıkılaştıkça D4 − D3'ün büyümesi hangi hedefte gösterildi? |
| [ ] | Ku bandı | "Second case: Ku band" | B7 | D4 birkaç hedefte izinli genliğin altında; bu yazılı mı? 8 × 8 dizi 3GPP uydusu değil, onun yerine konan bir modeldir |
| [ ] | Doyum gücü | "Sensitivity to the saturation power" | B8 | 3 / 5 / 7 dB arasında hangi cümleler değişiyor? |
| [ ] | 16QAM duyarlılığı | "Sensitivity to the modulation-quality limit (16QAM, 12.5 %)" | B9 | %12,5 sınırıyla hangi hedefler kayboluyor, hangi cümle değişiyor? D2c bu sınırla koşulmadı (A8) |
| [ ] | Tohum ve blok boyu | "Seeds and block sizes" | 4 | Saklanan sonuç tek tohumdur; D4'ün tohum yayılımı düşük hedeflerde 0,22–0,39 dB, iki ana durumun karşılaştırılan ve 0 dB'nin üstündeki hedeflerinde, cephenin aldığı tasarımda, 0,05–0,21 dB (A1). Bundan küçük bir farka yüklenen bir cümle var mı? |
| [ ] | Bozulmanın yönü ve model varsayımları | "Where the distortion goes"; "Checks of the modelling assumptions" | 4 | Analitik model ile zaman bölgesi örtüşüyor mu? |
| [ ] | Gösterilmeyenler | — | 5, 7 | Eksik bulduğunuz bir sınırlılık var mı? |

Tespit sonuçları ayrı dosyada, `results/c3/detection/DETECTION.md`:

- [ ] "Main case" ve "Contrast case" haritaları: hangi referans anteni kazancından sonra D4 geride değil? Yalnızca
      kullanıcı verisini bilen, referans anteni olmayan alıcıda D4 neden kaybediyor?
- [ ] Bu haritaların hepsi Gauss simgelerledir. QPSK ile karşılığı `results/c3/alphabet/ALPHABET.md`, "Answer": D3'ün
      hangi üstünlüğü kalıyor, hangisi kalmıyor (A12)?
- [ ] ‡ ve § işaretli tasarımlar sıralanmaz. Düşük ve orta hedeflerde D2'nin neden çoğu kez ‡ olduğuna bakın.
- [ ] Bazı hedeflerde D4'ün ve D2c'nin altındaki not (DEC-43, DEC-44): cephe orada başka bir tasarım alıyor.
- [ ] Farkı 0,5 dB'ye yakın satırlar (A9).
- [ ] "Scatter": veri durum başına tek yerleşim ve tek tohum içeriyor.

## 4. Genel kontrol listesi

Sıra önem sırasıdır. Her maddeyi bitirince yanına tarih yazın; bulduğunuz her tutarsızlığı iletin.

| # | Ne | Nerede | Nasıl | Süre |
|---|---|---|---|---|
| 1 | Önerme 1'in ispatı | `FORMULATION.md` Bölüm 4 | Adım adım elle izleyin: `R_y − Σ v_k v_k^H ⪰ 0` neden doğru, ideal modeldeki SINR neden SINDR'a eşit | 45 dk |
| 2 | Yayın kuralları | TS 38.108 V19.3.0: Tablo 6.6.3.2-2 (24 dB), 9.7.3.2a-2 (16 dB), 6.6.4.2-1 (maske), 6.5.2.2-1 (EVM), 5.3.2-1 (işgal edilen bant) | K4'teki değerlerle ve kanal genişlikleriyle karşılaştırın | 45 dk |
| 3 | 3GPP senaryo parametreleri | `PARAMETERS.md`; S bandı: TR 38.821 Tablo 6.1.1.1-1 ve -2; Ku bandı: TR 38.863 V20.0.0 Tablo 6c.2.2.1-2 ve 6c.2.2.2-1 | EIRP yoğunluğu, anten kazancı, gürültü sayısı değerlerini kaynakla karşılaştırın | 45 dk |
| 4 | Bağlantı bütçesi | `src/satisac/scenarios.py`; `tests/test_satisac_link.py`, `tests/test_satisac_scenarios.py` | Bir satırı elle hesaplayın: 600 km, 2 GHz, EIRP 20 MHz kanal üzerinden, gürültü 15,264 MHz simge hızı üzerinden; bütün dizi doyumda, tek hüzme, dört kullanıcının ortalama kazancıyla: 16,5 dB | 30 dk |
| 5 | Yükselteç serisi | `FORMULATION.md` 3.3; Demir ve Björnson 2021 | Bussgang kazancı formülünü kaynaktakiyle karşılaştırın | 45 dk |
| 6 | Bir çalışma noktasını yeniden üretin | aşağıdaki komut | Çıktıyı `RESULTS.md` içindeki satırla karşılaştırın | 15 dk |
| 7 | Testler | `uv run pytest` | Hepsi geçmeli; bütün takım yaklaşık 20 dakika | 25 dk |
| 8 | Şekiller | `results/c3/*.png` | İçi boş işaret: hedefini ya da EVM kuralını kaçıran ya da bir yayın kuralının ne kadar az olursa olsun altında okunan nokta; eksen ve birimler anlamlı mı | 30 dk |
| 9 | Yeni sonuçlar | Bölüm 3 | Tabloyu satır satır izleyin | 2–3 saat |
| 10 | Tespit modeli | `DETECTION_MODEL.md` Bölüm 5, 10 ve 11 | Varsayımları alıcı deneyiminizle karşılaştırın (A3) | 1 saat |
| 11 | En yakın çalışmalar | A5 | Tam metin okuyun | 15–20 saat, A5'in 1. ve 2. grubu hariç |
| 12 | Sınırlılıklar | `FORMULATION.md` Bölüm 8 | Deneyiminize göre gerçek dışı bulduğunuz varsayımı işaretleyin | 30 dk |

Madde 6 için komut (ana durum, tek nokta; üç ile beş dakika):

```bash
uv run python -c "
from math import log10
from satisac import pa, scenarios, study, waveform
scn = scenarios.build('s8_nadir', pa.Rapp(2.0), n_users=4)
rules = scenarios.emission_limit('s8_nadir', evm_max=waveform.EVM_QPSK)
rec = study.point(scn, 3.213, limits=study.drive_limits(scn.amp, rules), seed=20261222)
for name, r in rec['designs'].items():
    if r.get('feasible') and 'gs' in r:
        print(name, round(10 * log10(r['gs']), 2), round(r['min_sindr_db'], 2))
"
```

Birinci sütun simge hızındaki aydınlatmadır (dB). Karşılaştırılacak satır: `RESULTS.md`, "Tables of every case",
`s8_nadir_p2_k4`, simge hızı tablosu, hedef 3,21 dB. Komut 24 Aralık'ta çalıştırıldı; yedi değer de satırla
aynı çıktı. İkinci sütun, tasarımın simge hızı modelindeki en küçük SINDR değeridir; D4'te hedefin üstünde
olması beklenir, çünkü tasarım darbe biçimlendirmeden sonraki değere göre ayarlanır.

## 5. Bilinen zayıf noktalar (hakem ya da danışman soracaktır)

- **Tasarımlar simge hızında yapılıyor.** Sızıntı oranı ve maske, tek eleman sinyalinden türetilen bir sürüş
  sınırı olarak giriyor; dizi sinyalinde ölçülüyor ama kısıt olarak konmuyor. SINDR hedefi ve EVM kuralı darbe
  biçimlendirilmiş sinyalde ölçülerek ayarlanıyor. Yalnızca D2c dalga biçimi düzeyinde aranıyor.
- **Karşılaştırma tam simetrik değil.** D2c bütün kuralları kendi dalga biçiminde ölçerek tutuyor; D2, D3 ve
  D4'te sızıntı ve maske sürüş sınırı üzerinden. D4'ün EVM'si kullanıcılar arası girişimi de sayar,
  doğrusal tasarımlarınki saymaz. D4, bir bloğun bütün simgelerini önceden bilir ve blok başına bir eniyileme
  ister; gerçek zamanlı bir yöntem değildir.
- **D2c bir aramadır.** Bir simge bloğunda aranır, ikinci blokta kabul edilir ve o ikinci bloktan raporlanır;
  yani raporlanan blok seçime katılır. Araması D2'ninkinden zayıftır (geri çekme payı en çok 12 dB); cephesi bunu,
  sızıntı oranını ve maskeyi raporlanan bloğunda tutan D2 tasarımlarını alarak örter; beş hedefte örtemiyor (DEC-44,
  DEC-46).
- **D3 ve D4 için küresel eniyilik yok.** İkisi de durağan nokta. D1g ve D1c aynı hızda ne kadar daha
  kazanılabileceğini sınırlar, ama EVM kuralını bilmez; kural bağladığında uzaklık kuralın bedelini de içerir.
  Daha iyi bir D4 bulunabilir; aramasının bilinen sınırları A1'de.
- **Tek tohum, durum başına tek yerleşim.** Saklanan sonuçlar tek tohumdan. Yayılım iki ana durumun düşük hedeflerinde
  ölçüldü: D4'te 0,22–0,39 dB, D3'ün tasarımında 0,02 dB (DEC-45); saklanan tohum orada D4 için denenenlerin en düşüğü.
  D4 ayrıca iki ana durumun karşılaştırılan bütün hedeflerinde üç tohumla yapıldı. Bunların 0 dB'nin üstündekilerinde,
  cephenin aldığı tasarımda 0,05–0,21 dB; Ku 4,44 dB'nin kendi tasarımlarında 0,37 dB; S −2,79 ve −0,29 dB'de 0,19 ve
  0,17 dB (darbe biçimlendirmeden sonra; DEC-53 verisi).
  Öbür 12 cephede ölçülmedi. Kullanıcı yerleşiminin etkisine yalnızca ana Ku durumunun üç orta hedefinde, beş
  yerleşimle ve Gauss simgelerle bakıldı (DEC-56): D3 − D2 ve D4 − D3 aydınlatma farklarının işareti hiçbirinde
  değişmedi, büyüklükleri değişti; D4 ile D3 arasındaki dizi kazancı farkının ise işareti de değişti. S bandında yerleşimin etkisi ölçülmedi.
- **Simge alfabesi.** Kullanıcı simgeleri Gauss, EVM sınırı QPSK'nin. Yalnızca veriyi bilen ve referans anteni olmayan
  alıcıda D3'ün D4'e üstünlüğü QPSK ile ana S durumunda 0 dBi'de 11 hedefin hepsinde kayboluyor (DEC-53, A12). QPSK iki
  ana durumda denendi; öbür 12 cephe, öbür yerleşimler, D2c, 16QAM ve çok taşıyıcılı sinyal o kontrolde yok.
- **Tek taşıyıcı.** 3GPP aşağı bağlantısı CP-OFDM kullanır; sabit zarf OFDM ile bağdaşmaz. Bu, D4'ün pratikteki
  yerini sınırlar.
- **Kullanıcı sayısı az, kanal görüş hattı.** Dört kullanıcı (iki ve yedi ile birer deneme). Çok kullanıcılı
  karasal sonuçlar buraya taşınamaz.
- **Tespit modeli varsayımlara dayanıyor.** Uyduya doğru anten kazancı, parazit yankı ve referans kaydı
  varsayımdır; hareketli parazit yankı ve çoklu hedef yok (`DETECTION_MODEL.md`, Bölüm 10 ve 11).
- **Hiçbir şey ölçülmedi.** Yükselteç eğrisi ve DC yasası modeldir; bir uydu yükseltecinden alınmadı.
- **Bağımsız kontrol nereye kadar geçerli.** 24 Aralık koşusu ve ondan üretilen raporlar bağımsız kontrol edildi
  (DEC-45). Ardından yapılan düzeltmeler yedi parçada yazıldı, her biri ikinci bir okumayla denetlenip düzeltildi
  (DEC-46); üretilen makale metni ve notlar sonraki adımda aynı yolla düzeltildi (DEC-47), son bir
  tutarlılık okumasının bulguları da işlendi (DEC-50). Kasıtlı
  hata denemesinde testler 154 hatanın 154'ünü yakaladı; deneme rapor ve deney betiklerini kapsamıyor. Aday ve danışman
  hiçbirini kontrol etmedi.
- **Özgünlük geçici.** Tarama birkaç açık arama arayüzüne dayanıyor; birçok çalışma kısmen ya da özet
  düzeyinde okundu ve hiçbirini siz henüz okumadınız (A5).
