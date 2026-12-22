# C3 deneysel ayak: ölçüm planı

Sürüm 0.2 · 22 Aralık 2026 · Karar kayıtları: DEC-28, DEC-29

**Durum.** Bu belge bir plandır. Donanımla hiçbir ölçüm yapılmadı. Analiz kodu yazıldı ve
benzetilmiş kayıtlar üzerinde sınandı ("kuru prova", `results/c3/bench_dryrun.md`). Belgedeki
beklenen değerler o kuru provadan gelir; ölçüm sonucu değildir.

**Kim ne yaptı.** Planı, analiz kodunu ve kuru provayı asistan yazdı. Bağımsız bir inceleme
yapılamadı (kullanım sınırı 25 Aralık 2026 06:00 UTC'ye kadar). Ölçümü yalnızca aday yapabilir.
Donanım bilgileri arama özetlerinden alındı; aday veri sayfalarından doğrulayacak (Bölüm 14).

**Sürüm 0.2'de değişenler (DEC-29).** Parça listesi önerisi ayrı bir belgede:
[`PARTS_LIST.md`](PARTS_LIST.md). Parça araştırması planı dört yerde değiştirdi: radyo sınırlarının
bir kısmı birincil kaynaktan doğrulandı (4.1); verici–alıcı yalıtımı için bir gereksinim ve radyo
düzeni seçenekleri eklendi (4.5); güvenlik kurallarına yükselteç girişinin korunması eklendi
(Bölüm 5); sızma testi Adım 1'in ilk ölçümü oldu. Kabul ölçütleri (Bölüm 2) değişmedi.

---

## 0. Özet

- **Ne ölçeceğiz?** Tek bir yükselteçte, bir komşu kanal sızıntı sınırı altında, iki sinyal
  ailesinin çıkarabileceği gücü: Gauss benzeri sinyal ve sabit zarflı sinyal. C3'ün ana bulgusu
  bu iki gücün oranına dayanıyor.
- **Nasıl?** Kablolu döngü: radyo → yükselteç → zayıflatıcılar → aynı radyonun alıcısı. Hiçbir
  şey ışımaz. Mutlak güç kalibrasyonu gerekmez; bütün büyüklükler oran.
- **Neye ihtiyaç var?** Eldeki bir USRP B210 (ya da ADALM-Pluto), küçük bir yükselteç, SMA
  zayıflatıcılar, kablolar ve bir DC kaynağı.
- **Ne bekliyoruz?** 24 dB sınırında sabit zarflı sinyal Gauss sinyalinden yaklaşık 2,0 dB fazla
  güç çıkarabilmeli. Kuru provada bu oran yükselteç eğrisinin biçimine neredeyse bağlı değil
  (2,0–2,2 dB).
- **Ne kadar sürer?** Asistanın tahmini, ölçüm değil: parçalar geldikten sonra haftada yaklaşık
  10 saatle E1–E3 için 4–6 hafta; E4 için 2 hafta daha.
- **Sizden beklenen:** Bölüm 13'teki dört soru (yükselteç, zayıflatıcılar, yazılım, kapsam).

## 1. Neden bu deney

C3 simülasyonlarının sonucu şu: yayın sınırı altında belirleyici olan, ön kodlayıcının
eniyilenmesi değil, sinyalin zarfı ve bu zarfın yükselteçten çıkarmasına izin verdiği güç.
Bu sonuç tek bir yükselteç modeline (belleksiz Rapp eğrisi, faz kayması yok) dayanıyor.
Deney üç şeyi sınar:

1. Gerçek bir yükselteçte iki ailenin izinli güç oranı modelin dediği kadar mı?
2. Kırpılmış Gauss sinyali aynı gücü çıkarabiliyor mu, bedeli ne?
3. Belleksiz bir model gerçek yükseltecin sızıntı davranışını öngörebiliyor mu?

**Deneyin göstermeyeceği şeyler:**

- Elemanlar arası kuplaj ve yükselteçler arası farklar. Tek zincir ölçüyoruz.
- Işıma örüntüsü ve gerçek bir dizinin davranışı. Dizi yalnızca yazılımda öykünülür (E4).
- Uydu faydalı yükündeki gerçek yükselteç. Ölçülen, laboratuvardaki küçük bir yükselteç olacak.
- Çok taşıyıcılı ya da OFDM dalga biçimleri. Çalışma tek taşıyıcılı.

## 2. Sorular, beklenen değerler ve kabul ölçütleri

Kabul ölçütleri ilk ölçümden önce burada sabitlenir ve tutmayan bir ölçüm için sonradan
değiştirilmez (DEC-28, kural 2). Eşikler asistanın önerisidir; ölçüme başlamadan önce
değiştirmek isterseniz karar kaydına yazıp değiştiririz.

Öngörüler ölçülen yükseltecin kendi eğrisinden yapılır, simülasyondaki Rapp s = 2 modelinden
değil (DEC-28, kural 3).

### E1. İki ailenin izinli güç oranı (öncelik 1)

- **Soru.** 24 dB sızıntı sınırında sabit zarflı sinyal Gauss sinyalinden kaç dB fazla çıkış
  gücü kullanabilir?
- **Ölçülen.** R = P_sabit − P_Gauss [dB]. Her biri, sızıntı oranının 24 dB'ye düştüğü
  seviyedeki ortalama çıkış gücü. Ayrıca 30 dB sınırında.
- **Beklenen (kuru prova, Bölüm A).**

  | Yükselteç modeli | R, 24 dB | R, 30 dB | R, 36 dB |
  |---|---|---|---|
  | Rapp s = 2 (çalışmanın modeli) | 2,01 | 2,78 | 3,29 |
  | Rapp s = 1 … 5, sert sınırlayıcı, 20°'ye kadar faz kayması | 2,01–2,19 | 2,75–3,30 | 3,11–4,06 |

- **Dikkat.** Çalışmanın tasarım modeli sembol düzeyinde 2,37 dB diyor. Tezgâhta ölçülen,
  darbe biçimlendirilmiş dalganın oranıdır; simülasyon bunun için 2,0 dB veriyor (sabit zarflı
  sinyalin zarfı semboller arasında çöküyor). Karşılaştırma 2,0 dB ile yapılır.
- **Öngörü.** Ölçülen yükseltecin kendi eğrisinden hesaplanır (Adım 5) ve ölçümle yan yana
  raporlanır. Kuru provaya göre bu öngörünün 2,0–2,2 dB aralığında çıkması beklenir.
- **Kabul.** Sekiz bağımsız sinyal çiftinin ortalaması R̄ ve standart hatası SE ile:
  - destekleniyor: R̄ − 2·SE ≥ 1,5 dB;
  - çürütüldü: R̄ + 2·SE < 1,0 dB;
  - arası: belirsiz, ölçüm tekrarlanır ya da kayıt uzatılır.

### E2. Kırpma aynı gücü verir mi (öncelik 1)

- **Soru.** Gauss sinyali sert kırpılıp süzülürse sabit zarflı sinyalle aynı izinli güce ulaşır
  mı, bant içi kalitesi ne olur?
- **Ölçülen.** Kırpma seviyesi −6, −3, 0, +3 dB (sinyalin etkin genliğine göre) için izinli çıkış
  gücü ve eşleşmiş süzgeçten sonraki bant içi sinyal/bozulma oranı (SDR).
- **Beklenen (Rapp s = 2, 24 dB).**

  | Sinyal | İzinli güç [dB, doyuma göre] | Bant içi SDR [dB] |
  |---|---|---|
  | Gauss | −3,47 | 16,4 |
  | Kırpma −6 dB | −1,14 | 7,6 |
  | Kırpma −3 dB | −1,40 | 8,5 |
  | Kırpma 0 dB | −1,86 | 10,1 |
  | Kırpma +3 dB | −2,55 | 12,7 |
  | Sabit zarf | −1,47 | 23,9 |

  Yani sert kırpma sabit zarflı sinyalden 0,3 dB fazla güç çıkarıyor, ama bant içi kalitesi
  yaklaşık 16 dB daha kötü. Simülasyonda iki tasarımın düşük ve orta hızda başa baş çıkmasının
  nedeni bu: o hızlarda 8 dB'lik bir SDR yetiyor.
- **Kabul.** −6 dB kırpmada: (a) P_kırpma − P_sabit, ölçülen eğriden yapılan öngörünün ±0,5 dB
  içinde; (b) kırpılmış sinyalin SDR'si sabit zarflı sinyalinkinden en az 10 dB düşük.

### E3. Belleksiz model yeterli mi (öncelik 1)

- **Soru.** Aynı yükselteçte ölçülen statik eğri (genlik ve faz), sızıntı süpürmelerini ve bant
  içi bozulmayı öngörebiliyor mu? Hangi bant genişliğine kadar?
- **Ölçülen.** Her aile ve her sınır için: eğriden öngörülen izinli güç eksi süpürmeyle ölçülen.
  Dört sembol hızında tekrarlanır (Bölüm 6, Adım 5).
- **Beklenen (kuru prova, Bölüm D).** Belleksiz bir yükselteçte fark ±0,1 dB içinde; Rapp eğrisine
  uymayan bir yükselteçte (sert sınırlayıcı) de öyle. Yükselteçten önce bir sembol gecikmeli 0,2
  genlikli bir yankı varsa (güçlü bellek) fark −0,3 … −0,6 dB'ye çıkıyor. Yükselteçten sonraki
  yankı ise farkı 0,15 dB'nin altında bırakıyor: çıkıştaki doğrusal süzgeç sorun değil.
- **Kabul.** |öngörü − ölçüm| ≤ 0,3 dB ise o bant genişliğinde belleksiz model yeterli sayılır.
  Aşılırsa bu bir bulgudur: çalışmanın modelinin o yükselteç için eksik olduğunu gösterir.

### E4. Tek yükselteçle dizi öykünmesi (öncelik 2)

- **Soru.** D2, D2c, D3 ve D4 tasarımlarının eleman sinyalleri tek yükselteçten sırayla
  geçirilip yazılımda birleştirilirse, aydınlatma ve SINDR sıralaması simülasyondaki gibi mi?
- **Varsayım.** Bütün elemanların yükselteci aynı ve elemanlar arasında kuplaj yok.
- **Beklenen (kuru prova, Bölüm E).** Tipik radyo varsayımlarıyla öykünme, doğrudan hesaptan
  SINDR'de en çok 0,04 dB, aydınlatmada en çok 0,05 dB sapıyor.
- **Kabul.** Ölçülen çıkışlarla hesaplanan değerler, ölçülen eğriyle yapılan simülasyondan
  SINDR'de en çok 0,3 dB, aydınlatmada en çok 0,2 dB sapar; tasarımların sıralaması aynıdır.

### E5. DC akımı ve sinyal ailesi (öncelik 3, yalnızca AB sınıfı yükselteçle)

- **Soru.** Eşit çıkış gücünde yükseltecin çektiği DC akım sinyal ailesine nasıl bağlı?
  Simülasyondaki iki "eşit DC güç" tanımından hangisi eldeki yükselteci anlatıyor?
- **Ölçülen.** Sürekli dalga, Gauss, kırpılmış ve sabit zarflı sinyalde, birkaç çıkış gücünde
  besleme akımı.
- **Kabul.** Tanımlayıcı: iki yasadan hangisi ölçümü %10 içinde veriyorsa o raporlanır. A sınıfı
  küçük bir kazanç bloğunda akım sinyalle değişmez; bu soru o yükselteçle yanıtlanamaz.

## 3. Yöntemin özü

**Kablolu döngü.** Radyonun vericisi yükselteci sürer; yükselteç çıkışı zayıflatıcılardan geçip
aynı radyonun alıcısına girer. Anten yok, ışıma yok.

**Çerçeve.** Her ölçüm tek bir tamponun sürekli tekrarıdır:

```
| pilot (256 sembol, zayıf) | koruma | ölçüm sinyali (4096 sembol) | koruma |
```

- Pilot yükseltecin doğrusal bölgesinde kalır. Aynı kayıttaki pilottan küçük sinyal kazancı,
  gecikme ve faz bulunur. Böylece kayıtlar arasındaki kazanç kayması sonucu etkilemez.
- Koruma aralıkları ölçüm sinyalinin kendi başı ve sonudur; analiz sinyali kendi başına
  tekrarlanmış gibi görür.

**Göreli ölçüm.** Çıkış gücü pilot kazancına bölünerek girişe indirgenir. Sonuçlar "doyuma göre
dB" ya da "1 dB sıkışma noktasına göre dB" olarak verilir. Watt cinsinden güç gerekmez.

**Süpürme.** Seviye sayısal olarak değiştirilir (tampon ölçeklenir); radyonun analog kazancı
süpürme boyunca sabit kalır. Sızıntı oranının sınıra indiği seviye, komşu iki ölçüm arasında
doğrusal ara değerle bulunur. 0,5 dB adımın hatası 0,001 dB'nin altında (kuru prova, Bölüm B).

**Bant genişliği ölçekleme.** Çalışmanın senaryosu 30 MHz kanal kullanıyor. Kanal ile iki komşu
kanalı görmek için kanalın üç katı gerekir; B210 bunu 30 MHz'te karşılayamaz. Ölçüm daha dar
kanalda yapılır:

| Örnekleme hızı | Sembol hızı (8 örnek/sembol) | Kanal genişliği | Görülen bant |
|---|---|---|---|
| 5 MS/s | 0,625 MBd | 0,78 MHz | 2,3 MHz |
| 10 MS/s | 1,25 MBd | 1,56 MHz | 4,7 MHz |
| 20 MS/s (ana ölçüm) | 2,5 MBd | 3,13 MHz | 9,4 MHz |
| 40 MS/s | 5 MBd | 6,25 MHz | 18,8 MHz |

Belleksiz bir yükselteçte sızıntı oranı bant genişliğine bağlı değildir. Bağlıysa bellek etkisi
vardır; E3 tam bunu arar.

**Sızıntı tanımı.** Simülasyondakiyle aynı: kanal (1 + 0,25) sembol hızı genişliğinde; komşu
kanallar aynı genişlikte ve bitişik; dikdörtgen süzgeç; iki yandan kötü olanı. Bu, 3GPP'nin
ölçüm süzgeciyle birebir aynı değildir; iki aileyi aynı tanımla karşılaştırmak için yeterlidir.

## 4. Donanım

### 4.1 Elde olanlar (danışmanın bildirdiği)

- 2 adet USRP B210
- 2 adet ADALM-Pluto

**[B]** birincil kaynak açıldı; **[Ö]** arama özeti, doğrulanmadı. Ayrıntılı tablo ve kaynaklar:
[`PARTS_LIST.md`](PARTS_LIST.md), Bölüm 7.

| Özellik | USRP B210 | ADALM-Pluto |
|---|---|---|
| Frekans aralığı | 70 MHz – 6 GHz [Ö] | 325 MHz – 3,8 GHz [B] |
| Anlık bant genişliği | 200 kHz – 56 MHz [B] | 20 MHz'e kadar [B] |
| Dönüştürücü | 12 bit [Ö] | 12 bit [B] |
| Verici çıkışı | 10 dBm'den fazla [Ö]; kapı sınırı +20 dBm [B] | başlık değeri 7 dBm [Ö] |
| Alıcı girişine en çok | −15 dBm [B] (tepe mi ortalama mı yazmıyor; tepe sayıyoruz) | kart için değer yok; yonga için +2,5 dBm tepe [Ö] |
| Döngü bağlantısı kuralı | en az 30 dB zayıflatma [B] | verici zayıflatması 10 dB'den az iken bağlanmaz [B] |
| Harici 10 MHz referans | var, en çok +15 dBm [B] | aranmadı |
| Bağlantı | USB 3.0 [Ö] | USB 2.0 [Ö] |

### 4.2 Gerekenler

Somut parça numaraları, adetler, fiyatlar ve alım sırası: [`PARTS_LIST.md`](PARTS_LIST.md).

| Parça | Neden | Not |
|---|---|---|
| Deney yükselteci | Ölçülecek aygıt | Seçim ölçütleri 4.3'te |
| SMA zayıflatıcılar: 10 dB (1 adet), 20 dB (1), 10 dB (2) | Alıcıyı korumak; vericiyi yükselteçten yalıtmak | İlk zayıflatıcı yükselteç çıkış gücünü taşımalı (en az 1 W) |
| SMA kablolar (4 adet, kısa) ve 50 Ω sonlandırıcı (2 adet) | Bağlantı; açık uçları kapatmak | |
| DC güç kaynağı, akım sınırlı | Yükselteci beslemek | Akım göstergesi E5 için gerekli |
| İsteğe bağlı: spektrum analizörü ya da güç ölçer | Mutlak seviyeyi bir kez doğrulamak | Yoksa Bölüm 5'teki güvenlik payları daha önemli |
| İsteğe bağlı: 10 MHz ortak referans | İki ayrı radyoyla ölçüm | Tek radyoyla gerekmez |

### 4.3 Yükselteç seçimi

**Ölçütler.**

1. Çalışma frekansı aralıkta olmalı. Öneri 2 GHz (çalışmanın senaryosu); kablolu ölçümde başka
   bir frekans da olur.
2. **Doyum için gereken giriş gücü düşük olmalı: en çok −15 dBm.** Doyum giriş gücü yaklaşık
   P_doyum,çıkış − kazanç. Karakteristik ölçümünde sinyal tepeleri bunun 10–11 dB üstüne çıkar;
   radyo bu tepeleri kendi bozulmasını eklemeden vermek zorunda.
3. Yükseltecin izin verilen en büyük giriş gücü, tepe sürüşten (doyum girişi + 11 dB) büyük
   olmalı.
4. Veri sayfasında 1 dB sıkışma noktası yazmalı; ölçümümüzü onunla karşılaştıracağız.

**İki kademe.**

- **Kademe 1: küçük kazanç bloğu** (çıkış doyumu +5 … +15 dBm, kazanç 20 dB ve üstü).
  Ucuz, güvenli, zayıflatması kolay. E1–E4 için yeterli. Eksisi: A sınıfıdır; uydu yükseltecini
  temsil etmez ve E5'i yanıtlayamaz.
- **Kademe 2: AB sınıfı güç yükselteci değerlendirme kartı** (çıkış +25 … +30 dBm). Daha
  gerçekçi ve E5'i yanıtlar. Eksisi: daha çok zayıflatma, bir sürücü katı ve daha çok dikkat
  ister.

Öneri: Kademe 1 ile başlamak. Yöntem çalışırsa ve danışman isterse Kademe 2'ye geçmek.

**Adaylar.** Parça araştırmasının sonucu [`PARTS_LIST.md`](PARTS_LIST.md) Bölüm 3'te (Kademe 1)
ve Bölüm 4'te (Kademe 2). Kısaca: varsayılan öneri Mini-Circuits ZFL-500LN+ (450 MHz dolayında),
alternatif ZKL-1R5+ (1 GHz dolayında); seçim Adım 1'in sonucuna göre yapılır. Kademe 2 şimdi
önerilmiyor. Değerlerin hepsi arama özetlerindendir.

Araştırmanın eklediği beşinci ölçüt: **yanlış bir kazanç ayarında radyonun verebileceği en yüksek
güç, ön zayıflatıcıdan sonra yükseltecin giriş sınırını aşmamalı**; aşıyorsa kayıt betiğinde
kazanca sabit bir üst sınır konur.

Laboratuvarda hâlihazırda bir yükselteç varsa, modelini yazın; ölçütlere göre birlikte bakarız.

### 4.4 Seviye planı (örnek hesap)

Aşağıdaki sayılar örnektir; gerçek parçanın veri sayfasıyla yeniden hesaplanır.

Örnek yükselteç: kazanç 20 dB, çıkışta 1 dB sıkışma +3 dBm.

| Büyüklük | Hesap | Değer |
|---|---|---|
| Çıkış doyumu | 1 dB sıkışma + 2,2 dB (Rapp s = 2 için) | ≈ +5 dBm |
| Doyum için giriş | +5 − 20 | ≈ −15 dBm |
| Karakteristik sinyalinin tepe girişi | −15 + 1 + 10,8 | ≈ −3 dBm |
| Ön zayıflatıcı (10 dB) öncesinde radyo tepe çıkışı | −3 + 10 | ≈ +7 dBm |
| Yükselteç tepe çıkışı | doyum | ≈ +5 dBm |
| Alıcıda tepe, 30 dB zayıflatmayla | +5 − 30 | ≈ −25 dBm |
| Alıcı sınırına pay | −15 − (−25) | 10 dB |

Bu örnekte radyonun tepe çıkışı +7 dBm ediyor; bu, B210'un en büyük çıkışına yakın ve radyonun
kendi bozulmasını artırır. Çözümler: ön zayıflatıcıyı 6 dB yapmak, daha yüksek kazançlı bir
yükselteç seçmek ya da karakteristik sinyalini 1 dB yerine 0 dB sürmek. Hangisinin yettiğini
Adım 1 ölçer.

Sayısal seviye: doyum sürüşü tam ölçeğin 16 dB altına denk getirilir. Böylece en tepeli sinyal
(Gauss, tepe/ortalama 10,8 dB) tam ölçeği aşmaz ve 12 bitlik dönüştürücünün çözünürlüğü yeter.

Bu hesabı herhangi bir yükselteç için `scripts/c3_bench_levels.py` yapar (kazanç, 1 dB sıkışma,
ön zayıflatıcı ve giriş sınırı verilir; seviyeleri, zayıflatmayı, gereken yalıtımı ve uyarıları
yazar).

### 4.5 Radyo düzeni ve yalıtım (sürüm 0.2)

Verici sinyalinin radyonun içinden alıcıya sızan kopyası bozulmamıştır ve ölçümü olduğundan iyi
gösterir. Adım 1'in koşulu (sızma, yükselteçli yolun en az 30 dB altında) şu yalıtımı ister:

    yalıtım ≥ 30 + ön zayıflatıcı + çıkış zayıflatması − kazanç      [dB]

Adaylarda 46–59 dB eder. B210 için üretici değeri yok; kullanıcı bildirimleri 20 dB ile 50 dB ve
üstü arasında çelişiyor (arama özeti). Bu yüzden:

| Düzen | Yalıtım | Saatler | Durum |
|---|---|---|---|
| (a) Tek B210: verici A kanalı TX/RX, alıcı B kanalı RX2 | Ölçülecek | Ortak | İlk denenecek |
| (b) İki B210: biri verici, biri alıcı | Sorun değil | Ayrı | (a) yetmezse |
| (c) Pluto verici, B210 alıcı | Sorun değil | Ayrı, daha uzak | Yükselteç girişi için en güvenli |

(b) ve (c)'de iki radyonun örnekleme saatleri ayrıdır. Analiz frekans kaymasını kestirir, ama
örnekleme saati kaymasını **henüz düzeltmez**; uzun kayıtlarda hizalama bozulur. İki çözüm var:
iki B210'a ortak 10 MHz referans vermek ya da analize saat kayması düzeltmesi eklemek. İkincisi
yazılmadı; DEC-28'in birinci kuralı gereği önce kuru provada sınanacak. Sızıntı oranı (güç
spektrumundan hesaplanır) bu kaymadan etkilenmez; eğri ve bant içi kalite etkilenir.

