# Literatür ön okuması — Aralık 2026

> **Durum.** Taslak, 9 Aralık 2026. Çürütme katmanı sürüyor: on doğrulayıcı ajandan üçü bitti (Bölüm 6). Belge, doğrulayıcılar bittikçe güncellenir.
>
> **Kimin için.** Aday için K2 kapısında başlangıç noktası, danışman paketi için de özgünlük bölümünün (Belge A §6) dayanağı. Bu, asistanın ön okumasıdır ve adayın okumasının yerine geçmez. Tezde bir kaynağa atıf yapılmadan önce aday ilgili bölümü kendisi okur. **K2 kararı adayındır.**

## Özet

- **Kapsam.** 21 okuma kaydının tamamı tam metinden okundu (A düzeyi). Kayıtlar 27 künyeye dayanıyor: 18 makale, bildiri ve tez ile 9 3GPP belgesi. Bir istisna var: MIT tezinin (Morrison 2025) yalnızca özeti okunabildi (B düzeyi).
- **Alıntılar kaynakta var.** Okuyucuların 168 alıntısının hepsi kaynak metinde bulundu. Bunlardan 44 iddia ayrıca elle, bağlamıyla okundu; hepsi destekleniyor.
- **Tam kapsama ya da çelişki yok.** Okuyucu hükümlerine göre hiçbir kaynak bir hedefi ya da hipotezi tam kapsamıyor, hiçbiri bir hipotezle çelişmiyor. Çürütme katmanı sürüyor.
- **G4 en çok daralan hedef.** Bachl, Lei ve Nabeel (2026), SSB'nin gerçek yapısından ölçüm varyansı türetiyor ve saat sapmasıyla kaymasını da içeren çok epoklu bir CRB'yi Monte Carlo ile doğruluyor. Doğrulayıcı bu kaynağın G4 için tehdidini "orta-yüksek" buldu. "G4'ün çoğu kapsanmış" ifademizi ise abartılı saydı. Açık kalanlar şunlar:
  - eşik etkisi ve PBCH çözme eşiği;
  - gerçekçi bağ bütçesi;
  - dalga biçimi düzeyinde ulaşılabilirlik;
  - yörünge ve saat nuisance'larıyla etkileşim.

  Tezin N0 aşaması bu yüzden katkı sayılmaz; "önceki N0 türü çalışma" olarak atıf alır.
- **G1 kısmen kapsanmış, ama "harita" olarak ayakta.**
  - Emenonye, Dhillon ve Buehrer tanımlanabilirliği FIM'in pozitif tanımlılığıyla veriyor. Yörünge hatası, önsel kullanımı ve koşul sayısı analizi yok.
  - Asistanın kontrolüne göre makalenin "tek uydu, dört zaman dilimi" sonucu fiziksel olmayan bir geometriye dayanıyor. Gerçek bir geçişte koşul sayısı gecikme için 1e8–1e12, Doppler için 1e5–1e9 mertebesinde (Bölüm 5.1).
  - Ayrıca yörünge hataları serbest bırakılırsa kullanıcı ile tüm uyduların ortak katı dönmesi de ölçümleri değiştirmez. Bu yüzden harita önselsiz durumda hep rank eksik çıkar; anlamlı soru "hangi önsel ve hangi geometride iyi koşullu" sorusudur.
- **G2 kısmen kapsanmış; açık kısım 3GPP RAN4'ün açık sorusuyla örtüşüyor.**
  - GNSS'siz konumdan TA ve Doppler ön-düzeltmesine giden zincir birçok çalışmada var.
  - Hiçbiri yörünge ve saat belirsizliğini korelasyonuyla birlikte taşımıyor ve hiçbiri sınıra dayanmıyor.
  - RAN4 katkıları kullanıcı ve uydu konum hatalarını toplamalı biçimde bütçeliyor. "Konumlama hatası sınırlanabilir mi" sorusunu da açık bırakıyor.
- **H4'ü kapsayan kaynak bulunmadı.**
  - Mekanizmaya en yakın üç kaynak sönümlenmeyi hesaplamıyor: Khairallah ve Kassas 2024, Ma vd. 2025, Emenonye vd. 2026.
  - TR 38.742, H4'ün saat kısmını destekliyor.
  - H4 test edilirken başarı ölçütü açıkça tanımlanmalı: ağdaki fiziksel uplink hizalaması mı, yoksa TS 38.133 test referansı mı? (Bölüm 5.6)
- **Standart motivasyonu.** RAN1, Rel-20'de terminal öz-konumlamasını değil, ağ destekli ön-düzeltmeyi seçti (TR 38.742 §8; RAN1#126 kararları, RP-262190). Tez bu yüzden "standardın yolu" olarak değil, şunların analizi olarak konumlanmalı:
  - öz-konumlama seçeneğinin sınırları;
  - genişletilen TAC ve FAC aralıklarının karşılaması gereken artık hatalar.
- **Standarttan yeni bir model girdisi.** SIB19 efemerisi konumu 1,3 m, hızı 0,06 m/s adımla nicemliyor; yardım bilgisi 5–900 s geçerli (TS 38.331 V18.11.0 §6.3.2).
  - Hız nicemlemesi, efemeris çağından bu yana geçen süreyle doğrusal büyüyen bir hata üretir. Görüş doğrultusunda RMS değeri 60 s'de 1,1 m, 900 s'de 15,6 m; bu, 7 ns ve 104 ns TA hatası demek.
  - Bu hata uydudan uyduya bağımsızdır, yani yörünge belirleme kusursuz olsa bile kalan en küçük hatadır. Hem N2 aşaması hem H4 testi için somut bir girdidir (Bölüm 7).

## 1. Amaç ve kapsam

Bu ön okumanın iki amacı var:

1. Danışman paketindeki özgünlük tablosunu (Belge A §6) arama özetlerine değil, okunmuş kaynaklara dayandırmak.
2. Adayın K2 okumasına bir başlangıç noktası sağlamak: ne okunmalı, hangi bölüm, hangi soruyla.

Bu belge sistematik bir literatür taraması değildir. Kaynaklar üç yoldan seçildi: denetimin tohum taraması, okuyucuların izlediği atıflar ve bir eksik kaynak eleştirmeni. Seçilmemiş yakın çalışmalar olabilir. Bölüm 8 bunların bilinenlerini listeler.

## 2. Yöntem

### 2.1 Erişim

Kaynaklar şu yerlerden indirildi:

- arXiv;
- yayıncı ve yazar sayfaları;
- NSF PAR ve MIT DSpace;
- 3GPP sunucusu (TR, TS, RP ve R4 belgeleri).

Kaynak metinleri telif nedeniyle depoya girmedi. Her kaydın okunan sürümü ve adresi `okuma_kayitlari.json` içinde yazılı.

### 2.2 Okuma

İki iş akışı çalıştı:

- **`literatur-on-okuma`:** 19 kaynak, kaynak başına bir okuyucu ajan.
- **`literatur-tamamlama`:** şu ajanlardan oluşuyor:
  - kalan iki kaynağın okuyucuları (MIT JCLS ve TR 22.837);
  - kararları taşıyan kaynaklar için on çürütme ajanı;
  - bir eksik kaynak eleştirmeni.

Okuyucular aynı şablonu doldurdu:

