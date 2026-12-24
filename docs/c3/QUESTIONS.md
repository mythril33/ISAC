# C3 — Sorular, kararlar ve kontrol listesi

Durum: 24 Aralık 2026. Bu dosya adaya ve danışmana yöneliktir. Beş bölümü var: yanıtlanan sorular K1–K10
(Bölüm 1), şimdi açık olan sorular (Bölüm 2), yeni sonuçlarda neye bakılacağı (Bölüm 3), genel kontrol
listesi (Bölüm 4) ve bilinen zayıf noktalar (Bölüm 5). Kararların tam metni karar kaydındadır:
`docs/thesis-audit/DECISION_LOG.md`.

Sonuçlar 24 Aralık 2026'da biten tam koşudandır (tohum 20261222). Burada yalnızca bir kararı anlamak için
gereken sayılar yazılıdır; tamamı `results/c3/RESULTS_NOTES.md` (yorum) ve `results/c3/RESULTS.md` (tablolar)
içindedir. **Sayılar geçicidir:** DEC-41 ve DEC-42'nin bağımsız kontrolü bitmedi (A1).

## 1. Yanıtlanan sorular (K1–K10)

| Soru | Yanıt | Karar kaydı | Bundan kalan |
|---|---|---|---|
| K1 | Birleşik tez: deneysel çekirdek + düzeltilmiş çalışma (benzetim bölümü) + isteğe bağlı 3GPP sınır tablosu | DEC-32 | Yeni sayılar kararı değiştiriyor mu (A2) |
| K2 | Benzetime tespit modeli eklendi; karşılaştırma eşit kullanıcı SINDR'ında | DEC-32, DEC-43 | Kayıpların türü (A3) |
| K3 | İki "eşit DC güç" tanımı yan yana raporlanıyor, hiçbiri asıl ilan edilmiyor | DEC-32 | — |
| K4 | Ana durum S bandı, 20 MHz, 24 dB; ikinci durum Ku bandı, 100 MHz, 16 dB. Yayın maskesi ve EVM sınırı da kural | DEC-32, DEC-34, DEC-36 | 16QAM duyarlılığı (A8) |
| K5 | Rapp modeli (s = 2 ve s = 3) örnek model olarak kalıyor; ölçülen yükselteç eğrisiyle yinelenecek | DEC-32 | Ölçüme bağlı (A4) |
| K6 | 5 dB referans geri çekme varsayım olarak kalıyor; 3 ve 7 dB duyarlılık noktaları koşuldu | DEC-32 | — |
| K7 | Deneysel ayak tezin çekirdeği; ölçüm planlandı, yapılmadı | DEC-28, DEC-32 | Donanım ve plan soruları (A4) |
| K8 | Ölçümü beklemeyen, yalnızca benzetimle yayımlanabilir bir katkı aranıyor | DEC-32 | Aday seçimi (A6) |
| K9 | Metinlere beyan eklenmeyecek; okuma düzeyi etiketleri kalıyor | DEC-33 | — |
| K10 | C1 paralel sürüyor; issue 7 sekiz kalemlik listeye göre güncellendi; 13 ve 16 açık; PR 32 değiştirilmedi | DEC-32, DEC-33 | — |

### K1. C3 tez konusu olarak nasıl sürsün? (yanıtlandı, DEC-32)

- **Soru.** Benzetimin bulgusu beklenenden zayıftı; konu bu hâliyle mi sürsün, genişlesin mi, deneysel ayak mı
  eklensin?
- **Yanıt.** Birleşik tez: (1) üç sinyal ailesinin tek bir gerçek yükselteçte, aynı ölçülmüş sızıntı oranında
  izinli gücü ve yankı tespiti; öngörü ölçümden önce yazılır; (2) düzeltilmiş çalışma, benzetim bölümü olarak;
  (3) isteğe bağlı olarak TS 38.108'den bir gereksinim tablosu. Gerekçe ve seçenekler: `OZGUNLUK.md`.
- **Dikkat.** Karar eski senaryonun sayılarıyla verildi. Yeni koşuda ne değiştiği A2'de.

### K2. Algılama ölçütü "aydınlatma" olarak kalsın mı? (yanıtlandı, DEC-32 ve DEC-43)

- **Yanıt.** Aydınlatma ana ölçüt olarak kalıyor, yanına bir tespit modeli eklendi: hedefin yakınında,
  yerde, işbirliği yapan bir alıcı; doğrudan yolu bastırıp eşevreli bir aralıkta ilişki alıyor. Tanım:
  `DETECTION_MODEL.md`; sonuçlar: `results/c3/detection/DETECTION.md`.
