# C3 deneyi: Ocak 2027 ortasına kadar sipariş özeti

25 Aralık 2026. Hiçbir şey sipariş edilmedi, hiçbir şey ölçülmedi. Kaynaklar: [`PARTS_LIST.md`](PARTS_LIST.md) (liste),
[`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md) Bölüm 4 ve 5 (plan), `scripts/c3_bench_levels.py` (hesap). Kararlar:
DEC-28, DEC-29, DEC-51.

**Kapsam (DEC-51; danışmanla kesinleşecek).** Bir küçük yükselteç. E1: aynı sızıntı sınırında iki sinyal ailesinin
güç oranı. E2: kırpılmış sinyalin gücü. E3: ölçülen eğriyle öngörü, tek ek örnekleme hızıyla. Yankı bölümü yazılımla
yapılır; ona parça alınmaz. Dizi öykünmesi (E4) ve akım ölçümü (E5) yok.

**Kısa yanıt.** Ocak ortasına kadar yalnızca zayıflatıcı, sonlandırıcı ve kablo sipariş edilir. Yükseltecin adayı
seçilir ve veri sayfası okunur, ama **siparişi Adım 1'i bekler** (Adım 1: radyo tek başına, yükselteçsiz ölçüm). Hangi
yükseltecin uyduğunu Adım 1'in iki sonucu belirler: radyonun temiz verdiği tepe güç ve radyonun içindeki yalıtım.

*Terimler.* dB: güç oranı. dBm: 1 miliwatt'a göre güç. RF: radyo frekansı. DC: doğru akım. SMA: küçük vidalı RF
bağlayıcısı. P1: kazancın 1 dB düştüğü çıkış gücü. Doyum: yükseltecin verebildiği en yüksek çıkış. Sızıntı oranı: kanal
içi gücün komşu kanala sızan güce oranı. Yalıtım: vericinin radyo içinden alıcıya ulaşırken uğradığı zayıflama. Süpürme:
gücün adım adım artırılarak ölçülmesi. B210 ve Pluto: eldeki yazılım tabanlı radyolar (ikişer adet). ZFL ve ZKL:
ZFL-500LN+ ve ZKL-1R5+ yükselteçleri.
İşaretler: **[B]** kaynağı açılıp okundu, **[Ö]** arama özeti, **[H]** hesabımız, **[?]** doğrulanamadı.

**Ocak ortasına kadar verilecek kararlar.** (1) Daraltılmış kapsam danışmanla onaylandı mı? (2) Hangi pasif parçalar
alınacak? (3) Yükselteç adayı ve taşıyıcı: ZFL, 450 MHz dolayı mı; ZKL, 1 GHz dolayı mı? (4) İki kapının tarihleri.

## (a) Önce laboratuvarda sorulacaklar

- [ ] Kullanılabilecek küçük bir yükselteç var mı? Modeli ne? (Varsa önce o değerlendirilir.)
- [ ] **Güç ölçer ya da spektrum analizörü var mı?** 450 MHz ve 1 GHz'i ölçer mi, girişine en çok kaç dBm verilir?
      Verici kazancının güvenli üst sınırı bununla bulunur. Yoksa plan Bölüm 5, kural 9'daki tarama gerekir; o da en
      az 45 dB yalıtım ister.
- [ ] Zayıflatıcılar: 30, 20, 10, 10 ve 6 dB var mı? Her birinin gücü (watt) ve frekans aralığı ne?
- [ ] 50 Ω sonlandırıcı (4) ve kısa SMA kablo (4) var mı? Sağlamlıkları denetlendi mi?
- [ ] DC güç kaynağı: 15 V ve 12 V verir mi, akım sınırı ve akım göstergesi var mı?
- [ ] Bağlayıcı türleri: radyolar ve ölçü aletleri SMA mı, başka tür mü; erkek mi, dişi mi? Listede dönüştürücü yok.
- [ ] Lehim yapılabilir mi? (ZFL gövdesinde besleme lehim ucundan olabilir **[?]**.)
- [ ] Kablolu RF ölçümü için kural ya da izin var mı? Bütçe ve sipariş yolu ne?

## (b) En küçük sipariş tablosu

Laboratuvarda bulunan parça listeden düşer. Üretici yazmıyorsa Mini-Circuits'tir; hepsi 50 Ω, SMA. Fiyatlar tarihi belli
olmayan dolar listelemeleridir **[Ö]**; kargo ve vergi hariçtir.

| Parça, adet | Gereken özellik | Neden | Tercih | Alternatif | Doğrulanmamış |
|---|---|---|---|---|---|
| 30 dB zayıflatıcı, 1 | 2 W | Yükselteç çıkışında durur, hiç sökülmez | VAT-30W2+ (28,04 GBP) | Pasternack PE7091-30 | Değer, güç, yön |
| 20 dB zayıflatıcı, 1 | DC–6 GHz | İlk açılıştaki ek pay; ZKL'de ikinci zayıflatıcı | VAT-20W2+ (45,01) | Listede ayrı parça yok; K1-VAT+ takımında bir adet, 1 W | Aynı |
| 10 dB zayıflatıcı, 2 | En az 0,1 W **[H]** | Biri yükselteç girişinde, biri çıkışta | VAT-10W2+ (33,28) | Aynı takımda yalnız bir adet | Aynı |
| 6 dB zayıflatıcı, 1 | En az 0,1 W **[H]** | Radyo 0 dBm dolayında temizse girişte | Parça numarası aranmadı | K1-VAT+ takımı | Parça, güç, fiyat |
| Sonlandırıcı, 4 | 50 Ω, 1 W | Açık kapılar; yalıtım testi | ANNE-50+ (17,96) | Listede yok | Güç, yön |
| Kısa kablo, 4 | SMA erkek–erkek | Bağlantılar | 086-6SM+ | 086-12SM+ | Kayıp, fiyat |
| **Yükselteç, 1 (Adım 1'den sonra)** | (c)'deki sayılar | Ölçülecek aygıt | **ZFL-500LN+**, 450 MHz dolayı (133,50–150,61) | **ZKL-1R5+**, 1 GHz dolayı (296,38) | Bütün değerleri |

- Fiyatı görülen pasif parçalar (20 dB, 2 × 10 dB, 4 sonlandırıcı): 183,41 dolar **[Ö]**.
- 3 dB zayıflatıcı ve DC blok (BLK-18-S+) listede var. Bu özetteki düzenler 3 dB'yi kullanmaz. DC blok, yalnızca yükselteç
  çıkışında DC olmadığı doğrulanamazsa alınır.
- DC kaynağı laboratuvardan beklenir; listede parça numarası yok.
- Plan önce tek B210'u dener. Yalıtım yetmezse iki radyo gerekir; o da ortak 10 MHz referans ya da henüz yazılmamış iki
  yazılım düzeltmesi ister. Bunun için şimdi parça alınmaz.

**Seviye planı [H]** (B210 verici; girdiler **[Ö]**, varsayılan doyum eğrisi: Rapp modeli, s = 2):

| | ZFL-500LN+, girişte 10 / 6 dB | ZKL-1R5+, girişte 10 / 6 dB |
|---|---|---|
| Girdi: kazanç; P1; giriş sınırı | 27,89 dB; +8,01 dBm; +5 dBm | 40,1 dB; +18,8 dBm; +13 dBm **[?]** |
| Radyodan istenen tepe | +4,2 / +0,2 dBm | +2,8 / −1,2 dBm |
| Verici kapısında tam ölçekli ton: planlanan | +8,3 / +4,3 dBm | +6,9 / +2,9 dBm |
| Verici kapısında tam ölçekli ton: en çok | +12 / +8 dBm | +20 / +16 dBm |
| Yanlış kazanç ayarında yükselteç girişine gelebilen | +10 / +14 dBm: **sınırı aşar** | +10 / +14 dBm: 6 dB ile **aşar** |
| Doyum çıkışı; çıkıştan alıcıya zayıflatma | +10,2 dBm; 40 dB (ilk açılışta 50) | +21,0 dBm; 50 dB (ilk açılışta 60) |
| Alıcıda tepe | −29,8 dBm | −29,0 dBm |
| Gereken yalıtım | 52 / 48 dB | 50 / 46 dB |

## (c) Kontrol ve sipariş sırası

**Veri sayfasında okunacak sayılar.** Hiçbir veri sayfası açılmadı. Eşikler öteki girdiler tablodaki gibi kalırsa geçerlidir
**[H]**; bir sayı farklıysa betik yeniden çalıştırılır.

| Okunacak | Karar nerede değişir |
|---|---|
| Çalışma frekansında kazanç ve P1 (ZFL'nin değeri yalnızca 500 MHz için görüldü) | Kazanç − P1 farkı şimdi 19,9 (ZFL) ve 21,3 (ZKL). Her 1 dB azalma radyodan 1 dB fazla ister; 17,2'nin altında planın ölçütü tutmaz, aday düşer |
| P1'in kendisi | ZFL'de +13,3, ZKL'de +23,3 dBm'i aşarsa çıkışa 10 dB daha gerekir |
| En büyük giriş (hasarsız); beslemesizken ve çıkış yüksüzken | ZFL: +1,3 dBm'in altındaysa plan sığmaz, aday düşer. ZKL: +13'ün altındaysa 10 dB ile de kazanca üst sınır gerekir; +10'un altındaysa yanlış ayar onu da bozabilir |
| Doyum çıkışı (hiçbir adayda görülmedi) | ZFL: +13,9 dBm'i aşarsa planlanan tam ölçekli ton üst sınırı geçer, sayısal seviye yeniden ayarlanır; +15,5'i aşarsa 50 dB gerekir. ZKL: +25,5'i aşarsa 60 dB gerekir |
| Besleme | ZFL 15 V (en çok 17), 60 mA; ZKL 12 V (en çok 13), 115 mA **[Ö]**. Kaynak vermiyorsa seçim değişir |
| Zayıflatıcıların gücü, yönü, sapması | 30 dB'lik parça doyumun iki katını taşımalı: 21 mW (ZFL), 250 mW (ZKL) **[H]** |

**Sıra.** Bütün tarihler **öneridir**; kapı tarihlerini DEC-51 açık bıraktı.

1. *8 Ocak'a kadar:* (a) listesi; danışmanla kapsam, bütçe ve kapı tarihleri.
2. *12 Ocak'a kadar:* pasif parçaların ve iki yükseltecin veri sayfaları; stok, teslim süresi, Türkiye'ye gönderim.
3. *15 Ocak'a kadar:* pasif parçaların siparişi. Yükselteç için yalnızca aday ve taşıyıcı frekansı seçilir.
4. *Parçalar gelince Adım 1.* **Radyo kapısı**, sızıntı oranı en az 34 dB ve yeterli yalıtım: öneri 15 Mart ya da 15 Nisan.
5. *Yükselteç siparişi,* radyonun temiz tepe gücüne ve girişteki zayıflatıcıya göre: +4 dBm ve üstü: ZFL, 10 dB. +3 dolayı:
   ZKL, 10 dB. 0 dolayı: ZFL, 6 dB (ikinci yol ZKL, 6 dB). −1'in altı: ikisi de olmaz. "Temiz", sızıntı oranının en az 40 dB
   olmasıdır. Yalnızca 34 dB tutuyorsa yükselteç yine alınabilir, ama 30 dB sınırındaki sonuçlar hükme girmez.
   Öneri: siparişten önce en yakın beş çalışma okunmuş ve özgünlük kararı verilmiş olsun.
6. **Süpürme kapısı**, yükselteçle yapılan ilk süpürme: öneri 15 Mayıs ya da 30 Haziran.

- Yeni karar verilene kadar eski tarihler (3 Şubat ve 17 Mart) geçerlidir (`TAKVIM_VE_YAYIN.md`, A.4 ve A.7).
- 15 Mart / 15 Mayıs çifti Ocak ortası siparişle dardır: o tahmin siparişten sonra 10 ve 18 hafta ister; bu 26 Mart ve
  21 Mayıs eder.
- **Teslim süresi riski.** Bir liste ZKL için 14 hafta gösteriyor **[Ö]**. 15 Nisan'da sipariş edilirse 22 Temmuz'da gelir ve
  30 Haziran'ı kaçırır; yetişmesi için en geç 24 Mart gerekir. Süreyi Ocak'ta sorun. Yükselteci Ocak'ta almak bu riski
  azaltır, ama DEC-29 bunu seçmedi: uymayan parça alınabilir.
- Ek örnekleme hızı siparişi etkilemez, ama ölçümden önce seçilir. Kabul eşikleri değişmez.

## (d) Radyoyu ya da yükselteci bozabilecek üç nokta

1. **Alıcıya fazla güç.** B210'un hiçbir RF girişine −15 dBm'den fazlası verilmez **[B]**. Adım 1'de en az 40 dB takılır; 30 dB
   yetmez. Zayıflatıcı, radyonun *içinden* sızan güce karşı korumaz: yalıtım ölçülene kadar verici kapısı −20 dBm'i geçmez.
   Sonraki sınır "yalıtım eksi 25" dBm'dir (yalıtım 45 dB ise +20 dBm). Yükselteç takılınca toplam zayıflatma, DC verilmeden
   önce plana karşı denetlenir.
2. **Yükselteç girişine fazla güç.** B210'un kapı sınırı +20 dBm'dir **[B]**; 10 dB'den sonra +10 dBm kalır, ZFL'nin sınırı
   +5'tir **[Ö]**. Betikteki kazanç üst sınırı Adım 1'de ölçülür ve girişteki zayıflatıcı ya da yükselteç değişince
   RF açılmadan yenilenir. Radyo ayarlanırken verici yolu yükselteçten sökülür ve sonlandırılır; DC'yi kesmek yetmez.
   Güç ölçer yoksa ve yerine tarama da yapılamıyorsa ZFL yalnızca 16 dB (10 + 6) ile bağlanır; bu da radyodan +10,2 dBm tepe ister **[H]** ve ölçüme uymaz.
3. **Yüksüz yükselteç çıkışı.** 30 dB'lik zayıflatıcı takılı değilken yükselteç ne beslenir ne sürülür. ZFL'nin giriş sınırı
   yüksüzken −15 dBm'e iner **[Ö]**. Sıra: zayıflatıcı ve kablolar, denetim, DC (akım sınırlı), en son RF. Kapatırken tersi.

Tam kurallar: plan Bölüm 5. Açılış listesi: `PARTS_LIST.md` Bölüm 8.