- problem;
- bilinmeyenler ve nuisance parametreleri;
- yörünge ve saat hata modeli;
- sınır türü;
- tanımlanabilirlik bulgusu;
- ana sayılar;
- varsayımlar ve sınırlamalar;
- G1–G4 ve H1–H4 ile ilişki: hüküm ve gerekçe;
- tehdit düzeyi;
- her iddia için kaynaktan birebir alıntı ve konum: PDF sayfası, bölüm ya da madde.

Okuma düzeyleri:

| Düzey | Anlamı |
|---|---|
| A | Tam metin okundu |
| B | Özet ve giriş okundu |
| C | Yalnızca arama özeti var |

### 2.3 Doğrulama katmanları

| Katman | Kapsam | Sonuç |
|---|---|---|
| Alıntı denetimi: `scripts/check_lit_quotes.py`, ajansız | 21 kayıt, 168 alıntı | Bulunamayan alıntı yok. 95 birebir; 62 boşluk, tire, alt-üst simge ya da aksan farkıyla; 4 araya giren şekil ya da sayfa sonuyla kesintili; 7 matematik ya da glif gürültüsü nedeniyle yakın eşleşme. Yakın eşleşmelerin yedisi de elle kontrol edildi. İki alıntı kaynağa göre düzeltildi; ikisi de kayıtta yazılı. |
| Elle bağlam okuması | Her kayıttan en az iki iddia, toplam 44 | 44 iddianın 44'ü destekleniyor. "Hiç modellenmemiş" türü iddialar ayrıca tam metin aramasıyla sınandı. |
| Çürütme ajanı | Kararları ya da Belge A'daki sayıları taşıyan 11 kayıt, 10 ajan | Üçü bitti (Bölüm 6). |
| Künye denetimi | `kaynaklar.bib` içindeki tüm künyeler | arXiv API, Crossref ve OpenAlex ile karşılaştırıldı. Farklar okunan sürümle açıklandı; her künyenin `note` alanında okunan sürüm yazılı. |
| Eksik kaynak eleştirmeni | Okunan 21 kaydın dışı | 12 aday. Beş kritik alıntıyı asistan indirilen metinde kendisi buldu: dört RAN4 alıntısı ve Saroufim–Kassas. |

### 2.4 Sınırlar

- **Tek okuyucu.** Okuyucu hükümleri tek bir ajanın çıkarımıdır. Çürütme katmanı yalnızca 11 kaydı kapsıyor. Diğer 10 kaydın hükümleri alıntı denetimine ve elle okunan iki iddiaya dayanıyor.
- **Alıntının bulunması, yorumun doğruluğu değildir.** Alıntı denetimi yalnızca alıntının metinde geçtiğini gösterir. "Bu kaynak X'i kapsamaz" gibi yokluk iddiaları en zayıf halkadır. Bu yüzden elle okumada tam metin aramasıyla ayrıca sınandılar.
- **B düzeyindeki adaylar.** Eleştirmenin adaylarının çoğu yalnızca özetinden okundu (B düzeyi). En çok önem taşıyan ikisinin, SPIN ve SN2'nin, tam metnine ulaşılamadı.
- **Asistan hesapları.** Asistanın kendi hesapları ayrıca işaretlendi: Bölüm 5.1'deki koşul sayıları ve Bölüm 7'deki nicemleme hataları. Bunlar kaynakların değil, bu çalışmanın betikleridir.

## 3. Kaynak tablosu

| Kaynak | Künye | Grup | Düzey | Okunan sürüm | Alıntı (b/s/k/y/yok) | Elle | Tehdit G1/G2/G4 | Çürütme |
|---|---|---|---|---|---|---|---|---|
| emenonye2025_geoloc | emenonye2025geolocation | G1 | A | arXiv v1 | 4/4/0/0/0 | 2 | orta/yok/düşük | planlanmadı |
| emenonye_fundamentals | emenonye2025fundamentals | G1 | A | arXiv v2 | 7/1/0/0/0 | 2 | orta/yok/düşük | iddia 8/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| emenonye_leo_bs | emenonye2026joint | G1 | A | arXiv v4 | 6/1/0/1/0 | 2 | orta/yok/düşük | iddia 8/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| ma2025_orbital_errors | ma2025orbital | G1 | A | arXiv v2 | 2/5/1/0/0 | 2 | düşük/düşük/düşük | bekliyor |
| orbital_plane_conditioning | thornton2026orbital | G1 | A | arXiv v2 | 1/7/0/0/0 | 2 | düşük/yok/yok | planlanmadı |
| diff_leo_async_clocks | bader2026differential | G1 | A | arXiv v1 | 1/7/0/0/0 | 2 | düşük/yok/orta | planlanmadı |
| khairallah_kassas_tracking | khairallah2024ephemeris | G1 | A | kabul edilmiş yazar kopyası | 6/1/0/1/0 | 2 | düşük/orta/düşük | bekliyor |
| kassas_eph_error_modeling | hayek2023ephemeris | G1 | A | yazar PDF'i | 8/0/0/0/0 | 2 | düşük/düşük/yok | planlanmadı |
| hayek_saroufim_kassas | hayek2024analysis | G1 | A | bildiri ön baskısı | 5/3/0/0/0 | 2 | düşük/yok/yok | planlanmadı |
| zhu2024_ta_leo | zhu2024timing | G2 | A | arXiv v1 | 4/3/0/1/0 | 2 | düşük/düşük/yok | planlanmadı |
| loc_based_ta_2105 | wang2021location | G2 | A | arXiv v1 | 4/3/1/0/0 | 2 | düşük/orta/düşük | bekliyor |
| residual_timing_2604 | he2026edge | G2 | A | arXiv v1 | 4/2/0/2/0 | 2 | yok/düşük/yok | planlanmadı |
| vsat_rach_2609 | menzione2026enhancing | G2 | A | arXiv v1 | 1/7/0/0/0 | 2 | düşük/orta/orta | bekliyor |
| jrc147995_single_sat | menzione2026enhancing | G2 | A | arXiv v1 (JRC kaydı yalnızca künye) | 2/6/0/0/0 | 2 | düşük/orta/orta | bekliyor |
| ojcoms2026_pss_gnssfree | gallardoduval2026towards | G2 | A | yayıncı PDF'i | 3/3/1/1/0 | 2 | yok/düşük/düşük | planlanmadı |
| 3gpp_rel20_gnss_resilient | 3gpp_tr38742, 3gpp_rp261568, 3gpp_rp262891 | G2 | A | TR 38.742 V20.0.0; RP-261568, RP-262891 | 8/0/0/0/0 | 2 | düşük/düşük/düşük | bekliyor |
| 3gpp_ntn_requirements | 3gpp_ts38133, 3gpp_ts38101_5, 3gpp_ts38300, 3gpp_ts38211, 3gpp_ts38213 | G2 | A | TS 38.133 ve 38.101-5 V19.6.0; 38.300, 38.211, 38.213 ilgili maddeler | 5/3/0/0/0 | 2 | yok/düşük/düşük | bekliyor |
| ssb_crb_ntn | bachl2026achievable | G4 | A | arXiv v1 | 5/2/0/1/0 | 2 | düşük/yok/orta | iddia 8/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| you2024_ical | you2024integrated | G4 | A | arXiv v1 | 8/0/0/0/0 | 2 | yok/yok/düşük | planlanmadı |
| mit_jcls | morrison2024sidelink, morrison2025joint | G4 | A | IEEE sürümü (NSF PAR); tezin yalnızca özeti | 3/4/1/0/0 | 3 | orta/yok/düşük | bekliyor |
| 3gpp_tr22837_isac | 3gpp_tr22837 | çerçeve | A | TR 22.837 V19.4.0 | 8/0/0/0/0 | 3 | yok/yok/yok | planlanmadı |