- **Eşit SINDR (DEC-43).** Tespit raporu aynı SINDR hedefi için yapılmış tasarımları karşılaştırır. Sonuç
  raporunun cepheleri ise "en az bu SINDR ile en çok aydınlatma" sorusunu yanıtlar. En düşük hedeflerde iki
  rapor D4 için farklı tasarım gösterebilir. O hedeflerdeki tespit değerini kullanan metin, karşılaştırmanın
  eşit kullanıcı SINDR'ında olduğunu yazmalı ve değeri "D4'ün yapabileceğinin en iyisi" diye sunmamalı.
- **Sıralama hakkında.** Aydınlatmadaki sıra tespitte her zaman korunmuyor: alıcının referansına ve
  doğrudan yolun düzeyine bağlı. Savunulabilir ifade bu iki eksen üzerindeki haritadır; "sabit zarf daha kötü
  algılar" ya da "sıralama tersine döner" denmez (`DETECTION_MODEL.md`, Bölüm 9).
- Tek konumlu (monostatik) yankı hiçbir yerde varsayılmıyor.

### K3. "Eşit DC güç" hangi anlamda? (yanıtlandı, DEC-32)

- **Yanıt.** İki tanım yan yana: (i) yükselteçler aynı, ortalama DC tüketim eşit; (ii) yükselteçler dalga
  biçimine göre yeniden boyutlanır. (ii) için rapor iki kestirim verir; tasarım koşusu yapılmadı.
- **Yeni koşunun gösterdiği** (ana durum, D4 − D3, darbe biçimlendirmeden sonra). (i) altında D4 hesaplanan
  bütün hızlarda geride. (ii)'nin iki kestirimi düşük ve orta hızda da küçük eksi değer veriyor; yüksek hızda
  kestirimler birbirinden ayrılıyor ve orada ne değer ne işaret veriliyor. "İki tanım zıt işaret verir"
  cümlesi (DEC-27) bu koşuda düşük ve orta hız için **geçerli değil**. Bakılacak yer: `RESULTS_NOTES.md`, B5.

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
  Faz bozulması ve bellek yok; bütün elemanlar özdeş.
- **Yardımcı olur, şart değil.** S ya da Ku bandında bir katı hâl yükselteç için kamuya açık AM/AM ve AM/PM
  verisi biliyorsanız iletin. Gizli ya da işverene ait veri kullanmayın.

### K6. `P_sat` eşlemesi (yanıtlandı, DEC-32)

- **Yanıt.** Eleman başına doyum gücü, 3GPP EIRP yoğunluğunu tek hüzmeyle veren güç × 5 dB referans geri
  çekmedir ve varsayım olarak kalır. 5 dB yalnızca TR 38.821 Set-1 tablosunda, köşeli parantez içinde geçiyor.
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
- **Kalan.** Donanım yanıtlarınız ve danışmanın onayı: A4. Onlar gelmeden ölçüme başlanmaz.

### K8. Yayın (yanıtlandı, DEC-32)

- **Yanıt.** Ölçümü beklemeyen bir katkı bulunacak; tez birleşik kalıyor, buna ek olarak yalnızca benzetimle
  yayımlanabilir bir katkı aranıyor. Adaylar ve seçim: A6. Hedef dergi ya da konferans seçilmedi.
- Makale taslağındaki "ilgili çalışmalar" bölümü çoğu özet ya da kısmi metin düzeyinde okunmuş kaynaklara
  dayanıyor. Siz tam metin okumadan hiçbir yere gönderilmemeli (A5).

### K9. Beyan (yanıtlandı, DEC-33)

- **Yanıt.** Metinlere beyan eklenmeyecek. Kanıtla ilgili iki şey kalıyor: her literatür ifadesinin okuma
  düzeyi ve kaynağı sizin okuyup okumadığınız.
- Kurumun ya da hedef yayının kuralı araştırılmadı; bir beyan isterlerse o zaman eklenmesi gerekir.

### K10. C1 dönemi soruları (yanıtlandı, DEC-32 ve DEC-33)

- C1 (kod, sekiz kalemlik okuma listesi, literatür kapısı) paralel sürüyor. Issue 7'nin başlığı ve listesi
  güncellendi; issue 13 ve 16 açık kalıyor; birleştirilmiş olan PR 32 değiştirilmedi.

## 2. Açık sorular

A2–A7 sizden yanıt, karar ya da okuma bekliyor; A1 ve A8 bilgi içindir.

### A1. DEC-41 ve DEC-42'den kalan açık işler (bilgi)

