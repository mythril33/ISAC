# C3 deneysel ayak: ölçüm planı

Sürüm 0.9 · 1 Ocak 2027 · Karar kayıtları: DEC-28, DEC-29, DEC-31, DEC-32, DEC-35, DEC-51, DEC-52, DEC-57, DEC-58, DEC-59

**Durum.** Bu belge bir plandır. Donanımla hiçbir ölçüm yapılmadı. Analiz kodu yazıldı ve
benzetilmiş kayıtlar üzerinde sınandı ("kuru prova": `results/c3/bench_dryrun.md`; E6 için
`results/c3/echo/ECHO_DRYRUN.md`). Belgedeki
beklenen değerler o kuru provalardan gelir; ölçüm sonucu değildir.

**İnceleme ve kaynak durumu.** Planın bağımsız incelemesi sürüm 0.2'den sonra yapıldı; bulguları
sürüm 0.3'te işlendi. Sürüm 0.4'ün sayıları için ayrı bir inceleme yapılmadı. Sürüm 0.5'te eklenen yankı
bölümü (E6) bir kez ayrıca denetlendi ve bulguları işlendi; düzeltilmiş hâli yeniden denetlenmedi, danışman
onayı da yok. Donanım bilgilerinin
çoğu arama özetlerinden alındı; veri sayfalarından doğrulanmaları gerekiyor (Bölüm 14).

**Sürüm 0.9'da değişenler.** Bu sürüm de hiçbir ölçüm yapılmadan önce yazıldı.

- Adım 4 ve Adım 5'in süpürmelerini işleyen betik yazıldı: `scripts/c3_bench_report.py` (Bölüm 9). Yalnızca benzetilmiş kayıtlarla
  sınandı. Karara bağlı iki okumayı iki türlü de yazar (Bölüm 13, madde 8 ve 9).
- **Eğri faz ile birlikte ve doyuma kadar ölçülmeli.** Adım 3 bunu zaten ister; önemi yeni hesapla ortaya çıktı. Yayımlanmış bir GaN
  eğrisinde faz atılınca sabit zarfın 30 dB sınırındaki güç üstünlüğü 3,11 yerine 3,61 dB çıkıyor; eğri doyumdan önce bittiği için de
  24 dB'deki değer varsayıma kalıyor (`results/c3/PA_SENSITIVITY.md`).
- Kayıt betiği Adım 4'ün altı sinyalini çalar ve her süpürmenin başında ve sonunda birer gürültü kaydı alır (Bölüm 9). Rapor
  iki gürültü kaydını karşılaştırır. Yalnızca benzetilmiş radyoyla denendi.
- Buradan iki yeni karar çıktı: iki gürültü kaydı ayrılırsa hangisi geçerli, alıcı kazancı Adım 2'de nereye ayarlanacak (Bölüm
  13, madde 10 ve 11).
- Hiçbir kural ve hiçbir eşik değişmedi.

**Sürüm 0.8'de değişenler.** O sürüm de hiçbir ölçüm yapılmadan önce yazıldı.

- Radyo yazılımı seçildi: UHD ve Python (DEC-57). B210 için kayıt betiği yazıldı: `scripts/c3_bench_capture.py`
  (Bölüm 9). Yalnızca benzetilmiş radyoyla sınandı.
- Hiçbir kural ve hiçbir eşik değişmedi.

**Sürüm 0.7'de değişenler.** O sürüm de hiçbir ölçüm yapılmadan önce yazıldı.

- Adım 1 ve Adım 3'ün kayıtlarını işleyen betik yazıldı: `scripts/c3_bench_steps.py` (Bölüm 9). Yalnızca benzetilmiş
  kayıtlarla sınandı. Radyonun açıklanamayan pay tablosunu ve sekiz sinyalden tek eğriyi yazar; E6'nın öngörüsü
  bunları okur.
- **Hiçbir eşik değişmedi.** İki kabul kuralının metni iki türlü okunabiliyor; ilk ölçümden önce biri seçilmeli
  (Bölüm 13, madde 7). Seçilene kadar betik, iki okuma farklı sonuç verirse "belirsiz" yazar.
- E6'nın değerlendirmesi iki tür bozuk kaydı artık reddediyor: içinde sayı olmayan örnek bulunan kayıt ve verici
  açıkken alınmış gürültü kaydı. Eğri ile radyo tablosunun verici kazancı farklıysa öngörü yazılmaz.

**Sürüm 0.6'da değişenler.** O sürüm de hiçbir ölçüm yapılmadan önce yazıldı.

- E6'nın işlevleri ve betikleri yazıldı ve sınandı (Bölüm 9, Ek C).
- **E6'nın beklenen değerleri ve tabloları artık depodaki kuru provadan gelir** (`scripts/c3_echo_dryrun.py`,
  `results/c3/echo/ECHO_DRYRUN.md`). Orada olmayan üç hesap metinde "ayrıca hesaplandı" diye işaretlidir: taşıyıcı
  sızıntısının sayısal yankı denetimine etkisi, yükselteçsiz bağlantıda alıcının taştığı seviyeler ve 5 dB fazla
  zayıflatmanın radyonun payına etkisi. Sürüm 0.5'in sayıları depoda olmayan bir denemedendi. Beklenen Γ tablosu
  yuvarlama içinde aynı çıktı. Küçük değişiklikler: tipik radyonun tek başına payı −40 yerine −39,7 dB (artık E6
  gibi yalnızca 3–5. çerçevelerden okunuyor); sayısal yankı denetiminde en büyük fark 0,08 yerine 0,10 dB (daha çok
  yankı düzeyi deneniyor); hata tablosunda η'nın iki değeri 0,01 dB oynadı.
- **Hiçbir eşik değişmedi.** Kuru provada hiçbir hüküm planın yazdığından farklı çıkmadı.
- İki kural, kodda tek anlama gelsin diye açıldı: E6c'de radyonun payı en büyük farkın çıktığı ailenin payıyla
  karşılaştırılır; "bu aile daha iyi" cümlesi için hangi hükmün gerektiği yazıldı (Bölüm 2, E6).
- **Sayısal yankı denetimi için bir karar gerekiyor (Bölüm 13, madde 6).** Taşıyıcı sızıntısı gerekçede yoktu. Onun
  yüzünden denetim, tipik radyoda yazılım doğru olsa bile yaklaşık onda bir olasılıkla kalıyor; o zaman E6 için hiç
  hüküm verilmez. Eşik değiştirilmedi.
- Uygulamada boş kalan üç nokta yazıldı: yinelenen süpürmenin sinyalleri de öngörü dosyasındadır; radyonun payı iki
  tablo kazancının arasında da ara değerle okunur; 24 dB sınırının iki yanındaki kayıtlar komşu adımlar olmalıdır.

**Sürüm 0.5'te değişenler.** O sürüm de hiçbir ölçüm yapılmadan önce yazıldı.

- Yankı tespiti planlandı: E6 (Bölüm 2), Adım 8 (Bölüm 6) ve işlevler (Ek C). DEC-32'deki
  çekirdekte vardı, planı yoktu. E1–E5'in numaraları değişmedi.
- Belge daraltılmış kapsama (DEC-51) getirildi. Düşen parçalar silinmedi; **"daraltılmış kapsamda yok"**
  diye işaretlendi. Tam liste: Bölüm 0.1.
- **E1, E2, E3 ve E4'ün kabul ölçütleri değişmedi.** E6'nın ölçütleri yenidir ve ilk ölçümden önce burada
  sabitlenir.
- E6'nın sayıları o sürümde depoda olmayan küçük bir denemedendi; sürüm 0.6 onları depodan yeniden üretti.

**Sürüm 0.4'te değişenler.** O sürüm de hiçbir ölçüm yapılmadan önce yazıldı.

- Beklenen değerler, `results/c3/bench_dryrun.md` dosyasındaki tam kuru provadan alındı (24 Aralık
  2026; 102 denetimin 102'si geçti). Sızıntı oranı artık çalışmanın ana durumundaki tanımla
  ölçülüyor: S bandı, 20 MHz kanal, bandın %95,4'ü dolu (DEC-32, DEC-35; Bölüm 3).
- E1'in beklenen oranı bu tanımla 2,01 dB'den 1,85 dB'ye indi. **Kabul ölçütleri sürüm 0.3'teki
  gibidir; hiçbiri değiştirilmedi.** Beklenen oran 1,5 dB'lik kabul çizgisine artık daha yakın; bu
  bir risktir (Bölüm 2, E1; Bölüm 10).
- Çalışmanın sonuçlarına değinen cümleler yeniden koşunun sonuçlarına göre düzeltildi (Bölüm 1, E1,
  E2, E4).
- Tam provanın dosyasında bulunmayan az sayıda değer aynı kodla ayrıca hesaplandı; metinde "ayrıca
  hesaplandı" diye işaretlidir. Bunlar geçti/kaldı denetimine girmez.

**Sürüm 0.3'te değişenler.** O sürüm hiçbir ölçüm yapılmadan önce yazıldı. Ölçüm askıdadır; hiçbir
parça alınmadı.

- Kabul ölçütleri (Bölüm 2) ilk ölçümden önce sıkılaştırıldı.
- Güvenlik kuralları (Bölüm 5) sayı ve formül içeriyor. Sızma testi düşük güçte yapılıyor (kural 15);
  ön zayıflatıcı değişince kazanç sınırı yeniden hesaplanıyor (kural 9).
- Sızma payı ve iki ayrı radyo hakkındaki yanlış ifadeler düzeltildi (4.5).
- Süpürme iki sınırı tek pencerede kapsıyor (Adım 4).
- Analiz kodu bozuk kaydı reddediyor (Bölüm 9).

**Sürüm 0.2'de değişenler (DEC-29).** Parça listesi önerisi ayrı bir belgede:
[`PARTS_LIST.md`](PARTS_LIST.md). Parça araştırması planı dört yerde değiştirdi: radyo sınırlarının
bir kısmı birincil kaynaktan doğrulandı (4.1); verici–alıcı yalıtımı için bir gereksinim ve radyo
düzeni seçenekleri eklendi (4.5); güvenlik kurallarına yükselteç girişinin korunması eklendi
(Bölüm 5); sızma testi Adım 1'in ilk ölçümü oldu. Kabul ölçütleri (Bölüm 2) değişmedi.

---

## 0. Özet

- **Ne ölçeceğiz?** Tek bir yükselteçte, bir komşu kanal sızıntı sınırı altında, iki sinyal
  ailesinin çıkarabileceği gücü: Gauss benzeri sinyal ve sabit zarflı sinyal. C3'te sabit zarflı
  tasarımın (D4) yayın sınırı altındaki üstünlüğü bu iki gücün oranına dayanıyor.
- **Nasıl?** Kablolu döngü: radyo → yükselteç → zayıflatıcılar → aynı radyonun alıcısı. Hiçbir
  şey ışımaz. Mutlak güç kalibrasyonu gerekmez; bütün büyüklükler oran.
- **Neye ihtiyaç var?** Eldeki bir USRP B210 (ya da ADALM-Pluto), küçük bir yükselteç, SMA
  zayıflatıcılar, kablolar ve bir DC kaynağı.
- **Ne bekliyoruz?** 24 dB sınırında sabit zarflı sinyal Gauss sinyalinden yaklaşık 1,85 dB fazla
  güç çıkarabilmeli. Kuru provada bu oran, faz kayması en çok 20° olan bütün eğri biçimlerinde
  1,85–2,01 dB çıkıyor. Daha büyük faz kaymasında oran büyüyor: 40°'de 2,3 dB, 60°'de 2,8 dB.
- **Yankı bölümü (E6).** Aynı kayıtlara yazılımda bir yankı eklenir; yeni ölçüm gerekmez. Soru: eşit
  sızıntıda hangi sinyal ailesi daha iyi tespit edilir ve bu, alıcının elindeki referansa nasıl bağlı?
- **Ne kadar sürer?** Bu belgenin eski tahmini: parçalar geldikten sonra haftada yaklaşık 10 saatle E1–E3
  için 4–6 hafta; E4 için 2 hafta daha (E4 daraltılmış kapsamda yok). Yeni ve daha uzun tahmin
  `TAKVIM_VE_YAYIN.md`, Bölüm A'dadır; ikisi ayrılırsa o geçerlidir.
- **Sizden beklenen:** Bölüm 13'teki sorular (yükselteç, zayıflatıcılar, yazılım). Kapsam sorusu DEC-51 ile
  yanıtlandı.

### 0.1 Daraltılmış kapsam (DEC-51)

Danışmanla kesinleşecek. Tam kapsama dönülürse aşağıda "yok" denen parçalar yazıldığı gibi geçerlidir.

| Parça | Daraltılmış kapsamda | Not |
|---|---|---|
| E1, E2 (iki ana deney) | var | Ölçütler aynı |
| E3 | var, tek ek örnekleme hızıyla | Önceki plan üç ek hız istiyordu (5, 10, 40 MS/s) |
| E4 ve Adım 6 (dizi öykünmesi) | **yok** | Tasarımların eleman kayıtları ve dışa aktarma betiği düşer |
| E5 ve Adım 7 (DC akımı) | **yok** | Kademe 2 yükselteç, sürücü katı ve akım ölçer düşer |
| E6 ve Adım 8 (yankı) | var, kısa | Adım 4'ün kayıtlarını kullanır |
| Adım 0–4 ve güvenlik kuralları | var | Adım 0, 2, 3 ve güvenlik kuralları değişmedi. E6 için Adım 1'e radyonun açıklanamayan payı, Adım 4'e öngörü dosyası koşulu ve ham kayıtların saklanması eklendi |
| Adım 5 (bant genişliği taraması) | var, Adım 3 ve 4 bir kez yinelenir | Üç kez değil |
| İkinci radyoyla çapraz kontrol | var, tek süpürme | `TAKVIM_VE_YAYIN.md`, A.5, madde 4 |
| Takvimin 5–6. ve 7. haftaları (Bölüm 11) | **yok** (yazım kalır) | |

**Tek ek hız hangisi olsun? (öneri; ölçümden önce onaylanmalı.)** Hız sonradan keyfe göre seçilmesin
diye kural şimdiden yazılır:

- E3 ana hızda (20 MS/s) tutarsa ek hız 40 MS/s'dir; açılmazsa 30 MS/s. Soru o zaman "daha geniş bantta da
  tutuyor mu?" olur.
- E3 ana hızda tutmazsa ya da orada hüküm verilemezse ek hız 5 MS/s'dir. Soru o zaman "daha dar bantta tutuyor mu?" olur.

Bedeli: tek ek hızla bellek etkisinin nerede başladığı bulunamaz; yalnızca iki bant genişliği karşılaştırılır.

## 1. Neden bu deney

C3 simülasyonlarında sabit zarflı tasarım (D4), ana durumda yükselteci bilen doğrusal ön
kodlayıcıdan (D3) daha çok aydınlatıyor. Ana durum: S bandı, 2 GHz, 20 MHz kanal, sızıntı oranı en az
24 dB; ayrıca yayın maskesi ve hata vektörü büyüklüğü (EVM) ≤ %17,5. Farklar eşit en küçük kullanıcı hızında, ortak hız
aralığının başında, ortasında ve sonunda (`results/c3/summary.json`):

- D4 − D3, darbe biçimlendirmeden sonra: +0,53, +0,94 ve +2,66 dB.
- D3 − D2, sembol düzeyinde (ön kodlayıcıya yükselteci öğretmenin kazancı): +1,06, +0,22 ve +0,20 dB.

En düşük hızda ön kodlayıcının, orta ve yüksek hızda sinyal ailesinin etkisi daha büyük. Bu sonuçlar
belleksiz ve faz kaydırmayan bir Rapp eğrisiyle hesaplandı.
Deney üç şeyi sınar:

1. Gerçek bir yükselteçte iki ailenin izinli güç oranı modelin dediği kadar mı?
2. Kırpılmış Gauss sinyali aynı gücü çıkarabiliyor mu, bedeli ne?
3. Belleksiz bir model gerçek yükseltecin sızıntı davranışını öngörebiliyor mu?

E6 bunlara bir soru ekler: izinli güç üstünlüğü yankı tespitine ne kadar taşınıyor?

**Deneyin göstermeyeceği şeyler:**

- Elemanlar arası kuplaj ve yükselteçler arası farklar. Tek zincir ölçüyoruz.
- Işıma örüntüsü ve gerçek bir dizinin davranışı. Dizi yalnızca yazılımda öykünülür (E4; daraltılmış
  kapsamda yok).
- Gerçek bir yankı ya da gerçek bir doğrudan yol. İkisi de yazılımda eklenir (E6).
- Uydu faydalı yükündeki gerçek yükselteç. Ölçülen, laboratuvardaki küçük bir yükselteç olacak.
- Çok taşıyıcılı ya da OFDM dalga biçimleri. Çalışma tek taşıyıcılı.

## 2. Sorular, beklenen değerler ve kabul ölçütleri

**E1–E4'ün ölçütleri hiçbir ölçüm yapılmadan önce gözden geçirildi (sürüm 0.3).** E6'nın ölçütleri sürüm
0.5'te eklendi; o gözden geçirme onları kapsamaz. Bütün ölçütler ilk ölçümden önce burada
sabitlenir ve tutmayan bir ölçüm için sonradan değiştirilmezler (DEC-28, kural 2). Eşikler
öneridir; ölçüme başlamadan önce değiştirmek isterseniz karar kaydına yazılıp değiştirilir.
Sürüm 0.4 yalnızca beklenen değerleri yeniledi; eşiklere dokunmadı. Sürüm 0.5 de E1–E4'ün ölçütlerine
dokunmadı.

Bir sınır, yalnızca radyonun kendi sızıntı oranı o sınırdan en az 10 dB iyiyse sınanır (DEC-28,
kural 4). 24 dB için en az 34 dB, 30 dB için en az 40 dB gerekir. Radyo 40 dB'yi vermezse 30 dB
sınırındaki değerler yalnızca betimleyicidir ve E3'ün hükmüne girmez.

E1–E3'ün istatistiklerini `src/satisac/bench.py` hesaplar (`ratio_verdict`, `clipping_verdict`,
`clipping_chain_check`, `model_verdict`). Kuru prova bunları benzetilmiş kayıtlarda uçtan uca dener
(Bölüm F).

Öngörüler ölçülen yükseltecin kendi eğrisinden yapılır, simülasyondaki Rapp s = 2 modelinden
değil (DEC-28, kural 3).

