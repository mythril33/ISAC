# C3 — Sorular, kararlar ve kontrol listesi

Bu dosya adaya ve danışmana yöneliktir. Üç bölümü var: sizden beklenen kararlar (Bölüm 1), kendi gözünüzle
kontrol etmeniz gerekenler (Bölüm 2) ve bilinen zayıf noktalar (Bölüm 3). Yanıtlarınız karar kaydına
(`docs/thesis-audit/DECISION_LOG.md`) işlenecek; yanıtlanana kadar her maddede "şimdilik varsayılan" geçerlidir.

Sayılar bu dosyada tekrarlanmaz: `results/c3/RESULTS_NOTES.md` (yorum) ve `results/c3/RESULTS.md` (tablolar).

## 1. Kararlar

**Yanıtlar (22 Aralık 2026, DEC-32).** Aşağıdaki maddelerin metni soruların sorulduğu hâliyle duruyor;
adayın yanıtları şunlar:

| Soru | Yanıt |
|---|---|
| K1 | Birleşik tez: deneysel çekirdek + düzeltilmiş çalışma (benzetim bölümü) + isteğe bağlı 3GPP sınır tablosu. Gerekçe ve seçenekler: `OZGUNLUK.md`. |
| K2 | Benzetime tespit modeli eklenecek (yerde bistatik alıcı ve bir tespit ölçütü). |
| K3 | İki "eşit DC güç" tanımı yan yana raporlanacak. |
| K4 | Ana durum: S bandı, 20 MHz, 24 dB. İkinci durum: Ku bandı, 100 MHz, 16 dB (TS 38.108 V19.3.0, Tablo 6.6.3.2-2 ve 9.7.3.2a-2; aday belgeyi sağladı, asistan tabloları okudu). |
| K5 | Rapp modeli kalır; ölçülen yükseltecin eğrisiyle karşılaştırma yinelenecek. |
| K6 | 5 dB varsayım olarak kalır; 3 ve 7 dB duyarlılık noktaları eklenecek. |
| K7 | K1 ile karara bağlandı: deneysel ayak tezin çekirdeği. Donanım soruları açık. |
| K8 | Ölçümü beklemeyen, yalnızca benzetimle yayımlanabilir bir katkı aranacak. |
| K9 | Beyan yazılmayacak, metinlerde anılmayacak (DEC-33). Okuma düzeyi etiketleri kalır. |
| K10 | C1 paralel sürecek. Issue 7 sekiz kalemlik listeye göre güncellendi; 13 ve 16 açık kalıyor; PR 32 birleştirilmiş olduğu için değiştirilmedi (DEC-33). |


Her madde: soru, neden önemli, şimdilik varsayılan, yanıt değişirse ne değişir.

### K1. Ana bulgu beklenenden zayıf: C3 bu hâliyle tez konusu olarak sürsün mü? (danışmanla)

- **Bulgu.** Yayın sınırı altında, yükselteç modelini optimizasyona katan tasarım (D3), iyi ayarlanmış
  sıradan tasarıma (D2) göre düşük ve orta hızlarda ölçülebilir bir kazanç sağlamıyor; kazancın tavanı
  ispatlı bir üst sınırla (D1g) veriliyor. Sabit zarflı gönderimin (D4) üstünlüğü, yayın sınırının ona
  bıraktığı daha büyük çıkış gücünden geliyor; sıradan doğrusal tasarıma sert kırpma ve süzme eklenince
  (D2c) ana durumda aynı sonuca ulaşılıyor, yalnızca yüksek hızlarda D4 önde kalıyor. Yani D4'ün blok
  düzeyindeki eniyilemesi de az şey katıyor. Eşit DC güçte sonucun işareti, "eşit"in nasıl tanımlandığına
  bağlı. Ayrıntı ve sayılar: `RESULTS_NOTES.md`.
- **Neden önemli.** "Yeni tasarım X dB kazandırıyor" türünde bir sonuç yok. Elimizde olan: bir üst sınır, bir
  ortak model ve "hangi incelik işe yaramıyor, neden" sorusunun yanıtı: belirleyici olan ön kodlayıcının
  eniyilenmesi değil, zarfın biçimi ve onun izin verdiği çıkış gücü. Bu, yayımlanabilir ama daha mütevazı
  bir katkı.
