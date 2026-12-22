# C3 deneysel ayak: parça listesi önerisi

Sürüm 0.1 · 22 Aralık 2026 · Karar kaydı: DEC-29 · Plan: [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md)

**Durum.** Bu belge bir öneridir. Hiçbir şey sipariş edilmedi, hiçbir şey ölçülmedi.

**Kim ne yaptı.**

- Parçaları dört paralel ajan aradı (küçük yükselteçler, güç yükselteci kartları, pasif parçalar
  ve araçlar, radyo sınırları). Her birinin sonucunu ayrı bir ajan bağımsız olarak denetledi.
- Asistan sonuçları okudu, radyo sınırlarını üreticilerin açık kaynak depolarındaki belgelerden
  kendisi açıp kontrol etti, her aday için seviye planını hesapladı ve bu listeyi yazdı.
- Aday veri sayfalarını açıp doğrular, kararı verir ve siparişi verir.

**Okuma düzeyi.** Bu oturumun ağı satıcı ve üretici sitelerine kapalıydı. Bu yüzden parça
değerlerinin ve fiyatların **hepsi arama özetlerinden** gelir; hiçbir veri sayfası açılmadı.
Yalnızca radyo sınırlarının bir kısmı birincil kaynaktan okundu. Her sayının yanında düzeyi yazar:

| İşaret | Anlamı |
|---|---|
| **[B]** | Birincil kaynak açıldı ve satır okundu |
| **[Ö]** | Arama özeti; belge açılmadı |
| **[H]** | Bizim hesabımız (`scripts/c3_bench_levels.py`) |
| **[?]** | Aranıp doğrulanamadı ya da kaynaklar çelişiyor |

Fiyatlar 22 Aralık 2026'da görülen, tarihi belli olmayan ABD doları listelemeleridir [Ö].
Kargo, gümrük ve vergi dahil değildir; Türkiye'de bulunurluk aranmadı.

---

## 0. Özet

**Öneri: üç aşamalı alım.**

| Aşama | Ne zaman | Ne alınır | Fiyatı görülenler |
|---|---|---|---|
| 0 | Şimdi | Zayıflatıcılar, sonlandırıcılar, kablolar | ≈ 183 USD (30 dB zayıflatıcı ve kablolar hariç) |
| 1 | Adım 1 ölçüldükten sonra | Yükselteç. Varsayılan: Mini-Circuits ZFL-500LN+ | ≈ 134–151 USD |
| 2 | E1–E3 bittikten sonra, isteğe bağlı | AB sınıfı kart, sürücü, güç zayıflatıcısı, akım ölçer | Şimdi alınmasın |