## 5. Güvenlik ve hasar önleme

1. **Alıcı girişi.** B210'un hiçbir RF girişine −15 dBm'den fazla verilmez (UHD el kitabı,
   kaynağı açılıp okundu). Tasarım hedefi: tepe en çok −25 dBm. Pluto kartı için sınır bulunamadı;
   aynı hedef kullanılır.
2. **Yükselteç çıkışı hiçbir zaman doğrudan alıcıya bağlanmaz.** İlk zayıflatıcı yükselteç
   çıkışına takılır ve çıkış gücünü taşıyacak güçtedir.
3. **Ön zayıflatıcı.** Verici ile yükselteç arasında sabit bir zayıflatıcı durur. Yanlış bir
   kazanç ayarında yükselteç girişine ulaşabilecek gücü sınırlar.
4. **Sıra.** Önce zayıflatıcılar ve kablolar, sonra DC besleme, en son RF. Kapatırken tersi.
5. **Besleme.** Akım sınırı veri sayfasındaki değerin biraz üstüne ayarlanır.
6. **Açık uç bırakılmaz.** Kullanılmayan radyo kapıları 50 Ω ile kapatılır. Hiçbir şey ışımaz;
   bu yüzden frekans izni gerekmez. Yine de laboratuvar kurallarını danışmana sorun.