- **Seçenekler.**
  - (a) Bu hâliyle sürdür; sonucu "sınır + olumsuz bulgu + açık kod" olarak sun.
  - (b) Kapsamı bulgunun gösterdiği yöne genişlet: dalga biçimi düzeyinde tasarım (tepe azaltmanın ön
    kodlamayla birlikte eniyilenmesi), CP-OFDM, ön bozma (predistortion), hatalı ya da kalibrasyonsuz elemanlar.
  - (c) Deneysel ayak ekle (K7): bulgunun dayandığı tek sayı, bir yükselteç ve bir SDR ile ölçülebilir.
  - (d) C1 ya da C13'e dön.
- **Şimdilik varsayılan.** (a). (c) için ölçüm planı yazıldı (22 Aralık, DEC-28): `EXPERIMENT_PLAN.md`.
  Ölçüm yapılmadı; K1 danışman bulguyu görene kadar açık.
- **Asistanın önerisi.** (a) ile (c)'nin birleşimi. Gerekçe: olumsuz bulgu sağlam (üst sınır ispatlı ve
  sayısal olarak sertifikalı), deneysel ayak danışmanın vurguladığı şey ve küçük.

### K2. Algılama ölçütü "aydınlatma" olarak kalsın mı? (danışmanla)

- **Durum.** Çalışma yalnızca algılama yönüne gönderilen gücü ölçüyor. Alıcı, hedef, parazit yankı, mesafe ya
  da Doppler işleme yok. FDD bir faydalı yükün kendi aşağı bağlantı bandında alıcısı olmadığı için tek
  konumlu (monostatik) yankı hiçbir yerde varsayılmadı.
- **Neden önemli.** Bir hakem "bu algılama değil, hüzme biçimlendirme" diyebilir.
- **Şimdilik varsayılan.** Aydınlatma; yerdeki alıcıda yankı gücünün ve güç akı yoğunluğunun bununla doğru
  orantılı olduğu belirtiliyor.
- **Yanıt değişirse.** Yerde iki konumlu (bistatik) bir alıcı ve bir tespit ya da kestirim ölçütü eklenir
  (yaklaşık 3–4 hafta); karşılaştırmaların sırası büyük olasılıkla değişmez, çünkü ölçüt aydınlatmada tekdüze.

### K3. "Eşit DC güç" hangi anlamda esas alınsın?

- **Durum.** İki tanım zıt işaret veriyor:
  - yükselteçler aynı kalır, ortalama DC güce sınır konur → dalgalı zarflı doğrusal tasarım öne geçer;
  - birim DC güç başına aydınlatma (yükselteçler tasarıma göre boyutlandırılır) → sabit zarf öne geçer.
- **Neden önemli.** Makalenin ikinci sorusunun yanıtı buna bağlı.
- **Şimdilik varsayılan.** İkisi de raporlanıyor, hiçbiri "asıl" ilan edilmiyor.
- **Sizden istenen.** Faydalı yük deneyiminizle: bir LEO dizisinde bağlayıcı kısıt hangisi? Yükseltecin tepe
  gücü mü (donanım sabit), ortalama DC güç mü (güneş paneli ve ısıl bütçe), ikisi birden mi?

### K4. Yayın sınırı: 24 dB sızıntı oranı ve 30 MHz taşıyıcı

- **Durum.** 24 dB değeri TS 38.108 V20.0.0 Tablo 6.6.3.2-2'den (LEO sınıfı) okundu. Tablo 3–20 MHz kanal
  genişliklerini kapsıyor; senaryo 30 MHz kullanıyor. Aynı belgenin bant dışı yayın maskesi (madde 6.6.4)
  modellenmedi. Ölçümümüz 3GPP tanımının yaklaşığı (kanal ve iki eşit genişlikli komşu).
- **Seçenekler.** (a) 30 MHz kalsın, ekstrapolasyon olduğu yazılsın; (b) taşıyıcı 20 MHz'e insin (sonuçlar
  normalize olduğu için eğriler değişmez, yalnızca watt cinsinden değerler ve bağlantı bütçesi değişir);
  (c) maske de modellensin.
- **Şimdilik varsayılan.** (a). Sınırın kendisi 18–45 dB arasında tarandı (`RESULTS.md`, "limit sweep").

### K5. Yükselteç modeli ve parametreleri

- **Durum.** Rapp modeli, düzgünlük `s = 2` (kaynaksız), `s = 3` (3GPP'de karasal baz istasyonu için emsal
  var) ve yumuşak sınırlayıcı. Faz bozulması (AM/PM) yok, bellek yok, bütün elemanlar özdeş.