**Neden aşamalı.** Araştırma iki bilinmeyen ortaya çıkardı. İkisi de yükselteç seçimini
değiştiriyor ve ikisi de yalnızca Aşama 0 parçalarıyla, yükselteç olmadan ölçülebiliyor
(planın Adım 1'i):

1. Radyonun kendi bozulmasını eklemeden verebildiği en yüksek tepe gücü.
2. Vericiden alıcıya, yükselteçten geçmeden sızan sinyalin seviyesi (yalıtım).

Aşama 0 her yükselteç seçeneğinde aynen kullanılır; bu yüzden beklemeye gerek yok.

## 1. Araştırmanın değiştirdiği üç şey

### 1.1 Yalıtım: tek radyo yetmeyebilir

Verici sinyalinin bir kısmı radyonun içinden doğrudan alıcıya sızar. Bu kopya bozulmamıştır ve
ölçülen bozulmayı olduğundan iyi gösterir. Planın Adım 1 koşulu: sızma, yükselteçli yolun en az
30 dB altında olmalı.

- Bu koşul için gereken yalıtım: 30 + ön zayıflatıcı + çıkış zayıflatması − kazanç **[H]**.
  Adaylarda 46–59 dB eder (Bölüm 3).
- B210 için üretici değeri bulunamadı. Bir kullanıcı ölçümü "20 dB'den iyi değil" diyor, aynı
  tartışmadaki bir yanıt 50 dB ve üstünü bekliyor **[?]**.

Sonuç: sızma, Adım 1'de ilk ölçülen şey olmalı. Yetmezse verici ve alıcı ayrı radyolar olur
(Bölüm 6). Elinizde dört radyo olduğu için bu ek parça gerektirmez.

### 1.2 Sürüş: bütün adaylar radyodan 0 … +4 dBm tepe istiyor

Karakteristik sinyalinin tepeleri doyum sürüşünün yaklaşık 12 dB üstüne çıkar. Ön zayıflatıcıyla
birlikte radyonun kapısında 0 … +4 dBm tepe gerekir **[H]**. B210'un özellik sayfası çıkışı
"10 dBm'den fazla" diye verir **[Ö]**; bir liste yazısı kullanışlı aralığı bunun epey altında
gösterir **[?]**. Radyonun bu seviyede yeterince temiz olup olmadığını Adım 1 ölçer.

### 1.3 Yükseltecin girişi de korunmalı

Plan yalnızca alıcıyı korumayı düşünüyordu. Küçük yükselteçlerin izin verilen en büyük giriş gücü
de düşük:

- ZFL-500LN+ için +5 dBm; çıkışı yüksüzken 20 dB daha az (−15 dBm) **[Ö]**.
- B210'un kapı tablosu verici için "en çok +20 dBm" der **[B]**. Yanlış bir kazanç ayarı, 10 dB'lik
  ön zayıflatıcıdan sonra bile +10 dBm verebilir **[H]**.
- Pluto, taşıyıcı 100 MHz'den fazla değişince verici kalibrasyonu yapar **[B]**. Bir forum yazısı,
  bu sırada en düşük zayıflatmayla çıkan sinyalin bir güç yükseltecini bozduğunu anlatır **[Ö]**.

Bu yüzden iki aday, kazançları ve bantları çok uygun olduğu hâlde elendi (Bölüm 9).

## 2. Aşama 0: şimdi alınabilecekler

Hepsi Mini-Circuits, 50 Ω, SMA.

| # | Parça | Adet | Görev | Değerler | Fiyat (adet) |
|---|---|---|---|---|---|
| 1 | VAT-30W2+ (30 dB, 2 W) | 1 | Yükselteç çıkışındaki ilk zayıflatıcı; yükselteçten hiç sökülmez | DC–6 GHz; 2 GHz'de tipik 29,22 dB, VSWR 1,09 **[Ö]** | USD fiyatı görülmedi (28,04 GBP görüldü) **[Ö]** |
| 2 | VAT-20W2+ (20 dB, 2 W) | 1 | Yüksek çıkışlı yükselteçte ikinci zayıflatıcı; ilk açılışta ek pay | DC–6 GHz; 2 GHz'de tipik 19,60 dB, VSWR 1,16 **[Ö]** | 45,01 **[Ö]** |
| 3 | VAT-10W2+ (10 dB, 2 W) | 2 | Biri ön zayıflatıcı (verici ile yükselteç arası), biri çıkışta ikinci zayıflatıcı | DC–6 GHz; 2 GHz'de tipik 10,11 dB, VSWR 1,08 **[Ö]** | 33,28 **[Ö]** |
| 4 | ANNE-50+ (50 Ω sonlandırıcı, 1 W) | 4 | Kullanılmayan radyo kapıları; sızma testi | DC–18 GHz; 4 GHz'e kadar geri dönüş kaybı en az 30 dB **[Ö]** | 17,96 **[Ö]** |
| 5 | Kısa SMA erkek–erkek kablo (ör. 086-6SM+, 086-12SM+) | 4 | Bağlantılar | Biçimini koruyan yarı sert kablo; 2 GHz kaybı görülmedi **[?]** | Görülmedi |
| 6 | BLK-18-S+ (DC blok), isteğe bağlı | 1 | Yükselteç çıkışında DC olmadığı doğrulanamazsa | 10 MHz–18 GHz; RF girişi en çok 36 dBm **[Ö]** | Görülmedi |

Fiyatı görülen kalemlerin toplamı: 45,01 + 2 × 33,28 + 4 × 17,96 = **183,41 USD** **[H]**.
Eksik kalemler: 1, 5 ve 6.

Notlar:

- **Neden bu dört zayıflatıcı.** 10, 20, 30, 40, 50, 60 ve 70 dB kurulabilir. Adım 1 (radyo tek
  başına) 30–40 dB ister; ZFL-500LN+ 40 dB, ZKL-1R5+ 50 dB ister (Bölüm 3).
- **Gerçek değer anma değerinden farklıdır.** 30 dB + 20 dB zinciri 2 GHz'de tipik 48,8 dB eder
  **[H]**. Ölçüm oranlara dayandığı için sonucu değiştirmez; güvenlik payını 1,2 dB azaltır.
- **Güç.** Kademe 1 yükselteçlerinin doyum çıkışı en çok +21 dBm (0,13 W) **[H]**; 2 W'lık
  zayıflatıcılar yeter. Kademe 2 için yetmez (Bölüm 4).
- **K1-VAT+ takımı** (3, 6, 10, 20, 30 dB; her birinden bir adet, 1 W) **[Ö]** ince ayar için
  işe yarar ama tek başına yetmez: aynı anda iki tane 10 dB gerekir.
- **Alternatif üretici.** Pasternack PE7091-30 (30 ± 0,9 dB, 2 W) **[Ö]**. Fairview SA6S5W-30 bir
  dağıtıcıda "üretimden kalktı" görünüyor **[Ö]**.

Laboratuvarda bu parçalardan varsa almaya gerek yok; yalnızca güç değerlerine ve bağlayıcı
türüne bakın.

## 3. Aşama 1: yükselteç (Kademe 1)

### 3.1 Adaylar ve seviye planları

Seviye planları `scripts/c3_bench_levels.py` ile hesaplandı **[H]**; girdileri arama özetinden
gelen tipik değerlerdir **[Ö]**. Çıktının tamamı Ek A'da.

| | ZFL-500LN+ | ZKL-1R5+ | ZX60-63GLN+ | ZFL-1000LN+ |
|---|---|---|---|---|
| Bant | 0,1–500 MHz | 10–1500 MHz | 1,8–6 GHz | 0,1–1000 MHz |
| Kazanç / çıkışta 1 dB sıkışma (tipik) | 27,9 dB / +8,0 dBm (500 MHz) | 40,1 dB / +18,8 dBm (1010 MHz) | 30,9 dB **[?]** / +14,8 dBm (2 GHz) | 23,5 dB / +7,4 dBm (872 MHz) |
| En büyük giriş (hasarsız) | +5 dBm | +13 dBm **[?]** | +10 dBm | +5 dBm |
| Besleme | 15 V, 60 mA | 12 V, 115 mA | 5 V, 67 mA | 15 V, 60 mA |
| Fiyat | 133,50 – 150,61 | 296,38 | 262,91 | 150,20 – 188,46 |
| Stok (anlık görüntüler çelişiyor) | Bir listede var | Bir listede yok, 14 hafta | Çelişkili | Çelişkili |
| Doyum çıkışı **[H]** | +10,2 dBm | +21,0 dBm | +16,9 dBm | +9,6 dBm |
| Doyum için giriş **[H]** | −17,7 dBm | −19,1 dBm | −14,0 dBm | −13,9 dBm |
| Çıkış zayıflatması **[H]** | 40 dB | 50 dB | 50 dB | 40 dB |
| Alıcıda tepe **[H]** | −29,8 dBm | −29,0 dBm | −33,1 dBm | −30,4 dBm |
| Radyodan istenen tepe, ön zayıflatıcı 10 dB / 6 dB **[H]** | +4,1 / +0,1 dBm | +2,7 / −1,3 dBm | +7,8 / +3,8 dBm | +7,9 / +3,9 dBm |
| Gereken yalıtım, 10 dB / 6 dB **[H]** | 52 / 48 dB | 50 / 46 dB | 59 / 55 dB | 56 / 52 dB |
| Yanlış ayara karşı güvenli ön zayıflatıcı: B210 / Pluto **[H]** | 15 dB / 6 dB | 7 dB / gerekmez | 10 dB / 1 dB | 15 dB / 6 dB |

Son satır şunu söyler: radyonun verebileceği en yüksek güç (B210 için kapı tablosundaki +20 dBm
**[B]**, Pluto için bir üretici grafiğinden gözle okunan yaklaşık +10,4 dBm **[Ö]**) ön
zayıflatıcıdan sonra yükseltecin giriş sınırını aşmasın diye en az kaç dB gerekir.

### 3.2 Öneri

**Varsayılan: ZFL-500LN+**, taşıyıcı 450 MHz dolayında.

- En ucuz aday ve bir listede stokta.
- Doyum çıkışı düşük (+10 dBm). Zayıflatıcılar takılıyken yükselteç ne yaparsa yapsın alıcıya en
  çok −30 dBm ulaşır; B210'un −15 dBm sınırının 15 dB altı **[H]**.
- Üreticinin tipik değer satırı arama özetinde görüldü (500 MHz: 27,89 dB, 8,01 dBm) **[Ö]**.

Bilinen zayıflıkları:

- **B210 verici olursa yanlış bir kazanç ayarı yükselteci bozabilir** (10 dB'lik ön zayıflatıcıyla
  +10 dBm'e kadar, sınır +5 dBm) **[H]**. Risk yükselteçtedir, radyoda değil. Önlemler: kayıt
  betiğinde verici kazancına sabit bir üst sınır; düşük kazançla başlamak; ya da vericiyi Pluto
  yapmak (10 dB ile güvenli, ama Bölüm 6'daki saat sorunu doğar).
- Tipik değerler yalnızca 500 MHz'de, yani bandın ucunda görüldü; 400–450 MHz değerleri
  görülmedi **[?]**.
- Düşük gürültülü bir A sınıfı yükselteçtir. Uydu güç yükseltecini temsil etmez ve E5'i (DC akımı)
  yanıtlayamaz. E1–E4 için bu bir engel değil: ölçülen şey, bir sıkışma eğrisinin iki sinyal
  ailesine izin verdiği güç.

**Adım 1'in sonucuna göre seçim.** Adım 1, radyonun temiz kaldığı en yüksek tepe gücünü ölçer
(Gauss sinyalinin sızıntı oranı en az 34 dB olmalı). O değere göre:

| Radyonun temiz tepe gücü | Seçim |
|---|---|
| +4 dBm ve üstü | ZFL-500LN+, ön zayıflatıcı 10 dB |
| +3 dBm dolayı | ZKL-1R5+, ön zayıflatıcı 10 dB (B210 ile yanlış ayara karşı da güvenli, +13 dBm doğrulanırsa) |
| 0 dBm dolayı | ZFL-500LN+, ön zayıflatıcı 6 dB ve kazanç üst sınırı; ya da ZKL-1R5+, 6 dB |
| −1 dBm'in altı | Bu adayların hiçbiri yetmez; birlikte yeniden bakarız |

**ZKL-1R5+ ne zaman tercih edilir.** 1 GHz dolayında ölçmek istenirse, B210 verici olacaksa ya da
Kademe 2'de sürücü olarak da kullanılacaksa. Bedeli: iki kat fiyat, belirsiz teslim süresi,
+21 dBm çıkış (50 dB zayıflatma ve daha çok dikkat), 40 dB kazanç yüzünden yalıtıma duyarlılık.

**2 GHz şart mı.** Çalışmanın senaryosu 2 GHz'tir, ama bu ölçüm taşıyıcıya değil zarfa ve sıkışma
eğrisine bakar; 450 MHz ya da 1 GHz sonucu değiştirmez. 2 GHz istenirse uygun fiyatlı tek aday
ZX60-63GLN+'dır; kazancı doğrulanamadı ve radyodan en çok gücü o ister.

**Taşıyıcı seçimi.** Radyonun referans frekansının tam katlarından kaçının (Analog Devices, tam
katta verici hata vektörünün 8 dB kötüleştiğini bildiriyor) **[Ö]**.

### 3.3 Yükselteçle birlikte gerekenler

- **DC güç kaynağı, akım sınırlı:** ZFL-500LN+ için 15 V (en çok 17 V), ZKL-1R5+ için 12 V
  (en çok 13 V) **[Ö]**. Laboratuvarda yoksa söyleyin.
- **Besleme bağlantısı.** ZFL gövdelerinde besleme bir lehim ucundan verilir (bellekten,
  doğrulanmadı **[?]**); fotoğrafa bakın, gerekiyorsa tel ve lehim hazırlayın.

## 4. Aşama 2: AB sınıfı kart (isteğe bağlı, şimdi alınmasın)

E5 (DC akımının sinyal ailesine bağlılığı) ve daha gerçekçi bir yükselteç için gerekir.
Araştırmanın sonucu: bu kademe düşünülenden zor.

- **Her aday bir sürücü ister.** 1 dB sıkışma için giriş +4 … +16 dBm; tepeler +16 … +28 dBm
  **[H]**. Radyolar bunu veremez.
- **Tepe sürüş bazı kartların giriş sınırını aşıyor.**
- **Çıkış 1–2 W.** İlk zayıflatıcı 5 W olmalı (ör. BW-S30W5+, 77,96 USD **[Ö]**), toplam zayıflatma
  en az 55 dB.
- **Kartlardaki bağlayıcıların SMA olduğu doğrulanamadı** **[?]**.

| Kart | Frekans | Kazanç / 1 dB sıkışma | Giriş sınırı | Planlanan tepe sürüş **[H]** | Akım | Fiyat | Not |
|---|---|---|---|---|---|---|---|
| ADL5605-EVALZ (Analog Devices) | 943 MHz | 23 dB / +30,9 dBm | +20 dBm | +20,9 dBm (sınırın üstünde) | 307 mA; 30 dBm çıkışta 560 mA'dan fazla | ≈ 144–170 | Akımın sürüşle arttığına dair en iyi kanıt |
| ADL5606-EVALZ (Analog Devices) | 2140 MHz | 24,3 dB / +30,8 dBm | +18 dBm | +19,5 dBm (sınırın üstünde) | 362 mA | ≈ 138–171 | Bir forumda Pluto kalibrasyonuyla bozulan örnek |
| QPA9119-PCB2140 (Qorvo) | 2140 MHz | 17 dB / +27,2 dBm | +27 dBm | +23,2 dBm | 130 mA | ≈ 107–134 | Giriş payı var; +23 dBm temiz sürücü ister |
| TQP9111-PCB2140 (Qorvo) | 1,8–2,2 GHz | 29,8 dB / +32,5 dBm | +23 dBm | +15,7 dBm | 521–545 mA | ≈ 129–140 | En küçük sürücü; çıkış 2 W |

Hepsi **[Ö]**. Akımın sürüşle değişimi yalnızca ADL5605 için sayıyla görüldü; QPA9119 ve TQP9111
için görülmedi **[?]**.

Öneri: E1–E3 Kademe 1 ile bitsin, yöntem çalıştığı görülsün, sonra bu tabloya birlikte dönelim.
O zaman sorulacaklar: hangi frekans, sürücü ne olacak (ZKL-1R5+ bir aday), 5 W zayıflatıcı.

E5 için akım ölçer: Adafruit 5832 (INA228, 15 mΩ %0,1 şönt, 14,95 USD) **[Ö]**. Ortalama akımı
ölçer; sinyalin zarfını izleyemez.

## 5. Araçlar (isteğe bağlı)

Ölçüm oranlara dayanır; mutlak güç gerekmez. Bir araç yalnızca güvenlik için işe yarar: alıcıya
bağlamadan önce seviyenin beklenen yerde olduğunu görmek.

| Araç | Ne için | Değerler | Fiyat |
|---|---|---|---|
| Laboratuvardaki spektrum analizörü ya da güç ölçer | Seviye kontrolü | — | Varsa en iyi seçenek |
| tinySA Ultra (el tipi spektrum analizörü) | Kaba seviye ve harmonik kontrolü | 100 kHz–5,3 GHz; giriş en çok +6 dBm; doğruluk yaklaşık ±2 dB **[Ö]**, 2 GHz doğruluğu doğrulanamadı **[?]** | ≈ 139 |
| Mini-Circuits PWR-6GHS+ (USB güç algılayıcı) | Tek bir doğru mutlak güç ölçümü | 1 MHz–6 GHz; −30 … +20 dBm; yalnızca modülasyonsuz taşıyıcıyla **[Ö]** | 795 |

Öneri: satın almayın. Laboratuvarda bir analizör varsa bir kez kullanın; yoksa Bölüm 8'deki
açılış sırası yeter. Güç algılayıcı yükselteç çıkışına doğrudan bağlanmaz.

## 6. Radyo düzeni: üç seçenek

| Düzen | Yalıtım | Saatler | Yazılım | Durum |
|---|---|---|---|---|
| **(a) Tek B210:** verici A kanalının TX/RX kapısı, alıcı B kanalının RX2 kapısı | Bilinmiyor; ölçülecek | Ortak; sorun yok | Tek (UHD) | İlk denenecek |
| **(b) İki B210:** biri verici, biri alıcı | Sorun değil | Ayrı; frekans kaymasını analiz kestirir, örnekleme saati kaymasını **henüz düzeltmez** | Tek (UHD) | (a) yetmezse |
| **(c) Pluto verici, B210 alıcı** | Sorun değil | Ayrı ve daha uzak; düzeltme şart | İki (pyadi-iio ve UHD) | Yükselteç girişi için en güvenli |

(b) ve (c) için iki yol var:

- **Ortak 10 MHz referans.** B210'un harici 10 MHz girişi var (en çok +15 dBm) **[B]**. İki B210'a
  aynı kaynaktan referans verilirse saatler kilitlenir. Kaynak ve bölücü araştırılmadı.
- **Yazılımda düzeltme.** Analiz koduna örnekleme saati kayması kestirimi eklenir. Bu kod henüz
  yazılmadı; DEC-28'in kuralı gereği önce kuru provada sınanır.

Tek B210'da iki kanal birlikte kullanılınca saat hızı sınırının 30,72 MHz'e inip inmediği
(el kitabı bunu "çift kanal kipi" için söyler **[B]**) doğrulanmadı **[?]**. İnerse E3'ün
40 MS/s satırı bu düzende yapılamaz.

## 7. Radyo sınırları: ne doğrulandı

| Bilgi | Değer | Düzey |
|---|---|---|
| B210, herhangi bir RF girişine en çok | −15 dBm ("Never apply more than -15 dBm") | **[B]** UHD el kitabı kaynağı, 4.9 |
| B210, döngü bağlantısında en az zayıflatma | 30 dB | **[B]** aynı |
| B210, −15 dBm tepe mi ortalama mı | El kitabı söylemiyor; liste yanıtları çelişiyor. Tepe sayıyoruz | **[?]** |
| B210, TX/RX kapısı verici gücü | "en çok +20 dBm" (kapı tablosu; garanti edilen çıkış değil) | **[B]** |
| B210, verici çıkışı | "10 dBm'den fazla"; frekansa göre 7–18 dBm arası değerler bildiriliyor | **[Ö]**, **[?]** |
| B210, kazanç aralıkları | Verici 0–89,75 dB (0,25 dB adım), alıcı 0–76 dB (1 dB adım) | **[B]** sürücü kodu |
| B210, bant genişliği ve saat | 200 kHz–56 MHz; 5–61,44 MHz (çift kanalda 30,72 MHz) | **[B]** |
| B210, harici referans | 10 MHz girişi en çok +15 dBm; PPS 1,8–5 V | **[B]** |
| B210, RF kapılarında DC | Üretici değeri yok; bir kullanıcı seri 470 pF kondansatör bildiriyor | **[?]** |
| B210, verici–alıcı yalıtımı | 20 dB (bir kullanıcı ölçümü) ile 50 dB ve üstü (bir yanıt) arası | **[?]** |
| Pluto, döngü bağlantısı kuralı | Verici zayıflatması 10 dB'den az iken TX, RX'e bağlanmaz | **[B]** Analog Devices belgesi |
| Pluto, alıcı girişi | Kart için değer yok; yonga için +2,5 dBm tepe | **[Ö]** |
| Pluto, verici çıkışı | Başlık değeri 7 dBm; üretici grafiğinde 400 MHz'de ≈ 9,6, 2 GHz'de ≈ 8,0 dBm | **[Ö]** (grafik gözle okundu) |
| Pluto, aralık ve dönüştürücü | 325 MHz–3,8 GHz; 20 MHz'e kadar; 12 bit | **[B]** / **[Ö]** |
| Pluto, USB üzerinden kesintisiz akış | 4 MS/s'ye kadar; döngüsel verici arabelleği bundan etkilenmez | **[Ö]** |
| pyadi-iio öznitelik adları | `tx_cyclic_buffer`, `tx_hardwaregain_chan0`, `gain_control_mode_chan0`, `rx_hardwaregain_chan0`, `rx_buffer_size` | **[B]** kaynak kodu |
| pyadi-iio, alıcı kazancı | Yalnızca kip `manual` iken geçerli; örnek betik `slow_attack` kullanıyor | **[B]** |

## 8. Siparişten ve ilk açılıştan önce kontrol listesi

**Siparişten önce (aday, veri sayfasını açarak).**

- [ ] Seçilen yükseltecin kullanılacak frekanstaki kazancı ve 1 dB sıkışma noktası.
- [ ] En büyük giriş gücü (hasarsız) ve yüksüz çıkıştaki azaltma notu.
- [ ] Besleme gerilimi, akımı ve beslemenin nasıl bağlandığı.
- [ ] Zayıflatıcıların bağlayıcı yönü (erkek–dişi) ve güç değeri.
- [ ] Güncel fiyat, stok ve teslim süresi; Türkiye'ye gönderim.
- [ ] Sayılar bu belgedekinden farklıysa yazın: `uv run python scripts/c3_bench_levels.py
      --gain … --p1db … --pad … --max-input …` ile seviye planını yeniden hesaplarız.

**İlk açılışta (planın Bölüm 5'ine eklenenler).**

- [ ] 30 dB'lik zayıflatıcı yükselteç çıkışına takılır ve bir daha sökülmez.
- [ ] Yükselteç, çıkışı yüksüzken hiç beslenmez ve sürülmez.
- [ ] Radyo ayarlanırken (frekans, örnekleme hızı) yükseltecin beslemesi kapalıdır.
- [ ] Verici kazancı en düşükten başlar; kayıt betiğinde sabit bir üst sınır vardır.
- [ ] Alıcı kazancı elle ayarlanır; otomatik kazanç kapalıdır.
- [ ] Önce sızma testi: yükselteç yolu sökülü, iki kapı sonlandırılmış, verici planlanan
      seviyede. Alıcıda görülen seviye kaydedilir.

## 9. Elenen parçalar ve nedenleri

| Parça | Neden |
|---|---|
| Mini-Circuits ZX60-2534MA+, ZX60-2531MA+ | Kazanç ve bant çok uygun, ama hasarsız giriş yalnızca −15 dBm; planlanan tepeler bunu aşar **[Ö]** |
| Mini-Circuits ZKL-2+ | Tipik değerlerle 2–3,5 dB daha fazla sürüş ister **[Ö]** |
| Mini-Circuits ZKL-33ULN-S+ (1,5 GHz altında) | Giriş sınırı −10 … 0 dBm aralığında veriliyor; pay 6 dB'ye inebilir **[Ö]** |
| Mini-Circuits ZX60-53LN+, ZX60-V62+ | Doyum girişi 0 dBm dolayında; radyo süremez (plan 4.3) **[Ö]** |
| Pasternack PE15A1009, PE15A1041; Fairview SLNA-010-40-08-SMA, FMAM1009 | Teknik olarak uygun, fiyat 990–1610 USD ya da görülmedi **[Ö]** |
| ADL5324-EVALZ, ADL5320-EVALZ | Planlanan tepe sürüş giriş sınırını 5–8 dB aşar **[H]** |
| TQP7M9103, TQP7M9102 kartları | Üretimden kalkıyor (son alım 21 Aralık 2025) **[Ö]** |
| EVAL-CN0522-EBZ | Girişinde dar bantlı süzgeç; USB beslemesi akım ölçümünü zorlaştırır **[Ö]** |
| Mini-Circuits ZHL-2W-63-S+ | 28 V besleme; giriş hasar sınırı +7 dBm **[Ö]** |

## 10. Bilinmeyenler

- Hiçbir veri sayfası açılmadı. Tablo sütunları arama özetlerinde bazen karışık geldi.
- Hiçbir adayın doyum çıkış gücü veri sayfasından görülmedi; doyum, 1 dB sıkışma noktasından
  Rapp eğrisi (s = 2) varsayımıyla hesaplandı (+2,2 dB) **[H]**. Gerçek parça farklı olabilir.
- ZKL-1R5+ için +13 dBm giriş sınırı "+" ekli sürüm için doğrulanamadı.
- ZX60-63GLN+ için 2 GHz kazancı doğrulanamadı.
- Fiyatlar anlık görüntülerdir ve birbirini tutmuyor (aynı parça için %10–25 fark).
- B210'un gerçek çıkış gücü, temiz kaldığı seviye ve verici–alıcı yalıtımı ölçülmeden bilinemez.
- Yapılmamış yazılım işleri (ölçümden önce, kuru provayla): örnekleme saati kayması düzeltmesi,
  sızmanın yazılımda çıkarılması seçeneği, radyoları süren kayıt betikleri.

## 11. Kaynaklar

Açılan belgeler **[B]**:

- UHD el kitabı kaynağı, B200/B210 sayfası (4.6 ve 4.9 dalları):
  <https://raw.githubusercontent.com/EttusResearch/uhd/UHD-4.9/host/docs/usrp_b200.dox>
- UHD sürücü kodu, kazanç aralıkları:
  <https://raw.githubusercontent.com/EttusResearch/uhd/UHD-4.6/host/lib/include/uhdlib/usrp/common/ad9361_ctrl.hpp>
- Analog Devices, Pluto belgeleri (verici):
  <https://raw.githubusercontent.com/analogdevicesinc/documentation/main/docs/tools/pluto/users/transmit.rst>
- pyadi-iio kaynak kodu:
  <https://raw.githubusercontent.com/analogdevicesinc/pyadi-iio/main/adi/ad936x.py>,
  <https://raw.githubusercontent.com/analogdevicesinc/pyadi-iio/main/adi/rx_tx.py>

Arama özetlerinin gösterdiği, açılmayan belgeler **[Ö]**:

- ZFL-500LN+: <https://www.minicircuits.com/pdfs/ZFL-500LN+.pdf>
- ZKL-1R5+: <https://www.minicircuits.com/pages/s-params/ZKL-1R5+_VIEW.pdf>
- ZX60-63GLN+: <https://www.minicircuits.com/pdfs/ZX60-63GLN+.pdf>
- ZFL-1000LN+: <https://www.minicircuits.com/pages/s-params/ZFL-1000LN+_VIEW.pdf>
- ZX60-2534MA+: <https://www.minicircuits.com/pdfs/ZX60-2534MA+.pdf>
- VAT-10W2+, VAT-20W2+, VAT-30W2+: <https://www.minicircuits.com/pdfs/VAT-20W2+.pdf>,
  <https://www.mouser.com/datasheet/2/1030/VAT_10W2_2b-1701714.pdf>,
  <https://www.mouser.com/datasheet/2/1030/VAT_30W2_2b-1701717.pdf>
- ANNE-50+: <https://www.minicircuits.com/pdfs/ANNE-50+.pdf>
- BLK-18-S+: <https://www.minicircuits.com/pdfs/BLK-18-S+.pdf>
- K1-VAT+: <https://www.minicircuits.com/pdfs/K1-VAT+.pdf>
- BW-S30W5+: <https://www.digikey.com/en/products/detail/mini-circuits/BW-S30W5/16682761>
- ADL5605, ADL5606: <https://www.analog.com/media/en/technical-documentation/data-sheets/ADL5605.pdf>,
  <https://www.analog.com/media/en/technical-documentation/data-sheets/ADL5606.pdf>
- QPA9119-PCB2140: <https://www.rfmw.com/products/detail/qpa9119pcb2140-qorvo/604877/>
- TQP9111-PCB2140: <https://octopart.com/part/qorvo/TQP9111-PCB2140>
- Adafruit INA228: <https://learn.adafruit.com/adafruit-ina228-i2c-power-monitor/overview>
- PWR-6GHS+: <https://www.minicircuits.com/pdfs/PWR-6GHS+.pdf>
- B210 yalıtım tartışması (Ettus kullanıcı listesi):
  <https://lists.ettus.com/empathy/thread/HPOMDFJIQUI3KAXSJHHOHEV4OZGKKY7G>

## Ek A. Seviye planı çıktıları

Girdiler arama özetinden gelen tipik değerlerdir. "radio-max" radyonun temiz verdiği varsayılan
güç (B210 için 10, Pluto için 7 dBm), "radio-worst" verebileceği en yüksek güçtür (20 ve
10,4 dBm).

```text
ZFL-500LN+ (500 MHz: 27.89 dB, +8.01 dBm), B210 TX, pad 10 dB
  saturation output                                +10.2 dBm
  input for saturation                             -17.7 dBm
  probe at the amplifier input, mean / peak        -16.7 / -5.9 dBm
  radio port, peak                                 +4.1 dBm
  radio port, full-scale tone                      +8.3 dBm
  attenuation after the amplifier                  40 dB
  peak at the receiver port                        -29.8 dBm
  first attenuator, average power rating           at least 21 mW
  isolation needed, transmit port to receive port  52 dB
  WARNING: radio must deliver peaks of +4.1 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own
  WARNING: a wrong gain setting could put +10.0 dBm into the amplifier, above its maximum input
           (+5 dBm): use a larger pad or cap the gain

ZFL-500LN+, B210 TX, pad 6 dB
  saturation output                                +10.2 dBm
  input for saturation                             -17.7 dBm
  probe at the amplifier input, mean / peak        -16.7 / -5.9 dBm
  radio port, peak                                 +0.1 dBm
  radio port, full-scale tone                      +4.3 dBm
  attenuation after the amplifier                  40 dB
  peak at the receiver port                        -29.8 dBm
  first attenuator, average power rating           at least 21 mW
  isolation needed, transmit port to receive port  48 dB
  WARNING: radio must deliver peaks of +0.1 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own
  WARNING: a wrong gain setting could put +14.0 dBm into the amplifier, above its maximum input
           (+5 dBm): use a larger pad or cap the gain

ZFL-500LN+, Pluto TX, pad 10 dB
  saturation output                                +10.2 dBm
  input for saturation                             -17.7 dBm
  probe at the amplifier input, mean / peak        -16.7 / -5.9 dBm
  radio port, peak                                 +4.1 dBm
  radio port, full-scale tone                      +8.3 dBm
  attenuation after the amplifier                  40 dB
  peak at the receiver port                        -29.8 dBm
  first attenuator, average power rating           at least 21 mW
  isolation needed, transmit port to receive port  52 dB
  WARNING: radio must deliver peaks of +4.1 dBm: less than 10 dB below its maximum output (+7
           dBm), expect distortion of its own

ZKL-1R5+ (1010 MHz: 40.1 dB, +18.8 dBm), B210 TX, pad 10 dB
  saturation output                                +21.0 dBm
  input for saturation                             -19.1 dBm
  probe at the amplifier input, mean / peak        -18.1 / -7.3 dBm
  radio port, peak                                 +2.7 dBm
  radio port, full-scale tone                      +6.9 dBm
  attenuation after the amplifier                  50 dB
  peak at the receiver port                        -29.0 dBm
  first attenuator, average power rating           at least 250 mW
  isolation needed, transmit port to receive port  50 dB
  WARNING: radio must deliver peaks of +2.7 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own

ZKL-1R5+, Pluto TX, pad 6 dB
  saturation output                                +21.0 dBm
  input for saturation                             -19.1 dBm
  probe at the amplifier input, mean / peak        -18.1 / -7.3 dBm
  radio port, peak                                 -1.3 dBm
  radio port, full-scale tone                      +2.9 dBm
  attenuation after the amplifier                  50 dB
  peak at the receiver port                        -29.0 dBm
  first attenuator, average power rating           at least 250 mW
  isolation needed, transmit port to receive port  46 dB
  WARNING: radio must deliver peaks of -1.3 dBm: less than 10 dB below its maximum output (+7
           dBm), expect distortion of its own

ZX60-63GLN+ (2000 MHz: 30.93 dB unverified, +14.76 dBm), B210 TX, pad 10 dB
  saturation output                                +16.9 dBm
  input for saturation                             -14.0 dBm
  probe at the amplifier input, mean / peak        -13.0 / -2.2 dBm
  radio port, peak                                 +7.8 dBm
  radio port, full-scale tone                      +12.0 dBm
  attenuation after the amplifier                  50 dB
  peak at the receiver port                        -33.1 dBm
  first attenuator, average power rating           at least 99 mW
  isolation needed, transmit port to receive port  59 dB
  WARNING: radio must deliver peaks of +7.8 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own

ZX60-63GLN+, B210 TX, pad 6 dB
  saturation output                                +16.9 dBm
  input for saturation                             -14.0 dBm
  probe at the amplifier input, mean / peak        -13.0 / -2.2 dBm
  radio port, peak                                 +3.8 dBm
  radio port, full-scale tone                      +8.0 dBm
  attenuation after the amplifier                  50 dB
  peak at the receiver port                        -33.1 dBm
  first attenuator, average power rating           at least 99 mW
  isolation needed, transmit port to receive port  55 dB
  WARNING: radio must deliver peaks of +3.8 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own
  WARNING: a wrong gain setting could put +14.0 dBm into the amplifier, above its maximum input
           (+10 dBm): use a larger pad or cap the gain

ZFL-1000LN+ (872 MHz: 23.5 dB, +7.4 dBm), B210 TX, pad 10 dB
  saturation output                                +9.6 dBm
  input for saturation                             -13.9 dBm
  probe at the amplifier input, mean / peak        -12.9 / -2.1 dBm
  radio port, peak                                 +7.9 dBm
  radio port, full-scale tone                      +12.1 dBm
  attenuation after the amplifier                  40 dB
  peak at the receiver port                        -30.4 dBm
  first attenuator, average power rating           at least 18 mW
  isolation needed, transmit port to receive port  56 dB
  WARNING: radio must deliver peaks of +7.9 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own
  WARNING: a wrong gain setting could put +10.0 dBm into the amplifier, above its maximum input
           (+5 dBm): use a larger pad or cap the gain

ZFL-1000LN+, B210 TX, pad 6 dB
  saturation output                                +9.6 dBm
  input for saturation                             -13.9 dBm
  probe at the amplifier input, mean / peak        -12.9 / -2.1 dBm
  radio port, peak                                 +3.9 dBm
  radio port, full-scale tone                      +8.1 dBm
  attenuation after the amplifier                  40 dB
  peak at the receiver port                        -30.4 dBm
  first attenuator, average power rating           at least 18 mW
  isolation needed, transmit port to receive port  52 dB
  WARNING: radio must deliver peaks of +3.9 dBm: less than 10 dB below its maximum output (+10
           dBm), expect distortion of its own
  WARNING: a wrong gain setting could put +14.0 dBm into the amplifier, above its maximum input
           (+5 dBm): use a larger pad or cap the gain
```