Bunlar bitene kadar D4 sayıları ve cephe okumasına dayanan farklar geçicidir.

| İş | Neden önemli | Nerede |
|---|---|---|
| DEC-41 madde 1'in (D4'te en çok aydınlatan tasarımın saklanması) ve DEC-42'nin (cephelerin okunması) bağımsız kontrolü | İkisi de ikinci bir kontrol olmadan yapıldı ve sınandı | DEC-41 ve DEC-42, "Open" |
| Ku bandında D4'ün maske okumaları | Raporlanan blokta s = 2 cephesinde 11 noktanın 7'si 0,11–0,35 dB kısa, hepsi aynı yönde. Tek yönlü bir eksik saçılma değildir. Gidermenin bedeli çıkış gücünde en çok 0,05 dB | `RESULTS.md`, "Emission rules on the pulse-shaped points"; DEC-42, açık madde 2 |
| D4'ün tohumdan tohuma yayılımı | Düşük Ku hedeflerinde düzeltmeden önce üç tohum arasında yaklaşık 0,3 dB idi; yeniden ölçülüp cephenin yanında verilmeli | DEC-41, "Open" |
| Cephe sonunda D4 | En yüksek hedeflere yakın bir D4 tasarımı doğrudan bir tasarımın 0,1–0,15 dB altında kalabilir (tek nokta denendi). Raporların iki tasarımı ayırmak için aradığı 0,5 dB'nin altında | DEC-41, "Open" |

DEC-42'nin birinci açık maddesi (tespitte "eşit SINDR" mi, "en az SINDR" mi) DEC-43 ile kapandı.

### A2. Yeni sonuçlar K1 kararını değiştiriyor mu? (danışmanla)

- **Neden soruluyor.** K1 yanıtlandığında bulgu şuydu: D3, D2'ye göre düşük ve orta hızda ölçülebilir bir şey
  kazandırmıyor; D2c ana durumda D4'e yetişiyor. Yeni kurallar, düzeltilmiş aramalar ve ayarlamayla bu iki
  cümle değişti:
  - D3 − D2, sekiz S bandı durumunda düşük ve orta hızda en çok 0,89 dB; ana durumda orta hızda yaklaşık sıfır.
    Ku bandında (s = 2) düşük / orta hızda 1,31 / 1,02 dB. EVM kuralının bağladığı noktalarda D1g'ye uzaklık
    kuralın bedelini de içerir, bu yüzden "kazancın tavanı" gibi okunamaz.
  - D4 − D3, ana durumda darbe biçimlendirmeden sonra orta hızda 0,94 dB; izinli güçlerin oranından (1,84 dB)
    küçük.
  - D2c ana durumda ortak hız aralığının tamamında D4'ün altında: 0,52 ile 2,05 dB arasında.
- **Dikkat.** `OZGUNLUK.md`'deki C, D, E ve F değerlendirmeleri eski sayılara dayanıyor. Oradaki "yapılmış"
  kararları çalışmaların içeriğiyle ilgilidir; yeni sayılar tek başına özgünlük kanıtı değildir.
- **Şimdilik varsayılan.** DEC-32 geçerli.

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
3. **Yazılım.** Radyo hangi yazılımla sürülecek (UHD, GNU Radio, pyadi-iio, MATLAB), hangi işletim sisteminde?
4. **Kapsam.** Yalnızca E1–E3 mü, yoksa E4 (ve AB sınıfı yükselteçle E5) de mi?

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
   Himed 2015, 10.1109/radar.2015.7131100, ve orada sayılan üç ön baskı.
3. **Benzetim bölümünün en yakın çalışmaları.** Sıra ve her biri için yanıtlanacak sorular: `LITERATURE.md`,
   Bölüm 5 (on iki kalem; `OKUMA_REHBERI.md` adım 6 da oraya gönderir). İlk altısı: Zhang vd. 2026
   (arXiv 2507.14018); Chukkapalli vd. 2025; M. Zhang vd. 2026 (J. Microwaves); Mollén, Larsson, Eriksson 2016
   (arXiv 1510.01397); Tsinos vd. 2020; Qureshi vd. 2026 (arXiv 2610.26153).
4. **Savunma için ayrıca** (`OZGUNLUK.md`, Bölüm 5): Pang, Zhou, Zhang 2022 (IEEE TWC); Jee, Kwon, Park 2020
   (10.1109/tvt.2020.3026752); Gökçeli vd. 2020 (IEEE Access).