- **Sizden istenen.** S bandında bir GaN katı hâl yükselteç için kamuya açık AM/AM ve AM/PM verisi biliyor
  musunuz (veri sayfası, makale, 3GPP katkısı)? Gizli ya da işverene ait veri kullanmayın.
- **Yanıt değişirse.** Model parametreleri değişir, deneyler yeniden koşar (yaklaşık 2 saat); AM/PM eklenmesi
  yükselteç istatistiği kodunu etkilemez (genel `G(|x|²)` karmaşık olabilir), testleri etkiler.

### K6. `P_sat` eşlemesi

- **Durum.** Eleman başına doyum gücü, 3GPP EIRP yoğunluğunu tek hüzmeyle veren güç × 5 dB referans geri
  çekme olarak alındı. 5 dB yalnızca TR 38.821 Set-1 tablosunda, köşeli parantez içinde geçiyor.
- **Neden önemli.** Bütün eğriler `P_sat`'a göre normalize; bu varsayım eğrilerin biçimini değil, hangi
  senaryonun "gürültü sınırlı", hangisinin "bozulma sınırlı" olduğunu değiştirir.
- **Şimdilik varsayılan.** Olduğu gibi; `PARAMETERS.md` içinde "varsayım" olarak işaretli.

### K7. Deneysel ayak eklensin mi? (danışmanla)

- **Fikir.** Bulgunun dayandığı sayı, aynı sızıntı sınırında iki sinyal ailesinin izin verilen çıkış gücü
  oranı. Bu, tek zincirde ölçülebilir: bir USRP B210 ya da ADALM-Pluto, bir güç yükselteci, bir zayıflatıcı
  ve ikinci cihazla (ya da aynı cihazın alıcısıyla) spektrum ölçümü. Üç sinyal üretilir (Gauss benzeri,
  kırpılmış ve süzülmüş, sabit zarflı), her biri için sızıntı oranı sınırda tutulacak şekilde sürüş artırılır
  ve çıkış gücü ile DC akım ölçülür.
- **Ne kazandırır.** Model varsayımlarından (Rapp, B sınıfı DC yasası) bağımsız bir doğrulama ve danışmanın
  istediği deneysel bileşen. Dizi gerekmez.
- **Ne gerekir.** Doğrusal olmayan bölgeye sürülebilecek bir yükselteç (grupta var mı?), 30 dB zayıflatıcı,
  DC akım ölçümü. SDR'ın kendi doğrusallığı sınır olabilir; önce o ölçülür.
- **Durum (22 Aralık 2026, DEC-28).** Planlandı, ölçülmedi. Plan: `EXPERIMENT_PLAN.md`. Analiz kodu
  (`src/satisac/bench.py`) yazıldı ve benzetilmiş kayıtlarla sınandı (`results/c3/bench_dryrun.md`).
- **Kuru provanın gösterdiği iki şey.**
  - Tezgâhta ölçülecek oran yaklaşık 2,0 dB; tasarım modelinin sembol düzeyindeki 2,37 dB'si değil. Fark,
    sabit zarflı sinyalin darbe biçimlendirmeden sonra zarfının bozulmasından geliyor. Bu oran yükselteç
    eğrisinin biçimine neredeyse bağlı değil (Rapp s = 1 … 5, sert sınırlayıcı: 2,0–2,2 dB).
  - Sert kırpılmış Gauss sinyali sabit zarflı sinyalden biraz fazla güç çıkarabiliyor (0,3 dB), ama bant
    içi kalitesi yaklaşık 16 dB daha kötü. Ölçüm yalnızca gücü değil (güç, bant içi kalite) çiftini
    raporlamalı.
- **Parça listesi önerisi (22 Aralık 2026, DEC-29).** `PARTS_LIST.md`. Üç aşamalı alım öneriliyor: önce
  zayıflatıcılar, sonlandırıcılar ve kablolar; yükselteç, radyonun tek başına ölçümünden (Adım 1) sonra;
  AB sınıfı kart şimdilik değil. Parça değerleri ve fiyatlar arama özetlerindendir; veri sayfalarını siz
  açıp doğrulayacaksınız. Araştırma, verici–alıcı yalıtımının tek radyoda yetmeyebileceğini gösterdi;
  ilk ölçüm bu olacak.
- **Sizden beklenen.** `EXPERIMENT_PLAN.md` Bölüm 13: dört karar (yükselteç, yardımcı parçalar, yazılım,
  kapsam) ve yedi kontrol; `PARTS_LIST.md` Bölüm 8'deki sipariş öncesi kontrol listesi.