Tezgâh yalnızca sızıntı oranını sınar. Çalışmanın öteki iki kuralı (yayın maskesi ve kullanıcıda
EVM ≤ %17,5) prova sinyallerine uygulanmaz.

### E1. İki ailenin izinli güç oranı (öncelik 1)

- **Soru.** 24 dB sızıntı sınırında sabit zarflı sinyal Gauss sinyalinden kaç dB fazla çıkış
  gücü kullanabilir?
- **Ölçülen.** R = P_sabit − P_Gauss [dB]. Her biri, sızıntı oranının 24 dB'ye düştüğü
  seviyedeki ortalama çıkış gücü. Ayrıca 30 dB sınırında.
- **Beklenen (kuru prova, Bölüm A).**

  | Yükselteç modeli | R, 24 dB | R, 30 dB | R, 36 dB |
  |---|---|---|---|
  | Rapp s = 2 (çalışmanın modeli) | 1,85 | 2,68 | 3,24 |
  | Rapp s = 1 … 5, sert sınırlayıcı, 20°'ye kadar faz kayması | 1,85–2,01 | 2,62–3,20 | 3,02–3,99 |
  | Rapp s = 2, 40° / 60° faz kayması | 2,31 / 2,83 | 3,23 / 3,31 | 3,38 / 3,41 |

- **Dikkat.** Çalışmanın tasarım modeli ana durumda sembol düzeyinde 2,23 dB diyor. Tezgâhta ölçülen,
  darbe biçimlendirilmiş dalganın oranıdır; çalışmanın uzun sınama sinyalleri bunun için 1,84 dB,
  kuru prova 1,85 dB veriyor (sabit zarflı sinyalin zarfı semboller arasında çöküyor).
  Karşılaştırma 1,85 dB ile yapılır.
- **Öngörü.** Ölçülen yükseltecin kendi eğrisinden hesaplanır (Adım 5) ve ölçümle yan yana
  raporlanır. Yükseltecin faz kayması en çok 20° ise bu öngörünün 1,85–2,0 dB aralığında çıkması
  beklenir. Tipik radyonun tam benzetiminde (Bölüm F: 4096 sembollük 8 kayıt) ölçülen oran
  1,80 ± 0,02 dB (±: standart hata), öngörüden farkı +0,01 dB; hüküm "destekleniyor".
- **Risk: beklenen oran kabul çizgisine yaklaştı.** 1,85 dB ile E1a'nın 1,5 dB çizgisi arasında 0,35 dB
  var (sürüm 0.3'te 0,5 dB). Kayıt gürültüsü bu payı tek başına tüketmez: sekiz çiftin standart hatası
  yaklaşık 0,02 dB. Ama oranı düşüren sistematik bir etki tüketebilir. Kuru provada yükselteçten
  önce bir
  sembol gecikmeli 0,2 genlikli bir yankı oranı 1,49 ± 0,02 dB'ye indirdi ve hüküm "tekrar" oldu.
  1,5 dB çizgisi bu nedenle değiştirilmez (DEC-28, kural 2).
- **Kabul, 24 dB sınırında.** Sekiz bağımsız sinyal çiftinin ortalaması R̄ ve standart hatası SE ile:

  **E1a, belirgin bir üstünlük var mı?**

  | Sonuç | Koşul |
  |---|---|
  | destekleniyor | R̄ − 2·SE ≥ 1,5 dB |
  | çürütüldü | R̄ + 2·SE < 1,0 dB |
  | kısmi: üstünlük beklenenden küçük | R̄ ± 2·SE aralığının tamamı 1,0 ile 1,5 dB arasında |
  | tekrar | aralık bir eşiğin iki yanına düşüyor |

  Tekrar yalnızca bir kez yapılır. İki koşunun kayıtları birleştirilir ve hüküm yeniden verilir.
  Aralık yine bir eşiğin iki yanındaysa sonuç "belirsiz" olarak yazılır; üçüncü koşu yapılmaz.

  **E1b, model bu yükselteci doğru öngörüyor mu?** |R̄ ölçülen − R öngörülen| ≤ 0,3 dB. Öngörü,
  ölçülen yükseltecin kendi eğrisindendir.

- **Bölüm 1'deki birinci sorunun yanıtı** yalnızca E1a "destekleniyor" ve E1b tutuyorsa "evet"tir.
  E1a tutar, E1b tutmazsa: üstünlük var, ama modelin dediği kadar değil. E1a tutmaz, E1b tutarsa:
  model doğru öngörüyor, ama bu yükselteçte üstünlük küçük.
- **30 dB sınırındaki oran** betimleyicidir; hüküm verilmez. Radyonun kendi sızıntı oranı en az
  40 dB ise E1b'nin aynı farkı 30 dB için de raporlanır.
- **Kuralın davranışı** (tek çiftte 0,056 dB standart sapma, 8 çift, yalnızca kayıt gürültüsü;
  20 000 benzetim):

  | Gerçek oran | destekleniyor | kısmi | belirsiz | tekrar gereken |
  |---|---|---|---|---|
  | 1,25 dB | 0,00 | 1,00 | 0,00 | 0,00 |
  | 1,50 dB | 0,06 | 0,06 | 0,88 | 0,92 |
  | 1,60 dB | 1,00 | 0,00 | 0,00 | 0,00 |
  | 1,80 dB | 1,00 | 0,00 | 0,00 | 0,00 |
  | 2,00 dB | 1,00 | 0,00 | 0,00 | 0,00 |

### E2. Kırpma aynı gücü verir mi (öncelik 1)

- **Soru.** Gauss sinyali sert kırpılıp süzülürse sabit zarflı sinyalle aynı izinli güce ulaşır
  mı, bant içi kalitesi ne olur?
- **Ölçülen.** Kırpma seviyesi −6, −3, 0, +3 dB (sinyalin etkin genliğine göre) için izinli çıkış
  gücü ve eşleşmiş süzgeçten sonraki bant içi sinyal/bozulma oranı (SDR).
- **Beklenen (Rapp s = 2, 24 dB).**

  | Sinyal | İzinli güç [dB, doyuma göre] | Bant içi SDR [dB] |
  |---|---|---|
  | Gauss | −3,14 | 15,6 |
  | Kırpma −6 dB | −1,05 | 7,6 |
  | Kırpma −3 dB | −1,30 | 8,4 |
  | Kırpma 0 dB | −1,73 | 10,0 |
  | Kırpma +3 dB | −2,37 | 12,5 |
  | Sabit zarf | −1,29 | 23,3 |

  Yani sert kırpma (−6 dB) sabit zarflı sinyalden 0,2 dB fazla güç çıkarıyor, ama bant içi kalitesi
  yaklaşık 16 dB daha kötü. Fark yükselteç biçimine göre değişiyor: faz kayması en çok 20° olan
  biçimlerde +0,1 dB (sert sınırlayıcı) ile +0,4 dB (s = 1) arasında, 60°'de +0,6 dB.

  Çalışmanın dizisinde bu güç üstünlüğü kullanılamıyor. Kırpabilen tasarımın (D2c) araması ana
  durumda 1,71 dB hedefe kadar kırpma seçmiyor; 3,21 dB hedeften başlayarak etkin genliğin 6 ile
  3 dB üstü arasında kırpıyor. Sabit zarflı tasarım (D4) ile fark, D4 − D2c, darbe
  biçimlendirmeden sonra ortak hız aralığının başında, ortasında ve sonunda +1,52, +1,14 ve
  +0,52 dB. İlk iki değer D4'ü kırpılmamış bir sinyalle karşılaştırır; yalnızca sondaki +0,52 dB
  kırpılmış bir sinyalle (+3 dB) karşılaştırır. Yayın kuralı olan saklı kayıtlarda D2c, etkin
  genliğin 2 dB üstünden daha sert hiçbir kırpma seviyesi seçmedi. Bu, EVM kuralıyla uyumlu:
  %17,5'lik EVM yaklaşık 15,1 dB'lik bir SDR demektir, −6 dB kırpılmış prova sinyali ise 7,6 dB
  veriyor. E2 bu yüzden yükseltecin izin verdiği gücü sınar; −6 dB kırpmanın çalışmanın kurallarıyla
  kullanılabilir olduğunu göstermez.
- **Kabul.** −6 dB kırpmada, 24 dB sınırında, sekiz eşli kayıtla:
  - **(a)** P_kırpma − P_sabit farkının ortalaması, ölçülen eğriden yapılan öngörünün ±0,2 dB
    içinde. "Kırpma en az sabit zarf kadar güç verir" cümlesi yalnızca ortalama − 2·SE ≥ 0 ise
    yazılır.
  - **(b)** Kırpılmış sinyalin SDR'si sabit zarflı sinyalinkinden en az 10 dB düşük (sekiz eşli
    farkın ortalaması; `clipping_chain_check`). **Bu, zincirin kontrolüdür, yükseltecin değil.**
    Farkı yazılımdaki kırpma belirler; benzetilen bütün belleksiz yükselteçlerde 14,5–16,3 dB çıkıyor.
    Yükselteçten önce bir sembol gecikmeli 0,2 genlikli bir yankı farkı 9,2 dB'ye indiriyor
    (kuru prova, Bölüm F): yankı sabit zarfın SDR'sini düşürür. Tutmazsa bu farktan yükselteç
    hakkında bir şey
    söylenmez; önce zincirdeki yankı ve hatalar aranır, güçlü bellek de neden olabilir.
  - **Eşiğe yakınlık.** (a)'daki "ortalama − 2·SE ≥ 0" koşulu için beklenen fark s = 2'de +0,25 dB, sert
    sınırlayıcıda yalnızca +0,07 dB. Çok sert bir yükselteçte bu cümle yazılamayabilir.

### E3. Belleksiz model yeterli mi (öncelik 1)

- **Soru.** Aynı yükselteçte ölçülen statik eğri (genlik ve faz), sızıntı süpürmelerini ve bant
  içi bozulmayı öngörebiliyor mu? Hangi bant genişliğine kadar?
- **Ölçülen.** Her aile ve her sınır için: eğriden öngörülen izinli güç eksi süpürmeyle ölçülen.
  Dört sembol hızında tekrarlanır (Bölüm 6, Adım 5). *Daraltılmış kapsamda iki hız: ana hız ve tek ek hız
  (Bölüm 0.1).*
- **Beklenen (kuru prova, Bölüm D).** Belleksiz bir yükselteçte ölçülen eğriyle yapılan öngörünün farkı
  ±0,03 dB içinde; Rapp eğrisine uymayan yükselteçlerde (kazanç genişlemesi, küçük sürüşte dönen
  faz) de öyle. Yükselteçten önce bir sembol gecikmeli 0,2
  genlikli bir yankı varsa (güçlü bellek) fark −0,37 … −0,77 dB'ye çıkıyor. Yükselteçten sonraki
  aynı yankı farkı +0,01 … +0,19 dB'de bırakıyor.
  Yankı bant içi SDR'yi ise bozar (aşağıda).
- **Eşiğe yakınlık.** Yükselteçten sonraki bu yankının 0,19 dB'si, aşağıdaki 0,2 dB eşiğinin hemen
  altındadır. Kablolardaki güçlü bir yankı bu yüzden yükselteç belleksiz olduğu hâlde E3'ü çizgiye
  taşıyabilir.
- **Kabul.** Her aile ve her sınır için öngörü − ölçüm farkının sekiz kayıt üzerindeki ortalaması
  alınır. İstatistik, bu ortalamaların mutlak değerce **en büyüğüdür** (bütün aileler ve sınanan
  bütün sınırlar). Tek bir kayda bakılmaz. Bu değer ≤ 0,2 dB ise o bant genişliğinde belleksiz model
  yeterli sayılır. Bir satır bile ölçülememişse hüküm verilmez. Aşılırsa bu bir bulgudur: çalışmanın
  modelinin o yükselteç için eksik olduğunu gösterir.
- **Öngörü modeli** ölçülen eğrinin kendisidir (`table_chain`). Rapp uyumu yalnızca betimleme
  içindir.
- **Bant içi bozulma betimleyicidir.** Öngörülen ve ölçülen SDR yan yana raporlanır, hüküm
  verilmez: eşik henüz bir kuru provadan türetilmedi. Kuru provada belleksiz yükselteçte fark
  24 dB sınırında en çok 0,1 dB, 30 dB sınırında sabit zarfta 0,5 dB'ye kadar çıkıyor. Ayrıca
  kablolardaki ve radyodaki doğrusal yankı da ölçülen SDR'yi düşürür: yükselteçten bir sembol
  sonra gelen 0,1 genlikli bir yankı sabit zarfın SDR'sini 23 dB'den 19 dB'ye indirir (ayrıca
  hesaplandı). Bu bir
  yükselteç bozulması değildir. Karşılaştırma için radyonun yükselteçsiz SDR'si Adım 1'de ölçülür.

### E4. Tek yükselteçle dizi öykünmesi (öncelik 2; daraltılmış kapsamda yok)

- **Soru.** D2, D2c, D3 ve D4 tasarımlarının eleman sinyalleri tek yükselteçten sırayla
  geçirilip yazılımda birleştirilirse, aydınlatma ve SINDR sıralaması simülasyondaki gibi mi?
- **Varsayım.** Bütün elemanların yükselteci aynı ve elemanlar arasında kuplaj yok.
- **Çalışma noktası.** Senaryo `s8_nadir_p2_k4` (8 × 8 dizi, 4 kullanıcı), hedef SINDR 3 dB,
  sızıntı sınırı 24 dB. Ölçüme başlanmadan önce sabitlenmiştir. Senaryo DEC-32 ve DEC-35 ile
  değişti: 2 GHz'te 20 MHz kanal; saklı tasarımlar yayın maskesini ve EVM ≤ %17,5 kuralını da
  gözetiyor.
- **Beklenen (kuru prova, Bölüm E).** Tipik radyo varsayımlarıyla öykünme, doğrudan hesaptan
  SINDR'de en çok 0,05 dB, aydınlatmada en çok 0,05 dB sapıyor. **Bu sayılar vekil sinyal
  ailelerinden gelir** (doğrusal, kırpılmış, sabit zarflı); çalışmanın ayarlanmış D2, D2c, D3 ve D4
  tasarımları kuru provada denenmedi.
- **Kabul.** Ölçülen çıkışlarla hesaplanan değerler, ölçülen eğriyle yapılan simülasyondan
  SINDR'de en çok 0,3 dB, aydınlatmada en çok 0,2 dB sapar.
- **Sıralama testi** yalnızca aydınlatma için ve yalnızca simülasyonda birbirinden **0,4 dB'den
  fazla** ayrılan tasarım çiftleri için yapılır. Bu çiftlerin ölçülen sırası simülasyondakiyle aynı
  olmalıdır. SINDR sıralaması sınanmaz: tasarımlar aynı hedef SINDR'de karşılaştırılıyor, kalan
  farklar anlamlı değildir.
