# C3: özgünlük değerlendirmesi ve yeni yön adayları

**Durum:** 22 Aralık 2026. Karar belgesi; K1 kararının girdisi. Sürüm 0.1.

> **Not (24 Aralık 2026).** Bu belge 22 Aralık'ta yazıldı ve değerlendirmeleri değiştirilmedi.
>
> - **Sayılar eski.** Buradaki çalışma sonuçları, 24 Aralık 2026'dan önceki koşuların (eski senaryo: 2 GHz, 30 MHz)
>   sonuçlarıdır. Bugünkü sayılar `results/c3/RESULTS.md` ve `results/c3/RESULTS_NOTES.md` içindedir; cephelerin nasıl
>   okunduğu ve bağımsız kontrolün sonucu DEC-44, DEC-45 ve DEC-46'dadır. Eski sayılara dayanan C, D, E ve F
>   ifadeleri bugünkü sonuçlar için alıntılanmamalı (`QUESTIONS.md`, A2).
> - **Simge alfabesi.** Bu belgedeki bütün benzetim sonuçları Gauss dağılımlı kullanıcı simgeleriyledir. Sonraki kontrol
>   (DEC-48, DEC-53; iki ana durumda 11 ve 10 hedef), yalnızca kullanıcı verisini bilen ve referans anteni olmayan yer
>   alıcısında D3 ile D4'ün tespit sırasının QPSK simgelerle değiştiğini gösterdi. Ana S durumunda, uyduya doğru 0
>   dBi'de D3 Gauss simgelerle bütün hedeflerde önde, QPSK ile hiçbirinde değil (önde: en az 0,5 dB). Yayın
>   adaylarına etkisi `TAKVIM_VE_YAYIN.md`, B.3'te.
> - **Takvim geçersiz.** 24–29 haftalık toplamın yerini `TAKVIM_VE_YAYIN.md` içindeki tahmin aldı.
> - **Karar verildi.** K1 için Bölüm 6'daki (a) seçeneği seçildi: birleşik tez (DEC-32). Kapsam sonra daraltıldı ve C1'e
>   ara verildi (DEC-51; 25 Aralık 2026).

Bu belge iki soruyu yanıtlar: C3 çalışmasının sekiz iddiası (A–H) önceki çalışmalara göre özgün mü, ve özgün değilse hangi yöne dönülebilir?

## 1. Sonuç

- **Sekiz iddianın hiçbiri bugünkü hâliyle bir tezin ana katkısını taşımıyor.** Yedisi "büyük ölçüde önceden yapılmış", biri (üst sınır, B) "küçük bir adım" olarak değerlendirildi. Çürütme aramaları sekizini de zayıflattı.
- **Temiz, boş bir alan bulunmadı.** Önerilen 21 yeni yönün 21'i de "kısmen yapılmış" çıktı; hiçbiri "bulunamadı" değil.
- **Üç ayrı puanlama aynı birleşimi önerdi:** deneysel çekirdek (tek yükselteçte, eşit ölçülmüş sızıntıda sinyal ailelerinin izinli gücü ve yankı tespiti) + düzeltilmiş mevcut çalışma (benzetim bölümü olarak, iddialar "bilinen" diye yazılarak) + isteğe bağlı küçük bir 3GPP gereksinim tablosu.
- **Bu birleşimin de özgünlüğü dört okunmamış çalışmaya bağlı** (Bölüm 5). Onlar tam metinden okunmadan konu kesinleştirilmemeli.

## 2. Bu değerlendirme nasıl yapıldı