**Sütunlar.**

- **Grup:** kaynağın hangi hedef için okunduğu.
- **Düzey:** okuma düzeyi (Bölüm 2.2).
- **Alıntı:** alıntı denetiminin katmanları, sırasıyla birebir / sıkıştırma / kesintili / yakın / yok.
- **Elle:** bağlamıyla elle okunan iddia sayısı.
- **Tehdit:** okuyucunun G1, G2 ve G4 için tehdit hükmü.
- **Çürütme:** çürütme ajanının sonucu.
  - "bekliyor": ajan çalışıyor.
  - "planlanmadı": bu kayıt için çürütme ajanı yok.

## 4. Hedef ve hipotez ilişkileri

| Kaynak | G1 | G2 | G3 | G4 | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|---|---|
| emenonye2025_geoloc | kısmen | – | – | ilgili | – | ilgili | ilgili | – |
| emenonye_fundamentals | kısmen | – | – | ilgili | – | ilgili | ilgili | – |
| emenonye_leo_bs | kısmen | – | – | ilgili | ilgili | ilgili | ilgili | ilgili |
| ma2025_orbital_errors | ilgili | ilgili | – | ilgili | destekler | – | – | ilgili |
| orbital_plane_conditioning | ilgili | – | – | – | ilgili | – | – | – |
| diff_leo_async_clocks | ilgili | – | – | kısmen | – | – | – | – |
| khairallah_kassas_tracking | ilgili | kısmen | – | ilgili | ilgili | ilgili | ilgili | ilgili |
| kassas_eph_error_modeling | ilgili | ilgili | – | – | ilgili | ilgili | ilgili | – |
| hayek_saroufim_kassas | ilgili | – | – | – | ilgili | ilgili | – | – |
| zhu2024_ta_leo | ilgili | kısmen | – | – | – | – | – | ilgili |
| loc_based_ta_2105 | ilgili | kısmen | – | ilgili | ilgili | ilgili | – | ilgili |
| residual_timing_2604 | – | ilgili | – | – | – | – | – | ilgili |
| vsat_rach_2609 | ilgili | kısmen | – | kısmen | – | – | ilgili | – |
| jrc147995_single_sat | ilgili | kısmen | – | kısmen | ilgili | ilgili | ilgili | – |
| ojcoms2026_pss_gnssfree | – | ilgili | – | kısmen | – | – | – | – |
| 3gpp_rel20_gnss_resilient | ilgili | kısmen | – | ilgili | – | ilgili | – | destekler |
| 3gpp_ntn_requirements | ilgili | destekler | – | ilgili | – | ilgili | ilgili | ilgili |
| ssb_crb_ntn | ilgili | – | – | kısmen | – | – | – | – |
| you2024_ical | destekler | – | – | kısmen | – | – | – | – |
| mit_jcls | kısmen | – | – | ilgili | – | – | ilgili | – |
| 3gpp_tr22837_isac | – | – | ilgili | – | – | – | – | – |

Hücreler okuyucu hükümleridir:

- **kapsar:** hedefi tam kapsar;
- **kısmen:** hedefin bir kısmını kapsar;
- **destekler:** hipotezin bir kısmını destekler;
- **ilgili:** konuyla ilgilidir ama hüküm vermez;
- **–:** konuyla ilgisi yok.

Matriste "kapsar" ya da "çelişir" yok.

Hedefler ve hipotezler denetimin `RESEARCH_GAP_ANALYSIS.md` ve `THESIS_PROPOSAL.md` belgelerinde tanımlı:

- **G1:** yapılandırılmış nuisance kümesiyle tanımlanabilirlik haritası.
- **G2:** yörünge verisi doğruluğundan GNSS'siz uplink senkronizasyonuna kapalı döngü.
- **G3:** aynı aşağı bağlantı için kullanıcı ve pasif hedef sınırı.
- **G4:** sinyalden türetilen ölçüm gürültüsü.
- **H1–H4:** Belge A §3'teki hipotezler.

## 5. Değerlendirme

### 5.1 G1 — Tanımlanabilirlik haritası

**Bilinenler.**

- **Emenonye, Dhillon ve Buehrer üç çalışma.** Kaynaklar: emenonye2025fundamentals, emenonye2025geolocation, emenonye2026joint.
  - Eşdeğer FIM'in pozitif tanımlılığıyla gereken en az uydu, zaman dilimi ve anten sayısını veriyorlar.
  - Bağlantı başına zaman ve frekans ofsetleri ile kanal kazancı Schur tümleyeniyle eleniyor.
  - Yörüngeler biliniyor (TLE). Üçüncü çalışmada efemeris hatası, eşzamanlı 5G baz istasyonlarıyla çapalanarak düzeltiliyor.
  - Önsel yok, ama çerçeve önsel FIM'e izin veriyor (TIT 2025, Tanım 1). Koşul sayısı analizi yok.
  - Sonuçlar rastgele geometride sayısal pozitif tanımlılık denetimiyle bulunuyor; tolerans, geometri sayısı ve koşul sayısı verilmiyor. Doğrulayıcıya göre 2026 çalışmasındaki "üç uydu için dört zaman dilimi gerekir" sonucu büyük olasılıkla sayısal bir yapaylık: bağlantı başına blok yapıda uydu eklemek tanımlanabilirliği bozamaz.
- **Morrison (MILCOM 2024, MIT JCLS).**
  - Aşağı bağlantı TOA ölçümlerini kullanıcılar arası yan bağlantıyla birleştiriyor.
  - Kullanıcı saat ofsetlerini ve uydu başına saat ofsetini bilinmeyen alıyor.
  - Sınır önselsiz ve deterministik.
  - Okuyucunun hesabına göre FIM ortak saat ötelemesi doğrultusunda tekil. Makale de Gauss-Newton adımında saat parametrelerini "matris tersinirliği için" kestirimden çıkarıyor.
- **Thornton vd. (2026).** Yalnızca Doppler kullanıldığında tek geçişin FIM'i, yörünge düzlemi normali doğrultusunda neredeyse rank eksik. Bu bileşen, alıcının düzlem dışı uzaklığıyla orantılı olarak bastırılıyor. Modelde nuisance yok.
- **Bachl vd. (2026).** Nuisance'sız (N0) durumda epok sayısı ve aralığı üzerinden bir koşullanma haritası veriyor (Şekil 3). Doğrulayıcının notu: tez nuisance'sız gözlemleri yeni diye sunamaz.
- **Kassas grubunun efemeris çalışmaları.** Kaynaklar: hayek2023ephemeris, hayek2024analysis, khairallah2024ephemeris; ayrıca Saroufim–Kassas 2025, B düzeyi.
  - Along-track hata baskın ve enlem argümanında doğrusal büyüyor.
  - Hata, RSW çerçevesine analitik olarak eşleniyor.
  - Efemeris, konumu bilinen bir alıcıyla izleniyor; yani çapalı mimari.
- **Bilinen başka bir sonuç.** Efemeris önselli hibrit CRB'nin kendisi yeni değil: Fan vd. 2026 (B düzeyi) ve klasik Ho–Chan ile Sun–Ho çizgisi (eleştirmen).

**Asistanın kontrolü.** Kaynak: `docs/literatur/tek_uydu_kosul.py` ve çıktısı.