Her çalışma için tek soru yeter: "C3'ün yaptığını yapıyor mu, nerede ayrılıyor?" Yayıncı sitelerindeki metinler
için üniversite kütüphanesi gerekiyor. **Şimdilik varsayılan:** hiçbir özgünlük iddiası yazılmaz, taslak hiçbir
yere gönderilmez.

### A6. Ölçümsüz yayın katkısı: hangi aday? (danışmanla)

DEC-35'te daraltılmış hâliyle sürdürülebilir bulunan dört aday var; hepsi "kısmen yapılmış", hiçbiri seçilmedi:

- (a) eşit sızıntı sınırında ve eşit kullanıcı SINDR'ında tespit haritası;
- (b) her bantta çalışma noktasını hangi verici kuralının belirlediği ve EVM kuralı bağlayınca
  yükselteç-farkında ön kodlayıcının kazandırıp kazandırmadığı;
- (c) kullanıcılardaki EVM kuralının, sabit zarflı dalga biçiminde veriyi bilen bir algılama alıcısının
  açıklayamadığı payı sınırlamaması;
- (d) buna çare olarak algılama yönünde bir dalga biçimi sadakati kısıtı.

Adaylar yeni koşudan önce yazıldı; yeni sayılarla yeniden değerlendirilip önünüze konacak. (a) ve (c) için
belirleyici yakın çalışmalar yalnızca özet düzeyinde okundu (Searle vd. 2024; Liu, Li, Himed 2015).

### A7. Dalın birleştirilmesi ve takvim

- Çalışma dalının `main`'e birleştirilmesi her seferinde ayrıca sorulur; onayınız olmadan yapılmaz.
- DEC-32'deki 24–29 haftalık toplam artık düşük: tespit modeli, Ku durumu ve C1'in paralel sürmesi hesapta
  yoktu. Yeni tahmin hazırlanacak; danışmanın teslim tarihi bunun için gerekli.

### A8. Sırada olan koşular (bilgi)

- 16QAM EVM sınırıyla (%12,5) duyarlılık koşusu (DEC-36). Bu dosya yazılırken sonucu depoda yoktu.
- Ölçüm provasının (`results/c3/bench_dryrun.md`) bugünkü kodla tam koşusu.

## 3. Yeni sonuçlarda neye bakmalı

Önce `RESULTS_NOTES.md` Bölüm 1 ve 3'ü okuyun, sonra bu sırayla kontrol edin. "RESULTS" sütunu
`results/c3/RESULTS.md` içindeki bölüm başlığıdır, "NOTES" sütunu `results/c3/RESULTS_NOTES.md` içindeki bölüm.