7. **Otomatik kazanç kapalı.** Alıcı kazancı elle ayarlanır ve bir süpürme boyunca değişmez.
8. **Statik elektrik.** Yükselteç ve radyo girişlerine dokunmadan önce topraklanın.
9. **Yükselteç girişi (sürüm 0.2).** Küçük yükselteçlerin giriş sınırı düşüktür (ör. +5 dBm) ve
   radyo bunu aşabilir. Kayıt betiğinde verici kazancına sabit bir üst sınır konur; kazanç en
   düşükten başlar.
10. **Yüksüz çıkış yok (sürüm 0.2).** Yükselteç, çıkışına zayıflatıcı takılı değilken beslenmez
    ve sürülmez. İlk zayıflatıcı (30 dB) yükselteçten hiç sökülmez.
11. **Radyo ayarlanırken besleme kapalı (sürüm 0.2).** Frekans ya da örnekleme hızı değişirken
    yükseltecin beslemesi kapalıdır. Pluto, taşıyıcı 100 MHz'den fazla değişince verici
    kalibrasyonu yapar; bir forum yazısı bu sırada bir güç yükseltecinin bozulduğunu anlatır
    (arama özeti).

## 6. Ölçüm adımları

Her adımın sonunda bir "geçti / kaldı" koşulu var. Kalan adım geçilmeden sonrakine geçilmez.