- **Hangi çiftler.** Bu çalışma noktasında D2 ile D3 arasındaki fark 0,005 dB'dir
  (`results/c3/data/limits.json`, 24 dB sınırı, 3 dB hedef; darbe biçimlendirmeden sonra bant içi
  aydınlatma); bu çift sınanmaz. Aynı kayıtlarda D4, D2 ve D3'ün 0,99 dB, D2c'nin 1,18 dB üstünde; bu üç
  çift 0,4 dB koşulunu bugün sağlıyor. D2c, D2'nin 0,19 dB altında; D2–D2c ve D2c–D3 çiftleri
  sınanmaz. **Bu noktada saklı D2c tasarımı kırpılmamıştır** (`clip_db` boş). D2'nin altında kalması
  kırpmanın bedeli değildir: D2c'nin D2'ninkinden zayıf olan araması (DEC-44) daha büyük bir tasarım
  payı (0,875 dB; D2'de 0,366 dB) ve 0,2 dB daha düşük bir sürüş seçmiştir. E4 bu hâliyle kırpılmış
  bir tasarımı sınamaz. Çift listesi ölçümden önce güncel çalışma sonuçlarından yeniden çıkarılır ve
  ölçüm günlüğüne yazılır.

### E5. DC akımı ve sinyal ailesi (öncelik 3, yalnızca AB sınıfı yükselteçle; daraltılmış kapsamda yok)

- **Soru.** Eşit çıkış gücünde yükseltecin çektiği DC akım sinyal ailesine nasıl bağlı?
  Simülasyondaki iki "eşit DC güç" tanımından hangisi eldeki yükselteci anlatıyor?
- **Ölçülen.** Sürekli dalga, Gauss, kırpılmış ve sabit zarflı sinyalde, birkaç çıkış gücünde
  besleme akımı.
- **Kabul.** Tanımlayıcı: iki yasadan hangisi ölçümü %10 içinde veriyorsa o raporlanır. A sınıfı
  küçük bir kazanç bloğunda akım sinyalle değişmez; bu soru o yükselteçle yanıtlanamaz.

### E6. Yankı tespiti (kısa bölüm, yeni ölçüm yok; öncelik 1'in ardından)

- **Soru.** Üç sinyal ailesi aynı yükselteçte aynı ölçülmüş sızıntı oranına (24 dB) sürülüyor. Bir yankı alıcısının
  tespit oranı, yükseltecin eğrisinden önceden hesaplanabiliyor mu? Sonuç, alıcının elindeki referansa nasıl bağlı?
- **Kaydedilen.** Ek donanım ve yükselteçle ek ölçüm yok; yalnızca Adım 1'e, radyo tek başınayken, küçük bir tablo
  eklenir (aşağıda, ön koşul). E1 ve E2'nin süpürme kayıtları kullanılır (Adım 4, 20 MS/s): Gauss, sabit
  zarf ve −6 dB kırpılmış sinyal, her birinden 8 kayıt. Her kaydın 1–2. çerçeveleri alıcının "kayıt" referansını, 3–5.
  çerçeveleri yankıyı ve doğrudan yolu oluşturur. Aynı çerçeveler iki işe birden verilmez; verilseydi kaydın kendi
  gürültüsü referansla ilintili olur ve sonucu iyi gösterirdi.

**Terimler.** *Doğrudan yol*: vericinin sinyalinin hedefe uğramadan alıcıya gelen, yankıdan çok daha güçlü kopyası.
*Referans*: alıcının, gönderilen dalga olarak bildiği sinyal; alıcı bununla önce doğrudan yolu çıkarır, sonra yankıyı
arar. *Tespit oranı* Γ: bu aramanın çıkışındaki yankı gücünün gürültü ve artık gücüne oranı.

**Yankı nasıl eklenir?** Yükselteç çıkışının kaydından pilotla gecikme ve kazanç giderilir (`unframe`), dolu bant dışı
süzülür; bu sinyale q(t) diyelim. Alıcının gördüğü sinyal yazılımda kurulur:

    r(t) = √A_d · q(t) + √A_e · q(t − τ) + n(t)

| Büyüklük | Değer | Neden |
|---|---|---|
| Gecikme τ | rastgele tam sayıda örnek; doğrudan yoldan en az 16 sembol uzak | Tespit formülü yaklaşık 5 sembolden uzakta geçerli (`DETECTION_MODEL.md`, Bölüm 5) |
| Doppler kayması | 0 | Yazılımda eklenip aynı çarpımla geri alınırdı; hiçbir şey sınamazdı |
| Gürültü n(t) | beyaz; bütün aileler ve referanslar için aynı düzey | Aileler yalnızca yükseltecin verdiği güçle ayrılsın |
| Yankı düzeyi A_e | Gauss ailesinin **öngörülen** izinli gücünde ve eksiksiz referansla Γ = 13 dB; aynı A_e öteki ailelere de uygulanır | Sabit bir hedefi hücre başına 10⁻⁶ yanlış alarm olasılığıyla ve 0,9 olasılıkla bulmak için 13,2 dB gerekir (`DETECTION_MODEL.md`, Bölüm 5) |
| Denenen aralık | Γ = 7, 10, 13, 16, 19 dB; 4096 sembollük kayıtta sembol başına −29 … −17 dB | Hüküm 13 dB'de verilir; ötekiler yalnızca Γ'nın yankıyla bire bir arttığını denetler |
| Doğrudan yol A_d | üç koşul: **yok**, sembol başına **12 dB**, sembol başına **22 dB** (Gauss ailesinin öngörülen gücünde) | S bandı ana durumunda doymuş ve eşevreli bir hüzme, uyduya doğru 0 dBi kazançlı antende sembol başına 15,4 dB verir (`results/c3/detection/DETECTION.md`). Gauss sinyalinin 3,1 dB düşük gücüyle 12 dB; 10 dBi kazançta 22 dB. Ku bandında bu yol 34 dB zayıftır; "yok" koşulu onu temsil eder |

**Alıcının referansları.** Alıcı, referansı tek bir karmaşık kazançla doğrudan yola uydurup çıkarır, sonra aynı
referansla yankının gecikmesinde ilinti hesaplar.

| Referans | Ne | Alıcının bilmesi gereken |
|---|---|---|
| **İ**, ideal dalga | yükseltece verilen sayısal dalga; kırpılmış sinyalde kırpılmış hâli | vericinin sayısal sinyali |
| **İ-v**, yalnızca veri | aynı sembollerden kırpılmadan üretilen dalga; yalnızca kırpılmış ailede İ'den farklı | yalnızca veri |
| **M**, uydurulmuş yükselteç modeli | İ, Adım 3'te uydurulan Rapp eğrisinden (faz dahil) geçirilir; uyum reddedildiyse eğri tablosundan | İ ve yükselteç eğrisi |
| **K**, kayıt | aynı kaydın 1–2. çerçeveleri | verici çıkışının temiz bir kaydı |

**Raporlanan büyüklük.** Her aile, referans ve doğrudan yol koşulu için, eşit ölçülmüş sızıntıda (24 dB):

    Γ = a · P · η / (1 + b · P · (1 − η) · ξ)

P: kaydın dolu bant içindeki gücü. η: bu gücün, referansın açıkladığı payı. 1 − η: **açıklanamayan pay**. ξ: bu payın
referansla spektral örtüşmesi. a = 4096 · A_e / N ve b = A_d / N; N, bir sembol hızına düşen gürültü gücüdür. Yankı
4096 sembol boyunca toplanır; bu yüzden 13 dB'lik yankı sembol başına 13 − 36,1 = −23,1 dB'dir. Doğrudan yolun
düzeyleri (12 ve 22 dB) sembol başınadır; b'ye bu toplama kazancı girmez. İzinli seviye iki süpürme adımının
arasına düşer; Γ (dB), o kaydın izinli seviyesine iki komşu seviyeden doğrusal ara değerle taşınır (SDR'de olduğu gibi).
Sekiz kaydın ortalaması ve standart hatası verilir. Yanında 1 − η (dB) ve artığın gürültüye eşit olduğu doğrudan yol
düzeyi yazılır.

**Hangisi ölçüm, hangisi hesap?** Ölçülen yalnızca P, η ve ξ'dir. Yankı, gürültü ve doğrudan yol yazılımdandır. Bu
nedenle sayısal yankıyla yapılan deneme (kayıt başına 400 gürültü çekimi) yükselteci değil yazılımı sınar: Γ ≥ 7 dB olan
hücrelerde formülden sekiz kayıt ortalamasında en çok 0,2 dB ayrılmalıdır. 0,2 dB, 7 dB'deki beklenen saçılmanın
(0,05 dB) dört katıdır. Tutmazsa E6 için hüküm verilmez. Kuru provada (kayıt başına 400 çekim, beş yankı düzeyi)
bu koşulu sağlayan 130 hücredeki en büyük fark 0,10 dB çıktı.

*Çekim sayısıyla azalmayan bir pay.* 0,05 dB yalnızca gürültünün saçılmasıdır. Radyonun taşıyıcı sızıntısı (alıcıdaki
sabit ofset), doğrudan yolun artığında sıfır frekansta bir çizgi bırakır; bu çizgi yankı çıkışına her gecikmede aynı
değeri ekler. Etki 22 dB'lik yolda, 7 dB'lik yankıda ve M referansıyla en büyüktür; üç ailede de benzerdir. Aile başına
64 yeni benzetilmiş kayıtta (ayrıca hesaplandı) çizgi tek bir kaydı −0,80 ile +0,61 dB arasında kaydırıyor. Standart sapması
0,22–0,28 dB; işareti kayıttan kayda değişiyor. Sekiz kaydın ortalamasında geriye 0,08–0,10 dB'lik bir saçılma kalır.

**Bu yüzden denetim, yazılımda hata olmadan da kalabilir.** Aynı kayıtlarda denetimin tamamı yapıldı (400 çekim, bütün
hücreler) ve sekizer kayıtlık kümeler rastgele çekildi (ayrıca hesaplandı; doğru yazılım):

| Ofset, doyum çıkışına göre | Denetimin kalma olasılığı | En büyük farkın ortancası |
|---|---|---|
| −45 dB (tipik radyo varsayımı) | yaklaşık 0,09 | 0,12 dB |
| −40 dB | yaklaşık 0,5 | 0,19 dB |
| −45 dB, sıfır frekans çizgisi denetimin dışında | 0,00 | 0,09 dB |

Olasılıklar kabadır: kayıt sayısı azdır ve başka bir yaklaşık hesap −45 dB için 0,16, −40 dB için 0,58 verdi. Kuru
provanın 0,10 dB'si bu dağılımdan tek bir çekiliştir. Denetim kalırsa E6'nın hiçbir hükmü verilmez. Eşik değiştirilmedi;
ne yapılacağı ilk kayıttan önce kararlaştırılmalıdır (Bölüm 13, madde 6).

**Öngörü kuralı (ölçümden önce yazılır).**

1. Adım 3'ün eğrisi `table_chain` ile modele çevrilir. Rapp uyumu M referansı için dondurulur.
2. Adım 4'te çalınacak sinyallerin aynıları (aynı tohumlar) üretilir. Her biri için `predict` 24 dB'deki sürüşü verir.
   E1a'nın isteyebileceği tek tekrarın sinyalleri de (aile başına 8 sinyal daha) şimdiden üretilir ve dosyaya girer.
3. O sürüşte eğrinin çıkışı ile İ, İ-v ve M referanslarından P, η ve ξ hesaplanır. K referansı için η = 1 alınır.
4. A_e ve A_d, Gauss ailesinin ilk sekiz sinyalinin öngörülen gücünden bir kez hesaplanır ve sabitlenir. Ölçülen
   değerlerle ya da tekrar gerekirse yeniden ayarlanmaz.
5. Bütün Γ öngörüleri, tohumlar, eğri, A_e, A_d, radyonun tek başına payı (aşağıda, ön koşul) ve kodun sürümü tek bir
   dosyaya yazılır. Dosya **Adım 4'ün ilk kaydından önce** depoya işlenir; tarihi oradan okunur. Sonradan değiştirilmez.
   Dosyayı `scripts/c3_echo.py predict` yazar ve var olan bir dosyanın üstüne yazmaz.

**Beklenen (kuru prova, `results/c3/echo/ECHO_DRYRUN.md`, Bölüm 1: Rapp s = 2, tipik radyo, tek tohum kümesi, 8 kayıt;
donanım yok).** Eğriden öngörülen Γ [dB]:

| Aile | Referans | Yol yok | 12 dB | 22 dB | Açıklanamayan pay [dB] |
|---|---|---|---|---|---|
| Gauss | İ | 12,9 | 11,4 | 5,9 | −15,3 |
| Gauss | M | 13,0 | 13,0 | 13,0 | ölçülen: −39,1 |
| Sabit zarf | İ | 14,8 | 14,3 | 11,3 | −21,6 |
| Sabit zarf | M | 14,9 | 14,9 | 14,9 | ölçülen: −40,0 |
| Kırpma −6 dB | İ | 15,1 | 14,6 | 11,7 | −22,4 |
| Kırpma −6 dB | İ-v | 14,3 | 7,7 | −1,4 | −7,8 |
| Kırpma −6 dB | M | 15,1 | 15,1 | 15,1 | ölçülen: −40,0 |

“Ölçülen” burada benzetilmiş kayıttan okunan demektir. M satırlarında öngörülen pay −75 dB'nin altındadır; ölçülende
benzetilen radyonun kendi kusurları görünür. K referansı M'den en çok
0,04 dB ayrılıyor.

Okunuşu:

- **Doğrudan yol yokken E6, E1'in neredeyse aynısıdır.** Sabit zarfın Gauss'a üstünlüğü 1,96 dB'dir; 1,86 dB'si
  doğrudan çıkış gücünden gelir. `OZGUNLUK.md`, Bölüm 4'te bu ölçümü tarif eden yöne S2 denir (özgünlük
  değerlendirmesinin deneysel çekirdeği; Rapp eğrisinin s = 2 değeriyle ilgisi yok). Orada yazılı durdurma ölçütlerinden
  biri şudur: "kuru prova, aileler arasındaki bütün farkların doğrudan çıkış gücünden geldiğini gösterirse". Doğrudan
  yol yokken bu ölçüte çok yaklaşılıyor. E6 yalnız bu koşulla yapılırsa yeni bir şey söylemez.
- **Doğrudan yol varken referans belirleyicidir.** 22 dB'de sabit zarfın üstünlüğü İ ile 5,4 dB, M ile 1,9 dB'dir.
  Gauss sinyalinde yükselteç modelini bilmek 7 dB kazandırır.
- **Kırpılmış sinyalin sırası referansa bağlıdır.** İ ile sabit zarfın 0,2–0,4 dB önünde, yalnızca veriyle 0,5 dB
  (yol yok) ile 12,7 dB (22 dB) gerisindedir. Bu kaybı yazılımdaki kırpma belirler, yükselteç değil.

**Kabul, 24 dB sınırında.** Her fark önce sekiz kayıtta ortalanır; istatistik, ortalamaların mutlak değerce en
büyüğüdür. Süpürme E1a gereği yinelenirse E6 da birleşik kayıtlarla bir kez yeniden hesaplanır; E6 için ayrı ölçüm
yapılmaz. Yinelenen süpürmede öngörü dosyasındaki ikinci sekiz sinyal (kayıt 8–15) çalınır. Değerlendirme betiği ya ilk
sekiz kaydı ya da on altısını birlikte kabul eder; arasını kabul etmez. İkinci sonuç ayrı bir klasöre yazılır; ikisi de
saklanır, geçerli olan birleşik sonuçtur.

| Hüküm | Koşul | Eşiğin dayanağı |
|---|---|---|
| **E6a**, doğrudan yol yok; bütün aileler ve referanslar | Γ'da \|öngörü − ölçüm\| ≤ **0,3 dB** ve yalnızca η'dan gelen kısım ≤ **0,1 dB** | 0,2 dB güç öngörüsünün payı (E3 eşiği) + 0,1 dB η'nın payı. η'da 0,1 dB, açıklanamayan paya %2,3 eklenmesi, yani 0,15 genlikli bir zincir yankısı demektir. Toplam, E1b'nin eşiğine eşittir |
| **E6b**, 12 ve 22 dB; İ ve İ-v referansları | Γ'da \|öngörü − ölçüm\| ≤ **0,5 dB** | Ön koşulun izin verdiği radyo artığı en çok 0,41 dB (10 dB alttaki bir artık) + bant içi SDR öngörüsünün 24 dB'de kuru provadaki farkı 0,1 dB (E3) |
| **E6c**, 22 dB; M referansı | Γ'da \|öngörü − ölçüm\| ≤ **0,5 dB** | Modelin yaklaşık −33 dB'den fazlasını açıklanmamış bırakmaması demektir (sabit zarf). Kuru provada radyonun kusurları tek başına 0,13 dB'ye kadar getiriyor |
| **Zincir denetimi**, 22 dB; K referansı | doğrudan yol yokkenki değere göre kayıp ≤ **0,2 dB** | Aynı kaydın iki parçası birbirini tutmalı. Kuru provada 0,07–0,08 dB |

- **E6b'nin ön koşulu.** Radyo tek başınayken (Adım 1, sabit zarf) açıklanamayan pay, yükselteçli sabit zarf için
  öngörülenden en az 10 dB düşük olmalı (DEC-28, kural 4 ile aynı mantık). Rapp s = 2 için bu yaklaşık −32 dB eder.
  Benzetilen tipik radyo −39,7, sızıntı oranı 34 dB olan radyo −33,3 dB veriyor (doyuma göre +1,5 dB sürüşte; sabit zarfın
  s = 2 için öngörülen seviyesi budur). Tutmazsa E6b için hüküm verilmez.
- **Radyonun payı hangi seviyede okunur?** Pay seviyeye bağlıdır. 34 dB'lik radyoda doyuma göre −2,5 / −0,5 / +1,5 /
  +3,5 dB sürüşte −37,2 / −35,7 / −33,3 / −30,7 dB çıkıyor; tipik radyoda −38,6 ile −39,9 dB arasında kalıyor. Ön koşul
  seviye seçerek tutturulmasın diye kural şimdiden yazılır:
  - Adım 1'in sonunda sabit zarflı bir süpürme sinyaliyle küçük bir tablo ölçülür (42 kayıt). Verici
    kazancı üst sınırdan (Bölüm 5, kural 9) aşağı 2 dB adımla 6 değer alır; sayısal seviye tam ölçeğin 17 ile 11 dB
    altı arasında 1 dB adımla gider. Doyum tam ölçeğin 16 dB altına ayarlanır (Bölüm 4.4). Rapp s = 1–10 için sabit zarfın 24 dB'deki öngörülen sürüşü doyumun 0,9–2,1 dB üstündedir; tablo bunu kapsar.
    Yükselteç olmayınca çıkış doymaz: benzetimde alıcı, yükselteçli kayıtların ayarıyla en üst üç seviyede
    (−13 … −11 dB) her zaman, −14 dB'de ise 20 kaydın 4'ünde taştı (ayrıca hesaplandı).
    Bu tablo için **alıcı kazancı** yaklaşık 5 dB düşürülür. Onun yerine zayıflatma 5 dB artırılırsa
    alıcının sabit ofseti sinyale göre büyür ve benzetilen tipik radyonun payı −39,7'den yaklaşık −38,0 dB'ye çıkar
    (ayrıca hesaplandı).
  - Ön koşulda ve E6c'de tek bir değer kullanılır: Adım 2'de sabitlenen verici kazancında ve sabit zarfın 24 dB için
    öngörülen sayısal seviyesinde, tablodan dB olarak doğrusal ara değerle okunan pay. Ara değer önce seviyede, sonra
    kazançta alınır; Adım 2 kazancı ince ayarladığı için değer çoğu zaman iki tablo kazancının arasına düşer. Adım 3'ten
    sonra okunur ve öngörü dosyasına yazılır.
  - Bu nokta tablonun dışında kalırsa kayıt o ayarla, yükselteçsiz bağlantıda bir kez yinelenir (Bölüm 5, kural 3, 6
    ve 8 geçerlidir). Yinelenen kaydın kazancı ve seviyesi bu noktaya 0,1 dB içinde olmalıdır. Öngörü betiği böyle bir
    eksikte gereken kazancı ve seviyeyi yazar, dosya yazmadan durur. Yinelenmezse ön koşul tutmamış sayılır; dosya o
    zaman `--accept-missing-radio` ile yazılır.
- **E6c kalırsa** bu bir bulgu olabilir: belleksiz model o yükselteci alıcıya yeterince anlatmıyor. Neden radyo da
  olabilir. Yükselteç hakkında yazmak için iki koşul gerekir: zincir denetimi geçmeli ve radyonun tek başına payı,
  M'nin ölçülen payından (en büyük farkın çıktığı ailede) en az 10 dB düşük olmalı. Yoksa sonuç "belirsiz"dir. E6c geçerse ek koşul aranmaz; radyonun
  kusurlarının payı küçültmesi beklenmez.
- **Bunun sonucu: yükselteç hakkında bir şey yazabilmek için 0,5 dB'den büyük bir kayıp gerekir.** 22 dB'de, sabit
  zarfta:

  | Radyo | Tek başına payı | Yükselteç hakkında yazmak için M'nin payı en az | Karşılığı olan kayıp |
  |---|---|---|---|
  | tipik | −39,7 dB | −29,7 dB | yaklaşık 1,0 dB |
  | sızıntısı 34 dB | −33,3 dB | −23,3 dB | yaklaşık 3,2 dB |

  0,5 dB ile bu kayıp arasındaki her sonuç "belirsiz"dir. Ayrıca E6b'nin ön koşulunu ucu ucuna sağlayan bir radyo
  (−31,6 dB) tek başına yaklaşık 0,65 dB kaybettirebilir; o zaman E6c belleksiz bir yükselteçte bile kalır ve sonuç yine "belirsiz"
  olur. Bu, payın gürültüden ya da yankıdan geldiği durumdur. Pay radyonun belleksiz sıkışmasından geliyorsa Adım 3'ün
  eğrisi onu da içerir: 34 dB'lik radyoyla yapılan kuru provada M'nin ölçülen payı −40 dB, kayıp yalnızca 0,1 dB
  çıktı. Eşikler değiştirilmedi; E6c'ye ayrı bir ön koşul eklemek ilk ölçümden önce verilecek bir karardır
  (Bölüm 13, madde 5).
- **E3 ana hızda kalırsa** E6a'nın kalması ayrı bir bulgu sayılmaz; aynı güç hatasıdır. Bu yüzden η'nın kısmı ayrıca
  yazılır. İki hata ters işaretli olup birbirini kısmen örtebilir (aşağıdaki tabloda ikinci ve üçüncü satır).
- **"Bu aile daha iyi tespit edilir" cümlesi** yalnızca farkın ortalaması, 2 standart hata çıkarıldıktan sonra da en az
  0,5 dB ise ve ilgili hüküm tutuyorsa yazılır. İlgili hüküm: doğrudan yol yokken E6a; doğrudan yol varken İ ve İ-v için
  E6b, M için E6c, K için E6a ile zincir denetimi. 0,5 dB, benzetim bölümünde iki tasarımı ayırt etmek için kullanılan
  sınırdır (DEC-39). Beklenen değerlerle kırpılmış sinyal ile sabit zarf, doğrudan yol yokken ayırt **edilemez**.
- **Eşikler tutmayan bir ölçüm için değiştirilmez** (DEC-28, kural 2).

**Kural hatayı yakalıyor mu? (kuru prova, `ECHO_DRYRUN.md`, Bölüm 3; tek tohum kümesi, 8 kayıt)** En büyük farklar [dB] ve planın kuralıyla
verilen hüküm:

| Benzetilen zincir | E6a: Γ / η | E6b | E6c | Eşiği aşan fark | Planın verdiği hüküm |
|---|---|---|---|---|---|
| Rapp s = 2; s = 1,2 ve 10° faz; s = 2 ve 40° faz; sızıntısı 34 dB olan radyo; 30 dB altta sızma (0°) | ≤ 0,02 / ≤ 0,01 | ≤ 0,06 | ≤ 0,13 | yok | hepsi geçti |
| Yükselteçten **önce** bir sembol gecikmeli 0,2 yankı; yankı radyoda ya da kablolarda | 0,68 / 0,19 | 5,3 | 7,0 | hepsi | E6a kaldı; E6b hüküm yok; E6c belirsiz |
| Aynı sayılar; etki yükseltecin kendi belleği | 0,68 / 0,19 | 5,3 | 7,0 | hepsi | hepsi kaldı (tipik radyoda E6c yükseltece yazılabilir) |
| Yükselteçten sonra aynı 0,2 yankı, radyoda ya da kablolarda | 0,29 / 0,14 | 6,1 | 8,4 | hepsi (E6a'da yalnızca η) | E6a kaldı; E6b hüküm yok; E6c belirsiz |
| Yükselteçten sonra 0,1 yankı, radyoda ya da kablolarda | 0,14 / 0,04 | 2,8 | 4,1 | E6b, E6c | E6a geçti; E6b hüküm yok; E6c belirsiz |

Neden böyle: yükselteçsiz zincirde radyonun payı 0,2 yankıyla −15,6 dB, 0,1 yankıyla −21,3 dB çıkıyor (denenen bütün
seviyelerde 0,2 dB içinde aynı). İkisi de −32 dB'lik ön koşulu tutmuyor. Bu yüzden böyle bir yankı E6b ve E6c'den
ancak Adım 1'de **görünmüyorsa** gerçek bir "kaldı" çıkarır. E6a'nın böyle bir ön koşulu yoktur; zincir yankısında da
kalır ve tek başına yükselteç bulgusu değildir. İkinci ve üçüncü satır aynı benzetimdir; ikisini yalnızca Adım 1'in kaydı
ayırır. E6b ve E6c'nin zincirdeki doğrusal yankıya çok duyarlı olduğu son satırdan görülür.

**Kör nokta.** Yankı, Adım 1'de takılı olmayan bir parçadaysa (ör. yalnızca yükselteçle kullanılan bir zayıflatıcı ya da
kablo) Adım 1 onu görmez ve kural onu yükseltecin etkisi sayar. Bu yüzden Adım 1, olabildiğince Adım 4'te kullanılacak
zayıflatıcı ve kablolarla yapılır; ayrılan parçalar günlüğe yazılır.

Bir sembol 20 MS/s'de 0,4 µs'dir; kısa kablolardaki yansıma bundan çok daha kısadır. E6 yalnızca ana hız için planlandı.

**Şaşırtıcı sayılacak sonuçlar.**

- 22 dB'lik doğrudan yolda M referansı İ'den iyi değil: uydurulan eğri alıcıya yardım etmiyor. Nedeni önceden
  bilinmiyor; kuru provada 0,2'lik yankı bile tek başına bunu yapmadı (M her ailede en az 0,6 dB önde kaldı).
  Doğrudan yol yokken beklenen fark zaten 0,03–0,13 dB'dir; orada eşitlik şaşırtıcı değildir.
- E3 tutuyor, E6a'nın η kısmı ya da E6b tutmuyor: komşu kanal doğru, bant içi yanlış öngörülüyor.
- Sabit zarf, Gauss'tan 0,5 dB'den az önde ya da geride (herhangi bir referansla).
- K referansı 22 dB'de 0,2 dB'den çok kaybediyor: zincir çerçeveden çerçeveye yinelenmiyor. Bu bir zincir hatasıdır,
  yükselteç bulgusu değildir.

**E6'nın göstermeyeceği şeyler.**

- Gerçek yankı, gerçek doğrudan yol, yayılma, hedef hareketi ya da sabit yansımalar (parazit yankı). Doğrudan yol
  yalnızca yazılımda eklenir ve yankıyla aynı dalgadır.
- Dizi ve hüzme. Tek yükselteç, tek sinyal vardır; çalışmanın D2, D3 ve D4 tasarımları burada **sınanmaz**. Özellikle
  sabit zarflı prova sinyalini verisi neredeyse tam açıklar (pay −21,6 dB). D4'ün algılama yönündeki dalgasını kullanıcı
  verisi Gauss sembollerle 0,82–0,89, QPSK (dört noktalı faz modülasyonu) sembolleriyle 0,98–0,99 oranında açıklar
  (DEC-48, DEC-53). QPSK'de açıklanamayan pay −16 ile −21 dB arasıdır, yani prova sinyalininkine yakındır; bu ayrım orada büyük
  ölçüde kalkar. E6'daki üstünlük yine de D4'e taşınamaz. İki alfabede de geçerli nedenler şunlardır: tek yükselteç
  var, hüzme yok, sinyal kullanıcı sembollerine göre tasarlanmadı.
- −6 dB kırpılmış sinyalin kullanılabilir bir tasarım olduğu. İdeal referansla en iyi tespit edilen aile odur, ama bant
  içi SDR'si 7,6 dB'dir; çalışmanın EVM kuralı yaklaşık 15,1 dB ister (E2).
- Zayıf referans anteni. K referansı neredeyse gürültüsüzdür; gerçekte uzaktaki bir anten çok daha gürültülü kayıt
  verir.
- Uzun gözlem süresi ve 20 MHz'lik kanal. Kayıt 4096 sembol, yani 1,6 ms; kanal 3,3 MHz'tir.
- Mutlak menzil ya da algılanabilir hedef boyu. Yankı düzeyi seçilmiştir, ölçülmemiştir.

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
doğrusal ara değerle bulunur. Sızıntı eğrisi sınırı birden çok kez keserse **en düşük seviyedeki
kesişim** alınır: sürüş artarken sınırın ilk aşıldığı yer. Öngörü ve süpürme aynı tanımı kullanır,
kesişim sayısı raporlanır ve birden çoksa satır işaretlenir. 0,5 dB adımın hatası 0,001 dB'nin
altında (kuru prova, Bölüm B).

**Bant genişliği ölçekleme.** Çalışmanın ana durumu 20 MHz kanal kullanıyor (dolu bant 19,08 MHz).
Kanal ile iki komşu kanalın süzgeçlerini görmek için yaklaşık 59 MHz gerekir; B210'un anlık bant
genişliği en çok 56 MHz'tir (4.1). Ölçüm daha dar kanalda yapılır (kanal genişliği = dolu bant / 0,954):

| Örnekleme hızı | Sembol hızı (8 örnek/sembol) | Kanal genişliği | Görülen bant |
|---|---|---|---|
| 5 MS/s (ek hız adayı) | 0,625 MBd | 0,82 MHz | 2,4 MHz |
| 10 MS/s (daraltılmış kapsamda yok) | 1,25 MBd | 1,64 MHz | 4,8 MHz |
| 20 MS/s (ana ölçüm) | 2,5 MBd | 3,28 MHz | 9,7 MHz |
| 40 MS/s (yedek: 30 MS/s; ek hız adayı) | 5 MBd (3,75) | 6,55 MHz (4,91) | 19,4 MHz (14,5) |

40 MS/s her düzende mümkün olmayabilir. UHD el kitabı çift kanal kipinde saat hızını 30,72 MHz ile
sınırlar. Tek B210'da bir verici ve bir alıcı kanalın bu kipe girip girmediği doğrulanmadı. Adım 1
bunu denetler; 40 MS/s açılmazsa 30 MS/s kullanılır.

Belleksiz bir yükselteçte sızıntı oranı bant genişliğine bağlı değildir. Bağlıysa bellek etkisi
vardır; E3 tam bunu arar.

**Sızıntı tanımı.** Çalışmanın ana durumundakiyle aynı (DEC-35): süzgeçler dolu bant kadar, yani
(1 + 0,25) sembol hızı genişliğinde; komşu süzgeçlerin merkezi bir kanal genişliği, yani 1,31 sembol
hızı uzakta; dikdörtgen süzgeç; iki yandan kötü olanı. Süzgeçlerin yeri standardınki gibidir, ama
sinyal tek taşıyıcılıdır; bu bir uygunluk ölçümü değildir. Kodda bu, `probe_wave` işlevine
`occupancy` verilerek seçilir; verilmezse komşu kanallar bitişik sayılır (Ek B).

## 4. Donanım

### 4.1 Elde olanlar (danışmanın bildirdiği)

- 2 adet USRP B210
- 2 adet ADALM-Pluto

**[B]** birincil kaynak açıldı; **[Ö]** arama özeti, doğrulanmadı. Ayrıntılı tablo ve kaynaklar:
[`PARTS_LIST.md`](PARTS_LIST.md), Bölüm 7.

| Özellik | USRP B210 | ADALM-Pluto |
|---|---|---|
| Frekans aralığı | 70 MHz – 6 GHz [Ö] | 325 MHz – 3,8 GHz [B] (Pluto dizin sayfası) |
| Anlık bant genişliği | 200 kHz – 56 MHz [B] | 20 MHz'e kadar [B] (Pluto dizin sayfası) |
| Dönüştürücü | 12 bit [Ö] | 12 bit [B] (Pluto verici sayfası) |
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
| SMA zayıflatıcılar, sonlandırıcılar, kablolar | Alıcıyı ve yükselteç girişini korumak; açık uçları kapatmak | Adetler `PARTS_LIST.md` Bölüm 2'de: 30 dB, 20 dB, 2 × 10 dB, 6 dB, 3 dB; 4 sonlandırıcı; 4 kablo. İlk zayıflatıcı (30 dB) yükselteç çıkış gücünü taşımalı |
| DC güç kaynağı, akım sınırlı | Yükselteci beslemek | Akım göstergesi E5 için gerekli (daraltılmış kapsamda yok) |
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
  Ucuz, güvenli, zayıflatması kolay. E1–E4 ve E6 için yeterli. Eksisi: A sınıfıdır; uydu yükseltecini
  temsil etmez ve E5'i yanıtlayamaz.
- **Kademe 2: AB sınıfı güç yükselteci değerlendirme kartı** (çıkış +25 … +30 dBm; daraltılmış kapsamda
  yok). Daha
  gerçekçi ve E5'i yanıtlar. Eksisi: daha çok zayıflatma, bir sürücü katı ve daha çok dikkat
  ister.

Öneri: Kademe 1 ile başlamak. Yöntem çalışırsa ve danışman isterse Kademe 2'ye geçmek. Daraltılmış kapsam
yalnızca Kademe 1'i içerir.

**Adaylar.** Parça araştırmasının sonucu [`PARTS_LIST.md`](PARTS_LIST.md) Bölüm 3'te (Kademe 1)
ve Bölüm 4'te (Kademe 2). Kısaca: varsayılan öneri Mini-Circuits ZFL-500LN+ (450 MHz dolayında),
alternatif ZKL-1R5+ (1 GHz dolayında); seçim Adım 1'in sonucuna göre yapılır. Kademe 2 şimdi
önerilmiyor. Değerlerin hepsi arama özetlerindendir.

Araştırmanın eklediği beşinci ölçüt: **yanlış bir kazanç ayarında radyonun verebileceği en yüksek
güç, ön zayıflatıcıdan sonra yükseltecin giriş sınırını aşmamalı**; aşıyorsa kayıt betiğinde
kazanca sabit bir üst sınır konur (sayısı ve nasıl bulunacağı: Bölüm 5, kural 9).

Adaylardan ikisi (ZX60-63GLN+ ve ZFL-1000LN+) ikinci ölçütü tutmuyor: doyum girişleri −14,0 ve
−13,9 dBm.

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
Adım 1 ölçer. **İlk iki çözüm verici kazancının üst sınırını değiştirir;** sınır yeniden hesaplanmadan
RF açılmaz (Bölüm 5, kural 9).

Sayısal seviye: **doyum** sürüşü tam ölçeğin 16 dB altına denk getirilir. Bu iki geçişte yapılır:

1. Kaba geçiş: 1 dB sıkışma noktası tam ölçeğin yaklaşık 17 dB altına getirilir.
2. İnce geçiş: eğriden doyum seviyesi uydurulur ve verici kazancı, doyum −16 dB'ye gelecek biçimde
   yeniden ayarlanır.

Tek geçiş yetmez: yumuşak bir yükselteçte (s = 1) 1 dB noktası −17 dB'deyken doyum −11 dB'dedir ve
karakteristik sinyalinin tepesi tam ölçeği 0,7 dB aşar. Tepesi tam ölçeğin 1 dB altından yüksek
olan hiçbir tampon çalınmaz; `sweep_frame` böyle bir tamponu reddeder.

Bu hesabı herhangi bir yükselteç için `scripts/c3_bench_levels.py` yapar (kazanç, 1 dB sıkışma,
ön zayıflatıcı ve giriş sınırı verilir; seviyeleri, zayıflatmayı, gereken yalıtımı, verici kapısı
için üst sınırı, Adım 1'in zayıflatmasını ve uyarıları yazar). En yüksek sürüş, karakteristik
sinyalinin tepesi ile Gauss süpürmesinin en üst seviyesinin tepesinden büyük olanıdır. Giriş sınırı
(`--max-input`) verilmezse betik yükselteç hasarının denetlenmediğini söyler. Takılı zayıflatma
`--fitted-attenuation` ile denetlenir.

### 4.5 Radyo düzeni ve yalıtım (sürüm 0.2)

Verici sinyalinin radyonun içinden alıcıya sızan kopyası bozulmamıştır. Yükselteçli yoldan gelen
sinyalle hangi fazda toplandığına göre ölçülen gücü **artırır ya da azaltır**; faz bilinmez. En kötü
fazda izinli güçteki hata (24 dB sınırı; kuru prova, Bölüm C):

| Sızma, yolun altında | Gauss | Sabit zarf | Oran (E1) |
|---|---|---|---|
| 30 dB | ±0,21 dB | ±0,19 dB | ±0,03 dB |
| 36 dB | ±0,11 dB | ±0,09 dB | ±0,01 dB |
| 40 dB | ±0,07 dB | ±0,06 dB | ±0,01 dB |
| 50 dB | ±0,02 dB | ±0,02 dB | < 0,01 dB |

Benzetimde sızma, yükselteçli yolla aynı gecikmededir; başka gecikme denenmedi. Adım 1'in koşulu
sızmanın en az 30 dB altta olmasıdır; tek tek güçlerde yaklaşık ±0,1 dB isteniyorsa 36 dB gerekir. 30 dB
koşulu şu yalıtımı ister:

    yalıtım ≥ 30 + ön zayıflatıcı + çıkış zayıflatması − kazanç      [dB]

Adaylarda 46–59 dB eder. B210 için üretici değeri yok; kullanıcı bildirimleri 20 dB ile 50 dB ve
üstü arasında çelişiyor (arama özeti). Bu yüzden:

| Düzen | Yalıtım | Saatler | Durum |
|---|---|---|---|
| (a) Tek B210: verici A kanalı TX/RX, alıcı B kanalı RX2 | Ölçülecek | Ortak | İlk denenecek |
| (b) İki B210: biri verici, biri alıcı | Sorun değil | Ayrı | (a) yetmezse; önce saat işi (aşağıda) |
| (c) Pluto verici, B210 alıcı | Sorun değil | Ayrı, daha uzak | Yükselteç girişi için en güvenli; önce saat işi (aşağıda) |

**(b) ve (c)'de iki radyonun saatleri ayrıdır ve analiz bu kaymaların ikisini de düzeltmez.**

- **Taşıyıcı kayması.** Analiz yalnızca çerçeve başına yarım çevrime kadar olan kaymayı kestirir.
  20 MS/s'de 35 328 örneklik çerçeve için bu 283 Hz'tir: 450 MHz'te 0,63 ppm. Ayrı iki radyoda
  kayma bundan büyük olabilir. O durumda kestirim yanlış değere atlar ve bant içi kalite, güç ve
  eğri anlamsız çıkar; sızıntı oranı ise olağan görünür.
- **Örnekleme saati kayması.** Analiz çerçeveleri zamanda ortalar. Saat kayınca bu ortalama komşu
  kanal gücünü siler ve **sızıntı oranı da olduğundan iyi çıkar**: beş çerçevelik
  kayıtta 25 ppm'de 3–4 dB (ayrıca hesaplandı). Yalnızca saat 2 ppm kayarsa etkisi görülmez, ama
  onunla gelen taşıyıcı kayması yine sorundur.

Analiz iki durumu da artık sezer ve kaydı **reddeder** (`CaptureError`). Düzeltmez. İki çözüm var:

1. İki B210'a ortak 10 MHz referans vermek. Pluto için referans girişi araştırılmadı.
2. Analize iki düzeltme eklemek: geniş aralıkta taşıyıcı kayması kestirimi ve örnekleme saati
   kayması düzeltmesi. İkisi de yazılmadı. DEC-28'in birinci kuralı gereği önce kuru provada
   sınanır.

Bu iki yoldan biri tamamlanmadan iki radyolu ölçüm yapılmaz.

## 5. Güvenlik ve hasar önleme

Seviyeler ve sınırlar seviye planından alınır:
`scripts/c3_bench_levels.py --gain … --p1db … --pad … --max-input … --radio-worst 20`. Pluto verici
ise `--radio-worst 10.4` yazılır.

1. **Alıcı girişi.** B210'un hiçbir RF girişine −15 dBm'den fazla verilmez (UHD el kitabı,
   kaynağı açılıp okundu). Tasarım hedefi: tepe en çok yaklaşık −25 dBm. Pluto kartı için sınır
   bulunamadı; aynı hedef kullanılır.
2. **Yükselteç çıkışı hiçbir zaman doğrudan alıcıya bağlanmaz.** İlk zayıflatıcı yükselteç
   çıkışına takılır ve çıkış gücünü taşıyacak güçtedir.
3. **Adım 1'de zayıflatma (yükselteç yok).** Kural:

       en yüksek verici çıkışı − anma zayıflatması + 1,5 dB ≤ −15 dBm

   1,5 dB, zayıflatıcıların anma değerinden düşük çıkma payıdır. Verici B210 ise (+20 dBm) **en az
   40 dB** (30 + 10) takılır; alıcıya en çok −18,5 dBm ulaşır. 30 dB yetmez: −8,5 dBm olur. Verici
   Pluto ise (+10,4 dBm) en az 30 dB gerekir; −18,1 dBm ulaşır. **Bu kural yalnızca kablolu yolu
   korur.** Radyonun içinden sızan gücü kural 15 sınırlar.
4. **Toplam zayıflatma, DC verilmeden önce.** Yükselteç çıkışı ile alıcı arasındaki toplam
   zayıflatma günlüğe yazılır ve seviye planının değeriyle karşılaştırılır:

       toplam ≥ doyum çıkışı + 24,5 dB, 10 dB'lik adıma yukarı yuvarlanır, en az 30 dB

   Hedef, alıcıda −25 dBm tepedir; 0,5 dB aşım kabul edilir. Betik aynı kuralı uygular.

   ZFL-500LN+ için 40 dB, ZKL-1R5+ için 50 dB. Yalnızca 30 dB takılıysa ZKL-1R5+ alıcıya −9 dBm
   verir. **İlk açılışta 10 dB fazlası takılır** (50 ve 60 dB); seviye beklendiği gibi çıkınca
   fazlası RF ve DC kapalıyken sökülür. Takılı değer `--fitted-attenuation` ile denetlenir. İki
   sayı tutmuyorsa DC verilmez.
5. **Ön zayıflatıcı.** Verici ile yükselteç arasında sabit bir zayıflatıcı durur. Yanlış bir
   kazanç ayarında yükselteç girişine ulaşabilecek gücü sınırlar.
6. **Sıra.** Önce zayıflatıcılar ve kablolar, sonra kural 4'ün denetimi, sonra DC besleme, en son RF.
   Kapatırken tersi.
7. **Besleme.** Akım sınırı veri sayfasındaki değerin biraz üstüne ayarlanır.
8. **Yüksüz çıkış yok.** Yükselteç, çıkışına zayıflatıcı takılı değilken beslenmez ve sürülmez. İlk
   zayıflatıcı (30 dB) yükselteçten hiç sökülmez.
9. **Verici kazancının üst sınırı.** Tam ölçekli bir tonun verici kapısındaki gücü şunu geçemez:

       kapı gücü sınırı = yükseltecin giriş sınırı + ön zayıflatıcı − 3 dB

   | Yükselteç | Ön zayıflatıcı | Kapı gücü sınırı | Planlanan tam ölçek |
   |---|---|---|---|
   | ZFL-500LN+ (+5 dBm) | 10 dB | +12 dBm | +8,3 dBm |
   | ZFL-500LN+ (+5 dBm) | 6 dB | +8 dBm | +4,3 dBm |
   | ZKL-1R5+ (+13 dBm, doğrulanmadı) | 10 dB | +20 dBm | +6,9 dBm |
   | ZKL-1R5+ (+13 dBm, doğrulanmadı) | 6 dB | +16 dBm | +2,9 dBm |

   **Kazanç karşılığı Adım 1'de bulunur.** Ölçümün yapılacağı frekansta, tam ölçekli tonla,
   verici kapısının gücü kazanca karşı bir güç ölçer ya da spektrum analizörüyle ölçülür
   (zayıflatıcı üzerinden; kural 15'in sırasıyla). Üst sınır, bu eğrinin kapı gücü sınırını
   geçmediği en yüksek kazançtır ve ölçülmüş en yüksek kazancı geçmez. Değer günlüğe yazılır ve
   kayıt betiğine konur. Kazanç en düşükten başlar.

   **Ön zayıflatıcı ya da yükselteç değişirse üst sınır yeniden hesaplanır ve betikteki değer RF
   açılmadan önce değiştirilir.** Örnek: ZFL-500LN+ için 10 dB ile bulunan +12 dBm, 6 dB'lik
   zayıflatıcıyla yükseltece +6 dBm verir; giriş sınırı +5 dBm'dir. 3 dB'likle +9 dBm olur.

   **Güç ölçer yoksa** alıcı, 40 dB'nin ardında göreli ölçer olarak kullanılır. Çıkış, kazanca karşı en
   yüksek kazanca kadar kaydedilir; alıcı kazancı sabittir. En yüksek kazançtaki okuma +20 dBm sayılır
   (kapı sınırı). Üst sınır, okumanın bundan 8 dB düşük olduğu en yüksek kazançtır (+12 dBm için;
   +8 dBm için 12 dB düşük). Bu tarama yalnızca kural 15'in yalıtımı en az 45 dB ise yapılır. Kazanç
   değerinden doğrudan hesap yapılmaz: güç kazançla bire bir düşseydi üst sınır 81,75 dB (+8 dBm için
   77,75 dB) olurdu, ama bu varsayım doğrulanmadı. Çıkış katı en yüksek kazançta sıkışıyorsa 81,75 dB'de
   kapıda +12 dBm'den fazlası vardır. Tarama yapılamıyorsa üst sınır bulunmuş sayılmaz. O zaman
   ZFL-500LN+ yalnızca 16 dB ön zayıflatıcıyla (10 + 6) bağlanır: en kötü durumda +4 dBm alır.
10. **Adım 2 üst sınırda durur.** Kazanç üst sınıra geldiği hâlde sıkışma görünmüyorsa artırma
    durdurulur, RF kapatılır ve neden aranır (yanlış zayıflatma, alıcı ayarı, hizalama). Üst sınır
    yükseltilmez.
11. **Radyo ayarlanırken verici yolu yükselteçten ayrıdır.** Frekans ya da örnekleme hızı
    değişirken verici kapısı yükselteçten sökülür ve 50 Ω ile sonlandırılır. Yükseltecin
    beslemesini kapatmak yetmez: girişe gelen güç aynıdır ve giriş sınırının beslemesiz durumda
    geçerli olup olmadığı bilinmiyor. Pluto, taşıyıcı 100 MHz'den fazla değişince verici
    kalibrasyonu yapar; bir forum yazısı bu sırada bir güç yükseltecinin bozulduğunu anlatır
    (arama özeti).
12. **Açık uç bırakılmaz.** Kullanılmayan radyo kapıları 50 Ω ile kapatılır. Hiçbir şey ışımaz;
    bu yüzden frekans izni gerekmez. Yine de laboratuvar kurallarını danışmana sorun.
13. **Otomatik kazanç kapalı.** Alıcı kazancı elle ayarlanır ve bir süpürme boyunca değişmez.
14. **Statik elektrik.** Yükselteç ve radyo girişlerine dokunmadan önce topraklanın.
15. **Radyonun içinden sızan güç (tek radyo düzeni).** Vericinin bir kısmı, kablo takılı olmasa da
    radyonun içinden alıcıya ulaşır. Kural 3'ün 40 dB'si buna karşı korumaz. Yalıtım 20 dB ise (4.5)
    alıcıya +20 dBm'de 0 dBm, ZFL-500LN+ planının tam ölçeğinde (+8,3 dBm) −11,7 dBm ulaşır; ikisi de
    −15 dBm sınırının üstündedir. Bu yüzden:

    - Yalıtım ölçülmeden verici kapısının gücü **−20 dBm'i geçmez**. Yalıtım sıfır olsa bile alıcı
      sınırının 5 dB altında kalınır. Güç ölçer yoksa verici kazancı en çok 40 dB'dir (en yüksek
      değerin yaklaşık 50 dB altı; kazanç–güç ilişkisi doğrulanmadığı için pay bırakılmıştır).
    - Yalıtım ölçüldükten sonra:

          kapı gücü ≤ yalıtım − 25 dBm

      Böylece sızma alıcıda −25 dBm'i geçmez. 4.5'teki yalıtım koşulunu (en az 46 dB) sağlayan bir
      düzende bu, +20 dBm'e kadar sağlanır.
    - Güç en düşük kazançtan başlanarak en çok 5 dB'lik adımlarla artırılır. Her adımda alıcıdaki
      seviyeye bakılır; −25 dBm'e gelince durulur. 40 dB'lik kablolu yol takılıyken bu, kapıda +15 dBm
      demektir. Güç ölçersiz tarama (kural 9) bunun tek istisnasıdır: orada sınır kural 3'ünkidir.

## 6. Ölçüm adımları

Her adımın sonunda bir "geçti / kaldı" koşulu var. Kalan adım geçilmeden sonrakine geçilmez.

### Adım 0. Yazılım ve kuru prova (donanım yok)

- Depoyu kurun; `uv run python scripts/c3_bench_dryrun.py --quick` çalışmalı ve "Result: all …
  checks of the table passed" satırını yazmalı (yaklaşık 3 dakika). Rapor, geçen denetimleri türüne
  göre ayırır: bilinen doğruya karşı, iç tutarlılık (iki taraf aynı kodu paylaşır) ve reddedilmesi
  gereken kayıtlar. Ölçütü olmayan satırları da sayar.
- Radyo yazılımını kurun: [`KURULUM_WINDOWS.md`](KURULUM_WINDOWS.md). B210 için UHD ve Python arayüzü (DEC-57); Pluto için pyadi-iio.
- **Geçti:** kuru prova geçer; radyo bilgisayarda görünür.

### Adım 1. Radyo tek başına (yükselteç yok)

Bağlantı: verici → zayıflatıcı → alıcı. Verici B210 ise **en az 40 dB** (30 + 10), Pluto ise en az
30 dB (Bölüm 5, kural 3).

**Sıra** (Bölüm 5, kural 15). Planlanan seviye sızma bilinmeden kullanılmaz.

1. **Düşük seviyede güç.** Verici kapısının gücü kazanca karşı, en düşük kazançtan −20 dBm'e kadar
   ölçülür. Güç ölçer yoksa kazanç en çok 40 dB yapılır.
2. **Sızma, bu düşük seviyede.** Önce kablolu yol takılıyken alıcıdaki seviye okunur. Sonra yol sökülür,
   verici ve alıcı kapıları 50 Ω ile kapatılır ve seviye yeniden okunur. Alıcı ve verici kazançları iki
   okumada aynıdır.

       yalıtım = takılı zayıflatma + (kablolu okuma − sonlandırılmış okuma)      [dB]

   İki okumanın farkı 10 dB'den azsa (yalıtım 50 dB dolayında ya da altında) sızma kablolu okumayı da
   bozar ve sonuç güvenilir değildir. O zaman alıcının okuması ikinci radyoyla dBm'e bağlanır: ikinci
   radyonun gücü ölçülür ve 40 dB üzerinden alıcıya verilir, bu radyonun vericisi kapalıdır.
   Yalıtım = kapı gücü − sonlandırılmış okuma [dBm]. Bu yapılamıyorsa yalıtım bilinmiyor sayılır,
   −20 dBm geçilmez ve (b) ya da (c) düzenine bakılır. Zayıflatma 40 dB'nin altına indirilmez
   (kural 3). Sonlandırılmış okuma gürültü tabanından ayrılmıyorsa sonuç bir
   alt sınırdır; öyle yazılır.
3. **Karar.** Yalıtım 4.5'teki gereksinimle karşılaştırılır ve radyo düzeni seçilir. Sızma doğrusaldır:
   planlanan seviyedeki sızma, planlanan kapı gücü eksi yalıtımdır.
4. **Güç eğrisinin kalanı.** Kazanç 5 dB'lik adımlarla kural 15'in izin verdiği güce kadar artırılır.
   Verici kazancının üst sınırı buradan bulunur (kural 9) ve yükselteç bağlanmadan önce kayıt betiğine
   yazılır.

Bu ölçümler yalnızca zayıflatıcı, sonlandırıcı ve kablo ister; yükselteç gerekmez.

Ölçülenler ve koşullar:

| Ölçüm | Koşul | Dayanak (kuru prova, Bölüm C) |
|---|---|---|
| Süreklilik: ardışık çerçeveler aynı mı | ilinti en az 0,995 (gürültü payı çıkarılarak), toplam zaman kayması en çok yarım örnek; analiz tutmayan kaydı reddeder | Bir örnek kaybı ilintiyi 0,9825'e düşürüyor (kuru prova, Bölüm G) |
| Gauss sinyalinin sızıntı oranı, kullanılacak bütün seviyelerde: 24 dB sınırı için | en az 34 dB | 34 dB'de Gauss −0,21, sabit zarf −0,22 dB, oranda 0,00 dB; 28 dB'de her iki güçte −0,69 dB |
| Aynısı, 30 dB sınırı için | en az 40 dB; tutmazsa 30 dB satırları betimleyici olur | 34 dB'li radyo 30 dB sınırında −0,34 dB (Gauss) ve −0,37 dB (sabit zarf) hata yapıyor |
| Radyonun kendi kazanç eğrisi | koşul yok, kaydedilir | Aşağıdaki not |
| Radyonun yükselteçsiz bant içi SDR'si ve açıklanamayan payı (sabit zarf), 6 verici kazancı × 7 sayısal seviye (Bölüm 2, E6, "Radyonun payı hangi seviyede okunur?") | bu adım için koşul yok, kaydedilir; E6b ve E6c buradan tek bir değer okur. Kullanılan zayıflatıcı ve kablolar günlüğe yazılır | Doğrusal yankı SDR'yi düşürür (E3, E6) |
| 40 MS/s açılıyor mu (seçilen düzende) | açılmazsa 30 MS/s | Bölüm 3 |
| Gürültü tabanı (verici kapalı) | doyum çıkışının en az 30 dB altında; taban çıkarılır | 30 dB ve taban çıkarmayla hata en çok 0,03 dB |
| Vericiden alıcıya doğrudan sızma (iki kapı da sonlandırılmış) | yükselteçli yolun en az 30 dB altında | 30 dB'de güç hatası en kötü fazda ±0,2 dB, 36 dB'de ±0,1 dB (4.5) |
| Alıcıdaki tepe seviye | tam ölçeğin 3–20 dB altında; `full_scale` verilirse analiz taşan kaydı reddeder, bu yüzden her kayıtta verilir | Doyum çıkışı tam ölçeğin 40 dB altındaysa 30 dB sınırında −0,4 dB |
| Tekrarlanabilirlik: aynı kayıt 10 kez | güç dağılımı < 0,05 dB | |

**Radyonun sıkışması.** Sürüm 0.2 burada "sıkışma < 0,1 dB" diyordu. Bu koşul kaldırıldı, çünkü
sızıntı koşuluyla uyuşmuyordu. Benzetimdeki sıkışma yasasıyla 34 dB sızıntı oranı ortalama seviyede
yaklaşık 0,5 dB, tepede 4 dB sıkışma demektir; 40 dB ise 0,2 ve 2 dB (ayrıca hesaplandı).
Belirleyici koşul sızıntı
oranıdır. Sıkışma eğrisi yalnızca kaydedilir.

- **Alıcı kazancı, 42 noktalık tabloda.** Tablodaki kayıtların tepeleri yaklaşık 15–16 dB'lik bir aralığa yayılıyor;
  tepe koşulunun penceresi 17 dB. Kazanç, en yüksek kayıtta tepe tam ölçeğin 3,5–4 dB altında kalacak biçimde bir kez
  ayarlanır (benzetilmiş kayıtlarla; ayrıca hesaplandı).
- **Geçti:** bütün koşullar sağlanır. Sağlanmayan koşul için önce verici kazancı düşürülür.
- Aynı adım Pluto ile de yapılır; iki radyodan iyisi seçilir, diğeri çapraz kontrol için kalır.

### Adım 2. Yükselteç bağlanır, seviye ayarlanır

Bağlantı: verici → ön zayıflatıcı → yükselteç → zayıflatıcılar → alıcı (Bölüm 4.4'teki şema).

Bağlamadan önce: üst sınır betikte yazılı mı ve takılı ön zayıflatıcı ile yükselteç için mi
hesaplandı (kural 9), toplam zayıflatma seviye planına uyuyor mu
(kural 4)? İkisi de günlüğe yazılmadan DC verilmez.

1. Verici kazancı en düşükte başlar.
2. Gauss sinyali, ortalaması tam ölçeğin 16 dB altında çalınır; kazanç eğrisi çıkarılır.
3. Verici kazancı 2 dB adımlarla artırılır; eğride 1 dB sıkışma noktası tam ölçeğin yaklaşık
   17 dB altında görününce durulur. **Üst sınıra gelindiyse ve sıkışma görünmüyorsa durulur, RF
   kapatılır, nedeni bulunur** (kural 10).
4. İnce geçiş: eğriden doyum uydurulur; verici kazancı, doyum tam ölçeğin 16 dB altına gelecek
   biçimde yeniden ayarlanır. Üst sınır burada da geçerlidir. Üst sınıra takılırsa doyum tam ölçeğe
   daha yakın bırakılır; tampon tepesinin −1 dB kuralı geçerlidir. Örnek: s = 1 ise ZFL-500LN+ ve 10 dB
   ön zayıflatıcı için tam ölçek +13,0 dBm olmalıdır, üst sınır +12 dBm'dir (`PARTS_LIST.md`, Ek A,
   2. komut); doyum −15 dB'de kalır. Uyum reddedilirse (Bölüm 10) 1 dB
   noktası kullanılır ve tampon tepesi −1 dB sınırı ayrıca denetlenir.
5. Alıcı kazancı, kayıttaki tepe tam ölçeğin 6–10 dB altında olacak biçimde ayarlanır. Doyumdaki tepe 8–10 dB altında
   bırakılmalı; yoksa kayıt betiği Adım 3'ün sinyalini reddedebilir (Bölüm 9; öneridir: Bölüm 13, madde 11).
6. Ayarlar kaydedilir ve sonraki adımlarda değiştirilmez.

- **Geçti:** verilerdeki en büyük sürüş doyumun en az 6 dB üstünde; hiçbir kayıt kırpılmıyor;
  çalınan hiçbir tamponun tepesi tam ölçeğin 1 dB altından yüksek değil.

### Adım 3. Yükselteç eğrisi

- Gauss sinyali, ortalama sürüş doyumun 1 dB üstünde, 8192 sembol, 4 tekrar, 8 ayrı sinyal.
- Sinyal, süpürmelerdeki pilotla aynı çerçevede gönderilir (`frame_curve`). Böylece eğri ve süpürme
  aynı küçük sinyal kazancına başvurur.
- **`frame_curve`'e `full_scale` her zaman verilir.** Alıcı taşması sıkışan bir yükselteç gibi görünür
  ve Rapp uyumunun denetimi onu güvenilir biçimde yakalamaz: benzetimde tam ölçeğin 1,3 katındaki
  bir doyum çıkışı öngörülen gücü yaklaşık 1 dB düşürdü (sekiz sinyalde 0,9–1,1 dB; Rapp s = 2,
  Gauss sinyali, 24 dB sınırı) ve uyum sekiz sinyalin altısında yine "yeterli" çıktı (ayrıca
  hesaplandı).
- Çıkanlar: genlik ve faz eğrisi; modelsiz 1 dB sıkışma noktası; Rapp uyumu (s, doyum, faz terimi).
- **Kontrol:** ölçülen 1 dB sıkışma noktası ile veri sayfası arasındaki fark. Mutlak güç
  ölçmüyorsak yalnızca kazanç ve eğri biçimi karşılaştırılır.
- **Geçti:** sekiz sinyalden çıkan s değerleri %5 içinde tutarlı.

### Adım 4. Süpürmeler (E1 ve E2)

- **Başlamadan önce E6'nın öngörü dosyası yazılır** ve depoya işlenir (Bölüm 2, E6, öngörü kuralı). Dosya yoksa
  süpürme başlatılmaz.
- Sinyaller: Gauss, sabit zarf, kırpma −6, −3, 0, +3 dB. Her biri 4096 sembol.
- Her sinyal için 8 bağımsız örnek. Her örnek için **iki sınırı birden kapsayan tek bir süpürme**:
  30 dB sınırında öngörülen seviyenin 2 dB altından 24 dB sınırında öngörülen seviyenin 2 dB
  üstüne, 0,5 dB adımla (`sweep_levels`). Öngörüler Adım 3'ün eğrisinden gelir.
- Seviye sayısı yükselteç eğrisine bağlı: s = 1 için yaklaşık 20, s = 2 için 16–17, s = 3 ve daha sert
  eğriler için 13–16 (ayrıca hesaplandı). Toplam: 6 sinyal × 8 örnek × 13–20 seviye ≈ 640–960 kayıt.
  Her seviyede
  5 çerçeve kaydedilir. Tahminen 10–15 dakika.
- Süpürme bir sınırı kesmezse pencere o yönde 2 dB uzatılır ve süpürme yinelenir. Üstte sınır,
  tampon tepesinin −1 dB kuralıdır.
- Her süpürmenin başında ve sonunda verici kapalı bir gürültü kaydı alınır (en az iki çerçeve,
  tercihen beş).
- E6 için: Gauss, sabit zarf ve −6 dB kırpma sinyallerinde 24 dB sınırının hemen altındaki ve hemen üstündeki iki
  seviyenin beş çerçevelik ham kayıtları saklanır (en az 3 × 8 × 2 = 48 kayıt). Bu sinyaller öngörü dosyasındaki
  tohumlardan üretilir (`c3_echo.signal`). Her `.npz` dosyasında şunlar bulunur: kayıt, verici kapalı kayıt, çalınan
  tampon, aile, sinyal numarası, tohum, seviye ve alıcının tam ölçeği (alan adları betiğin başında yazılı). Tampon
  yuvarlanmadan ya da 12 bitlik dönüştürücüye yuvarlanmış olarak saklanabilir. İki seviye, süpürmenin komşu iki adımı
  olmalıdır (0,5 dB); daha aralıklı kayıtlarla değerlendirme durur.
- E1a "tekrar" derse yeni süpürmenin Gauss, sabit zarf ve −6 dB kırpma sinyalleri öngörü dosyasındaki ikinci sekiz
  sinyaldir (Bölüm 2, E6).
- **Sonuç:** E1 ve E2'nin kabul ölçütleri (Bölüm 2).

### Adım 5. Öngörü ve bant genişliği taraması (E3)

- Adım 3'ün eğrisinden her sinyal ve sınır için izinli güç öngörülür; Adım 4'ün ölçümüyle
  karşılaştırılır.
- **Daraltılmış kapsamda:** Adım 3 ve 4 yalnızca bir ek hızda, bir kez tekrarlanır; hız Bölüm 0.1'deki kuralla
  seçilir. Yaklaşık 640–960 kayıt daha demektir. Aşağıdaki madde tam kapsam içindir.
- Tam kapsamda: Adım 3 ve 4, 5, 10 ve 40 MS/s örnekleme hızlarında tekrarlanır. 40 MS/s seçilen radyo düzeninde
  açılmıyorsa (Adım 1) yerine 30 MS/s kullanılır ve E3'ün bant genişliği aralığı 4,9 MHz'te biter.
- **Sonuç:** E3'ün kabul ölçütü, her bant genişliği için ayrı.

### Adım 6. Dizi öykünmesi (E4; daraltılmış kapsamda yok)

- Tasarımlar ölçülen yükselteç eğrisiyle yeniden hesaplanır (D3 ve D4 yükselteç modelini
  kullanıyor).
- Her tasarımın 64 eleman sinyali pilotlu çerçevelerle sırayla çalınır ve kaydedilir.
- Çıkışlar yazılımda yönlendirme vektörleriyle birleştirilir; SINDR ve aydınlatma hesaplanır.
- **Sonuç:** E4'ün kabul ölçütü.

### Adım 7. DC akımı (E5, yalnızca Kademe 2; daraltılmış kapsamda yok)

- Eşit çıkış gücünde dört sinyal türü; her birinde besleme akımı okunur.
- Çıkış gücü üç seviyede tekrarlanır.

### Adım 8. Yankı çözümlemesi (E6; yeni ölçüm yok)

- Girdi: Adım 4'ün saklanan ham kayıtları, Adım 3'ün eğrisi ve öngörü dosyası. Radyo ve yükselteç açılmaz.
- Aşağıdakileri `scripts/c3_echo.py judge` tek seferde yapar. Tohumlar ya da çalınan sinyaller öngörü
  dosyasındakilerle uyuşmazsa durur ve hüküm vermez.
- Önce yazılım denetimi: sayısal yankıyla bulunan tespit oranı, formülünkinden en çok 0,2 dB ayrılır. Kayıt başına
  400'den az çekimle yapılan bir değerlendirme rapora "geçici" diye yazılır; hükümleri kullanılmaz.
- Sonra öngörü ile ölçüm yan yana konur ve E6'nın ölçütleri uygulanır.
- **Sonuç:** E6a, E6b ve E6c hükümleri ve kayıt referansının denetimi.

### Çapraz kontroller

- Adım 3 ve 4, ikinci radyoyla (Pluto; verici ve alıcı aynı cihaz) bir kez tekrarlanır. Aynı
  yükselteç için iki radyo aynı sonucu vermeli (fark en çok 0,3 dB).
  *Daraltılmış kapsamda:* ikinci radyoyla yalnızca Adım 3 ve tek bir süpürme yapılır. Öneri: birinci radyoda da
  kullanılan bir Gauss sinyali. 0,3 dB'lik koşul aynıdır.
- Bir süpürme ertesi gün tekrarlanır.

## 7. Ön koşullar ve belirsizlik

Kuru provanın gösterdiği (Rapp s = 2; 24 Aralık 2026 tam provası; ayrıntı
`results/c3/bench_dryrun.md`, Bölüm B–D):

**Kayıt uzunluğu.** Tek bir sinyal çiftinden bulunan oranın standart sapması:

| Sembol sayısı | Oranın standart sapması |
|---|---|
| 1024 | 0,16 dB |
| 4096 | 0,06 dB |
| 16384 | 0,03 dB |

4096 sembollük sekiz çiftle standart hata yaklaşık 0,02 dB olur. Belirsizliği kayıt uzunluğu
değil, radyonun kusurları belirleyecek.

**Radyo kusurları.** Her biri tek başına, 24 dB sınırında:

| Kusur | Gauss gücündeki hata | Sabit zarf gücündeki hata | Orandaki hata |
|---|---|---|---|
| Alıcı gürültüsü doyumun 20 dB altında, taban çıkarılmadan | −0,38 dB | −0,09 dB | +0,29 dB |
| Aynısı, taban çıkarılarak | −0,09 dB | +0,04 dB | +0,13 dB |
| Alıcı gürültüsü doyumun 30 dB altında, taban çıkarılarak | +0,01 dB | +0,01 dB | −0,01 dB |
| Radyo tek başına 28 dB'de sızdırıyor (sınırdan 4 dB iyi) | −0,69 dB | −0,69 dB | 0,00 dB |
| Radyo tek başına 30 dB'de sızdırıyor | −0,45 dB | −0,45 dB | 0,00 dB |
| Radyo tek başına 34 dB'de sızdırıyor (sınırdan 10 dB iyi) | −0,21 dB | −0,22 dB | 0,00 dB |
| Radyo tek başına 40 dB'de sızdırıyor | −0,08 dB | −0,09 dB | 0,00 dB |
| Vericiden alıcıya sızma, yolun 30 dB altında, en kötü faz | ±0,21 dB | ±0,19 dB | ±0,03 dB |
| Aynısı, 36 dB altında | ±0,11 dB | ±0,09 dB | ±0,01 dB |
| Aynısı, 40 dB altında | ±0,07 dB | ±0,06 dB | ±0,01 dB |
| Faz gürültüsü 3°, görüntü −30 dB, kazanç kayması 0,5 dB (her biri) | ≤ 0,01 dB | ≤ 0,01 dB | ≤ 0,01 dB |
| DC ofseti doyumun 40 dB altında | +0,03 dB | +0,02 dB | 0,00 dB |
| "Tipik radyo" (bütün varsayımlar birlikte) | −0,05 dB | −0,03 dB | +0,02 dB |

30 dB sınırında aynı kusurlar daha çok etkiler: 8 bitlik verici dönüştürücü ya da alıcıda tam
ölçeğin 40 dB altında kalan seviye Gauss gücünü 0,4 dB düşürür; 34 dB'de sızdıran radyo her iki
gücü 0,3–0,4 dB düşürür. Bu son durum E3'ün 0,2 dB eşiğini aşar; ölçüm kuralı onu zaten dışarıda
bırakır: 34 dB'lik bir radyoyla 30 dB sınırı sınanmaz (Bölüm 2).

**Vericinin gürültüsü.** Seviye sayısal olarak düşürülünce vericinin gürültü tabanı düşmez; düşük
seviyelerde göreli olarak büyür. Kuru prova bunu artık böyle benzetiyor.

**Okuma.** İki gücün oranı (E1) radyo kusurlarına neredeyse duyarsız: radyonun bozulması iki
sinyali aynı miktarda etkiliyor. Tek tek güçler ve onlara dayanan E3 karşılaştırması daha
duyarlı. E3'te eğri de süpürme de aynı radyodan geçtiği için radyonun sıkışması "ölçülen aygıtın"
parçası olur; bu, hatayı azaltır ama yok etmez.

**Radyonun kendi bozulması** en büyük kalemdir. Benzetimde bu, fazı değiştirmeyen yumuşak bir
sıkışmadır; gerçek radyonun bozulması faz da içerebilir ve yükselteçinkiyle farklı toplanabilir.
Bu yüzden 10 dB'lik pay bir alt sınırdır; Adım 1'de daha fazlası varsa daha iyi.

**Vericiden alıcıya sızma.** Aynı radyoda gönderip alırken vericinin bir kısmı yükselteçten
geçmeden alıcıya ulaşır. Bu, doğrusal bir kopyadır ve kazanç eğrisini büker. Etkinin yönü sızmanın
fazına bağlıdır. Kuru provada 30 dB altındaki sızma uydurulan s değerini 0° fazda 1,94'ten 1,74'e
indiriyor, 180° fazda 2,20'ye çıkarıyor; doyum sürüşünü yaklaşık ±0,25 dB kaydırıyor. İzinli
güçlerdeki hata
4.5'teki tablodadır. Ölçülen eğriyi doğrudan model alan öngörü aynı sızmayı içerdiği için süpürmeyle
uyuşur (0,03 dB içinde): **E3 sızmayı göstermez.** Bu yüzden Adım 1 sızmayı ayrıca ölçer ve en az
30 dB pay ister.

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

**Yazıldı ve sınandı** (`src/satisac/bench.py`, 50 test işlevi; `scripts/c3_bench_dryrun.py`):

| İşlev | Ne yapar |
|---|---|
| `probe_wave`, `sweep_frame` | Ölçüm sinyallerini ve pilotlu çerçeveyi üretir; tepesi −1 dB'yi aşan tamponu reddeder |
| `align`, `unframe` | Kaydı hizalar; pilottan gecikme, faz ve kazancı bulur; örnek kaybını, saat kaymasını ve çözülemeyen taşıyıcı kaymasını sezip kaydı reddeder; `unframe` iki çerçeveden kısa kaydı da reddeder (kayma orada görülemez) |
| `check_overload` | Alıcı taşmasını tam ölçeğe yakın örneklerin oranından bulur; `full_scale` verilirse `measure_frame` ve `frame_curve` taşan kaydı reddeder. Verilmezse `measure_frame` satıra `overload_checked = False` yazar |
| `measure_frame` | Çıkış gücü, sızıntı oranı, bant içi SDR; gürültü tabanını çıkarır |
| `frame_curve`, `gain_curve`, `compression_point` | Genlik ve faz eğrisi (pilot kazancına göre); modelsiz 1 dB sıkışma noktası |
| `fit_characteristic`, `table_chain` | Rapp uyumu ve uyumun yeterli olup olmadığı; ya da ölçülen eğrinin kendisini model yapar |
| `predict` | Bir eğriden izinli gücü öngörür (E3) |
| `sweep_levels`, `permitted_from_sweep` | İki sınırı kapsayan seviyeler; süpürmeden izinli güç, SDR ve kesişim sayısı (E1, E2) |
| `ratio_verdict`, `clipping_verdict`, `clipping_chain_check`, `model_verdict` | E1, E2 (a ve b) ve E3'ün kabul hükümleri |
| `sequential_array`, `evaluate_output` | Tek zincirle dizi öykünmesi ve değerlendirme (E4) |
| `Chain` | Benzetilmiş zincir; kuru prova için |

E6'nın hesabı bunlara ek olarak depoda bulunan şu işlevleri kullanır: `detect.in_channel`, `detect.split`
(`src/satisac/detect.py`); `detection.gamma`, `detection.critical_direct_level`
(`src/satisac/post/detection.py`). Bunları kayda bağlayan işlevler de yazıldı ve sınandı
(`src/satisac/post/echo.py`, `scripts/c3_echo.py`, `scripts/c3_echo_dryrun.py`; Ek C).

Adım 1 ve Adım 3'ün kayıtlarını `scripts/c3_bench_steps.py` işler (52 test):

- `radio`: Adım 1'in kayıttan okunabilen koşullarına hüküm verir (süreklilik, sızıntı oranı, alıcıdaki tepe,
  tekrarlanabilirlik), gerisini kaydeder ve `radio.json` tablosunu yazar. Tablo için Adım 2'de seçilen verici kazancı
  gerekir; bu yüzden betik Adım 2'den sonra başka bir klasöre bir kez daha koşulur. Yalıtım, kapı gücü ve örnekleme
  hızı kayıttan okunmaz; elle denetlenir.
- `curve`: sekiz sinyalin örneklerini birlikte 192 genlik aralığına böler ve tek eğri yazar (`curve.npz`). Benzetimde
  bu eğrinin hatası tek sinyalinkinin yaklaşık yarısı (ayrıca hesaplandı).
- Kayıtlardan biri reddedilirse hiçbir dosya yazılmaz ve reddedilenlerin hepsi nedeniyle sayılır.

Kayıtları `scripts/c3_bench_capture.py` alır (B210; UHD ve Python, DEC-57). **Radyoda henüz çalıştırılmadı.**
Güvenlik kuralları, adımların sırası ve dosyalar benzetilmiş radyoyla sınandı; UHD çağrıları kaynak koddan
yazıldı.

- `template`: boş düzen dosyası yazar (frekans, takılı zayıflatma, yalıtım, kapı gücü tablosu, yükselteç).
- `tone`: kapı gücünü kazanca karşı ölçer; güç ölçerle ya da kural 9'daki gibi alıcıyla.
- `plan`: Adım 1 ve Adım 3'ün kayıt listelerini yazar (`table`, `leakage`, `repeat`, `curve`).
- `check`: Bölüm 5'in sayıyla denetlenebilen kurallarını (3, 4, 8, 9, 15) listedeki her kazanca uygular.
- `run`: aynı denetimi yapar. Kural çiğneniyorsa radyo hiç açılmaz. Sonra kablo ve besleme adımlarını sorar,
  radyoyu bir kez ayarlar, kazancı en düşükten en çok 5 dB'lik adımlarla artırır ve kayıtları yazar.
  Örnek kaybı olan kayıt yinelenir; dosya değiştirilmez.
- **Sinyaller.** Betik Adım 4'ün altı sinyalini çalar. Üçü E6'nındır ve `c3_echo.py`'deki hâliyle kalır; −3, 0 ve +3 dB
  kırpma bu betikte tanımlıdır. Tohum kuralı altısı için tektir (`signal_seed`): kırpılmış sinyal, aynı kayıt numarasındaki
  Gauss sinyalinin kırpılmışıdır. Güvenlik ve tepe kuralları altısına da aynen uygulanır.
- **Gürültü kayıtları.** Her süpürmenin ilk kaydından önce ve son kaydından sonra, verici kapalıyken beş çerçeve kaydedilir.
  Süpürme: tek sinyalin, tek kazanç ayarında art arda gelen kayıtları. Her dosyada ikisi de bulunur: `noise` (baştaki) ve
  `noise_end` (sondaki). Süpürmenin dosyaları ancak sondaki kayıt alınınca yazılır; yarıda duran süpürmeden dosya kalmaz.
  Sondaki kayıt alınırken verici hâlâ açıksa süpürme reddedilir. Adım 1'in ve E6'nın betikleri yalnızca baştakini okur.

**Kazanç artırılırken duran denetim (`go_to`).** Betik her adımdan önce, alıcıda görülen tepenin adımın tamamı kadar (en çok
5 dB) yükseleceğini varsayar; sonuç tam ölçeğin 3 dB altını aşacaksa durur ve alıcı kazancının düşürülmesini ister. Doymuş bir
yükselteçte tepe aslında daha az yükselir. Bu yüzden Adım 3'ün sinyali, son tepesi pencerenin içinde kalacak olsa da
reddedilebilir. İncelendi ve **kural değiştirilmedi:**

- *Neden gevşetilmedi?* Betik yalnızca tepeyi görür. Tepenin adımdan az yükselmesi yükseltecin doyması da olabilir, alıcının
  kendi girişinin sıkışması da; ikincisi denetimin yakalaması gereken durumdur. Düşünülen seçenek, sınıra yaklaşınca adımı
  küçültmekti. Alıcısı −5 dB'de sıkışan, yükselteci doğrusal bir benzetimde bugünkü kural duruyor; o seçenekte ise görülen
  tepe −5 dB'yi geçmediği için betik planlanan kazanca kadar çıkardı. Gevşetmenin güvenli olduğu gösterilemez.
- *Ne yapılmalı?* Adım 2'de alıcı kazancı, doyumdaki tepe tam ölçeğin **8–10 dB** altında kalacak biçimde ayarlanır (Adım
  2'nin 6–10 dB'lik penceresinin alt yarısı). Çıkışı sürüşle azalmayan bir yükselteç orada reddedilmez: önceki adımın
  tepesi son tepeyi aşmaz, adım da en çok 5 dB'dir. Tam 8 dB'de gürültü yüzünden yine de ret gelebilir. Benzetimde geçen en yüksek son tepe s = 1 için −7,1 … −7,5, s = 2 için
  −7,6 … −7,9, ideal kırpıcı için −7,8 … −8,0 dB'dir (sekiz sinyal, dört verici kazancı; ayrıca hesaplandı). Ret iletisi, bir
  sonraki adım için alıcı kazancının en az kaç dB düşürüleceğini yazar; sonraki denemede biraz daha istenebilir.