- **Okuma:** 74 çalışmanın okuma kaydı çıkarıldı (56 tam metin, 18 yalnızca özet); kayıtlar ikinci, ayrı bir okumayla kontrol edildi (74 kaydın 73'ünün kontrol dosyası var; `hua2023` için yok). Kayıtlar `docs/c3/literature/records/` altında.
- **Hakemlik:** her iddia için bir hakem kararı yazıldı; ardından çürütme aramalarında (B ve C için üçer, diğerleri için birer) iddiayı öldürecek çalışma arandı.
- **Yön önerisi:** sekiz açıdan 21 yön önerildi; her yön önceki çalışmalara ve süreye karşı ayrıca sınandı; üç bakış açısıyla (tez jürisi, dergi hakemi, süre yöneticisi) ayrı ayrı puanlandı.
- **Roller hakkında.** "Hakem", "jüri" ve "puanlayıcı" bu değerlendirmenin içindeki rollerin adıdır; dışarıdan bir hakemin, bir jüri üyesinin ya da danışmanın görüşü değildir.
- **Ayrıca kontrol edilenler:** Mollén vd. 2016 ve Mohammed–Larsson 2013'teki belirleyici ifadeler kaynak metinde; yayın sınırındaki sürüşte Gauss sinyalinin sıkışması (2,07 dB) ve sinyal-bozulma oranı (14,9 dB) ayrı bir hesapla; 3GPP R1-2609479'daki yöntem cümlesi ve "Binding limit" tablosu indirilen metinde; Bölüm 5'teki ilk dört çalışmadan DOI'si olan üçünün ve EuMIC 2026 çalışmasının künyesi DOI kayıtlarında.
- **Aday:** bu çalışmaların hiçbirini henüz okumadı. Kararı aday ve danışman verir.

**Okuma düzeyi uyarısı.** Aşağıdaki her "yapılmış" ya da "bulunamadı" ifadesi bu okuma kayıtlarına ve aramalara dayanır, adayın okumasına değil. "Bulunamadı", okunan çalışmalarda ve yapılan aramalarda bulunamadı demektir. Puanlar yargıdır, ölçüm değildir. Taramaların bulduğu 56 aday çalışma hiç okunmadı.

## 3. İddia iddia karar

| İddia | Hakem kararı (güven) | Çürütme | En yakın çalışmalar (okuma düzeyi) |
|---|---|---|---|
| A. Ortak model; sürüş sınırı sızıntı gereksiniminden | büyük ölçüde yapılmış (yüksek) | zayıfladı | Mollén vd. 2016 (tam metin, ön baskı); Aghdam vd. 2020 (tam); Brihuega vd. 2018 (tam); Qureshi vd. 2026 (tam) |
| B. İdeal yükselteçli tasarım üst sınırdır | küçük adım (orta) | zayıfladı (3/3) | X. Liu vd. 2020 (tam); Björnson vd. 2012 (tam); Xiu vd. 2025 (tam); M. Liu vd. 2025 (kısmen) |
| C. Yükselteç-farkında tasarım düşük ve orta hızda kazandırmıyor | büyük ölçüde yapılmış (orta) | zayıfladı (3/3) | Aghdam vd. 2019–2020 (tam); Feys vd. (tam); Rottenberg vd. 2022 (tam, şekil gözle okundu); Pang vd. 2022 (özet) |
| D. Sabit zarfın üstünlüğü = izinli çıkış gücü oranı | büyük ölçüde yapılmış (yüksek) | zayıfladı | Mollén vd. 2016 (tam); Sani vd. 2026 (tam); 3GPP R1-2608092, R1-2610056 (ilgili bölümler) |
| E. Kırpılıp süzülen doğrusal tasarım sabit zarfa yetişiyor | büyük ölçüde yapılmış (yüksek) | zayıfladı | Mohammed–Larsson 2013 (tam); Saxena vd. 2020 (özet) |
| F. Eşit DC güçte işaret tanıma bağlı | büyük ölçüde yapılmış (orta) | zayıfladı | Jedda vd. 2017 (tam); Mollén vd. 2016 (tam); Marcastel vd. 2019 (tam) |
| G. Eleman başına güç sınırının kaybı | büyük ölçüde yapılmış (yüksek) | zayıfladı | Christopoulos vd. 2014 (kısmen: ilgili bölümler ve şekiller); F. Liu vd. 2018 (tam) |
| H. Planlanan ölçüm | büyük ölçüde yapılmış (orta) | zayıfladı | 3GPP R1-060023 ve R1-040642 (2004–2006; tam); Gökçeli vd. 2020 (özet); Duan vd. 2026 (tam) |

### Her iddiadan geriye ne kalıyor

- **A.** Kalan: Mollén vd. 2016'nın karşılaştırmasına bir algılama niceliği (bir yöne ışınan güç) eklenmesi ve bunun 24 dB sızıntı sınırında bir LEO düzlem dizisi için hesaplanması. Bileşenlerin her biri bilinir.
- **B.** Kalan: sınırın bir *araç* olarak kullanımı (yükselteç farkındalığının en çok ne ekleyebileceğinin senaryo başına sayısı). Kuramsal katkı olarak sunulamaz; Önerme 1 bilinen iki sonucun doğrudan sonucudur.
- **C.** Kalan dar bir sayı: sürüş sınırını bilen, sıkışmayı dengeleyen ve geri çekmeyi gerçek SINDR üzerinde ayarlayan bir tasarıma, uzamsal bozulma kovaryansını eklemenin aydınlatmaya en çok ne kattığı (orta hızda 0,08–0,24 dB). En yüksek hızlarda sınır gevşek ve D3 kazanıyor.
- **D.** Kalan: bir bağlantı bütçesi sayısı. 24 dB sınırında biçimlendirilmiş sinyallerle yaklaşık 2,0 dB (çıkış geri çekmesi 1,48 dB'ye karşı 3,47 dB). İlke 3GPP katkılarında ve Mollén vd.'de var.
- **E.** Kalan: tek bir dizi için nicelenmiş bir durum (ortak hız aralığında yaklaşık 0,4 dB içinde; yüksek hızda 2,5 dB'ye kadar geride). Sayılar D2c araması düzeltilip yeniden koşana kadar geçici.
- **F.** Kalan: bu verici için iki DC güç tanımının sayısal örneği. İşaret ayrıca sınır düzeyine, DC yasasına ve hıza bağlı.
- **G.** Katkı olarak öne sürülmüyordu; taban çizgisi olarak kalır.
- **H.** Bugün sonuç yok: hiçbir şey ölçülmedi. Ölçüm yapılırsa kalan: 24 dB sınırının eklenmesi, kırpılmış sinyal, bant içi bozulma ve statik eğriden öngörü hatası.

### Makalede ve tezde söylenmemesi gerekenler

Hakemlerin listelerinden, en önemlileri:

- "İlk kez gösteriyoruz" ya da "yeni bulgu" (hiçbir iddia için).
- "Yayın sınırı altında kazanılacak bir şey kalmıyor." Çalışmanın kendi verisinde D3 en yüksek hızda kazanıyor ve kırpma yaklaşık 1,9 dB ekliyor.
- "Yayın sınırındaki sürüşte yükselteç neredeyse doğrusaldır." Sıkışma 2,07 dB, sinyal-bozulma oranı 14,9 dB.
- "Ön kodlayıcı değil, yayın sınırı belirleyicidir" cümlesini yeni bir içgörü olarak sunmak (Mollén vd. 2016).
- "Bozulma baskın değilken farkındalık gereksizdir" cümlesini kendi bulgumuz olarak sunmak (Aghdam vd.; Feys vd.).
- "Sınır her iletim şeması için geçerlidir." Yalnızca doğrusal Gauss ön kodlama için geçerli; kırpılmış sinyal D1c'den fazla ışıyabilir.
- "Sabit zarfın üstünlüğü 2,4 dB'dir." Bu simge hızındaki tasarım değeri; biçimlendirilmiş sinyallerde yaklaşık 2,0 dB.
- "İki eğri 0,22 dB içinde." Ortak aralığın tamamında en büyük fark 0,41 dB.
- "Ölçüm doğruluyor" ya da geçmiş zamanlı herhangi bir ölçüm cümlesi.
- You vd. ve Zhang vd.'yi C iddiasına destek olarak göstermek.

Bu liste hakemlerin tam listelerinin özetidir; iddia başına tam liste ve savunma için gereken ek işler istenirse ek olarak yazılır.

## 4. Yeni yön adayları

Sekiz açıdan 21 yön önerildi. Sınama sonucu: 4'ü "daraltılarak sürdür", 7'si "beklet", 10'u "bırak". Puanlayıcılar mevcut çalışmayı da bir seçenek olarak puanladı. Üç puanlayıcının toplam puanlarına göre ilk altı (her puanlayıcı 20 üzerinden; toplam 60 üzerinden):

| Sıra | Yön | Toplam | Sınama | Süre (10 saat/hafta, tahmin) | Donanım |
|---|---|---|---|---|---|
| 1 | Mevcut çalışma, olduğu gibi (düzeltilmiş) | 37,0 | iddialar "bilinen" diye yazılırsa savunulabilir | 3–4 hafta (puanlayıcıların tahmini) | yok |
| 2 | **S2.** Eşit ölçülmüş sızıntıda sinyal ailelerinin izinli gücü ne kadar yankı tespitine dönüşüyor? | 36,0 | daraltılarak sürdür | tam: 25–29; daraltılmış: 17–20 | 1 B210, küçük yükselteç, zayıflatıcılar |
| 3 | **N1.** TS 38.108 sınırları altında bir algılama/konumlama referans simgesi veriden kaç dB fazla sürülebilir? | 33,5 | daraltılarak sürdür | tam: 29–34; daraltılmış: 24–28 | aynı düzenek |
| 4 | P1. Sırayla mı, birlikte mi: doymuş algılama patlaması ile eşzamanlı ISAC hüzmeleri | 29,5 | daraltılarak sürdür | 24–28 | aynı düzenek |
| 5 | R1. Geri çek, kapıla ya da kırp: DC ve yayın sınırlı faydalı yük için kayıp bütçesi | 29,0 | daraltılarak sürdür | 30–36 (daraltılmamış) | aynı düzenek + akım ölçümü |
| 6 | E2. Bistatik alıcı için düşük tepe güçlü sinyalin bedeli: ölçülen bastırma tabanı | 28,0 | beklet | 26–33 | 1–2 B210 |

C1'e dönüş açısından üretilen üç yön (konumlama) 26,0; 24,5 ve 10,5 puan aldı; ikisi "beklet", biri "bırak".

### S2: deneysel çekirdek (üç puanlayıcının ikisinde birinci, birinde ikinci)

- **Daraltılmış soru:** Gauss benzeri, kırpılmış ve sabit zarflı sinyaller tek bir gerçek yükselteçte *aynı ölçülmüş sızıntı oranına* sürüldüğünde, yankı tespit SNR'ı yankısız ölçülen üç sayıdan (bant içi çıkış gücü, seçilen referans altındaki bant içi bozulma, alıcı gürültüsü) öngörülebilir mi, ve öngörü nerede bozulur?
- **Yapı:** planladığımız tek yükselteç ölçümü (E1–E3) + kaydedilen yükselteç çıkışına *sayısal olarak eklenen* yankı; üç referans türü (ideal dalga biçimi, uydurulmuş yükselteç modeli, kaydedilen çıkış).
- **Neden bu:** donanım elde, deney planı ve analiz kodu yazılı, danışmanın deneysel vurgusuna uyuyor; başarısız olursa düzeltilmiş mevcut çalışma yedek olarak duruyor.
- **Zayıf yanı:** en olası "başarılı" sonuç mütevazı: her sayı aritmetik öngörüyle ölçüm yayılımı içinde örtüşür. Düzenekte kullanıcı, dizi ve gerçek hedef yok; ISAC niteliği "kısmen".
- **Durdurma ölçütleri:** radyonun kendi sızıntı tabanı yaklaşık 34 dB'den iyi değilse; kuru prova, aileler arasındaki bütün farkların doğrudan çıkış gücünden geldiğini gösterirse; eşit sızıntıda yankı tespitini ölçen bir çalışma bulunursa.

### N1: 3GPP gereksinimleri (dergi hakemi puanlayıcısında birinci)

- **Daraltılmış soru:** TS 38.108 sınırları altında (ACLR, maske, veride EVM) bilinen bir referans simgesi veriden kaç dB fazla sürülebilir; (a) veri EVM sınırına kadar kırpılabiliyorsa, (b) aynı yükselteç 1, 2, 4 ya da 8 hüzme taşıyorsa, (c) ortalama taşıyıcı gücü sınırlıysa ya da değilse? Bu sayı gerçek bir yükseltecin ölçülen statik eğrisinden 0,3 dB içinde öngörülebilir mi?
- **Önceki iş:** süpürme yöntemi ve "bağlayıcı sınır" tablosu Kasım 2026 tarihli 3GPP katkılarında var (terminal ve karasal baz istasyonu için). Uydu sınırlarıyla, çok hüzmeli yükselteçle ve ölçümle yapılmışı bulunamadı.
- **Zayıf yanı:** kazanç bir kural yorumuna bağlı (referans simgesi anma gücünü aşabilir mi); bunu tez değil 3GPP çözer. Yükselteç birden çok hüzme taşıyınca düşük tepe gücünün yararı birkaç onda bir dB'ye iniyor (sınama sırasında yapılan hızlı hesap).

### Üç puanlayıcının ortak önerisi

Tek tez, üç parçadan:

1. **Mevcut çalışmadan (3–4 hafta):** ana durum ve bir ikinci durum için düzeltilmiş D2 ve D2c sonuçları; sınır yardımcı araç olarak; C–F iddiaları durum sonuçları olarak, önceki çalışmalar açıkça yazılarak.
2. **S2'den (17–20 hafta, yazım dahil):** üç sinyal ailesinin 24 ve 30 dB'de izinli gücü (radyo tabanı izin verirse 36 dB), uydurulmuş yükselteç modeli, ölçümden önce yazılmış öngörü, sayısal yankı ve üç referans türü.
3. **N1'den (yaklaşık 2 hafta, isteğe bağlı):** TS 38.108 sınırlarının gereksinim tablosu ve bir benzetim eğrisi.

Süre yöneticisi puanlayıcının tahmini: toplam 24–29 hafta, 2 hafta yedekle; zamanında bitme olasılığı yaklaşık 0,65, 30. haftada teslim edilebilir bir tezin var olma olasılığı yaklaşık 0,9 (yedek: düzeltilmiş çalışma tek başına). Bunlar yargıdır.

**İki kapı (süre yöneticisinin önerisi):** 8. haftaya kadar radyo tek başına 34 dB sızıntı oranına ve yeterli yalıtıma ulaşmazsa iki radyoya geçilir; 14. haftaya kadar bir yükselteç süpürmesi yoksa düzenek bırakılır ve düzeltilmiş çalışma teslim edilir.

**Eklenmemesi önerilenler:** AB sınıfı kart, kapılama, ön bozma, birden çok yükselteç, donanımsal yankı, yeni eniyileyici. Her biri süreyi 30 haftanın üstüne itiyor.

## 5. Konu kesinleşmeden önce tam metinden okunması gerekenler

S2'nin katkısı bunlara bağlı. İkisinin (İTÜ tezi, Michev vd. 2023) açık metni 31 Aralık 2026'da kayda geçti; şekiller ve Michev'in tabloları görülmedi. İkisinde de verilen sinyal aynıyken yalnızca alıcının referansının değiştiği bir karşılaştırma var; ikisi de farklı sinyalleri karşılaştırmıyor ve sızıntı bildirmiyor. Öbür üçü yalnızca özet düzeyinde biliniyor. Aday hiçbirini henüz okumadı:

| Çalışma | Tanıtıcı | Neden belirleyici |
|---|---|---|
| Akca, Memişoğlu, Çırpan, Arslan, "Integrated Sensing and Communication with Power Amplifier Impairment", ICCSPA 2024 | 10.1109/iccspa61559.2024.10794378 | Referansa yükselteç modelini koyan OFDM radar karşılaştırması |
| "Güç yükselteci destekli ISAC", tez, İTÜ, 2024 | hdl.handle.net/11527/27367 | Referansa yükselteç modelini koyan iki benzetim; sızıntı hesaplanmıyor, ölçüm yok, tek dalga biçimi (kayıt: `literature/records/akca2024tez.md`) |
| Michev, Sridhar, Hasch, Waldschmidt, IEEE Journal of Microwaves 3, 2023 | 10.1109/jmw.2023.3247128 | Sıkıştırılmış vericiyle ölçülmüş 78 GHz OFDM radar; ideal ve bozulmuş referans aynı ham veride karşılaştırılıyor. Bildirilen en az yaklaşık 5,8 dB'lik kazanç daha yüksek sürüşte; sızıntı ölçülmüyor (kayıt: `literature/records/michev2023.md`) |
| Michev, Shu, Werbunat, Hasch vd., IEEE TMTT, 2023–2024 | 10.1109/tmtt.2023.3285438 | Verici ve alıcı düzeltmesinin yüksek geri çekmeyle karşılaştırması |
| Searle, Lechner, Doğançay, IEEE Trans. Radar Systems 2, 2024 | 10.1109/trs.2024.3462471 | Verici doğrusalsızlığı altında bistatik alıcıda bastırma (jüri puanlayıcısı bunu da istiyor) |

**S2'nin durdurma ölçütü bu iki metinle gerçekleşmiş sayılmadı** ("eşit sızıntıda yankı tespitini ölçen bir çalışma bulunursa", Bölüm 4). Michev vd. aynı ham veriyi iki referansla işliyor; verilen sinyal aynı olduğu için sızıntı da aynıdır. Ama sızıntı ölçülmüyor ve sinyal aileleri eşit sızıntıda karşılaştırılmıyor; S2'nin sorusu budur. İTÜ tezi ölçüm içermiyor. Buna karşılık referans türlerini aynı sürüşte karşılaştırmak yeni değildir; S2 bu parçayı Michev vd.'ye dayandırmalıdır. Bu bir yorumdur; aday iki metni okuyunca kendisi karar verir.

Kalan üç çalışmanın yayıncı sitelerine tarama sırasında erişilemedi; aday üniversite kütüphanesinden ister. İTÜ tezi ve Michev vd. 2023 açık erişimlidir.

Mevcut çalışmanın savunması için ayrıca: Pang, Zhou, Zhang 2022 (IEEE TWC; yalnızca özet), Jee, Kwon, Park 2020 (10.1109/tvt.2020.3026752; yalnızca özet), Gökçeli vd. 2020 (IEEE Access; yalnızca özet).

## 6. K1 için seçenekler

| Seçenek | İçerik | Süre (tahmin) | Özgünlük | Ana risk |
|---|---|---|---|---|
| (a) Birleşik: S2 çekirdek + düzeltilmiş çalışma + küçük N1 | Bölüm 4'teki ortak öneri | 24–29 hafta | dar, deneysel; dört okumaya bağlı | düzenek ilk kez kurulacak; sonuç mütevazı olabilir |
| (b) N1 çekirdek + ölçüm + düzeltilmiş çalışma | 3GPP gereksinimleri altında referans simgesi gücü | 24–28 hafta | dar; 3GPP katkılarına çok yakın | kural yorumu; EVM ve maske kodu yeni |
| (c) Yalnızca düzeltilmiş çalışma | Bilinenleri açıkça yazan benzetim tezi | 3–4 hafta + yazım | zayıf | deney yok; jüri sınırı ve ispatı sorgular |
| (d) C3'ü bırak, C1 ya da C13'e dön | Önceki adaylar | C1: 24–30 hafta | C1: okumaya bağlı | bugüne kadarki C3 işi yan ürün olur |

Öneri: (a), Bölüm 5'teki dört okuma ve radyonun tek başına sızıntı tabanı ölçümü koşuluyla. İkisi de ilk üç–dört haftada bitirilebilir ve ikisi de (a)'yı (c)'ye çevirebilecek erken kapılardır.

## 7. Bu belgede olmayanlar

- İnceleme bulgularının kod düzeltmeleri ve deneylerin yeniden koşulması bu belge yazılırken sürüyordu; C, D, E ve F'deki sayılar o koşudan öncekilerdir (baştaki nota bakın).
- Hakem ve puanlayıcı kararlarının hepsi kaynak metne karşı tek tek doğrulanmadı; doğrulananlar Bölüm 2'de sayıldı.
- 21 yönün tam metinleri, sınama gerekçeleri ve aramaları bu depoda değil.