### Adım 0. Yazılım ve kuru prova (donanım yok)

- Depoyu kurun; `uv run python scripts/c3_bench_dryrun.py --quick` çalışmalı ve "all checks
  passed" yazmalı (yaklaşık 3 dakika).
- Radyo yazılımını kurun (UHD ya da pyadi-iio; Bölüm 13, soru 3).
- **Geçti:** kuru prova geçer; radyo bilgisayarda görünür.

### Adım 1. Radyo tek başına (yükselteç yok)

Bağlantı: verici → 30–40 dB zayıflatıcı → alıcı.

**İlk ölçüm sızmadır (sürüm 0.2).** Zayıflatıcılı yol sökülür, verici ve alıcı kapıları 50 Ω ile
kapatılır, verici planlanan seviyede çalışır ve alıcıda görülen seviye kaydedilir. Buradan
yalıtım çıkar; 4.5'teki gereksinimle karşılaştırılır ve radyo düzeni seçilir. Bu adım yalnızca
zayıflatıcı, sonlandırıcı ve kablo ister; yükselteç gerekmez.

Ölçülenler ve koşullar:

| Ölçüm | Koşul | Dayanak (kuru prova, Bölüm C) |
|---|---|---|
| Süreklilik: ardışık iki çerçeve aynı mı | ilinti > 0,999 | Örnek kaybı analizi bozar |
| Her sinyalin sızıntı oranı, kullanılacak bütün seviyelerde | sınırdan en az 10 dB iyi (24 dB sınırı için ≥ 34 dB) | 34 dB'de her iki güçte −0,19 dB, oranda 0,00 dB; 28 dB'de −0,59 dB |
| Radyonun kendi kazanç eğrisi | kullanılan aralıkta sıkışma < 0,1 dB | Radyonun sıkışması yükselteç eğrisine karışır |
| Gürültü tabanı (verici kapalı) | doyum çıkışının en az 30 dB altında; taban çıkarılır | 30 dB ve taban çıkarmayla hata en çok 0,05 dB |
| Vericiden alıcıya doğrudan sızma (iki kapı da sonlandırılmış) | yükselteçli yolun en az 30 dB altında | 30 dB'de güç hatası +0,1 dB (Bölüm 7) |
| Alıcıdaki tepe seviye | tam ölçeğin 3–20 dB altında | Doyum çıkışı tam ölçeğin 40 dB altındaysa 30 dB sınırında −0,4 dB |
| Tekrarlanabilirlik: aynı kayıt 10 kez | güç dağılımı < 0,05 dB | |