- *Denetim neyi korumaz?* Yalnızca sayısal taşmayı önler. Tam ölçeğe göre dB, dBm değildir: −15 dBm sınırını bu denetim değil,
  radyo açılmadan uygulanan kural 3, 4, 9 ve 15 korur. Alıcı 8 dB'den daha aşağıda sıkışıyorsa denetim bunu görmez.

Betik gerçekte ne takılı olduğunu göremez; düzen dosyasındaki sayılara güvenir. Takılı zayıflatma ve ön
zayıflatıcı her değişiklikte dosyaya elle yazılır. `port_cap_dbm` günlükteki sınırdır; ön zayıflatıcı ya da
giriş sınırı değişip bu sayı yenilenmezse betik RF'i açmaz.

Kayıt betiğindeki bu değişiklikler de yalnızca benzetilmiş radyoyla denendi (1 Ocak 2027). Önceki sürümle karşılaştırma:
rastgele seçilmiş 250 düzen ve planda (E6'nın üç sinyali) yeni betik aynı planları reddetti, geçenlerde aynı kazançları aynı
sırayla kullandı. Yeni üç sinyalin 250 planında kazanca bağlı kurallar, aynı seviyedeki Gauss sinyalindekilerle aynı sonucu
verdi (ayrıca hesaplandı).

Adım 4 ve 5'in süpürmelerini `scripts/c3_bench_report.py` işler (60 test). **Gerçek kayıtla henüz çalıştırılmadı;**
yalnızca benzetilmiş kayıtlarla sınandı.

- `plan`: Adım 4'ün kayıt listesini `c3_bench_capture.py run` biçiminde, altı sinyalin hepsi için yazar. Seviyeler Adım 3'ün
  eğrisinden, Gauss, sabit zarf ve −6 dB kırpma sinyalleri E6'nın öngörü dosyasından gelir; dosya yoksa liste yazılmaz. Öteki
  üç sinyalin tohumu aynı kuraldan hesaplanır; rapor başka tohumlu bir kaydı reddeder. Benzetimde (s = 2) liste 48 süpürme ve
  775 kayıttır; dosyalar toplam yaklaşık 1,4 GB tutar (ayrıca hesaplandı).
- `plan --second-run`: E1a "tekrar" derse çalınacak ikinci sekiz sinyali verir, yalnızca Adım 4'ün tekrar için adını andığı üç
  aileyle. `plan --extra-rate`: Adım 5'in ek hızındaki listeyi verir.
- Sınırı kesmeyen süpürme için liste `--only ce:3 --extend-down 2` (ya da `--extend-up 2`) ile yeniden yazılır: yalnızca o
  aile ve kayıt, 2 dB daha geniş pencere. Yukarıda tepe kuralı (−1 dB) yine keser; uzatmaya hiç yer kalmıyorsa betik durur.
  Aynı süpürmenin eski kayıtları rapordan önce klasörden çıkarılır, çünkü rapor aynı seviyede iki kaydı reddeder.
- `report`: bir örnekleme hızının kayıtlarını okur, E1a, E1b, E2a, E2b ve E3 satırlarını Bölüm 2'deki eşiklerle yazar
  (`SWEEP.md`, `sweep.json`). Ek hızda yalnızca E3'e hüküm verir. Radyonun sızıntı koşulunu `step1.json` dosyasından okur;
  24 dB sınırının koşulu tutmuyorsa durur, 30 dB sınırınınki tutmuyorsa o satırlar betimleyici kalır.
- 20 MS/s'te `--prediction` zorunludur: eğrinin bu süpürmelere ait olduğunu yalnızca E6'nın öngörü dosyası gösterir. Eğri
  ve `step1.json` örnekleme hızını taşımaz; rapor bunu denetleyemez ve yazar.
- **Adım 1 hangi seviyeye kadar ölçmeli?** Değer okunan en yüksek seviyeye kadar: bütün aileler ve iki sınır üzerinden,
  sınırın hemen üstündeki kayıt. Adım 1 daha alçakta bitmişse rapor yazılmaz. Bu seviye Gauss sinyalininkinden 3–4 dB
  yukarıdadır ve Adım 3'ün eğrisinden sonra bilinir; gerekirse Adım 1'in sızıntı ölçümü o seviyeye kadar yinelenir.
  Benzetimde (Rapp s = 1, 2, 3, 6; doyum tam ölçeğin 16 dB altında; altı sinyal) en yüksek öngörülen değer −12,8 dB'dir
  (s = 1, kırpma −6 dB). `step1.json` iki sınır için de bütün seviyelerin en kötüsünü kullanır. Bu yüzden sınırda bir
  radyoda yüksek bir seviye 30 dB satırlarını betimleyici yapabilir: benzetilmiş tipik radyo −13 dB'de 40,2 dB,
  −12 dB'de 38,5 dB verdi (ayrıca hesaplandı).
- Rapor alıcıdaki en düşük ve en yüksek tepeyi yazar; Adım 1'in penceresinin (3–20 dB) dışında kayıt varsa uyarır. Bu bir
  kabul ölçütü değildir.
- Taşan ya da örnek kaybı olan kayıt, verici kapalı kaydı bulunmayan kayıt, eksik sinyal, yarım kalmış süpürme ve 24 dB
  sınırını kesmeyen süpürme reddedilir. Reddedilenlerin hepsi nedeniyle sayılır ve rapor yazılmaz.
- Yalnızca 30 dB sınırında okunamayan süpürme raporu durdurmaz, çünkü E1 ve E2'nin hükmü 24 dB'dedir. Değer boş kalır ve
  nedeni yazılır. Radyo 30 dB sınırını sınamaya yetiyorsa E3'e hüküm verilmez; yetmiyorsa satır zaten betimleyicidir.
- Plan iki noktada iki türlü okunabiliyor. E3'teki "bütün aileler" kuru provanın üç ailesi mi, Adım 4'ün altı sinyali mi?
  E1a tekrar isterse E2 ve E3 ilk sekiz kayıtla mı, on altısıyla mı hesaplanır? Betik iki okumayı da yazar; sonuçları
  farklıysa "belirsiz" der. İlk ölçümden önce biri seçilmeli. Ek hız (Bölüm 0.1) okumaların hepsi aynı hızı veriyorsa
  yazılır; "kaldı" ile "hüküm yok" ikisi de 5 MS/s demektir.
- **İki gürültü kaydı ayrılırsa.** Sayılar ve hükümler baştaki kayıtla hesaplanır; E6 da onu okur. Sonra aynı hesap sondaki
  kayıtla yinelenir. Rapor gürültü gücündeki ve izinli güçteki en büyük değişimi yazar. Bu değişimler için eşik yoktur; sonucu
  iki kayıtla farklı çıkan satır "belirsiz" yazılır ve kabul ölçütü sağlanmış sayılmaz. 24 dB sınırı iki kayıtla da okunmalıdır,
  yoksa rapor yazılmaz. E1a'nın tekrar isteyip istemediğine baştaki kayıt karar verir; yalnızca sondaki kayıt tekrar
  isterse rapor tekrar yapılmayacağını yazar. Adım 1'in ölçtüğü en yüksek seviye yalnızca sondaki kayıtla aşılıyorsa ret iletisi
  bunu, süpürmeleri ve gürültü gücündeki değişimi yazar: önce neden bulunur ve o süpürmeler yinelenir. Bu okuma bir öneridir (Bölüm
  13, madde 10). İkinci kaydı olmayan süpürme baştakiyle
  okunur ve rapor bunu yazar.
- −3, 0 ve +3 dB kırpma kayıtları yoksa rapor `--without-other-clips` ile yazılır ve E3'ün altı sinyalli okuması "hüküm yok"
  kalır.

Kasıtlı hata denemesi (31 Aralık 2026): bu betiğe tek tek konan 36 hatanın 35'ini testler yakaladı; yakalanmayan hata
(gürültü tabanı çıkarılmıyor) için bir test eklendi, o da artık yakalanıyor. İncelemeden sonra değişen yerlere konan
20 hatanın 20'sini testler yakaladı (1 Ocak 2027). Altı sinyal ve iki gürültü kaydı eklenince yeni bir deneme yapıldı
(1 Ocak 2027, betiklerin kopyalarında): kayıt betiğine 27, rapor betiğine 17 hata tek tek kondu. Testler önce 40'ını yakaladı.
Yakalanmayan dördü: kazancın her süpürmede sıfırdan başlatılması, yalnızca ilk kaydın tepe denetimi, alıcı taşmasının
denetlenmemesi ve Adım 1'in ulaşması gereken seviyede sondaki gürültü kaydının atlanması. Her biri için test eklendi; dördü de
artık yakalanıyor. Aynı gün yapılan ayrı bir incelemede, yakalanmayan bir hata daha bulundu: iki süpürme arasında yalnızca alıcı
kazancı değişince yeni kazancın uygulanmaması. Onun için de test eklendi. Bu incelemeden sonra değişen yerlere konan 8 hatanın
8'ini testler yakaladı.

Analiz bir kaydı reddederse `CaptureError` verir ve nedenini yazar. O kayıt kullanılmaz; neden
giderilir ve kayıt yinelenir.

Kasıtlı hata denemesi (24 Aralık 2026, bugünkü kodla): analiz koduna tek tek konan 16 hatanın
16'sını testler yakaladı (`docs/c3/VALIDATION.md`, Bölüm 5). Benzetilmiş zincirin kendisi bu
denemenin dışında.

**Yazılacak** (donanım ve yazılım yanıtlarınızdan sonra):

- Pluto için yakalama: B210 betiği radyoda bir kez çalıştıktan sonra aynı arayüze eklenir (pyadi-iio).
- E4 için eleman sinyallerini dışa aktaran betik (daraltılmış kapsamda yok).
- Sızmanın yazılımda çıkarılması seçeneği. Önce kuru provaya eklenir ve orada sınanır.

**İki ayrı radyoyla ölçümden önce zorunlu** (4.5; ortak referans yoksa ikisi de):

1. Geniş aralıkta taşıyıcı kayması kestirimi (çerçeve başına yarım çevrimin ötesi).
2. Örnekleme saati kaymasının kestirilip düzeltilmesi; çerçeveler ortalanmadan önce.

İkisi de yazılmadı. Kuru provaya eklenip orada sınanmadan iki radyolu ölçüm yapılmaz.

Seviye planı hesabı yazıldı: `scripts/c3_bench_levels.py` (yalnızca aritmetik; 10 test
işlevi).

Bu betikler burada donanımla denenemez. İlk çalıştırmayı sizinle birlikte yapacağız; hatalar
o zaman çıkar.

## 10. Riskler

| Risk | Belirti | Önlem |
|---|---|---|
| Radyonun kendi bozulması sınıra yakın | Adım 1'de sızıntı payı < 10 dB | Verici kazancını düşür; daha yüksek kazançlı yükselteç; ön zayıflatıcıyı küçült. Ön zayıflatıcı ya da yükselteç değişirse üst sınır yeniden hesaplanır ve betikteki değer RF açılmadan önce değiştirilir (kural 9) |
| Alıcı girişi zarar görür | — | Bölüm 5, kural 3, 4 ve 15: Adım 1'de en az 40 dB (B210); yalıtım ölçülmeden kapı gücü en çok −20 dBm; toplam zayıflatma DC'den önce yazılıp denetlenir; ilk açılışta 10 dB fazlası |
| Örnek kaybı (USB) | Analiz kaydı reddeder ("samples were lost") | Örnekleme hızını düşür; kaydı kısalt |
| Yükselteç ısınır, kazanç kayar | Pilot kazancı süpürme boyunca değişir | Pilot bunu düzeltir; kayma 0,5 dB'yi aşarsa bekleme süresi eklenir |
| Yükselteçte bellek etkisi | E3 farkı bant genişliğiyle büyür | Bu bir bulgudur; dar bantta ölçüm geçerli kalır |
| Rapp eğrisi uymuyor (kazanç genişlemesi) | Pilot seviyesinin üstündeki herhangi bir genlikte uyum hatası > 0,2 dB ya da > 1° | Uyum reddedilir. Öngörü zaten ölçülen eğriyle yapılır (`table_chain`); Rapp değerleri raporda "uymadı" diye yazılır |
| Sızıntı eğrisi sınırı birden çok kez keser | Kesişim sayısı > 1 | En düşük seviyedeki kesişim alınır, satır işaretlenir |
| Vericiden alıcıya sızma | Adım 1'de pay < 30 dB | Radyo düzenini değiştir (4.5); ayrı radyo ve ortak referans ya da Bölüm 9'daki iki düzeltme |
| İki radyonun saatleri ayrı | Analiz kaydı reddeder (taşıyıcı ya da zaman kayması) | Ortak 10 MHz; ya da taşıyıcı ve saat düzeltmeleri (ikisi de yazılmadı; Bölüm 9) |
| Yanlış kazanç ayarı yükselteci bozar | — | Bölüm 5, kural 5 ve 9–11: ön zayıflatıcı; ölçülmüş kapı gücünden üst sınır; Adım 2 üst sınırda durur; ayarda verici yolu ayrık |
| Uygun yükselteç bulunamaz ya da geç gelir | — | Laboratuvardaki herhangi bir kazanç bloğuyla Adım 0–3 yapılır |
| E1'in beklenen oranı (1,85 dB) kabul çizgisine (1,5 dB) yakın | R̄ ± 2·SE aralığı 1,5 dB'yi içeriyor; hüküm "tekrar" ya da "belirsiz" | Çizgi değiştirilmez. Yankı ve bellek önce Adım 1'de ve E3'te aranır; öngörü (E1b) ölçülen eğriden yan yana verilir; "belirsiz" öyle raporlanır |
| E6 yalnızca E1'i yineler | Doğrudan yol yokken aileler arası fark, çıkış gücü farkıyla aynı çıkar | Beklenen durum budur; E6 bu yüzden iki doğrudan yol düzeyinde de hesaplanır (Bölüm 2, E6) |
| Zincirdeki doğrusal yankı E6b ve E6c'yi bozar | Radyonun yükselteçsiz açıklanamayan payı yüksek | E6b için hüküm verilmez, E6c "belirsiz" olur; önce kablolar ve seviyeler (Bölüm 2, E6, ön koşul) |
| Sonuç modeli çürütür | E1, E3 ya da E6 kalır | Sonuç olduğu gibi raporlanır; eşik değiştirilmez |

## 11. Takvim

Tahmindir; haftada yaklaşık 10 saat varsayar. **Bu tablo iş sırasını gösterir; süreleri eskidir.** Güncel tahmin
`TAKVIM_VE_YAYIN.md`, Bölüm A'dadır (deneysel çekirdek için olası 153 saat, tam kapsam). E6 için ayrı bir süre
tahmini yapılmadı.

| Hafta | İş |
|---|---|
| 0 | Bölüm 13'teki yanıtlar; yükselteç ve zayıflatıcı seçimi ve siparişi; Adım 0; E6'nın işlevleri ve kuru provası |
| 1 | Yakalama betikleri; Adım 1 (zayıflatıcılar yeterli, yükselteç gerekmez) |
| 2 | Adım 2 ve 3; E6'nın öngörü dosyası |
| 3 | Adım 4; E1 ve E2 raporu |
| 4 | Adım 5 (daraltılmış kapsamda tek ek hız); ikinci radyoyla çapraz kontrol; Adım 8 (E6) |
| 5–6 | Adım 6 (E4): daraltılmış kapsamda yok |
| 7 | Adım 7 (varsa): daraltılmış kapsamda yok; yazım |

Parça tedarik süresi bilinmiyor; takvim parçalar geldiğinde başlar. Adım 0 ve 1 beklemez.

## 12. Kim ne yapar

| İş | Kim |
|---|---|
| Plan, analiz kodu, kuru prova, yakalama ve rapor betikleri | Depoda hazırlanır; siz okur ve çalıştırırsınız |
| Parça araştırması ve liste önerisi (`PARTS_LIST.md`) | Hazır; sonuçlar ayrıca denetlendi |
| Veri sayfalarının kontrolü, parça seçimi ve siparişi | Siz; danışmanın onayıyla |
| Kurulum ve bütün ölçümler | Siz |
| Ölçüm günlüğü | Siz |
| Kayıtların analizi ve rapor | Betik üretir; siz okur ve denetlersiniz |
| Kabul ölçütlerinin onayı, laboratuvar ve bütçe | Danışman |
| Planın bağımsız incelemesi | Yapıldı; bulguları sürüm 0.3'te. E6 bir kez ayrıca denetlendi; düzeltilmiş hâli yeniden denetlenmedi |

## 13. Sizden beklenen kararlar ve kontroller

**Kararlar.**

1. **Yükselteç.** Laboratuvarda kullanılabilecek bir yükselteç var mı (model)? Yoksa öneri:
   Adım 1'den sonra Kademe 1 (`PARTS_LIST.md`, Bölüm 3). Kademe 2 şimdi önerilmiyor.
2. **Yardımcı parçalar.** `PARTS_LIST.md` Bölüm 2'deki Aşama 0 listesi şimdi alınsın mı?
   Laboratuvarda hangileri var (zayıflatıcılar, kablolar, sonlandırıcılar, DC kaynağı, spektrum
   analizörü ya da güç ölçer)?
3. **Yazılım.** *Yanıt (DEC-57, 31 Aralık 2026):* UHD ve Python. Laboratuvar bilgisayarı Windows; UHD 4.11.0.0 ve Python 3.13
   (`KURULUM_WINDOWS.md`).
   Soru şuydu: Radyoyu hangi yazılımla süreceksiniz: UHD (Python), GNU Radio, pyadi-iio,
   MATLAB? İşletim sistemi?
4. **Kapsam.** Yalnızca E1–E3 mü, yoksa E4 (ve Kademe 2 ile E5) de mi? *Yanıt (DEC-51, 25 Aralık 2026):* daraltılmış
   kapsam; E1 ve E2, E3 için tek ek örnekleme hızı ve kısa bir yankı bölümü (`TAKVIM_VE_YAYIN.md`, A.2). E4 ve E5 bu
   kapsamda değil. Danışmanla kesinleşir. E1–E4'ün kabul ölçütleri değişmedi; yankı bölümünün planı sürüm 0.5'te
   yazıldı (E6).
5. **E6 ve tek ek hız.** E6'nın kabul ölçütleri (Bölüm 2), iki doğrudan yol düzeyi (sembol başına 12 ve 22 dB) ve ek
   hızın seçim kuralı (Bölüm 0.1) öneridir. İlk ölçümden önce onaylayın ya da değiştirin. İki nokta danışmanla
   konuşulmalı:
   - Doğrudan yol düzeyleri kabul edilmezse E6, özgünlük değerlendirmesindeki bir durdurma ölçütüne çok yaklaşır
     (`OZGUNLUK.md`, Bölüm 4, S2): aileler arasındaki fark neredeyse yalnızca çıkış gücünden gelir. O zaman E6'nın
     yapılıp yapılmayacağı ayrıca kararlaştırılmalı.
   - E6c için radyoya ayrı bir ön koşul konsun mu? Şimdiki kuralla 34 dB'lik bir radyoda yaklaşık 3 dB'ye kadar olan
     kayıplar "belirsiz" kalır (Bölüm 2, E6).
6. **Sayısal yankı denetimi radyonun ofseti yüzünden kalırsa ne olsun?** Bugünkü kuralla tipik radyoda bunun olasılığı,
   yazılım doğru olsa bile, yaklaşık onda birdir; ofset 5 dB daha büyükse yaklaşık 0,5. O zaman E6 için hiç hüküm
   verilmez (Bölüm 2, E6, "Çekim sayısıyla azalmayan bir pay"). İlk kayıttan önce danışmanla seçin:
   - **(a)** Kural olduğu gibi kalır ve bu olasılık kabul edilir. Seçim yapılmazsa geçerli olan budur.
   - **(b)** Sıfır frekans çizgisi yalnızca bu denetimin dışında bırakılır; 0,2 dB aynı kalır. Gerekçe: çizgi radyonun
     özelliğidir, yazılımın değil. Γ'nın öngörüsü, ölçümü ve öteki eşikler değişmez. Kod bunu henüz yapmıyor.
     **Öneri budur.**
   - **(c)** Kural kalır, ama kalmanın nedeni bu çizgiyse ne yapılacağı şimdiden yazılır.
7. **İki kabul kuralı nasıl okunacak?** İlk ölçümden önce seçin; eşikler aynı kalır.
   - *Adım 1, "aynı kayıt 10 kez, güç dağılımı < 0,05 dB".* Aralık mı (en büyük eksi en küçük), standart sapma mı?
     Benzetilmiş tipik radyoda onlu kayıtların aralığı 30 denemenin 15'inde (sabit zarf) ve 20'sinde (Gauss) 0,05
     dB'ye ulaştı; standart sapma hiçbirinde ulaşmadı (ayrıca hesaplandı). **Öneri: standart sapma.** Aralık kayıt
     sayısıyla büyür, bu yüzden bir dağılım ölçüsü olarak kayıt sayısına bağlıdır.
   - *Adım 3, "s değerleri %5 içinde tutarlı".* En büyük ile en küçüğün farkı mı, ortalamadan sapma mı? Benzetimde
     ikisi de %1'in altında. **Öneri: en büyük ile en küçüğün farkı** (daha sıkı olan).
8. **E3'te "bütün aileler" hangileri?** Kuru provadaki üç aile mi (Gauss, sabit zarf, −6 dB kırpma), Adım 4'ün altı sinyali mi?
   Adım 5 "her sinyal" diyor. **Öneri: altısı** (daha sıkı olan). Seçilene kadar betik iki okumayı da yazar ve ayrılırlarsa "belirsiz" der.
9. **E1a tekrar isterse E2 ve E3 kaç kayıtla hükme bağlanır?** İlk sekiz mi, on altının hepsi mi? Plan ikisi için de "sekiz" yazar ve
   birleştirmeden söz etmez. **Öneri: ilk sekiz**; yazılı metin budur. On altılık değer yanında gösterilir.
10. **Bir süpürmenin iki gürültü kaydı ayrılırsa hangisi geçerli?** Adım 4 başta ve sonda birer kayıt ister, ayrılırlarsa ne
    olacağını söylemez. **Öneri: baştaki**; E6 da onu okur. Hesap sondaki kayıtla yinelenir; hükmü değişen satır "belirsiz"
    yazılır ve sağlanmış sayılmaz. E1a'nın tekrar isteyip istemediğine yalnızca baştaki karar verir. Değişimin kendisi için eşik
    önerilmiyor. Betik bugün bunu uygular (Bölüm 9).
11. **Alıcı kazancı Adım 2'de nereye ayarlansın?** Adım 2 tepe için tam ölçeğin 6–10 dB altını ister. Doyumdaki tepe 6–8 dB
    altındaysa kayıt betiği, kazancı artırırken Adım 3'ün sinyalini reddedebilir (Bölüm 9, `go_to`). **Öneri: doyumdaki tepe 8–10
    dB altında.** Bu, aynı pencerenin alt yarısıdır; pencere ve eşikler değişmez. Karşılığı, alıcının sayısal aralığından en çok
    4 dB'nin kullanılmamasıdır.

**Kontroller.**

- [ ] Bölüm 2'deki kabul eşiklerini okuyun (E6 dahil); değiştirmek istediğiniz varsa ölçümden önce söyleyin.
- [ ] B210 alıcı giriş sınırını (−15 dBm) UHD el kitabından siz de okuyun (kaynak açıldı
      ve şu satır okundu: "Never apply more than -15 dBm of power into any RF input"; aday henüz okumadı).
- [ ] Pluto'nun alıcı giriş sınırını veri sayfasından bulun (kart için değer bulunamadı).
- [ ] `PARTS_LIST.md` Bölüm 8'deki sipariş öncesi kontrol listesini izleyin.
- [ ] Yükseltecin giriş sınırı beslemesiz durumda da geçerli mi? Veri sayfasında arayın; yazmıyorsa
      üreticiye sorun.
- [ ] Bölüm 5'teki üç sayıyı ölçümden önce günlüğe yazın: yalıtım, toplam zayıflatma ve verici
      kazancının üst sınırı (hangi ön zayıflatıcı ve yükselteç için olduğuyla birlikte).
- [ ] Seçilen yükseltecin kazancını, 1 dB sıkışma noktasını, en büyük giriş gücünü, besleme
      gerilimini ve akımını veri sayfasından yazın; Bölüm 4.4'ü o sayılarla yeniden hesaplayalım.
- [ ] Laboratuvarda kablolu RF ölçümü için bir kural ya da izin gerekip gerekmediğini sorun.
- [ ] Bu planı danışmana gösterin; özellikle Bölüm 1'deki "göstermeyeceği şeyler" listesini.

## 14. Kaynaklar ve doğrulanmamış bilgiler

Sürüm 0.2'de açılıp okunanlar (ayrıntı ve adresler `PARTS_LIST.md` Bölüm 7 ve 11'de): UHD el
kitabının B200/B210 sayfasının kaynağı (giriş sınırı, döngü kuralı, kapı tablosu, bant genişliği,
saat, referans girişi), UHD sürücü kodundaki kazanç aralıkları, Analog Devices'in Pluto verici
belgesi ve Pluto dizin sayfası (aralık ve bant genişliği), pyadi-iio kaynak kodu.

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
          [ön zayıflatıcı 6–10 dB]                      [zayıflatıcılar: seviye planının değeri]
                  │                                                   │
                  └──────────► [ deney yükselteci ] ──────────────────┘
                                       ▲
                                 DC kaynağı (akım sınırlı)