- Emenonye vd. (TIT 2025) tek uydudan dört zaman diliminde 3B konumun tanımlanabilir olduğunu söylüyor. Bu sonuç, uydunun hız yönünün her dilimde yeniden rastgele çekildiği bir benzetime dayanıyor (doğrulayıcı, s. 26). Doğrulayıcı bunu kendi geometrik kontrolüyle sorguladı.
- Aynı soruyu kendi test edilmiş kodumuzla, gerçekten görünür bir geçişte sorduk. Geometri: Walker 72×22/1, 550 km, 53°; ECEF ve Dünya'nın dönüşü dahil; bağlantı başına sabit ofset elendi.

| Geometri | Dilim aralığı | Koşul sayısı, gecikme | Koşul sayısı, Doppler |
|---|---|---|---|
| Gerçek geçiş (en yüksek nokta 89,6°) | 10 s | 3,8e12 | 8,9e8 |
| Gerçek geçiş | 80 s | 4,0e8 | 1,1e5 |
| Makaledeki gibi, her dilimde yeni yön | 10 s | 3,0e3 | 9,6e1 |
| Makaledeki gibi | 80 s | 5,7e1 | 6,4 |

Sonuç: "FIM pozitif tanımlı" sonucu, gerçek yörüngede iyi koşulluluk anlamına gelmiyor. Bu, G1'in koşul sayısı haritasını Kepler geometrisinde çıkarma gerekçesini güçlendiriyor.

**Açık görünen.** Çapasız (konumu bilinmeyen) bir terminal için bir rank ve koşul sayısı haritası. Nuisance kümesi:

- uydu başına RTN yörünge hatası (zamanla büyüyen along-track terimi dahil);
- terminal saat sapması ve kayması;
- uydu saat artıkları;
- bunların önselleri.

Eleştirmen bu bileşimi kapsayan bir çalışma bulamadı.

**Çekinceler.**

- **Ayar simetrileri.** İki simetri var: kullanıcıya ve tüm uydulara uygulanan ortak öteleme ve ortak katı dönme (Ma vd. 2025, Ek B). Bu yüzden önselsiz harita her zaman rank eksik çıkar. Haritanın değişkeni "önsel gücü" olmalı.
- **Sınır türü katkı değil.** Hibrit CRB türü yeni olmadığından katkı sınırın kendisinde değil, haritada ve onun gereksinimle bağlantısındadır.
- **Okunmamış en yakın adaylar.** Zhou vd. 2025 (SPOC, eşzamanlı konumlama ve yörünge düzeltmesi, çapasız) yalnızca özetinden okundu.

**Hüküm:** kısmen kapsanmış. G1, "hibrit CRB" olarak değil, "yapılandırılmış nuisance ve önsel altında Kepler geometrisinde koşul sayısı haritası" olarak ayakta.

### 5.2 G2 — GNSS'siz uplink senkronizasyonu

**Bilinenler.**

- **Zhu vd. (2024).** Üç uydudan tek seferlik SSB frekans ofsetiyle yalnızca Doppler kullanan öz-konumlama yapıyor.
  - TA'yı kestirilen konumdan hesaplıyor.
  - Efemeris tam biliniyor.
  - TA hatası ±0,1 ms; bu, 3GPP zamanlama gereksinimiyle değil TAC aralığıyla karşılaştırılıyor.
- **Wang vd. (2021).** Ardışık SSB'lerden TDOA ve FDOA alıyor ve TA'yı geometriden kuruyor. TA hatası tek uyduda km, 4–8 uyduda metre mertebesinde.
- **Menzione vd. (2026).** Tek hizmet uydusu izleyebilen VSAT için bir zincir kuruyor: AoA'dan kaba konum, ardından FoA ve ToA, sonra LMKF.
  - Yükseklik, saat sapmasından ayrılamadığı için yüzeye kısıtlanıyor.
  - Efemeris hatası, görüş doğrultusuna izdüşürülmüş Gauss bir terim.
- **Gallardo-Duval vd. (2026).** PSS ile frekans kestiriminin ±0,1 ppm gereksinimini karşılayıp karşılamadığını Monte Carlo ile inceliyor.
- **He vd. (2026).** GNSS tabanlı ön-düzeltmeden sonra kalan TA hatasını inceliyor. Efemeris ve kullanıcı konumu hatalarını bağımsız terimler olarak topluyor (Denk. 11).
- **TR 38.742 ve durum raporları.**
  - Çözüm 2A (tek ya da çok uydulu DL-TDOA): elverişli koşullarda yaklaşık 1 km ya da daha iyi (§7.1.9.3).
  - Öneri: referans konuma ya da ağın verdiği TA ve Doppler bilgisine dayalı ön-düzeltme (§8).
  - RAN1#126, bu ön-düzeltmeyi ve genişletilmiş TAC ile FAC aralıklarını kabul etti (RP-262190).
- **RAN4.** Asistan alıntıları indirilen metinde buldu.
  - R4-2606933, gidiş-dönüş gecikme kestirim hatasını kullanıcı ve uydu konum hatalarının toplamı olarak yazıyor: "Tp = Tp,ue + Tp,sat". Sayısal değerler hâlâ [X] m ve [Y] m.
  - R4-2607873'te CMCC'ye göre Çözüm 2A, Te_NTN'yi hem kullanıcı konumu hem uydu hatasıyla genişletiyor.
  - Aynı belgede Ericsson, RAN4'ün "konumlama hatasının sınırlanıp sınırlanamayacağını" tartışması gerektiğini; sınırlanamıyorsa açık döngü frekans gereksiniminin gereksiz olduğunu yazıyor.
- **Eleştirmen, B düzeyi.** Aynı zincir SPIN (2023), Qi vd. (2025) ve SN2'de (2025) de var. SPIN ve SN2'nin tam metnine ulaşılamadı; G2'yi daraltabilecek iki kaynak bunlar.

**Açık görünen.** Yörünge ve saat belirsizliğinin öz-konumlama kestiriminden ön-düzeltme hatasına ortak kovaryansıyla taşınması; Fisher bilgisine dayalı bir sınırla; TS 38.133 ve TS 38.101-5 gereksinimleriyle karşılaştırılarak. Bu, RAN4'ün açık sorusuyla ("sınırlanabilir mi") doğrudan örtüşüyor.

**Hüküm:** zincirin kendisi yeni değil. Korelasyonlu, sınıra dayalı ve gereksinimle karşılaştırılan analiz açık görünüyor; tezin en ayırt edici parçası bu. Konumlama 3GPP'nin seçtiği yol olarak değil, şu ikisinin analizi olarak sunulmalı (eleştirmenin önerisi):

- öz-konumlama seçeneğinin sınırları;
- genişletilen TAC ve FAC aralıklarının karşılaması gereken artık hatalar.

### 5.3 G4 — Sinyalden türetilen ölçüm gürültüsü

**Bilinenler.**

- **Bachl vd. (2026).** arXiv v1; NAVICON 2026'ya gönderilmiş, hakemsiz.
  - Ölçüm varyansları SSB'nin gerçek 830 kaynak elemanlık zaman-frekans dağılımından türetiliyor. 0 dB'de σ_ρ ≈ 0,60 m ve σ_f ≈ 101 Hz; doğrulayıcı hesabı 0,597 m ve 100 Hz.
  - Yükseklik açısının etkisi serbest uzay mesafe kaybıyla giriyor.
  - Aynı varyanslar kestiriciye ve sınıra giriyor.
  - Durum [r, b, d]; 5×5 deterministik CRB.
  - Monte Carlo yalnızca konum için yapılıyor; gürültü CRB düzeyinde Gauss çekiliyor.
  - Sayılar: en çok 8 uydu, 40° maske, 3,2 s aralıklı 20 epok; 0,52 m, 1,45 ns, 0,01 ppb. Bunların geometriler üzerinden ortalama olduğu yazılmıyor, ama öyle olması muhtemel.