- **Geçti:** bütün koşullar sağlanır. Sağlanmayan koşul için önce verici kazancı düşürülür.
- Aynı adım Pluto ile de yapılır; iki radyodan iyisi seçilir, diğeri çapraz kontrol için kalır.

### Adım 2. Yükselteç bağlanır, seviye ayarlanır

Bağlantı: verici → ön zayıflatıcı → yükselteç → zayıflatıcılar → alıcı (Bölüm 4.4'teki şema).

1. Verici kazancı en düşükte başlar.
2. Gauss sinyali tam ölçeğin 16 dB altında çalınır; kazanç eğrisi çıkarılır.
3. Verici kazancı 2 dB adımlarla artırılır; eğride 1 dB sıkışma noktası tam ölçeğin yaklaşık
   17 dB altında görününce durulur.
4. Alıcı kazancı, kayıttaki tepe tam ölçeğin 6–10 dB altında olacak biçimde ayarlanır.
5. Ayarlar kaydedilir ve sonraki adımlarda değiştirilmez.

- **Geçti:** verilerdeki en büyük sürüş doyumun en az 6 dB üstünde; hiçbir kayıt kırpılmıyor.

### Adım 3. Yükselteç eğrisi

- Gauss sinyali, ortalama sürüş doyumun 1 dB üstünde, 8192 sembol, 4 tekrar, 8 ayrı sinyal.
- Çıkanlar: genlik ve faz eğrisi; modelsiz 1 dB sıkışma noktası; Rapp uyumu (s, doyum, faz terimi).
- **Kontrol:** ölçülen 1 dB sıkışma noktası ile veri sayfası arasındaki fark. Mutlak güç
  ölçmüyorsak yalnızca kazanç ve eğri biçimi karşılaştırılır.
- **Geçti:** sekiz sinyalden çıkan s değerleri %5 içinde tutarlı.

### Adım 4. Süpürmeler (E1 ve E2)

- Sinyaller: Gauss, sabit zarf, kırpma −6, −3, 0, +3 dB. Her biri 4096 sembol.
- Her sinyal için 8 bağımsız örnek; her örnek için 19 seviye (0,5 dB adım, beklenen izinli
  seviyenin 5 dB altından 4 dB üstüne).
- Her seviyede 5 çerçeve kaydedilir. Toplam yaklaşık 900 kayıt; asistanın tahminiyle 10–15 dakika.
- Her süpürmenin başında ve sonunda verici kapalı bir gürültü kaydı alınır.
- **Sonuç:** E1 ve E2'nin kabul ölçütleri (Bölüm 2).

### Adım 5. Öngörü ve bant genişliği taraması (E3)

- Adım 3'ün eğrisinden her sinyal ve sınır için izinli güç öngörülür; Adım 4'ün ölçümüyle
  karşılaştırılır.
- Adım 3 ve 4, 5, 10 ve 40 MS/s örnekleme hızlarında tekrarlanır.
- **Sonuç:** E3'ün kabul ölçütü, her bant genişliği için ayrı.

### Adım 6. Dizi öykünmesi (E4)

- Tasarımlar ölçülen yükselteç eğrisiyle yeniden hesaplanır (D3 ve D4 yükselteç modelini
  kullanıyor).
- Her tasarımın 64 eleman sinyali pilotlu çerçevelerle sırayla çalınır ve kaydedilir.
- Çıkışlar yazılımda yönlendirme vektörleriyle birleştirilir; SINDR ve aydınlatma hesaplanır.
- **Sonuç:** E4'ün kabul ölçütü.

### Adım 7. DC akımı (E5, yalnızca Kademe 2)

- Eşit çıkış gücünde dört sinyal türü; her birinde besleme akımı okunur.
- Çıkış gücü üç seviyede tekrarlanır.

### Çapraz kontroller

- Adım 3 ve 4, ikinci radyoyla (Pluto) bir kez tekrarlanır. Aynı yükselteç için iki radyo aynı
  sonucu vermeli (fark en çok 0,3 dB).
- Bir süpürme ertesi gün tekrarlanır.

## 7. Ön koşullar ve belirsizlik

Kuru provanın gösterdiği (Rapp s = 2; ayrıntı `results/c3/bench_dryrun.md`, Bölüm B–D):

**Kayıt uzunluğu.** Tek bir sinyal çiftinden bulunan oranın standart sapması:

| Sembol sayısı | Oranın standart sapması |
|---|---|
| 1024 | 0,17 dB |
| 4096 | 0,05 dB |
| 16384 | 0,03 dB |

4096 sembollük sekiz çiftle standart hata yaklaşık 0,02 dB olur. Belirsizliği kayıt uzunluğu
değil, radyonun kusurları belirleyecek.

**Radyo kusurları.** Her biri tek başına, 24 dB sınırında:

| Kusur | Gauss gücündeki hata | Sabit zarf gücündeki hata | Orandaki hata |
|---|---|---|---|
| Alıcı gürültüsü doyumun 20 dB altında, taban çıkarılmadan | −0,46 dB | −0,10 dB | +0,36 dB |
| Aynısı, taban çıkarılarak | +0,04 dB | +0,02 dB | −0,02 dB |
| Alıcı gürültüsü doyumun 30 dB altında, taban çıkarılarak | −0,04 dB | +0,01 dB | +0,05 dB |
| Radyo tek başına 28 dB'de sızdırıyor (sınırdan 4 dB iyi) | −0,59 dB | −0,59 dB | 0,00 dB |
| Radyo tek başına 30 dB'de sızdırıyor | −0,39 dB | −0,39 dB | 0,00 dB |
| Radyo tek başına 34 dB'de sızdırıyor (sınırdan 10 dB iyi) | −0,19 dB | −0,19 dB | 0,00 dB |
| Radyo tek başına 40 dB'de sızdırıyor | −0,08 dB | −0,08 dB | 0,00 dB |
| Vericiden alıcıya sızma, yolun 30 dB altında | +0,11 dB | +0,10 dB | −0,01 dB |
| Vericiden alıcıya sızma, yolun 40 dB altında | +0,03 dB | +0,03 dB | 0,00 dB |
| Faz gürültüsü 3°, görüntü −30 dB, kazanç kayması 0,5 dB (her biri) | ≤ 0,01 dB | ≤ 0,01 dB | ≤ 0,01 dB |
| DC ofseti doyumun 40 dB altında | +0,03 dB | +0,02 dB | 0,00 dB |
| "Tipik radyo" (bütün varsayımlar birlikte) | −0,03 dB | −0,02 dB | +0,01 dB |

30 dB sınırında aynı kusurlar daha çok etkiler: 8 bitlik verici dönüştürücü ya da alıcıda tam
ölçeğin 40 dB altında kalan seviye Gauss gücünü 0,4 dB düşürür; 34 dB'de sızdıran radyo her iki
gücü 0,3 dB düşürür.

**Okuma.** İki gücün oranı (E1) radyo kusurlarına neredeyse duyarsız: radyonun bozulması iki
sinyali aynı miktarda etkiliyor. Tek tek güçler ve onlara dayanan E3 karşılaştırması daha
duyarlı. E3'te eğri de süpürme de aynı radyodan geçtiği için radyonun sıkışması "ölçülen aygıtın"
parçası olur; bu, hatayı azaltır ama yok etmez.

**Radyonun kendi bozulması** en büyük kalemdir. Benzetimde bu, fazı değiştirmeyen yumuşak bir
sıkışmadır; gerçek radyonun bozulması faz da içerebilir ve yükselteçinkiyle farklı toplanabilir.
Bu yüzden 10 dB'lik pay bir alt sınırdır; Adım 1'de daha fazlası varsa daha iyi.

**Vericiden alıcıya sızma.** Aynı radyoda gönderip alırken vericinin bir kısmı yükselteçten
geçmeden alıcıya ulaşır. Bu, doğrusal bir kopyadır ve kazanç eğrisini büker. Yolun 30 dB altında
bir sızma: uydurulan s değerini 1,95'ten 1,83'e, doyum sürüşünü 0,14 dB, fazı 2,8° kaydırıyor;
izinli güçleri 0,1 dB artırıyor; ölçülen eğriyi doğrudan model alan öngörü ise 0,01 dB içinde
kalıyor. 40 dB altında etkiler bunun üçte biri. Bu yüzden Adım 1 sızmayı ölçer ve en az 30 dB
pay ister.

**"Tipik radyo" varsayımı.** Kuru provadaki tipik değerler (gürültü, faz gürültüsü, görüntü,
ofset) varsayımdır, hiçbir cihazın ölçülmüş değeri değildir. Gerçek değerleri Adım 1 verir;
kuru prova o değerlerle yeniden koşturulur.

## 8. Veri ve kayıt

- Ham kayıtlar depoya girmez: büyükler ve depo herkese açık. Yerel bir `bench_data/` dizininde
  durur (git bu dizini yok sayar).
- Depoya giren: her adımın özet dosyası (JSON) ve üretilen rapor.
- Her kayıt için saklanan bilgiler: tarih ve saat, radyo türü, merkez frekansı, örnekleme hızı,
  verici ve alıcı kazancı, zayıflatıcı değerleri, yükselteç modeli, besleme gerilimi ve akımı,
  sinyal türü ve tohumu, seviye, tekrar sayısı.
- Cihaz seri numaraları ve kişi adları dosyalara yazılmaz.
- Dosya adı örneği: `adim4/gauss_s03_seviye-17.5.npz`.
- Bir ölçüm günlüğü tutulur (tarih, ne yapıldı, ne değişti, beklenmeyen ne oldu). Şablonunu
  yakalama betikleriyle birlikte vereceğim.

## 9. Analiz ve yazılım

**Yazıldı ve sınandı** (`src/satisac/bench.py`, 31 test; `scripts/c3_bench_dryrun.py`):

| İşlev | Ne yapar |
|---|---|
| `probe_wave`, `sweep_frame` | Ölçüm sinyallerini ve pilotlu çerçeveyi üretir |
| `align`, `unframe` | Kaydı hizalar; pilottan gecikme, faz ve kazancı bulur |
| `measure_frame` | Çıkış gücü, sızıntı oranı, bant içi SDR; gürültü tabanını çıkarır |
| `gain_curve`, `compression_point` | Genlik ve faz eğrisi; modelsiz 1 dB sıkışma noktası |
| `fit_characteristic`, `table_chain` | Rapp uyumu; ya da ölçülen eğrinin kendisini model yapar |
| `predict` | Bir eğriden izinli gücü öngörür (E3) |
| `permitted_from_sweep` | Süpürmeden izinli gücü bulur (E1, E2) |
| `sequential_array`, `evaluate_output` | Tek zincirle dizi öykünmesi ve değerlendirme (E4) |
| `Chain` | Benzetilmiş zincir; kuru prova için |

Kasıtlı hata denemesi: analiz koduna tek tek konan 16 hatanın 16'sını testler yakaladı
(`docs/c3/VALIDATION.md`, Bölüm 6). Benzetilmiş zincirin kendisi bu denemenin dışında.

**Yazılacak** (donanım ve yazılım yanıtlarınızdan sonra):

- Yakalama betiği: çerçeveleri radyoya yükler, kaydeder, bilgileri yazar (B210 ve Pluto için).
- Ölçüm raporu betiği: kayıtları okur, Bölüm 2'deki kabul satırlarını üretir.
- E4 için eleman sinyallerini dışa aktaran betik.
- Örnekleme saati kayması düzeltmesi (iki ayrı radyo kullanılırsa; 4.5) ve sızmanın yazılımda
  çıkarılması seçeneği. İkisi de önce kuru provaya eklenir ve orada sınanır.

Seviye planı hesabı yazıldı: `scripts/c3_bench_levels.py` (yalnızca aritmetik; 3 test).

Bu betikler burada donanımla denenemez. İlk çalıştırmayı sizinle birlikte yapacağız; hatalar
o zaman çıkar.

## 10. Riskler

| Risk | Belirti | Önlem |
|---|---|---|
| Radyonun kendi bozulması sınıra yakın | Adım 1'de sızıntı payı < 10 dB | Verici kazancını düşür; daha yüksek kazançlı yükselteç; ön zayıflatıcıyı küçült |
| Alıcı girişi zarar görür | — | Bölüm 5; ilk bağlantıda en yüksek zayıflatma |
| Örnek kaybı (USB) | Süreklilik koşulu tutmaz | Örnekleme hızını düşür; kaydı kısalt |
| Yükselteç ısınır, kazanç kayar | Pilot kazancı süpürme boyunca değişir | Pilot bunu düzeltir; kayma 0,5 dB'yi aşarsa bekleme süresi eklenir |
| Yükselteçte bellek etkisi | E3 farkı bant genişliğiyle büyür | Bu bir bulgudur; dar bantta ölçüm geçerli kalır |
| Rapp eğrisi uymuyor (kazanç genişlemesi) | Uyum hatası > 0,2 dB | Ölçülen eğri doğrudan model olarak kullanılır (`table_chain`) |
| Vericiden alıcıya sızma | Adım 1'de pay < 30 dB | Radyo düzenini değiştir (4.5); ayrı radyo ve ortak referans ya da saat düzeltmesi |
| İki radyonun saatleri ayrı | Hizalama uzun kayıtta bozulur; bant içi kalite kötü görünür | Ortak 10 MHz; ya da analizde saat kayması düzeltmesi (yazılmadı) |
| Yanlış kazanç ayarı yükselteci bozar | — | Bölüm 5, kural 9–11; ön zayıflatıcı; betikte üst sınır |
| Uygun yükselteç bulunamaz ya da geç gelir | — | Laboratuvardaki herhangi bir kazanç bloğuyla Adım 0–3 yapılır |
| Sonuç modeli çürütür | E1 ya da E3 kalır | Sonuç olduğu gibi raporlanır; eşik değiştirilmez |

## 11. Takvim

Asistanın tahminidir; haftada yaklaşık 10 saat varsayar.

| Hafta | İş |
|---|---|
| 0 | Bölüm 13'teki yanıtlar; yükselteç ve zayıflatıcı seçimi ve siparişi; Adım 0 |
| 1 | Yakalama betikleri; Adım 1 (zayıflatıcılar yeterli, yükselteç gerekmez) |
| 2 | Adım 2 ve 3 |
| 3 | Adım 4; E1 ve E2 raporu |
| 4 | Adım 5; ikinci radyoyla çapraz kontrol |
| 5–6 | Adım 6 (E4) |
| 7 | Adım 7 (varsa); yazım |

Parça tedarik süresi bilinmiyor; takvim parçalar geldiğinde başlar. Adım 0 ve 1 beklemez.

## 12. Kim ne yapar

| İş | Kim |
|---|---|
| Plan, analiz kodu, kuru prova, yakalama ve rapor betikleri | Asistan yazar; siz okur ve çalıştırırsınız |
| Parça araştırması ve liste önerisi (`PARTS_LIST.md`) | Paralel ajanlar aradı ve birbirini denetledi; asistan kontrol edip yazdı |
| Veri sayfalarının kontrolü, parça seçimi ve siparişi | Siz; danışmanın onayıyla |
| Kurulum ve bütün ölçümler | Siz |
| Ölçüm günlüğü | Siz |
| Kayıtların analizi ve rapor | Birlikte: betik üretir, siz ve asistan okur |
| Kabul ölçütlerinin onayı, laboratuvar ve bütçe | Danışman |
| Planın bağımsız incelemesi | Asistan, 25 Aralık'tan sonra ayrı gözden geçirenlerle |

## 13. Sizden beklenen kararlar ve kontroller

**Kararlar.**

1. **Yükselteç.** Laboratuvarda kullanılabilecek bir yükselteç var mı (model)? Yoksa öneri:
   Adım 1'den sonra Kademe 1 (`PARTS_LIST.md`, Bölüm 3). Kademe 2 şimdi önerilmiyor.
2. **Yardımcı parçalar.** `PARTS_LIST.md` Bölüm 2'deki Aşama 0 listesi şimdi alınsın mı?
   Laboratuvarda hangileri var (zayıflatıcılar, kablolar, sonlandırıcılar, DC kaynağı, spektrum
   analizörü ya da güç ölçer)?
3. **Yazılım.** Radyoyu hangi yazılımla süreceksiniz: UHD (Python), GNU Radio, pyadi-iio,
   MATLAB? İşletim sistemi?
4. **Kapsam.** Yalnızca E1–E3 mü, yoksa E4 (ve Kademe 2 ile E5) de mi?

**Kontroller.**

- [ ] Bölüm 2'deki kabul eşiklerini okuyun; değiştirmek istediğiniz varsa ölçümden önce söyleyin.
- [ ] B210 alıcı giriş sınırını (−15 dBm) UHD el kitabından siz de okuyun (asistan kaynağını
      açıp okudu: "Never apply more than -15 dBm of power into any RF input").
- [ ] Pluto'nun alıcı giriş sınırını veri sayfasından bulun (kart için değer bulunamadı).
- [ ] `PARTS_LIST.md` Bölüm 8'deki sipariş öncesi kontrol listesini izleyin.
- [ ] Seçilen yükseltecin kazancını, 1 dB sıkışma noktasını, en büyük giriş gücünü, besleme
      gerilimini ve akımını veri sayfasından yazın; Bölüm 4.4'ü o sayılarla yeniden hesaplayalım.
- [ ] Laboratuvarda kablolu RF ölçümü için bir kural ya da izin gerekip gerekmediğini sorun.
- [ ] Bu planı danışmana gösterin; özellikle Bölüm 1'deki "göstermeyeceği şeyler" listesini.

## 14. Kaynaklar ve doğrulanmamış bilgiler

Sürüm 0.2'de açılıp okunanlar (ayrıntı ve adresler `PARTS_LIST.md` Bölüm 7 ve 11'de): UHD el
kitabının B200/B210 sayfasının kaynağı (giriş sınırı, döngü kuralı, kapı tablosu, bant genişliği,
saat, referans girişi), UHD sürücü kodundaki kazanç aralıkları, Analog Devices'in Pluto verici
belgesi, pyadi-iio kaynak kodu.