```

Zayıflatıcıların toplamı: ZFL-500LN+ için 40 dB, ZKL-1R5+ için 50 dB; ilk açılışta 10 dB fazlası.
Başka bir yükselteçte seviye planı hesaplanır; 30 dB'nin altına inilmez.

Adım 1'de yükselteç ve ön zayıflatıcı yoktur: verici → zayıflatıcılar → alıcı. Verici B210 ise en az
40 dB.

## Ek B. Bir kaydın işlenmesi (kısa)

```python
from satisac import bench, scenarios
import numpy as np

# ölçüm sinyali ve çalınacak tampon (fr.buffer)
# (occupancy: komşu kanalların yeri, çalışmanın 20 MHz'lik ana durumundaki gibi)
wave = bench.probe_wave("ce", 4096, np.random.default_rng(3), occupancy=scenarios.S8.occupancy)
fr = bench.sweep_frame(wave, level_dbfs=-17.5, pilot_dbfs=-36.0)

# fr.buffer radyoda sürekli çalınır; `capture` en az beş çerçevelik kayıttır,
# `noise_capture` verici kapalıyken alınan, en az iki çerçevelik kayıttır;
# `full_scale` alıcı dönüştürücüsünün tam ölçeğidir (ör. 12 bitlik tamsayı örneklerde 2048)
row = bench.measure_frame(capture, fr, wave, noise_capture, full_scale=2048.0)
# (`frame_curve` da aynı `full_scale` değerini alır; verilmezse taşma denetlenmez)
# row: çıkış gücü, sızıntı oranı, bant içi SDR, pilot kazancı, tepe seviye;
# bozuk kayıtta bench.CaptureError verir ve nedenini yazar
```

Bir süpürmenin satırlarından izinli güç: `bench.permitted_from_sweep(rows, 24.0)`. Sekiz çiftin
oranından E1'in hükmü: `bench.ratio_verdict(oranlar, ongorulen)`.

## Ek C. E6'nın işlevleri

Kod yazıldı ve sınandı; donanımla denenmedi. Yeri `src/satisac/post/echo.py`: `satisac/post/` altındaki kod, saklanan
benzetim sonuçlarının anahtarına girmez (`DETECTION_MODEL.md`, Bölüm 7), bu yüzden o sonuçları geçersiz kılmaz.

**Referansların koddaki adları:** İ `ideal`, İ-v `data`, M `model`, K `recorded`. **Eşikler tek yerdedir:** aynı dosyanın
başındaki `E6…` sabitleri; değerlerini bir sınama bu belgedeki tabloyla karşılaştırır.

| İşlev (`satisac.post.echo`) | Girdi | Çıktı |
|---|---|---|
| `chain_record(q, references, wave)` | bir çerçevelik yükselteç çıkışı; adları ile referans dalgaları; prova sinyali | `detection.gamma` işlevinin okuduğu biçimde tek yönlü kayıt: bant gücü, 40 aralıklı spektrum, her referans için η, ξ ve açıklanan/açıklanamayan spektrumlar |
| `split_capture(capture, fr, n_reference=2)` | en az dört çerçevelik kayıt ve çerçeve tanımı | (referans yükü, yankı yükü): ilk iki çerçeveden ve kalanlardan ayrı ayrı `unframe` ile |
| `Levels.anchored(p_gaussian, n_symbols)` | Gauss ailesinin öngörülen bant içi gücü | A_e ve üç A_d |
| `cell_values(record, levels)` | `chain_record` çıktısı ve düzeyler | her referans için Γ (üç doğrudan yol), η, açıklanamayan pay ve artığın gürültüye eşit olduğu yol, dB |
| `echo_delays(wave, count, rng)`, `echo_trial(q, references, wave, a_e, a_d, delays, rng)` | çıkış, referanslar, düzeyler, denenecek gecikmeler | sayısal yankıyla bulunan Γ (yankılı çıkışın ortalamasının karesi / yankısız çıkışın ortalama gücü) |
| `trial_against_formula`, `trial_check` | aynısı; kayıtların sonuçları | bütün yol ve yankı düzeylerinde deneme ile formül; en büyük fark ve 0,2 dB koşulu |
| `echo_verdict(predicted, measured, radio_alone_db, trial=None)` | kayıt başına Γ, η ve pay tabloları; radyonun tek başına payı; yazılım denetimi | E6a, E6b, E6c ve zincir denetimi: istatistik, standart hata, en büyük farkın yeri, "geçti / kaldı / hüküm yok / belirsiz" |
| `family_leads(measured, verdict)` | ölçülen tablolar ve hükümler | aileler arasındaki farklar ve "bu aile daha iyi" cümlesinin yazılıp yazılamayacağı |

**Betikler.**

- `scripts/c3_echo.py predict --curve … --radio … --out …`: öngörü dosyasını yazar (öngörüler, tohumlar, eğri, düzeyler,
  radyonun payı, kodun sürümü; olası tekrarın sinyalleriyle birlikte aile başına 16 sinyal). Var olan dosyanın üstüne
  yazmaz. Radyonun payı tablodan okunamıyorsa gereken kazancı ve seviyeyi yazar, dosya yazmadan durur.
- `scripts/c3_echo.py judge --prediction … --captures … --out …`: kayıtları okur, Bölüm 2'nin hükümlerini verir. Tohumlar
  ya da sinyaller öngörü dosyasıyla uyuşmazsa, bir kayıt bozuksa, bir alanı eksikse ya da 24 dB komşu iki seviyenin
  arasında kalmıyorsa durur. Kayıtlar ilk koşunun hepsi ya da iki koşunun hepsi olmalıdır.
- `scripts/c3_echo_dryrun.py`: E6'nın kuru provası, `results/c3/echo/ECHO_DRYRUN.md`. `c3_bench_dryrun.py`'den ayrıdır; biri
  değişince öteki yeniden koşulmaz.

**Sınamalar** (`tests/test_satisac_echo.py`; benzetilmiş kayıtlarla).

1. Doğrusal yükselteç, kusursuz zincir: her referansta η = 1; Γ, a · P'ye eşit; doğrudan yol sonucu değiştirmez.
2. `chain_record` ile `detect.split` aynı η'yı verir; aralıkların toplamı bant gücüne eşittir. Tek elemanlı bir diziyle
   `detect.sensing_record`'un verdiği değerler de aynıdır.
3. Çıkış 1 dB artarsa Γ, doğrudan yol yokken 1 dB artar; çok güçlü doğrudan yolda değişmez.
4. Beyaz gürültülü referans: kayıp 1 + 1/ρ (ρ: referansın bant içi sinyal/gürültü oranı).
5. Sayısal yankı ile formül: üç aile ve dört referansta, Γ ≥ 7 dB olan hücrelerde fark, çekim sayısından önceden
   hesaplanan saçılmanın içinde (kısa kayıt payı 0,1 dB). 0,2 dB'lik koşulu 4096 sembolle kuru prova sınar. Bir de
   yankı, zamanda örnek örnek eklenip ayrı yazılmış bir alıcıyla bulunur.
6. `split_capture`: aynı çerçeveler iki parçaya birden girmez; dört çerçeveden kısa kayıt reddedilir.
7. `echo_verdict`: Bölüm 2'deki eşiklerin iki yanında elle hazırlanmış tablolar; ön koşul tutmayınca "hüküm yok";
   E6c kalıp koşullar tutmayınca "belirsiz"; aynı farklar radyo payı −40 dB iken "kaldı" verir; ters işaretli güç ve η
   hatalarında E6a'nın η koşulu yine kalır. Her hükmün hangi hücreleri ve hangi ailenin payını okuduğu, "bu aile daha
   iyi" cümlesinin hangi hükme bağlı olduğu tek tek sınanır.
8. Uçtan uca (kısa kayıtlarla): belleksiz benzetilmiş zincir geçer; yükselteçten önce 0,2 genlikli yankı olan zincirde
   E6a kalır, E6b "hüküm yok", E6c "belirsiz" verir; radyonun payı yankısız ölçülmüşse üçü de kalır. Depodaki raporun
   bütün hükümleri de Bölüm 2, E6'daki tabloyla karşılaştırılır. Dosyadan okunan kayıtlarda ara değer elle yeniden
   hesaplanır; yuvarlanmış tampon, yinelenen süpürme, taşan alıcı, eksik alan ve aralıklı seviyeler ayrıca sınanır.