| ✓ | Ne | RESULTS | NOTES | Sorulacak soru |
|---|---|---|---|---|
| [ ] | Tutarlılık | "Consistency checks over all stored operating points" | 4 | Sınır ve sıra denetimlerinde ihlal sıfır mı? Son satır (D3'te değerlendiricinin reddettikleri) bir ihlal değil, çözücü sayımıdır |
| [ ] | Bulunamayan noktalar | "Search health"; "Targets above the last point of a design" | 4 | `n.f.`, `EVM` ve `SINDR` "imkânsız" değil "bütçe içinde bulunamadı" demek; metin böyle mi okuyor? |
| [ ] | İzinli güç oranı | "Output power that the emission rules permit" | B1 | Simge hızı ile darbe biçimlendirilmiş oran karıştırılmamış mı? |
| [ ] | Bağlayan kural | "Which rule binds" | B1, B7 | Sürüşü durduran kural ile tasarımı durduran kural (EVM) ayrı mı anlatılıyor? |
| [ ] | Kısa okunan noktalar | "Emission rules on the pulse-shaped points" | 4 | En büyük eksik ve bedeli kabul edilebilir mi; Ku bandında D4'ün maske eksikleri neden tek yönlü (A1)? |
| [ ] | Ayarlama | "Calibration of D2, D3 and D4" | B1 | EVM kuralı altında D2 düşük hedefleri çok aşıyor; karşılaştırma bu yüzden eşit hızda |
| [ ] | Cephelerin okunması | "Fronts — minimum user rate against illumination", ilk tablo | Bölüm 1'den önceki "Cephelerin okunması" | D4'ün daha yüksek hedefe yapılmış tasarımı aldığı hedefler ve 0,99 dB'ye varan fark makul mü? |
| [ ] | D3'ün kazancı | "Differences in illumination at equal minimum rate", D3 − D2 ve D1g − D2 satırları | B2, 3 | Kazanç hangi hızda ve bantta? D1g uzaklığının EVM kuralının bedelini içerdiği yazılı mı? |
| [ ] | Sabit zarf | aynı bölüm, D4 − D3 ve D1c − D4 satırları | B3 | Simge hızı ile "shaped" satırlarını ayrı okuyun; aralığın sonundaki değerler durumlar arasında karşılaştırılamaz |
| [ ] | D2c | aynı bölüm, D4 − D2c; "Tables of every case" → `s8_nadir_p2_k4` → "Operating points chosen for D2c" | B4 | Ana durumda düşük ve orta hızda arama hiç kırpma seçmiyor, kırpma yalnızca yüksek hızda (3–6 dB düzeyinde). Beklediğiniz bu mu? |
| [ ] | Eşit DC güç | aynı bölüm, `at DC`, `per unit DC power` ve `resized` satırları | B5 | Üç satır türü birbirine karıştırılmamış mı; yüksek hızda işaret iddiası var mı? |
| [ ] | Sızıntı sınırının taranması | "Sweep of the emission limit" | B6 | Sınır sıkılaştıkça D4 − D3'ün büyümesi hangi hedefte gösterildi? |
| [ ] | Ku bandı | "Second case: Ku band" | B7 | D4 birkaç hedefte izinli genliğin altında; bu yazılı mı? 8 × 8 dizi 3GPP uydusu değil, onun yerine konan bir modeldir |
| [ ] | Doyum gücü | "Sensitivity to the saturation power" | B8 | 3 / 5 / 7 dB arasında hangi cümleler değişiyor? |
| [ ] | Tohum ve blok boyu | "Seeds and block sizes" | 4 | Tek tohum: ondalık desibellik farklara yüklenen bir cümle var mı? |
| [ ] | Bozulmanın yönü ve model varsayımları | "Where the distortion goes"; "Checks of the modelling assumptions" | 4 | Analitik model ile zaman bölgesi örtüşüyor mu? |
| [ ] | Gösterilmeyenler | — | 5, 7 | Eksik bulduğunuz bir sınırlılık var mı? |

Tespit sonuçları ayrı dosyada, `results/c3/detection/DETECTION.md`:

- [ ] "Main case" ve "Contrast case" haritaları: hangi referans anteni kazancından sonra D4 geride değil? Yalnızca
      kullanıcı verisini bilen, referans anteni olmayan alıcıda D4 neden kaybediyor?
- [ ] ‡ ve § işaretli tasarımlar sıralanmaz. Düşük ve orta hedeflerde D2'nin neden çoğu kez ‡ olduğuna bakın.
- [ ] En düşük hedefte D4'ün altındaki not (DEC-43): cephe orada başka bir tasarım alıyor.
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
  yani raporlanan blok seçime katılır.
- **D3 ve D4 için küresel eniyilik yok.** İkisi de durağan nokta. D1g ve D1c aynı hızda ne kadar daha
  kazanılabileceğini sınırlar, ama EVM kuralını bilmez; kural bağladığında uzaklık kuralın bedelini de içerir.
  Daha iyi bir D4 bulunabilir.
- **Tek tohum, durum başına tek yerleşim.** Tasarımların tohumdan tohuma yayılımı bu koşuda ölçülmedi (A1).
- **Tek taşıyıcı.** 3GPP aşağı bağlantısı CP-OFDM kullanır; sabit zarf OFDM ile bağdaşmaz. Bu, D4'ün pratikteki
  yerini sınırlar.
- **Kullanıcı sayısı az, kanal görüş hattı.** Dört kullanıcı (iki ve yedi ile birer deneme). Çok kullanıcılı
  karasal sonuçlar buraya taşınamaz.
- **Tespit modeli varsayımlara dayanıyor.** Uyduya doğru anten kazancı, parazit yankı ve referans kaydı
  varsayımdır; hareketli parazit yankı ve çoklu hedef yok (`DETECTION_MODEL.md`, Bölüm 10 ve 11).
- **Hiçbir şey ölçülmedi.** Yükselteç eğrisi ve DC yasası modeldir; bir uydu yükseltecinden alınmadı.
- **Bağımsız inceleme son değişiklikleri kapsamıyor.** Kod ve sonuçlar bir kez bağımsız incelendi, bulgular
  düzeltildi (DEC-30) ve sonraki düzeltme turları ayrıca sınandı; DEC-41 madde 1 ve DEC-42 bunların dışında
  (A1). Ayrıntı: `VALIDATION.md`.
- **Özgünlük geçici.** Tarama birkaç açık arama arayüzüne dayanıyor; birçok çalışma kısmen ya da özet
  düzeyinde okundu ve hiçbirini siz henüz okumadınız (A5).