Aşağıdakilerin hiçbiri tam metin okunmadı; bilgiler arama özetlerinden alındı.

- USRP B210: Ettus bilgi bankası, B200/B210 özellik sayfası, kullanıcı listesi yazıları (çıkış
  gücü, yalıtım, tepe/ortalama).
- ADALM-Pluto: Analog Devices ürün sayfası, yonga veri sayfası ve dağıtıcı sayfaları.
- Bütün yükselteç, zayıflatıcı ve araç değerleri ve fiyatları (`PARTS_LIST.md`).
- İlgili ölçüm düzenekleri: bir USRP tabanlı ön bozma düzeneği (arXiv:1810.04376); Rohde &
  Schwarz uygulama notu 1GP104; tek aygıtla dizi öykünmesi üzerine Chalmers çalışmaları.
- Sabit zarflı ön kodlamanın sızıntı sınırı altında karşılaştırması: Mollén, Larsson ve Eriksson
  (arXiv:1510.01397). Bu çalışma simülasyon ve analizdir; taramada doğrudan bir ölçüm
  karşılaştırması bulunmadı. "Bulunmadı", "yok" demek değildir: tarama dört sorguyla sınırlıydı.

Bellekten yazılan ve doğrulanmamış: B210 ve Pluto'nun aynı alıcı-verici ailesini kullandığı.
(B210'un 10 MHz referans girişi sürüm 0.2'de el kitabından doğrulandı.)