- **Eleştirmen.** OFDM'de gecikme eşik etkisi Graff ve Humphreys'te var (B düzeyi).
- **Emenonye vd.** Doğrulayıcıya göre gecikme bilgisi taşıyıcı terimiyle baskın. Bu yüzden oradaki CRB'ler, TA'nın ihtiyaç duyduğu türden kod gecikmesi varyansları değil.

**Açık görünen.** Doğrulayıcının listesi:

- eşik etkisi;
- PBCH çözme önkoşulu;
- gerçekçi C/N0 ile yükseklik açısı ilişkisi (Dünya'ya sabit hüzme örüntüsü, atmosfer kaybı);
- başka referans sinyalleri ve bantlar;
- dalga biçimi düzeyinde ulaşılabilirlik;
- yörünge ve saat nuisance'larıyla etkileşim.

**Hüküm:** G4'ün eşik dışı çekirdeği SSB için yapılmış (tehdit orta-yüksek). G4 tezde destek işi olarak kalır ve yukarıdaki noktalara daraltılır. Tezin N0 aşaması Bachl vd.'ye "önceki N0 türü çalışma" olarak atıf yapar; tezin N0'ı kendi senaryosunda koşar.

### 5.4 H1 — Düzlemler ve along-track hata

- **Ma vd. (2025, Ek B).** Kullanıcıyı ve uyduyu tek bir katı cisim olarak döndürmek, tek kullanıcının bütün ölçümlerini değiştirmiyor. Yörünge normali etrafındaki bir dönme, uydunun along-track kayması ile kullanıcının yer izi boyunca kaymasının toplamıdır. Bu yüzden tek uydu, önsel ya da referans olmadan bu ikisini ayıramaz. Bu, H1'in tek düzlem yarısını destekliyor.
- **Okuyucu notu ve doğrulayıcı kontrolü.** Tüm yörünge hataları serbestse aynı küresel dönme argümanı her düzlem sayısında geçerli. Emenonye vd. (2026) için doğrulayıcı, Ek A'daki Jacobian'da ortak mod vektörünün sıfır uzayında olduğunu sayısal olarak buldu: uydu başına yapılandırılmamış 3B ofsetlerde bu doğrultu her takımyıldız geometrisinde kalır. Düzlem çeşitliliği yalnızca yapılandırılmış bir hata modelinde (ör. uydu başına yalnız along-track) ya da uydu başına önsel altında işe yarar.
- **Emenonye vd. (TIT 2025).** Tek uydudan dört dilimde 3B konumun mümkün olduğunu söylüyor. Bu H1'e karşıt bir iddia, ama fiziksel olmayan geometriye dayanıyor (Bölüm 5.1). Tez bunu karşıt iddia olarak anıp Kepler geometrisinde koşulluluğu göstermeli.
- **Eleştirmen.** Klasik Transit Doppler konumlama yazını, tek geçişli çözümdeki along-track ve zaman belirsizliği için olası bir öncül. Örnek: van Graas'ın PLANS 2023 derlemesi, yalnızca özetinden. Aday bunu, H1'i yeni diye sunmadan önce kontrol etmeli.

**Hüküm:** H1, hangi hata modeli altında sorulduğu belirtilerek yeniden yazılmalı. Önerilen biçim: *"Uydu başına yalnız along-track yörünge hatası modelinde, bu hata ile terminalin yer izi boyunca kayması ancak farklı iz yönlerine sahip düzlemlerden uydu gözlendiğinde ayrışır. Tam RTN hata modelinde ayrışma uydu başına önsel gerektirir ve derecesi önsel gücüne bağlıdır."* Bu yeniden yazım bir karar değil, öneridir; kayda girmesi için adayın onayı gerekir.

### 5.5 H2 ve H3

- **H2.** H2 şunu söylüyor: mesafe ivmesinin yaklaşık sabit olduğu kısa pencerede along-track hata, uyduya özgü frekans ofsetinden ayrılamaz.
  - Bunu sınayan bir kaynak bulunmadı.
  - Emenonye vd.'nin bağlantı başına frekans ofseti modelinde along-track hata yok.
  - Bachl vd. 40° maskeyle uydu başına yayın en çok yaklaşık 100 s sürdüğünü veriyor (330 km). Bu, kısa pencere testlerinin geometrisini sınırlar. Tezin 550 km senaryosunda geçiş daha uzun.
- **H3.** Saroufim ve Kassas (2025, Teorem 1) efemeris ve zamanlama hatasını ayırıyor, ama konumu bilinen sabit bir alıcıyla. Yani doğrudan fakat çapalı bir öncül var. Tezin H3'ü çapasız durum için anlamlı. Saroufim–Kassas'ın tam metni K2'de A düzeyinde okunmalı.

### 5.6 H4 — Ön-düzeltmede yörünge hatasının sönümlenmesi

**Mekanizmaya en yakın kaynaklar.**

- **Khairallah ve Kassas (2024), §IV-B.** Alıcı, ölçümleri kendi hatalı efemeris modeline uyduracak biçimde durumunu güncelliyor. Bu tek bir NLS adımı: düzeltme, ölçüm farkının H'nin değer uzayına dik izdüşümü. Makale yalnızca emilen kısmı, yani konum hatasını hesaplıyor. TA ve Doppler ön-düzeltme hatasını belirleyecek olan tümleyen artığı, (I − H(HᵀH)⁻¹Hᵀ)Δz, hesaplamıyor.
- **Ma vd. (2025), §IV-B.** MCRB'nin "sözde-gerçek" parametresi tam olarak, inanılan yörünge altında ölçümleri en iyi yeniden üreten konum ve saat sapması; yani H4'ün mekanizması. Makale yalnızca konum sapmasını veriyor; artık gecikme hatasını vermiyor.
- **Emenonye vd. (2026).** Makale H4'ü ele almıyor. Ek A'daki gradyan yapısından çıkan, bizim çıkarımımız: kullanıcıya ve tüm uydu ofsetlerine uygulanan ortak öteleme ve hız kayması, tüm gecikmeleri ve Doppler'leri değiştirmiyor. Doğrulayıcının notu: makalenin ortak modelinde bu doğrultu konuma emilmiyor, tanımlanamıyor. Emilme ancak terminalin inanılan yörüngeyi kullandığı uyumsuz modelde ortaya çıkar; H4'ün mekanizması budur ve makale bu durumu incelemiyor. Bu yüzden makaleye yalnızca gradyan yapısı için atıf yapılmalı, H4 bağlantısı tezin kendi türetimi olarak sunulmalı.
- **TR 38.742, §7.1.11.3.** Aşağı bağlantı zaman damgası tek başına kullanıcı saat ofsetini tek yönlü gecikmeden ayıramıyor. Bu, H4'ün saat kısmını destekliyor.
- **Zhu vd. (2024).** Frekans tarafında benzer bir yapı var. Uplink frekans hatası 2·Δf_lo; hedef uydunun konum hatasından gelen Doppler hatası sönümleniyor. Ama bu konum hatası için gösteriliyor, yörünge hatası için değil. TA tarafında makale H4'ün tersini yapıyor: TA yalnızca kestirilen konumdan hesaplanıyor.

**Sönümlenmeyi baştan dışlayan bütçeler.** H4'ün sınayacağı karşı varsayım bunlar.

- **He vd. (2026), Denk. 11.** Hataları bağımsız terimler olarak topluyor.
- **RAN4.** R4-2606933, Tp = Tp,ue + Tp,sat. Eleştirmene göre Huawei, CMCC ve Qualcomm da toplamalı bütçeliyor; Nokia da Te'yi gerçek konuma göre değerlendiriyor.
- **TR 38.742 (§7.2.2.2 ve §7.4).** Efemeris hatası ile uydu konum hatası, toplamalı artık zamanlama kaynakları olarak yazılıyor.

**Başarı ölçütü çekincesi.** Okuyucu çıkarımı, eleştirmenin Nokia notuyla tutarlı. TS 38.133'ün test referansı, TA'yı gerçek kullanıcı konumu ve yayınlanan efemerisle kuruyor (A.14.3.1.1.2; testte kullanıcı konumu AT komutuyla veriliyor). Uyum bu referansa göre ölçülürse, öz-konumlama kestiriminin emdiği yörünge hatası terminale ceza olarak yazılır. Bu, ağdaki fiziksel uplink hizalaması iyileşse bile olur. Bu yüzden tez iki ölçütü ayrı ayrı raporlamalı:

- **(a) Fiziksel hizalama:** uplink sinyalinin ağın referans noktasındaki zamanlama hatası. H4 bununla ilgili.
- **(b) Test referansından sapma:** TS 38.133 anlamında uyumluluk.

**Hüküm:** H4'ü kapsayan kaynak yok. Eleştirmen de aynı sonuca vardı. H4 en ayırt edici aday olmaya devam ediyor. SIB19 nicemlemesi (Bölüm 7) H4 için somut bir test durumu sağlıyor: uydudan uyduya bağımsız olduğu için tam sönümlenmesi beklenmez.

### 5.7 Çerçeve: ISAC

- **Dar tanım: TR 22.837 V19.4.0.** Algılama, NR sinyalleriyle ortamın ve nesnelerin özelliklerini elde etmek olarak tanımlanıyor (§3.1).
  - Rel-17 sistemi cihazların konumlamasını destekliyor, ışıma yapmayan nesnelerinkini desteklemiyor; algılama bu boşluğa yerleştiriliyor (§5.4.5).
  - Raporda NTN, LEO, efemeris ve GNSS hiç geçmiyor.
  - Algılama vericisi ile alıcısı aynı ya da farklı varlıklar olabiliyor (§3.1). Bu, yedek yönü (bistatik) dar tanımın içine sokuyor.
- **Geniş tanım: ICAL.** You vd. (2024), tek LEO uydusunun aynı sinyalle hem haberleşmeyi hem kullanıcı konumlamayı yürüttüğü bir sistem öneriyor. Uydu konumu ve eşzamanlama kusursuz varsayılıyor.
- Çerçeve kararı danışmanın ve bölümün. Seçenekler Belge A §5'te.

## 6. Çürütme sonuçları

### 6.1 Biten doğrulayıcılar

**ssb_crb_ntn (Bachl vd. 2026).**

- **İddialar.** 8 iddianın 8'i doğrulandı. Künye eşleşiyor: arXiv v1, yayımlanmış sürüm yok.
- **Bizim cümlelerimiz.** S1–S3 destekleniyor. S4 abartılı: "G4'ün çoğu" yerine "G4'ün eşik dışı çekirdeği" denmeli. "N0 baseline'ı olarak atıf" yerine de "önceki N0 türü çalışma olarak atıf" denmeli.
- **Tehdit itirazı.** G4 için "orta" değil "orta-yüksek". G1 ve G2 hükümlerine katılıyor.
- **Atlanan noktalar.** Seçilmiş olanlar:
  1. **Geçiş süresi.** 330 km ve 40° maskeyle uydu başına yay en çok yaklaşık 100 s.
  2. **Yörünge hatasının neden yok sayıldığı.** Makale yörünge hatasının LEO konumlamasında baskın hata olduğunu kabul ediyor ve onu yok saymayı SIB19'un doğruluğuna dayandırıyor. Eş makale ([10]) uydunun GNSS ile kendi efemerisini ve saatini bildiğini varsayıyor. Tezin nuisance'ları tam olarak bu varsayımı sorguluyor.
  3. **SIB19 hız nicemlemesi.** Makale yalnızca konum adımını (1,3 m) anıyor. Hız adımını (0,06 m/s) anmıyor. Asistan bunu TS 38.331'de doğruladı (Bölüm 7).
  4. **Bütçe eksik görünüyor.** Makale onlarca metrelik, sapma baskın bütçelere atıf yapıyor. Kendi adlandırdığı sapmalar ise bu düzeye ulaşmıyor.
  5. **Monte Carlo kapsamı.** Monte Carlo saat sapması ve kayması sınırlarını sınamıyor. H4'te TA artığını σ_b belirlediği için bu önemli.
  6. **Manşet sayıların belirsizliği.** Sayıların tek geometriye mi, geometri ortalamasına mı ait olduğu belirsiz. Makale dış yeniden üretim hedefi olarak kullanılmadan önce bunun çözülmesi gerekir.
  7. **SNR çapası ödünç.** 3,6 dB'lik başucu SNR'si bir LTE-MTC IoT-NTN makalesinden ödünç alınmış.
  8. **İşaret kuralı.** Doppler'de +d·f_c ile pseudorange'de +c·d·t birlikte tutarlı değil. Sınıra etkisi muhtemelen ihmal edilebilir.
  9. **Yedek yön için ipucu.** Jopanya ve Moya Osorio (SPAWC 2025), SSB ile pasif drone algılama (Bölüm 8).

**emenonye_fundamentals (Emenonye vd., IEEE TIT 2025).**

- **İddialar.** 8 iddianın 8'i doğrulandı. Künye eşleşiyor: TIT 71(7):5277–5311.
- **Bizim cümlelerimiz.** S1, S2 ve S4 destekleniyor. S3 abartılı: makale yalnızca pozitif tanımlılığa bakmıyor, 9B durum için SNR, anten sayısı, dilim aralığı ve taşıyıcıya göre CRB değerleri de veriyor. Doğrusu: "koşul sayısı analizi yok".
- **İlişki itirazları.**
  - **G1:** "Önsel yok" zayıf bir ayrım, çünkü çerçeve önsel FIM'e izin veriyor. Asıl fark yörünge hatasının olmaması.
  - **H1:** Hüküm "ilgisiz" değil, "karşıt ve dolaylı" (Bölüm 5.4).
- **Atlanan noktalar.**
  1. **Fiziksel olmayan geometri.** Tek uydu sonuçları fiziksel olmayan geometriden geliyor. Asistan bunu kendi koduyla doğruladı (Bölüm 5.1).
  2. **9B en küçük yapılandırma gösterilmemiş.** Tabloda tek bir satır var.
  3. **Metin ve tablo çelişkileri.** Birkaç yerde var; tek tek tablo girdilerine atıf yapılırken dikkat gerekiyor.
  4. **Gecikme bilgisi taşıyıcı terimiyle baskın.** Bu yüzden CRB'ler TA'nın ihtiyaç duyduğu kod gecikmesi varyansı değil.
  5. **Saat modeli.** Bağlantı başına ofsetler ortak kullanıcı saat sapmasını da içine alıyor. Bu yüzden tek epokta GNSS türü dört uydulu çözüm temsil edilemiyor. Saat kayması da yok.

**emenonye_leo_bs (Emenonye vd., IEEE TIT 2026; arXiv v4 okundu).**

- **İddialar.** 8 iddianın 8'i doğrulandı. Künye eşleşiyor: TIT 72(4):2177–2200, Nisan 2026. Dergi özeti v4 ile aynı; dergi tam metni okunmadı.
- **Bizim cümlelerimiz.** S1, S2 ve S4 destekleniyor. S3 abartılı: makale ortak öteleme simetrisini hiçbir yerde yazmıyor ve neden en az üç baz istasyonu gerektiğini açıklamıyor. Simetri, Ek A'daki gradyanlardan bizim çıkarımımız; doğrulayıcı bunu sayısal olarak doğruladı (göreli artık yaklaşık 1e-17).
- **İlişki itirazı.** H4 için "ilgili" değil, "ele alınmıyor; yalnızca bizim çıkarımımızla bir benzetme" (Bölüm 5.6).
- **Tehdit.** G1 orta, G2 yok, G4 düşük hükümleri değişmiyor. Açık kalan boşluk şöyle daraltılmalı: çapasız konumlama + yapılandırılmış ve önselli efemeris ve saat nuisance'ları + analitik rank ve koşul sayısı haritası.
- **Atlanan noktalar.**
  1. **Taşıyıcı fazı.** Gecikme bilgisindeki f_c² terimi, 20 s'ye kadar aralıklı dilimler ve antenler boyunca eşevreli taşıyıcı fazı varsayıyor. Milimetre ve santimetre düzeyindeki sınırlar bundan geliyor; tezin kod gecikmesi sınırlarıyla karşılaştırılamaz.
  2. **H2 penceresi.** "20 s sonra" ifadesi dilim aralığı; ölçümler 40–60 s'ye yayılıyor.
  3. **Baz istasyonlarının rolü.** Makale, baz istasyonlarının LEO sinyallerini kendilerinin alıp almamasının gerekip gerekmediğini değerlendirmiyor (Remark 3).
  4. **Model tutarsızlıkları.** Baz istasyonu eşzamanlaması ve hız terimiyle ilgili birkaç tutarsızlık var; alıntı yaparken dikkat gerekiyor.
  5. **Saat modeli.** Bağlantı başına serbest zaman ofsetleri ortak kullanıcı saatini özel durum olarak içeriyor. Tezin "ortak kullanıcı saati + uydu artıkları" modeli bundan daha yapılı.

### 6.2 Bekleyenler

Yedi doğrulayıcı sürüyor ya da sırada:

- ma2025_orbital_errors;
- khairallah_kassas_tracking;
- loc_based_ta_2105;
- menzione2026_sensors (iki kayıt);
- 3gpp_rel20_gnss_resilient;
- 3gpp_ntn_requirements;
- mit_jcls.

Sonuçları geldikçe bu bölüm, kaynak tablosu ve `okuma_kayitlari.json` güncellenir.

## 7. Standarttan çıkan sayılar ve model girdileri

| Büyüklük | Değer | Kaynak | Tezde kullanımı |
|---|---|---|---|
| İlk uplink iletimi zamanlama hatası Te_NTN (FR1-NTN) | 22·64·Tc ile 29·64·Tc arası: 716–944 ns. SCS 30/30 için 716, 15/30 ve 30/15 için 781, 15/15 için 944 ns | TS 38.133 V19.6.0 Tablo 7.1C.2-1 | G2/S1 karşılaştırma hedefi |
| GNSS konum tanımı hatası payı T_GNSS_margin | 327,68·Tc = 166,7 ns. c·T = 50 m; TA iki yönlü olduğundan görüş doğrultusunda yaklaşık 25 m | TS 38.133 A.14.3.1.1.2. Metreye çevirme bizim yorumumuz; belirtim metre vermiyor | GNSS'li durumla karşılaştırma ölçeği |
| Uplink frekans hatası | ±0,1 ppm: 2 GHz'te ±200 Hz; mesafe hızında ±30 m/s | TS 38.101-5 V19.6.0 §6.4.1 | G2/S1 frekans hedefi |
| SIB19 efemeris nicemlemesi | Konum adımı 1,3 m, hız adımı 0,06 m/s | TS 38.331 V18.11.0 §6.3.2, EphemerisInfo | N2 aşaması ve H4 testi için en küçük yörünge hatası |
| Yardım bilgisinin geçerlilik süresi | 5–60 s (5 s adımla), 120, 180, 240, 900 s | TS 38.331 V18.11.0, NTN-Config, ntn-UlSyncValidityDuration | Hız nicemleme hatasının büyüme süresi |

**SIB19 nicemlemesinin etkisi.** Asistan hesabı; kaynak: `docs/danisman/sayi_kontrol.py`, Bölüm 8.

Hesabın varsayımları:

- Yuvarlama hatası eksen başına düzgün dağılımlı ve bağımsız. Bu yüzden her doğrultudaki izdüşümün RMS'i eksen başına RMS'e eşit.
- Hız hatası konuma birinci mertebeden etki ediyor.

| Efemeris çağından bu yana | Görüş doğrultusunda RMS | TA karşılığı (iki yönlü) | T_GNSS_margin'e oranı |
|---|---|---|---|
| 5 s | 0,39 m | 2,6 ns | %2 |
| 60 s | 1,10 m | 7,4 ns | %4 |
| 240 s | 4,17 m | 27,8 ns | %17 |
| 900 s | 15,6 m | 104 ns | %62 |

Bu, yörünge belirleme hatası sıfır olsa bile kalan en küçük hatadır ve uydudan uyduya bağımsızdır. Yayınlanan durumun yörünge belirleme hatası buna eklenir; 3GPP ise bu hata için bir değer vermiyor. Ayrıntılar:

- TR 38.742, efemeris yanlışlığını yalnızca nitel bir artık zamanlama kaynağı olarak anıyor (§7.2.2.2).
- Operatör kalitesindeki yörünge ve saat modellerinin düzeyi için okunacak bir kaynak var: Morgan vd., arXiv 2611.13655 (eleştirmen, okunmadı). Önsel düzeylerini seçmekte işe yarar.

## 8. Eksik kaynaklar ve K2 okuma listesi

Öncelik, kaynağın bir hükmü değiştirme olasılığına göre verildi. "Künye" sütunu `kaynaklar.bib` anahtarıdır.

| Öncelik | Eser | Neden | Bugünkü düzey | Künye |
|---|---|---|---|---|
| 1 | Chandrika vd., SPIN, IEEE IoTJ 2023 | G2 zincirini CRLB düzeyinde içeriyor olabilir | B | chandrika2023spin |
| 1 | Liu vd., SN2, SIGCOMM 2025 | GNSS'siz doğrudan hücreye bağlantı; G2'yi daraltabilir | B | liu2025directtocell |
| 1 | Zhou vd., SPOC, IEEE TIM 2025 | Çapasız eşzamanlı konumlama ve yörünge düzeltmesi; G1 | B | zhou2025simultaneous |
| 1 | Saroufim ve Kassas, IEEE TAES 2025 | H3'ün çapalı öncülü (Teorem 1) | B, bir alıntı doğrulandı | saroufim2025ephemeris |
| 2 | Dureppagari vd., arXiv 2410.18301 | 3GPP uyumlu LEO konumlama; denetimin ilk on iki listesinde | okunmadı | dureppagari2024leo |
| 2 | Psiaki, NAVIGATION 2021 | LEO Doppler navigasyonu; denetimin listesinde | okunmadı | psiaki2021navigation |
| 2 | Reid vd., NAVIGATION 2018 | Geniş bant LEO ile navigasyon; denetimin listesinde | okunmadı | reid2018broadband |
| 2 | Graff ve Humphreys, IEEE TWC 2026 | OFDM'de bilinmeyen veriyle sınırlar ve eşik etkisi; G4 | B | graff2026ofdm |
| 2 | Fan vd., IEEE OJCOMS 2026 | Efemeris belirsizliği altında ağırlıklı en küçük kareler; hibrit sınır türü | B | fan2026mitigating |
| 2 | 3GPP RAN4#119 belgeleri | Toplamalı bütçeler ve "sınırlanabilir mi" sorusu; G2 ve H4 | dört alıntı doğrulandı | 3gpp_r4_2606933, 3gpp_r4_2607873 |
| 2 | Transit dönemi Doppler konumlama yazını; örnek: van Graas, PLANS 2023 derlemesi | H1'in olası öncülü | okunmadı | künyesi doğrulanmadı |
| 3 | Qi vd., Symmetry 2025 | NB-IoT için konuma dayalı uplink eşzamanlaması; G2 | B | qi2025positioning |
| 3 | De Beelde vd., npj Wireless Technology 2026 | Konumdan bağımsız eşzamanlama: G2'nin motivasyonuna rakip bir yol | B | debeelde2026enhancing |
| 3 | Kassas ve Humphreys, IEEE T-ITS 2014 | İşbirlikli fırsat sinyalleriyle navigasyonda gözlenebilirlik; G1 | B | kassas2014observability |
| 3 | F. Liu vd., IEEE JSAC 2022 | ISAC çerçevesi | okunmadı | liu2022integrated |
| 3 | Jamshed vd., arXiv 2604.11593 | ISAC ve NTN; denetimin listesinde | okunmadı | jamshed2026isac |
| 3 | Ma vd., npj Wireless Technology 2026; Lin vd., arXiv 2104.10533 | Genel bakış | B | ma2026integrated, lin2021path |
| Yedek yön | Jopanya ve Moya Osorio, SPAWC 2025 | 5G NR SSB ile pasif drone algılama ve konumlama; G3 | okunmadı; künye OpenAlex'ten | jopanya2025utilizing |

**Denetimin "ilk on iki" listesi.**

- Okundu (7): Ma 2025, Hayek, Khairallah, Emenonye, Menzione (JRC), Wang (2105.03858) ve kısmen Saroufim–Kassas.
- Okunmadı (5): 2410.18301, Psiaki 2021, Reid 2018, F. Liu 2022 ve 2604.11593.

## 9. K2 için karar desteği

**K2 sorusu** (Belge A §8): Tanımlanabilirlik (G1) ya da uplink senkronizasyonu (G2) boşluğu, tam metin okumadan sonra ayakta mı?

**Asistanın ön değerlendirmesi.** Karar adayındır.

1. **G2'nin özü ayakta.** Özü şu: korelasyonlu, sınıra dayalı ve gereksinimle karşılaştırılan analiz ile H4. 3GPP RAN4'ün açık sorusuyla örtüşüyor. Daraltma riski taşıyan iki kaynak SPIN ve SN2.
2. **G1 ayakta, ama daraltılmalı.** Nuisance'sız gözlemler ve hibrit CRB türü yeni değil. Ayar simetrileri yüzünden soru "hangi önsel ve geometride iyi koşullu" biçiminde sorulmalı. Emenonye vd.'nin tek uydu sonucunun fiziksel olmayan geometriye dayanması, Kepler geometrisinde bir harita için iyi bir gerekçe.
3. **G4 destek işi.** N0, Bachl vd.'ye atıfla kurulur.
4. **Hipotezler.**
   - H1 yeniden yazılmalı (öneri Bölüm 5.4'te).
   - H3'ün çapalı öncülü var.
   - H2 ve H4 açık.
5. **Plan değişikliği önerilmiyor.** PLAN.md'deki M3–M5 bu bulgularla uyumlu. H1'in yeniden yazımı ve G4'ün daraltılması K2'de karar kaydına girer.

**Adayın K2 için en az okuması.** Önerilen sıra:

1. Emenonye vd. TIT 2025: §I–II, §IV'ün başı, §V-A ve Tablo V.
2. Bachl vd. 2026: tamamı, 7 sayfa.
3. Khairallah ve Kassas 2024: §IV-B.
4. Ma vd. 2025: §IV-B ve Ek B.
5. TR 38.742: §7.1.9, §7.1.11.3, §7.4 ve §8.
6. Zhu vd. 2024: §III.
7. SPIN ve SN2 tam metni: kütüphane erişimiyle.
8. Saroufim ve Kassas 2025: §IV.

**Hükmü değiştirecek bulgu.** Şu iki işi birlikte yapan bir çalışma H4'ü ve G2'nin özünü geçersiz kılar:

- öz-konumlamayla aynı inanılan efemerisi kullanarak TA ya da Doppler ön-düzeltme hatasını hesaplaması;
- bunu yaparken ölçüm uydurmasından sonra kalan artığı (post-fit residual) ya da MCRB sözde-gerçek parametresinin gecikme tahmin hatasını vermesi.

Aday K2'de bu türden bir çalışmayı özellikle aramalı. Önerilen anahtar sözcükler: "self-consistent ephemeris error timing advance", "pseudo-true parameter delay prediction", "post-fit residual uplink pre-compensation".

## 10. Dosyalar ve yeniden üretim

| Dosya | İçerik |
|---|---|
| `okuma_kayitlari.json` | Okuyucu ve doğrulayıcı çıktıları. Kaynaklarla aynı dilde: İngilizce alan adları, Türkçe özet. Alıntı düzeltmeleri gerekçeleriyle yazılı. |
| `alinti_denetimi.md` | Alıntı denetiminin çıktısı |
| `kaynaklar.bib` | Doğrulanmış künyeler. Okunanlar önce, "Okunacaklar" sonra. |
| `tek_uydu_kosul.py`, `tek_uydu_kosul_ciktisi.txt` | Bölüm 5.1'deki koşul sayıları |
| `../danisman/sayi_kontrol.py`, `../danisman/sayi_kontrol_ciktisi.txt` | Bölüm 7'deki sayılar ve danışman paketinin diğer sayıları |
| `../../scripts/check_lit_quotes.py`, `../../tests/test_check_lit_quotes.py` | Alıntı denetimi ve testleri |

Yeniden çalıştırma:

```bash
uv run python scripts/check_lit_quotes.py --texts <kaynak-metin-klasoru>
```

```bash
uv run python docs/literatur/tek_uydu_kosul.py > docs/literatur/tek_uydu_kosul_ciktisi.txt
```

```bash
uv run python docs/danisman/sayi_kontrol.py > docs/danisman/sayi_kontrol_ciktisi.txt
```

Kaynak metin klasöründe kaynak başına bir alt klasör bulunur ve adı kaydın `anahtar` alanıyla aynıdır. Kaynak metinleri telif nedeniyle depoda değildir. Her kaydın adresinden yeniden indirilebilir.