- **Şimdilik varsayılan.** Ölçüme, donanım yanıtlarınız ve danışmanın onayı gelmeden başlanmaz.

### K8. Yayın hedefi ve biçimi (danışmanla)

- Makale taslağı (`paper/paper.pdf`) bir mektup ya da konferans bildirisi boyutunda. Olumsuz bulguyu öne
  çıkaran bir başlık mı, sınırı öne çıkaran bir başlık mı? Hedef dergi ya da konferans?
- Taslaktaki "ilgili çalışmalar" bölümü, ajanların çoğunu özet ya da kısmi metin düzeyinde okuduğu
  kaynaklara dayanıyor. Siz tam metin okumadan hiçbir yere gönderilmemeli.

### K9. Yapay zekâ kullanımının beyanı (danışmanla)

- Tanım, kod, testler, deneyler, belgeler ve makale taslağı asistan tarafından yazıldı. Kurumun ve hedef
  yayının politikası ne istiyor? Bu soru danışman görüşmesinin kayıt formunda da açık duruyor.

### K10. Önceki açık sorular (C1 dönemi)

- 13 ve 16 numaralı issue'lar açık kalsın mı (öneri: kalsın)?
- 7 numaralı issue'nun başlığı ve listesi sekiz kalemlik okuma listesine göre güncellensin mi?
- 32 numaralı birleştirme isteğinin açıklaması güncellensin mi? (Bu dal artık C3 çalışmasını da içeriyor.)
- C1 çalışması (kod ve okuma listesi) beklemeye mi alındı, yoksa paralel mi sürecek?

## 2. Kontrol listesi

Sıra önem sırasıdır. Her maddeyi bitirince yanına tarih yazın; bulduğunuz her tutarsızlığı iletin.

| # | Ne | Nerede | Nasıl | Süre |
|---|---|---|---|---|
| 1 | Önerme 1'in ispatı | `FORMULATION.md` Bölüm 4 | Adım adım elle izleyin: `R_y − Σ v_k v_k^H ⪰ 0` neden doğru, ideal modeldeki SINR neden SINDR'a eşit | 45 dk |
| 2 | 24 dB sızıntı sınırı | TS 38.108 V20.0.0, Tablo 6.6.3.2-2 | Belgeyi 3GPP sitesinden açın, tabloyu ve kapsadığı kanal genişliklerini okuyun | 20 dk |
| 3 | 3GPP senaryo parametreleri | `PARAMETERS.md`; TR 38.821 Tablo 6.1.1.1-1 ve -2 | EIRP yoğunluğu, anten kazancı, G/T değerlerini kaynakla karşılaştırın | 30 dk |
| 4 | Bağlantı bütçesi | `PARAMETERS.md`, "link budget"; `tests/test_satisac_link.py` | Bir satırı elle hesaplayın (600 km, 2 GHz, 30 MHz) | 30 dk |
| 5 | Yükselteç serisi | `FORMULATION.md` 3.3; Demir ve Björnson 2021 | Bussgang kazancı formülünü kaynaktakiyle karşılaştırın | 45 dk |
| 6 | Bir çalışma noktasını yeniden üretin | aşağıdaki komut | Çıktıyı `RESULTS.md` içindeki ilgili satırla karşılaştırın | 15 dk |
| 7 | Testler | `uv run pytest tests/test_satisac_*.py` | Hepsi geçmeli; süre yaklaşık bir dakika | 5 dk |
| 8 | Şekiller | `results/c3/*.png` | İçi boş işaretler sızıntı sınırını tutmayan noktalardır; eksen ve birimler anlamlı mı | 30 dk |
| 8b | D2c'nin seçtiği noktalar | `RESULTS.md`, "Operating points chosen for D2c" | Kırpma düzeyi −6 dB (ızgaranın kenarı) olan satırları ve tepe-ortalama oranını okuyun; "sert kırpma neredeyse sabit zarf verir" yorumu size makul geliyor mu | 20 dk |
| 9 | En yakın çalışmalar | `LITERATURE.md` Bölüm 5 | Tam metin okuyun; her biri için "C3'ün yaptığını yapıyor mu?" sorusunu yanıtlayın | 15–20 saat |
| 10 | Sınırlılıklar | `FORMULATION.md` Bölüm 8 | Deneyiminize göre gerçek dışı bulduğunuz varsayımı işaretleyin | 30 dk |

Madde 6 için komut (ana senaryoda tek nokta, yaklaşık bir dakika):