## Ek A. Bağlantı şeması

```
            ┌──────────────── radyo (tek cihaz, ortak saat) ────────────────┐
 bilgisayar │ verici çıkışı                                    alıcı girişi │
 ── USB ────┤                                                               │
            └─────┬───────────────────────────────────────────────────▲────┘
                  │                                                   │
          [ön zayıflatıcı 6–10 dB]                      [zayıflatıcılar, toplam 30–50 dB]
                  │                                                   │
                  └──────────► [ deney yükselteci ] ──────────────────┘
                                       ▲
                                 DC kaynağı (akım sınırlı)
```

Adım 1'de yükselteç ve ön zayıflatıcı yoktur: verici → zayıflatıcılar → alıcı.

## Ek B. Bir kaydın işlenmesi (kısa)

```python
from satisac import bench
import numpy as np

# ölçüm sinyali ve çalınacak tampon (fr.buffer)
wave = bench.probe_wave("ce", 4096, np.random.default_rng(3))
fr = bench.sweep_frame(wave, level_dbfs=-17.5, pilot_dbfs=-36.0)

# fr.buffer radyoda sürekli çalınır; `capture` en az beş çerçevelik kayıttır,
# `noise_capture` verici kapalıyken alınan kayıttır
row = bench.measure_frame(capture, fr, wave, noise_capture)
# row: çıkış gücü, sızıntı oranı, bant içi SDR, pilot kazancı
```

Bir süpürmenin satırlarından izinli güç: `bench.permitted_from_sweep(rows, 24.0)`.