```bash
uv run python -c "
from satisac import pa, scenarios, study
scn = scenarios.build('s8_nadir', pa.Rapp(2.0), n_users=4)
rec = study.point(scn, 0.54, limits=study.drive_limits(scn.amp, 24.0))
for name, r in rec['designs'].items():
    if r.get('feasible') and 'gs' in r:
        print(name, round(float(r['gs']), 4), round(float(r['min_rate']), 3))
"
```

Madde 9 için okuma sırası (hepsi `LITERATURE.md` içinde künyeleriyle):

1. Zhang vd. 2026 (arXiv 2507.14018): bozulma-farkında ISAC hüzme tasarımı. En yakın çalışma.
2. Mollén, Larsson, Eriksson 2016 (arXiv 1510.01397): sabit zarf ile doğrusal ön kodlamanın tüketilen güç
   karşılaştırması. İkinci sorumuzun algılamasız, karasal hâli.
3. Qureshi vd. 2026 (arXiv 2610.26153): LEO için eleman başına Rapp modeli. Yayın sınırına dayalı bir sürüş
   sınırı kullanıyorlar mı?
4. Chukkapalli vd. 2025: SINDR kısıtı altında aydınlatma eniyilemesi (yalnızca özeti okundu).
5. M. Zhang vd. 2026 (J. Microwaves): zincir başına "çalışma bölgesi" kısıtı (yalnızca özeti okundu).
6. Tsinos vd. 2020: uydu için sabit zarflı ön kodlama (yalnızca özeti okundu).
7. Xiao vd. 2024: başlığına göre çok hüzmeli uyduda bozulma-farkında hüzme tasarımı (hiç okunmadı).
8. Aghdam vd. 2020 (arXiv 2012.13337), Dong ve Akan 2026, R. Liu vd. 2021, Yin ve Clerckx 2022.

## 3. Bilinen zayıf noktalar (hakem ya da danışman soracaktır)

- **Tasarımlar sembol hızında yapılıyor.** Yayın sınırı, tek eleman sinyalinden türetilen bir sürüş sınırı
  olarak giriyor; dizi sinyalinde ölçülüyor ama kısıt olarak konmuyor. Yalnızca D2c dalga biçimi düzeyinde
  aranıyor.
- **Karşılaştırma tam simetrik değil.** D2c'nin sızıntı oranı ölçülerek sınırlanıyor; D2, D3 ve D4'ünki
  sürüş sınırı üzerinden. D4, bir bloğun bütün sembollerini önceden bilir ve blok başına bir eniyileme
  ister; gerçek zamanlı bir yöntem değildir.
- **D2c bir ızgara araması ve kenarda duruyor.** Düşük ve orta hızlarda seçilen kırpma düzeyi ızgaranın en
  sert değeri; daha sert kırpma denenmedi. D2c noktaları bir simge bloğunda kabul edilip başka bir blokta
  raporlanıyor; raporlama bloğunda birkaç düşük hızlı nokta sızıntı sınırını yarım desibele kadar kaçırıyor
  (sayılar `RESULTS_NOTES.md`, B4). "D2c, D4'e yetişiyor" bulgusu orta hızlarda sınırı tutan noktalara
  dayanıyor; düşük hız ucunda biraz iyimser.
- **D3 ve D4 için küresel eniyilik yok.** İkisi de durağan nokta. D3 için bu önemli değil, çünkü üst sınır
  (D1g) kazancı zaten sınırlıyor; D4 için önemli: daha iyi bir D4 bulunabilir.
- **Tek taşıyıcı.** 3GPP aşağı bağlantısı CP-OFDM kullanır; Gauss benzeri zarf varsayımı OFDM için daha da
  uygundur, ama sabit zarf OFDM ile bağdaşmaz. Bu, D4'ün pratikteki yerini sınırlar.
- **Kullanıcı sayısı az, kanal görüş hattı.** Dört kullanıcı (iki ve yedi ile birer deneme). Bozulmanın
  yöne bağlılığı tam da bu yüzden önemli; çok kullanıcılı karasal sonuçlar buraya taşınamaz.
- **Bağımsız inceleme eksik.** Tanım üç ajan tarafından eleştirildi ve yanıtlandı; kodun ve sonuçların son
  hâli için planlanan altı mercekli inceleme kullanım sınırı yüzünden çalışmadı. Asistanın kendi
  kontrolleri `VALIDATION.md` içinde.
- **Özgünlük geçici.** Literatür notları iki arama arayüzüne dayanıyor; çoğu çalışma kısmen ya da özet
  düzeyinde okundu; aday hiçbirini okumadı.
