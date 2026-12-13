# Literatür ön okuması — Aralık 2026

> **Durum.** 9 Aralık 2026; 10 Aralık'ta N0 incelemesinin düzeltmeleri işlendi (DEC-18, DEC-19). Asistanın ön okuması ve çürütme katmanı tamamlandı: 21 okuma kaydı, on doğrulayıcı (Bölüm 6). Belge K2'de adayın kendi okumasıyla güncellenir. Bu notta "Belge A", danışman özetidir: `docs/danisman/DANISMAN_OZETI.md`.
>
> **10 Aralık 2026 düzeltmeleri.** Danışman belgelerinin incelemesinden sonra yedi ifade kaynağa göre düzeltildi: çürütme sayımı (Özet), ±0,1 ppm için iki ayrı şirket görüşü, R1-2603080'in iki senaryosu, RAN1#126 kararının kapsamı, "UE sözde-konumu" ifadesi, TS 38.300 §16.14.10'un konusu ve T_GNSS_margin'in metre karşılığı. H4 için tek seferlik bir denemenin sonucu eklendi (Bölüm 5.6; DEC-13).
>
> **Kimin için.** Aday için K2 kapısında başlangıç noktası, danışman paketi için de özgünlük bölümünün (Belge A §6 ve Ek B) dayanağı. Bu, asistanın ön okumasıdır ve adayın okumasının yerine geçmez. Tezde bir kaynağa atıf yapılmadan önce aday ilgili bölümü kendisi okur. **K2 kararı adayındır.**

## Özet

- **Kapsam.** 21 okuma kaydının tamamı tam metinden okundu (A düzeyi). Kayıtlar 27 künyeye dayanıyor: 18 makale, bildiri ve tez ile 9 3GPP belgesi. Bir istisna var: MIT tezinin (Morrison 2025) yalnızca özeti okunabildi (B düzeyi).
- **Alıntılar kaynakta var.** Okuyucuların 168 alıntısının hepsi kaynak metinde bulundu. Bunlardan 44 iddia ayrıca elle, bağlamıyla okundu; hepsi destekleniyor.
- **Tam kapsama ya da çelişki yok.** Okuyucu hükümlerine göre hiçbir kaynak bir hedefi ya da hipotezi tam kapsamıyor, hiçbiri bir hipotezle çelişmiyor. Çürütme katmanı bu sonucu değiştirmedi.
- **Çürütme katmanı.** On doğrulayıcı, kararı taşıyan 11 okuma kaydını kaynağın kendisinden yeniden okudu (Bölüm 6).
  - Okuyucuların 88 iddiasından 82'si doğrulandı. Çürütülen 6 iddianın beşi ifade düzeyinde abartı, biri küçük bir olgu hatası (Wang vd. kaydında C6: makalenin 3GPP kaynakları yalnızca TR 38.811 ve TR 38.821 değil).
  - Belgelerdeki 39 cümlemizden 26'sı desteklendi, 13'ü abartılı bulundu. Bunlardan birinin ikinci yarısı yanlıştı (TR 38.742 kaydında S5; Bölüm 6). 13 cümlenin hepsi düzeltildi.
  - 22 ilişki hükmüne itiraz edildi; bunlardan 7'si hükmü değiştirdi.
- **G4 en çok daralan hedef.** Bachl, Lei ve Nabeel (2026), SSB'nin gerçek yapısından ölçüm varyansı türetiyor ve saat sapmasıyla kaymasını da içeren çok epoklu bir CRB'yi Monte Carlo ile doğruluyor. Doğrulayıcı bu kaynağın G4 için tehdidini "orta-yüksek" buldu. "G4'ün çoğu kapsanmış" ifademizi ise abartılı saydı. Açık kalanlar şunlar:
  - eşik etkisi ve PBCH çözme eşiği;
  - gerçekçi bağ bütçesi;
  - dalga biçimi düzeyinde ulaşılabilirlik;
  - yörünge ve saat nuisance'larıyla etkileşim.

  Tezin N0 aşaması bu yüzden katkı sayılmaz; "önceki N0 türü çalışma" olarak atıf alır.
- **G1 kısmen kapsanmış, ama "harita" olarak ayakta.**
  - Emenonye, Dhillon ve Buehrer tanımlanabilirliği FIM'in pozitif tanımlılığıyla veriyor. Yörünge hatası, önsel kullanımı ve koşul sayısı analizi yok.
  - Asistanın kontrolüne göre makalenin "tek uydu, dört zaman dilimi" sonucu fiziksel olmayan bir geometriye dayanıyor. Seçilen bir başucu geçişinde (en yüksek nokta 89,6°; dilim aralığı 10 s ve 80 s) koşul sayısı gecikme için 4e8 ve 4e12, Doppler için 1e5 ve 9e8 çıktı; bu tek geçişin değeridir, aralık tahmini değildir (Bölüm 5.1).
  - Yörünge hataları serbest bırakılırsa ölçümleri değiştirmeyen ortak hareketler kalır. Hangisinin tam olduğu hata modeline bağlı: uydu başına serbest konum ofsetlerinde ortak öteleme; Kepler öğeleriyle tanımlı hatalarda, Dünya'nın dönüşü varken, dönme ekseni etrafındaki ortak dönme (Bölüm 5.1). Bu yüzden harita önselsiz durumda hep rank eksik çıkar; anlamlı soru "hangi önsel ve hangi geometride iyi koşullu" sorusudur.
  - MIT tezinin (Morrison 2025) tam metni okunamadı. Özetine göre çok epoklu işbirliği ve Fisher bilgisiyle doğruluk sınırları içeriyor. Geçiş boyunca değişen geometriyle uydu başına ofsetleri ayırıyorsa G1'i daraltabilir; tez K2'den önce edinilmeli (Bölüm 8).
  - 3GPP, ağın terminal konumunu terminalin GNSS'ine dayanmadan doğrulamasını zaten belirtiyor: tek uydulu çoklu RTT, aşağı bağlantı zamanlama kaymasıyla birlikte (TS 38.300 §16.14.10, "UE konumunun doğrulanması"). Çekirdek ağa ölçüm anındaki doğru uydu konumu ve hızı verilebiliyor; yani yöntem doğru yörünge verisine dayanıyor. Gecikme ve hız ölçümüyle LEO konumlama kavramı bu yüzden yeni değil; G1'in özgünlüğü yalnızca yapılandırılmış nuisance kümesi altındaki tanımlanabilirlik haritasında (Bölüm 5.1).
- **G2 kısmen kapsanmış; açık kısım 3GPP RAN4'ün açık sorusuyla örtüşüyor.**
  - GNSS'siz konumdan TA ve Doppler ön-düzeltmesine giden zincir birçok çalışmada var. 3GPP de zinciri nitel olarak ve şirket sayılarıyla kuruyor: TR 38.742'nin ölçütlerinden biri "konuma dayalı ön-düzeltmeden sonra kalan uplink zamanlama ve frekans hatası" (Tablo 7.1.9.1). Doğrulayıcı bu yüzden TR'nin G2 tehdidini "düşük"ten "düşük-orta"ya çıkardı.
  - Yörünge ve saat hatasını GNSS'siz konum hatasına sınırla taşıyan iki çalışma var, ikisi de tek uyduyla: Khairallah ve Kassas (2024) deterministik en kötü durum sınırıyla, Ma vd. (2025, arXiv v2) MCRB ile. Ama hiçbiri bunu TA ve Doppler ön-düzeltme hatasına taşımıyor, önselli istatistiksel bir sınır kullanmıyor, çok uyduyla çalışmıyor ya da sonucu 3GPP gereksinimiyle karşılaştırmıyor.
  - Menzione vd. (2026), GNSS'siz öz-konumlamadan TA hatasına giden anlatıyı 3GPP PRACH sınırlarıyla zaten kuruyor; benzetimdeki efemeris ve uydu saati hataları TA sayılarına örtük olarak giriyor. Bu yüzden tezin iddiası bu taşımanın kendisi olamaz. İddia, sınır temelli ve ayrıştırılmış ele alış, yapılandırılmış nuisance'lar, Doppler ön-düzeltmesi ve H4 üzerine kurulmalı (Bölüm 5.2).
  - RAN4 katkıları kullanıcı ve uydu konum hatalarını toplamalı biçimde bütçeliyor. Başlangıç frekans doğruluğu gereksinimi (±0,1 ppm) için TR 38.742 §7.4 iki ayrı görüş aktarıyor: bazı şirketler gevşetilmesini ya da yeniden tanımlanmasını önerdi; diğerlerine göre böyle bir gereksinime gerek olup olmadığı, konumlama hatasının sınırlanıp sınırlanamayacağına bağlı.
  - G2 bu yüzden dar biçimde yazılmalı: yörünge ve saat belirsizliğinin, yapılandırılmış nuisance'larla, sınır temelli (CRB, hibrit CRB) olarak TA ve Doppler ön-düzeltme hatasına taşınması.
  - Karşılaştırma hedefi dikkatle seçilmeli. Zamanlama gereksinimi Te_NTN, GNSS konum hatası için açık bir pay içeriyor (T_GNSS_margin). ±0,1 ppm frekans gereksiniminde ise konum hatası payı yok. Üstelik bu gereksinim, yayınlanan efemerisle hesaplanan "ideal ön-düzeltilmiş" referansa göre tanımlı; efemeris hatası referansa da girdiği için gereksinimde görünmez. Yörüngeden gelen ön-düzeltme hatası bu yüzden PRACH toleranslarına ve ağ tarafı sınırlara karşı değerlendirilmeli (iki 3GPP doğrulayıcısı; Bölüm 5.2).
- **H4'ü kapsayan kaynak bulunmadı.**
  - **10 Aralık 2026 eki: H4'ün yönü belli değil (DEC-13).** Tek anlık basit bir denemede sönümlenme, bütün uydular aynı vektörle kaymışsa tam çıktı; hatalar uydudan uyduya bağımsız ve yatay yöndeyse, servis uydusu en yakın uydu iken çıkmadı (Bölüm 5.6; DEC-19). H4 beklenen bir sonuç değil, açık bir sorudur.
  - Mekanizmaya en yakın üç kaynak sönümlenmeyi hesaplamıyor: Khairallah ve Kassas 2024, Ma vd. 2025, Emenonye vd. 2026. Üçünün doğrulayıcıları da aynı sonuca vardı.
  - TR 38.742 H4'ün yalnızca saat kısmıyla tutarlı: zaman damgası tek başına saat ofsetini gecikmeden ayıramıyor. Yörünge hatasını ise toplamalı bir kaynak sayıyor (doğrulayıcı).
  - H4'ün duyarlılık kısmının deneysel bir öncülü var, ama yalnızca bir senaryoda. TR 38.742'de anılan bir şirket katkısının ilk senaryosunda (hüzme merkezi 0°, 0°) iki uyduyla gecikme hatası koşuların %80'inde 0,1 µs'nin, konum hatası 1,2 km'nin altında. İkinci senaryoda (hüzme merkezi 6,6°) gecikme hatası 3,9 µs'ye çıkıyor (R1-2603080, doğrulayıcının okuması). Modelde yapılandırılmış yörünge hatası yok, yani sönümlenme mekanizması sınanmıyor. Özgünlük mekanizmada ve onun sınır temelli analizinde.
  - H4 test edilirken başarı ölçütü açıkça tanımlanmalı: ağdaki fiziksel uplink hizalaması mı, yoksa 3GPP test referansı mı? Zamanlamada (TS 38.133) ve frekansta (TS 38.101-5) test referansı gerçek kullanıcı konumuyla ve yayınlanan efemerisle kuruluyor (Bölüm 5.6).
- **Standart motivasyonu.** RAN1, Rel-20'de terminal öz-konumlamasını değil, ağ destekli ön-düzeltmeyi seçti (TR 38.742 §8; RAN1#126 kararları, RP-262190). Tez bu yüzden "standardın yolu" olarak değil, şunların analizi olarak konumlanmalı:
  - öz-konumlama seçeneğinin sınırları;
  - genişletilen TAC ve FAC aralıklarının karşılaması gereken artık hatalar.
- **GNSS bağımlılığı fizik katmanında değil.** TS 38.211 ve TS 38.213, terminale özgü TA düzeltmesini "UE konumu"ndan hesaplatıyor; GNSS demiyor. GNSS koşulu yalnızca Aşama 2 belirtimindeki "bu sürümde" kuralından geliyor (TS 38.300 §16.14.1). GNSS'siz bir konum kestirimi bu yüzden mevcut TA ve Doppler formüllerine değişmeden girer; değişmesi gereken yalnızca Aşama 2 kuralı (doğrulayıcı).
- **Standarttan yeni bir model girdisi.** SIB19 efemerisi konumu 1,3 m, hızı 0,06 m/s adımla nicemliyor; yardım bilgisi 5–900 s geçerli (TS 38.331 V18.11.0 §6.3.2).
  - Hız nicemlemesi, efemeris çağından bu yana geçen süreyle doğrusal büyüyen bir hata üretir. Görüş doğrultusunda RMS değeri 60 s'de 1,1 m, 900 s'de 15,6 m; bu, 7 ns ve 104 ns TA hatası demek.
  - Bu hata uydudan uyduya bağımsızdır, yani yörünge belirleme kusursuz olsa bile kalan en küçük hatadır. Hem N2 aşaması hem H4 testi için somut bir girdidir (Bölüm 7).

## 1. Amaç ve kapsam

Bu ön okumanın iki amacı var:

1. Danışman paketindeki özgünlük tablosunu (Belge A §6 ve Ek B) arama özetlerine değil, okunmuş kaynaklara dayandırmak.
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
| Alıntı denetimi: `scripts/check_lit_quotes.py`, ajansız | 21 kayıt, 168 alıntı | Bulunamayan alıntı yok. 95 birebir; 62 boşluk, tire, alt-üst simge ya da aksan farkıyla; 4 araya giren şekil ya da sayfa sonuyla kesintili; 7 matematik ya da glif gürültüsü nedeniyle yakın eşleşme. Yakın eşleşmelerin yedisi de elle kontrol edildi. Bir alıntı kaynağa göre düzeltildi (mit_jcls kaydında C7); kayıtta yazılı. |
| Elle bağlam okuması | Her kayıttan en az iki iddia, toplam 44 | 44 iddianın 44'ü destekleniyor. "Hiç modellenmemiş" türü iddialar ayrıca tam metin aramasıyla sınandı. |
| Çürütme ajanı | Kararları ya da Belge A'daki sayıları taşıyan 11 kayıt, 10 ajan | Onu da bitti (Bölüm 6). |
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
| ma2025_orbital_errors | ma2025orbital | G1 | A | arXiv v2 | 2/5/1/0/0 | 2 | düşük/düşük/düşük | iddia 6/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| orbital_plane_conditioning | thornton2026orbital | G1 | A | arXiv v2 | 1/7/0/0/0 | 2 | düşük/yok/yok | planlanmadı |
| diff_leo_async_clocks | bader2026differential | G1 | A | arXiv v1 | 1/7/0/0/0 | 2 | düşük/yok/orta | planlanmadı |
| khairallah_kassas_tracking | khairallah2024ephemeris | G1 | A | kabul edilmiş yazar kopyası | 6/1/0/1/0 | 2 | düşük/orta/düşük | iddia 8/8 doğrulandı; cümle: 1 destek, 3 abartılı |
| kassas_eph_error_modeling | hayek2023ephemeris | G1 | A | yazar PDF'i | 8/0/0/0/0 | 2 | düşük/düşük/yok | planlanmadı |
| hayek_saroufim_kassas | hayek2024analysis | G1 | A | bildiri ön baskısı | 5/3/0/0/0 | 2 | düşük/yok/yok | planlanmadı |
| zhu2024_ta_leo | zhu2024timing | G2 | A | arXiv v1 | 4/3/0/1/0 | 2 | düşük/düşük/yok | planlanmadı |
| loc_based_ta_2105 | wang2021location | G2 | A | arXiv v1 | 4/3/1/0/0 | 2 | düşük/orta/düşük | iddia 7/8 doğrulandı; cümle: 2 destek, 2 abartılı |
| residual_timing_2604 | he2026edge | G2 | A | arXiv v1 | 4/2/0/2/0 | 2 | yok/düşük/yok | planlanmadı |
| vsat_rach_2609 | menzione2026enhancing | G2 | A | arXiv v1 | 1/7/0/0/0 | 2 | düşük/orta/orta | iddia 7/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| jrc147995_single_sat | menzione2026enhancing | G2 | A | arXiv v1 (JRC kaydı yalnızca künye) | 2/6/0/0/0 | 2 | düşük/orta/orta | iddia 8/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| ojcoms2026_pss_gnssfree | gallardoduval2026towards | G2 | A | yayıncı PDF'i | 3/3/1/1/0 | 2 | yok/düşük/düşük | planlanmadı |
| 3gpp_rel20_gnss_resilient | 3gpp_tr38742, 3gpp_rp261568, 3gpp_rp262891 | G2 | A | TR 38.742 V20.0.0; RP-261568, RP-262891 | 8/0/0/0/0 | 2 | düşük/düşük/düşük | iddia 6/8 doğrulandı; cümle: 3 abartılı, 3 destek |
| 3gpp_ntn_requirements | 3gpp_ts38133, 3gpp_ts38101_5, 3gpp_ts38300, 3gpp_ts38211, 3gpp_ts38213 | G2 | A | TS 38.133 ve 38.101-5 V19.6.0; 38.300, 38.211, 38.213 ilgili maddeler | 5/3/0/0/0 | 2 | yok/düşük/düşük | iddia 8/8 doğrulandı; cümle: 5 destek |
| ssb_crb_ntn | bachl2026achievable | G4 | A | arXiv v1 | 5/2/0/1/0 | 2 | düşük/yok/orta | iddia 8/8 doğrulandı; cümle: 3 destek, 1 abartılı |
| you2024_ical | you2024integrated | G4 | A | arXiv v1 | 8/0/0/0/0 | 2 | yok/yok/düşük | planlanmadı |
| mit_jcls | morrison2024sidelink, morrison2025joint | G4 | A | IEEE sürümü (NSF PAR); tezin yalnızca özeti | 3/4/1/0/0 | 3 | orta/yok/düşük | iddia 8/8 doğrulandı; ek kontrol 6/6; cümle: verilmedi |
| 3gpp_tr22837_isac | 3gpp_tr22837 | çerçeve | A | TR 22.837 V19.4.0 | 8/0/0/0/0 | 3 | yok/yok/yok | planlanmadı |

**Sütunlar.**

- **Grup:** kaynağın hangi hedef için okunduğu.
- **Düzey:** okuma düzeyi (Bölüm 2.2).
- **Alıntı:** alıntı denetiminin katmanları, sırasıyla birebir / sıkıştırma / kesintili / yakın / yok.
- **Elle:** bağlamıyla elle okunan iddia sayısı.
- **Tehdit:** okuyucunun G1, G2 ve G4 için tehdit hükmü.
- **Çürütme:** çürütme ajanının sonucu.
  - "planlanmadı": bu kayıt için çürütme ajanı yok.

## 4. Hedef ve hipotez ilişkileri

| Kaynak | G1 | G2 | G3 | G4 | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|---|---|
| emenonye2025_geoloc | kısmen | – | – | ilgili | – | ilgili | ilgili | – |
| emenonye_fundamentals | kısmen | – | – | ilgili | –\* | ilgili | ilgili | – |
| emenonye_leo_bs | kısmen | – | – | ilgili | ilgili | ilgili | ilgili | ilgili\* |
| ma2025_orbital_errors | ilgili | ilgili | – | ilgili | destekler\* | – | – | ilgili |
| orbital_plane_conditioning | ilgili | – | – | – | ilgili | – | – | – |
| diff_leo_async_clocks | ilgili | – | – | kısmen | – | – | – | – |
| khairallah_kassas_tracking | ilgili | kısmen | – | ilgili | ilgili | ilgili | ilgili | ilgili |
| kassas_eph_error_modeling | ilgili | ilgili | – | – | ilgili | ilgili | ilgili | – |
| hayek_saroufim_kassas | ilgili | – | – | – | ilgili | ilgili | – | – |
| zhu2024_ta_leo | ilgili | kısmen | – | – | – | – | – | ilgili |
| loc_based_ta_2105 | ilgili | kısmen | – | ilgili | ilgili | ilgili | – | ilgili |
| residual_timing_2604 | – | ilgili | – | – | – | – | – | ilgili |
| vsat_rach_2609 | ilgili | kısmen | – | kısmen | – | –\* | ilgili | – |
| jrc147995_single_sat | ilgili | kısmen | – | kısmen | ilgili\* | ilgili | ilgili | – |
| ojcoms2026_pss_gnssfree | – | ilgili | – | kısmen | – | – | – | – |
| 3gpp_rel20_gnss_resilient | ilgili | kısmen | – | ilgili | – | ilgili\* | – | destekler\* |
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
- **–:** konuyla ilgisi yok;
- **\*:** doğrulayıcı bu hükme itiraz etti; itiraz ve önerdiği hüküm Bölüm 6.1'de.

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
  - Doğrulayıcı bunu bağımsız olarak doğruladı. İki kullanıcı ve 11 uyduyla kurduğu örnekte Jacobian 24×19 ve rankı 18; sıfır uzayı, 13 saat ofsetinin hepsine eklenen ortak sabit. Makalenin sayım koşulu (Denk. 17) makalenin kendi örneğinde (iki kullanıcı, altı uydu) eşitlikle sağlanıyor (14 = 14), ama ayar yüzünden rank en çok 13. Yani sayım koşulu gerekli, ama yeterli değil.
  - Doğrulayıcının yapı notu: yan bağlantı iki yönde ölçüldüğü için bir çiftin toplamı kullanıcılar arası mesafeyi, farkı da saat farkını doğrudan veriyor. Geriye ortak ayar ve uydu başına ofsetler kalıyor. Mutlak konum yalnızca görüş doğrultularının kullanıcılar arası tabanda değişmesiyle giriyor; bu, diferansiyel GNSS'teki çift fark yapısı. Taban mesafeye göre uzun değilse, önsel ya da zamanla değişen geometri olmadan işbirliği mutlak referansın yerini tutmuyor.
  - Doğrulayıcının yeniden hesabı (300 rastgele geometri; 550 km kabuk; 25° maske): kullanıcı başına konum sınırının medyanı 500 m tabanda 1,74 km, 5 km tabanda 185 m. Uydu saatleri biliniyorsa 0,26 m. Makalenin Şekil 2'de gösterdiği yaklaşık 44–61 m ortalama hatalar (10–14 uydu; doğrulayıcının şekilden piksel okuması) bu yanlılıksız sınırın çok altında. Doğrulayıcıya göre bunlar örtük önsellerden geliyor (sıfır saatle başlatma, LM sönümü). Şekil 5'teki CRLB eğrisi de tanımlanan modelin sınırına benzemiyor.
  - Doğrulayıcıya göre bu kusurlar G1'i önceden kapsamıyor; tersine, rank ve eşdeğer FIM temelli bir tanımlanabilirlik haritasının gerekçesini güçlendiriyor.
- **Thornton vd. (2026).** Yalnızca Doppler kullanıldığında tek geçişin FIM'i, yörünge düzlemi normali doğrultusunda neredeyse rank eksik. Bu bileşen, alıcının düzlem dışı uzaklığıyla orantılı olarak bastırılıyor. Modelde nuisance yok.
- **Bachl vd. (2026).** Nuisance'sız (N0) durumda epok sayısı ve aralığı üzerinden bir koşullanma haritası veriyor (Şekil 3). Doğrulayıcının notu: tez nuisance'sız gözlemleri yeni diye sunamaz.
- **Kassas grubunun efemeris çalışmaları.** Kaynaklar: hayek2023ephemeris, hayek2024analysis, khairallah2024ephemeris; ayrıca Saroufim–Kassas 2025, B düzeyi.
  - Konum hatasında along-track bileşen baskın ve enlem argümanında doğrusal büyüyor. Hız hatası ise çoğunlukla radyal (Khairallah–Kassas doğrulayıcısı).
  - Hata, RSW çerçevesine analitik olarak eşleniyor.
  - Efemeris, konumu bilinen bir alıcıyla izleniyor; yani çapalı mimari.
- **Bilinen başka bir sonuç.** Efemeris önselli hibrit CRB'nin kendisi yeni değil: Fan vd. 2026 (B düzeyi) ve klasik Ho–Chan ile Sun–Ho çizgisi (eleştirmen).
- **3GPP (iki 3GPP doğrulayıcısı).**
  - TS 38.300 §16.14.10 ile TS 38.133 §9.9C.4 ve §10.1.25C, ağın UE konumunu doğrulaması için tek uydulu çoklu RTT'yi belirtiyor. Gözlemler terminal ve gNB alma-gönderme farkları ile aşağı bağlantı zamanlama kayması (mesafe hızı türünden bir gözlem). Çekirdek ağa "ölçüm anında doğru uydu konumu ve hızı" verilebiliyor; yani yöntem, tezin incelediği yörünge hatasını varsayımla dışarıda bırakıyor. Doğrulayıcı bu yüzden G1 tehdidini "yok"tan "düşük"e çıkardı.
  - R1-2603080 (TR 38.742'nin [49] numaralı kaynağı): çok uydulu aşağı bağlantı zaman damgalarından konumu ve terminal saat sapmasını kısıtlı en küçük karelerle çözüyor. Terminal saat kayması ile uydu konum kaymasını bağımsız, kesik Gauss gürültüye (30 ve 50 ns) katıyor; CRB yok.
  - R1-2601963 ([16]): 50 ns'lik uydular arası eşzamanlama hatası, DL-TDOA'nın %95'lik yatay hatasını 67,6 m'den 334 m'ye çıkarıyor (0° enlem, 20° maske). Bu bir uydu saati artığı; TR bunu hiç anmıyor.
  - Bu katkıları asistan okumadı; doğrulayıcı kendi metinlerinden okudu.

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

- **Ayar simetrileri.** Ölçümleri değiştirmeyen ortak hareketler var; hangisinin tam olduğu hata modeline bağlı.
  - Uydu başına serbest konum ofsetlerinde, kullanıcıya ve tüm uydulara uygulanan ortak öteleme tam bir simetridir (Emenonye vd. 2026, Ek A; doğrulayıcı sayısal olarak doğruladı).
  - Kepler öğeleriyle tanımlı hatalarda iki cisimli hareket dönmeye göre değişmez, ama Dünya'ya sabit kullanıcı ve J2 bu simetriyi bozar. Geriye dönme ekseni etrafındaki ortak dönme kalır: tüm yörüngelerde ortak RAAN kayması ile kullanıcının boylam kayması. Bu, Ma vd. (2025, Ek B) sonucunun çok uyduya genellemesi; ma2025 doğrulayıcısının notu.
  - Bu yüzden önselsiz harita her zaman rank eksik çıkar. Haritanın değişkeni "önsel gücü" olmalı.
- **Çok uydulu ölçümün uygulanabilirliği.** Menzione vd. (2026, s. 2), Ku/Ka bandındaki terminallerin aynı anda birden çok uyduyu dinlemesinin bugünkü belirtimlerde desteklenmediğini yazıyor. Doğrulayıcıya göre bu, çok uydulu bir FR2 düzenine karşı bir uygulanabilirlik itirazı olarak gelebilir. Bant kararı (PD-5) bunu hesaba katmalı; o bantta çok uydulu ölçüm sıralı olmak zorunda kalabilir.
- **Sınır türü katkı değil.** Hibrit CRB türü yeni olmadığından katkı sınırın kendisinde değil, haritada ve onun gereksinimle bağlantısındadır.
- **Okunmamış en yakın adaylar.**
  - Zhou vd. 2025 (SPOC, eşzamanlı konumlama ve yörünge düzeltmesi, çapasız) yalnızca özetinden okundu.
  - Morrison'un MIT tezi (2025) yalnızca özetinden okundu. Özete göre tez, zaman boyunca bir yumuşak bilgi filtresi ve Fisher bilgisiyle "konumlama ve eşzamanlama doğruluk sınırları" içeriyor. MIT DSpace bir CAPTCHA sayfası döndürüyor; arXiv ya da dergi sürümü bulunamadı. Doğrulayıcıya göre tez, geçiş boyunca değişen geometrinin uydu başına ofsetleri ayırdığı çok epoklu bir FIM içeriyorsa H3'e değer ve G1 tehdidini orta-yükseğe çıkarır.

**Hüküm:** kısmen kapsanmış. G1, "hibrit CRB" olarak değil, "yapılandırılmış nuisance ve önsel altında Kepler geometrisinde koşul sayısı haritası" olarak ayakta. 3GPP'nin, ağın UE konumunu çoklu RTT ile doğrulaması ve şirket katkıları kavramı yeni olmaktan çıkarıyor; harita ise hiçbirinde yok.

### 5.2 G2 — GNSS'siz uplink senkronizasyonu

**Bilinenler.**

- **Zhu vd. (2024).** Üç uydudan tek seferlik SSB frekans ofsetiyle yalnızca Doppler kullanan öz-konumlama yapıyor.
  - TA'yı kestirilen konumdan hesaplıyor.
  - Efemeris tam biliniyor.
  - TA hatası ±0,1 ms; bu, 3GPP zamanlama gereksinimiyle değil TAC aralığıyla karşılaştırılıyor.
- **Wang vd. (2021).** Ardışık SSB'lerden TDOA ve FDOA alıyor ve TA'yı geometriden kuruyor. TA hatası tek uyduda km, 4–8 uyduda metre mertebesinde.
  - Senaryo 1'de efemeris hatasız biliniyor. Senaryo 2'de uydunun konumu kestiriliyor, ama kullanıcının konumu ve hızı GNSS'ten biliniyor ve yörüngenin yarıçapı ile düzlemi biliniyor; yani GNSS'siz değil.
  - Kısıtlı CRLB (Marzetta türü) kullanıcının konumu ve hızı için türetiliyor; TA için sınır yok. Özetteki "TA kestiriminin kısıtlı CRLB'si" ifadesi bu yüzden yanıltıcı (doğrulayıcı).
  - TA hatası Monte Carlo ile 0,67 ms'lik bir döngüsel öneke karşı değerlendiriliyor. Makale bunu 15 kHz alt taşıyıcı aralığının standart değeri diye sunuyor; oysa NR'de 15 kHz'teki normal önek yaklaşık 4,69 µs, 0,67 ms ise uzun PRACH biçimi 1'in önekine (yaklaşık 0,684 ms) yakın (doğrulayıcı). Bu ölçüt Te_NTN'den (716–944 ns) yaklaşık 700–940 kat gevşek. Tek uydudaki 14 km hata gidiş-dönüşte yaklaşık 93 µs, iki uydudaki 2,2 km yaklaşık 15 µs ediyor; ikisi de Te_NTN'nin çok üstünde. Yani tez bu çalışmadan yalnızca nuisance'larla değil, gereksinimle de ayrılıyor.
  - TA hatası, pencerenin başındaki ilk SSB anında, yalnızca birinci uyduya olan tek yönlü mesafe hatası (Denk. 67). Uplink gönderim anına öngörü incelenmiyor.
  - Çok uydulu TDOA ve FDOA, uyduların örtük olarak eşzamanlı olduğunu varsayıyor; H3 türü uydu başına zaman ve frekans ofseti tam da burada girer.
- **Menzione vd. (2026).** Tek hizmet uydusu izleyebilen VSAT için bir zincir kuruyor: AoA'dan kaba konum, ardından FoA ve ToA, sonra LMKF.
  - Yükseklik, saat sapmasından ayrılamadığı için yüzeye kısıtlanıyor.
  - Efemeris hatası, görüş doğrultusuna izdüşürülmüş Gauss bir terim.
  - Benzetimdeki ölçümlerde efemeris (1,5 m; 0,1 m/s), uydu saati (6,5 m) ve hüzme başına (±10 m) hatalar var ve sonuçtaki konum hataları TA'ya eşleniyor. Yani yörünge ve saat hatası TA sayılarına örtük olarak ulaşıyor. Ama etkileri ayrıştırılmıyor, sınır temelli değil ve TA eşlemesi iki nokta için aynı uydu konumunu kullandığından yörünge hatası eşlemede rol oynamıyor (doğrulayıcı).
  - Konum hatasından çıkan en büyük gecikme farkı metinde 3GPP FR2-NTN PRACH sınırlarıyla (0,65–8,11 µs) karşılaştırılıyor. Doğrulayıcıya göre Şekil 14'teki 60° ve 70° eşikleri bu sınırların ikisinden de yeniden üretilemiyor. Tablo 4'teki "ortalama" değerler de RMSE değil, nokta başına %95 hatalarının ortalaması. Tez kendi sınırını ve istatistiğini açıkça yazmalı.
  - Doppler'in ihmal edilebilir olduğu tek bir cümleye dayanıyor. 31,14 kHz, 120 kHz alt taşıyıcı aralığının yaklaşık %26'sı ve terminal frekans hatası gereksinimi sınanmıyor. G2'nin Doppler ön-düzeltme kısmı açık.
  - Doğrulayıcının uyarısı: makale aynı anlatıyı kuruyor; GNSS'siz öz-konumlamadan TA hatasına, 3GPP PRACH sınırlarına karşı, Rel-20 GNSS-resilient bağlamında. Tez "yörünge ve saat hatasını GNSS'siz konumlamadan TA'ya taşımak" için tek başına özgünlük iddia edemez. İddia edebilecekleri: sınır temelli ele alış, yapılandırılmış ya da zamanla ilişkili nuisance'lar, çok uydulu yalnız gecikme ve Doppler düzeni, Doppler ön-düzeltmesinin terminal frekans hatası gereksinimine karşı sınanması ve H4.
- **Gallardo-Duval vd. (2026).** PSS ile frekans kestiriminin ±0,1 ppm gereksinimini karşılayıp karşılamadığını Monte Carlo ile inceliyor.
- **Khairallah ve Kassas (2024).** Doğrulayıcının itirazıyla eklendi.
  - Uydu konum ve hız hatalarının (RTN) ve saat hatalarının (sapma ve kayma) pseudorange ve pseudorange hızı artıklarına birinci mertebeden etkisini modelliyor (Denk. 13 ve 17).
  - Eksen başına en büyük hatalardan artıklar için sınır kuruyor. Sonra tek uydunun geçişindeki artıkları tek bir NLS adımıyla sabit bir alıcının konum ve saat hatasına taşıyor (Denk. 19–22).
  - Doğrulayıcıya göre bu, "yörünge ve saat hatasının GNSS'siz konumlamadan sınırla taşınması" alt iddiası için doğrudan bir öncül; bu alt iddia için tehdit yüksek. Uplink, TA, ön-düzeltme ya da 3GPP yok.
- **Ma vd. (2025, arXiv v2).** Doğrulayıcının itirazıyla eklendi.
  - TLE yaşına bağlı gerçek yörünge hatası istatistiklerini (Kepler öğelerinde, ortalaması sıfır olmayan Gauss dağılım) MCRB ile GNSS'siz terminal konum hatasına taşıyor. Şekil 5 bunu takımyıldız başına TLE örnekleri üzerinden ortalıyor. Bu, G2 zincirinin ilk halkası.
  - Tek uydu; AoD, gecikme ve Doppler. Saat yalnızca sabit bir sapma; kayma ve frekans ofseti yok.
  - TA ya da Doppler ön-düzeltme hatası hesaplanmıyor; 3GPP belgeleri yalnızca motivasyon olarak anılıyor.
  - Baz istasyonlarıyla MAP yörünge kalibrasyonundan sonra bile konum hatası bir tabana oturuyor: en yüksek güçte (80 dBm) yaklaşık 120 m, sınır yaklaşık 37 m (Şekil 9).
- **He vd. (2026).** GNSS tabanlı ön-düzeltmeden sonra kalan TA hatasını inceliyor. Efemeris ve kullanıcı konumu hatalarını bağımsız terimler olarak topluyor (Denk. 11).
- **TR 38.742 ve durum raporları.**
  - Çözüm 2A (DL-TDOA, §7.1.9.3). Birçok şirkete göre çok uydulu DL-TDOA, elverişli konuşlanma ve görünürlük koşullarında yaklaşık 1 km ya da daha iyi kaba konum verebilir. Bazı şirketlere göre tek uydulu DL-TDOA uzun ölçüm süresi gerektirebilir ve ancak birkaç km doğruluk verebilir; gerçekçi saat kayması, LO doğruluğu ve sınırlı arama pencereleri başarımı belirgin biçimde düşürebilir. Bir şirket, TS 38.214'teki PRS arama penceresi sınırları uygulanınca belirgin bir düşüş bildiriyor.
  - §7.1.9.3'e göre yaklaşık 1 km doğruluk, PRACH ön-düzeltmesini mevcut formatların toleransı içinde tutabilir. TR'nin ölçütlerinden biri doğrudan G2'nin büyüklüğü: "konuma dayalı ön-düzeltmeden sonra kalan uplink zamanlama ve frekans hatası" (Tablo 7.1.9.1).
  - TR'deki en yakın hata-gereksinim eşlemesi ETRI'nin katkısı ([41], §7.1.11.3): zaman damgalarıyla, başucu hüzmesinde birleşik gecikme ve Doppler kesinti olasılığı yaklaşık %0,2 (LEO 600 km, 2 GHz, PRACH C2, 1,6 s pencere). Yörünge hatası yok.
  - §7.2.3.2'nin nitel sonucu: kullanıcı konumundaki belirsizlik ve yörünge dinamiği, kestirilen ile gerçek uplink frekans ofseti arasında uyumsuzluk yaratabilir; açık döngü düzeltme gereken frekans doğruluğunu korumaya yetmez.
  - Senaryo 2 (önceden alınmış GNSS konumu, X km konum belirsizliği), LEO 600 km. Kısa PRACH formatlarında X = 1 km'de birçok format çalışıyor, X = 5 km'de yalnızca C2-15 (Tablo 6.1.5-8, S bandı). Uzun formatlarda X = 5 km'de Format 0–2 (Tip A ve B) ile sınırsız Format 3 çalışıyor; X = 10 km'de Format 1 ve 2 Tip B hâlâ çalışıyor (Tablo 6.1.5-7).
  - Öneri (§8): ilk erişim için referans konuma ya da ağın verdiği TA ve Doppler bilgisine dayalı ön-düzeltme. DL-TDOA ile öz-konumlama (Çözüm 2A) öneriler arasında yok. §8'in notuna göre öneri, çalışma kaleminin tasarım kısıtına dayanıyor; kısıt olmasaydı farklı olabilirdi.
  - RAN1#126 bu ön-düzeltmeyi kabul etti; genişletilmiş TAC ve FAC aralıklarını ise incelemeye aldı ("RAN1 is to consider"; RP-262190). RAN1#127, TA kayma hızının birikmiş kapalı döngü frekans ayarından türetilmesini (TA_drift = FA/f_UL) belirtime eklemeye karar verdi. Değişiklik istekleri RAN#114'e (7–10 Aralık 2026) sunuldu; henüz belirtimde değil (RP-262891, doğrulayıcı).
  - Yöntem notu (doğrulayıcı). TR'nin ilk erişim sonuçları analitik bir en kötü durum hesabı (§6.1). Bağlı mod sonuçları şirketlerin bildirdiği değerlendirmeler (§6.2.3). §7 çoğunlukla şirket görüşlerinin nitel bir derlemesi. TR'de yörünge hatası için model ya da Fisher/CRB türü bir sınır yok; uydu saati artığı hiç geçmiyor ("clock" geçişlerinin hepsi terminal saati).
- **RAN4.** Asistan alıntıları indirilen metinde buldu.
  - R4-2606933, gidiş-dönüş gecikme kestirim hatasını kullanıcı ve uydu konum hatalarının toplamı olarak yazıyor: "Tp = Tp,ue + Tp,sat". Sayısal değerler hâlâ [X] m ve [Y] m.
  - R4-2607873'te CMCC'ye göre Çözüm 2A, Te_NTN'yi hem kullanıcı konumu hem uydu hatasıyla genişletiyor.
  - Aynı belgede Ericsson, RAN4'ün "konumlama hatasının sınırlanıp sınırlanamayacağını" tartışması gerektiğini; sınırlanamıyorsa açık döngü frekans gereksiniminin gereksiz olduğunu yazıyor.
- **RAN4, GNSS'siz işletim (RP-262891; doğrulayıcının okuması).**
  - Terminal frekans hatası, terminalin elindeki bilgiyle (GNSS konumu ya da referans konum, efemeris, açık frekans ayarı komutları) hesaplanan "ideal ön-düzeltilmiş" frekansa göre tanımlanıyor (RAN4#120-bis).
  - Te_NTN (RAN4#121). Dünya'ya göre hareket eden hücrelerde GNSS hatası da uydu hatası da çıkarıldığı için karasal değerler geçerli (12·64·Tc ≈ 0,39 µs); bu kabul edildi. Dünya'ya sabit hücrelerde yalnızca GNSS hatası çıkarılıyor; seçenekler 19, 16 ve 17·64·Tc (yaklaşık 0,62, 0,52 ve 0,55 µs) hâlâ açık.
  - TR 38.742 §7.4 (RRM): Te_NTN'nin "referans konum kullanımı, eskimiş UE konumu, uydu konum hatası ya da alternatif konumlama yöntemleri"ni hesaba katması gerekebilir. G2 için doğrudan bir bağlantı noktası.
- **Gereksinimlerin yapısı (ntn doğrulayıcısı).**
  - Zamanlama ve frekans asimetrik bütçeleniyor. Te_NTN'de GNSS konum hatası için açık bir pay var (T_GNSS_margin). TS 38.101-5 ise GNSS'i hiç anmıyor: ±0,1 ppm gereksiniminde konum hatası payı yok ve testte terminal konumu önceden veriliyor (Ek G.4.2). GNSS'siz bir terminalin Doppler ön-düzeltme hatası, ayrı bir alt bütçe olmadan, osilatör ve uygulama hatasıyla birlikte ±0,1 ppm'e sığmak zorunda.
  - Doğrulayıcının mertebe hesabı: 0,1 ppm yaklaşık 30 m/s mesafe hızı. Mesafe hızının kullanıcı konumuna duyarlılığı v_uydu/mesafe mertebesinde; 1000 km mesafede yaklaşık 7,5·10⁻³ 1/s (asistanın sayısal örneği). Yani birkaç km'lik konum hatası bile sığabilir. Tezde sınanmalı.
  - Efemeris güncellemesindeki sıçramalar muaf. Uydu konumu güncellenince N_TA,adj^UE'deki değişim zamanlama sınırlarına girmiyor (TS 38.133 §7.1C.2.1); TA ayarı doğruluğu da bunu kapsamıyor (§7.3C.2.2). Bu, efemeris çağları arasında büyüyen bir öngörü hatasıyla tutarlı. LEO testlerinde efemeris çağı 2,56 s'de bir, geçerlilik 5 s (Tablo A.3.36.5-1).
- **Wang vd.'yi atıf yapan çalışmalar, yalnızca OpenAlex özetinden (doğrulayıcı).** Qin, Li ve Cheng (CISCE 2026): tek uydudan pseudorange ve Doppler ile konum, saat ofseti ve kaymasını yükseklik açısına göre ağırlıklandırarak birlikte kestiriyor (G1 nuisance'ları, G4). Yeo ve Lee (IEEE Access 2024): ölçülen aşağı bağlantı zaman kaymasından EKF ile GNSS'siz uplink TA kuruyor (G2, H4). İkisi de okunmadı.
- **Eleştirmen, B düzeyi.** Aynı zincir SPIN (2023), Qi vd. (2025) ve SN2'de (2025) de var. SPIN ve SN2'nin tam metnine ulaşılamadı; G2'yi daraltabilecek iki kaynak bunlar.

**Açık görünen.** Yörünge ve saat hatasından konum hatasına giden ilk halkayı iki çalışma tek uydu için bir sınırla kurdu: Khairallah ve Kassas deterministik, Ma vd. MCRB ile. Açık kalanlar:

- hatanın TA ve Doppler ön-düzeltme hatasına eşlenmesi;
- en kötü durum sınırı ya da uyumsuzluk analizi yerine önselli istatistiksel sınır (hibrit CRB, Schur tümleyeni);
- çok uydulu ortak kestirim;
- PRACH toleransları, Te_NTN ve ağ tarafı sınırlarla karşılaştırma. ±0,1 ppm, efemeris hatasını tanım gereği dışarıda bıraktığı için tek başına uygun hedef değil.

Bu, RAN4'ün başlangıç frekans doğruluğu için sorduğu soruyla ("konumlama hatası sınırlanabilir mi") doğrudan örtüşüyor.

**Hüküm:** zincirin kendisi yeni değil. Yörünge ve saat hatasından konum hatasına sınır temelli ilk halka da tek uydu için yapılmış: deterministik olarak Khairallah ve Kassas, MCRB ile Ma vd. Doğrulayıcılar bu alt iddia için tehdidi "yüksek" ve "düşük-orta" buldu; G2'nin bütünü için "orta" hükmüne katıldılar. Önselli istatistiksel sınırla, çok uyduyla, TA ve Doppler ön-düzeltme hatasına kadar taşınan ve gereksinimle karşılaştırılan analiz açık görünüyor; tezin en ayırt edici parçası bu. Benzetimle örtük taşıma Menzione vd.'de var; özgünlük taşımanın kendisinde değil, sınır temelli ve ayrıştırılmış ele alışta, Doppler tarafında ve H4'te. 3GPP de zinciri nitel olarak ve şirket sayılarıyla kuruyor (TR 38.742 Tablo 7.1.9.1). G2 bu yüzden dar biçimde yazılmalı: yörünge ve saat belirsizliğinin, yapılandırılmış nuisance'larla, sınır temelli olarak TA ve Doppler ön-düzeltme hatasına taşınması. Konumlama 3GPP'nin seçtiği yol olarak değil, şu ikisinin analizi olarak sunulmalı (eleştirmenin önerisi):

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
- **Morrison (MILCOM 2024).** Gürültü varyansı bant genişliği ve SNR'den klasik ifadeyle giriyor (Denk. 27). RS süresi, işlem kazancı, yükseklik açısına bağlı C/N0 ya da eşik analizi yok (doğrulayıcı). G4 için tehdit düşük.
- **Menzione vd. (2026).** Doğrulayıcıya göre yalnızca ToA CRLB'si PSS/SSS yapısından türetiliyor (standart bir OFDM sınırı). FoA CRLB'si önceki bir çalışmadan alınıyor; AoA için genel bir dizi CRB'si kullanılıyor ve öğe SNR'sine karşı çiziliyor. Hata bütçesinde sabit değerler var (0,3 m; 0,1 m/s) ve eşik bölgesi varsayımla dışlanıyor. Okuyucunun "G4 orta" puanı bu kaynak için cömert; doğrulayıcıya göre G4 için daha güçlü tehditler Binder vd. (ION ITM 2026) ve Edjekouane vd. (OJ-COMS 2025). İkisi de okunmadı (Bölüm 8).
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

- **Ma vd. (2025, Ek B).** Kullanıcıyı ve uyduyu tek bir katı cisim olarak döndürmek, tek kullanıcının bütün ölçümlerini değiştirmiyor. Yörünge normali etrafındaki bir dönme, uydunun along-track kayması ile kullanıcının yer izi boyunca kaymasının toplamıdır. Bu yüzden tek uydu, önsel ya da referans olmadan bu ikisini ayıramaz. Bu, H1'in tek düzlem yarısıyla tutarlı, ama farklı ve idealize bir ifade. Doğrulayıcıya göre makale tek uyduyu inceliyor; along-track hatayı yer izi boyunca kaymayla karşılaştırmıyor ve birden çok düzleme bakmıyor. Bu yüzden hüküm "destekler" değil, "kısmen ilgili".
- **Okuyucu notu ve doğrulayıcı kontrolü.** Tüm yörünge hataları serbestse aynı küresel dönme argümanı her düzlem sayısında geçerli. Emenonye vd. (2026) için doğrulayıcı, Ek A'daki Jacobian'da ortak mod vektörünün sıfır uzayında olduğunu sayısal olarak buldu: uydu başına yapılandırılmamış 3B ofsetlerde bu doğrultu her takımyıldız geometrisinde kalır. Düzlem çeşitliliği yalnızca yapılandırılmış bir hata modelinde (ör. uydu başına yalnız along-track) ya da uydu başına önsel altında işe yarar.
- **ma2025 doğrulayıcısı, Kepler öğeleri için.** Aynı sonuca vardı. Serbest yörünge hatalarında dönme ekseni etrafındaki ortak dönme, her düzlem sayısında tam bir ayar olarak kalıyor. Bu dönmenin her uydudaki along-track bileşeni yaklaşık r·ΔΩ·cos i.
- **Emenonye vd. (TIT 2025).** Tek uydudan dört dilimde 3B konumun mümkün olduğunu söylüyor. Bu H1'e karşıt bir iddia, ama fiziksel olmayan geometriye dayanıyor (Bölüm 5.1). Tez bunu karşıt iddia olarak anıp Kepler geometrisinde koşulluluğu göstermeli.
- **Khairallah ve Kassas (2024).** Konumu bilinen bir çapayla tek geçiş along-track hatayı gözlüyor: 7,1 km'den 0,7 km'ye, yaklaşık 6 dakikada (s. 13). Doğrulayıcıya göre bu, H1'in öncülüyle tutarlı: karışma, bilinmeyen kullanıcı konumuyla ortaya çıkıyor.
- **Wang vd. (2021).** Senaryo 1'in bir örneğinde iki düzlemde ikişer uydu, tek düzlemdeki dört uyduya göre daha düşük TA hatası veriyor. Doğrulayıcının Şekil 14 okumasıyla en büyük hata yaklaşık 2,5 m'ye karşı 63 m. Ama efemeris hatasız ve makale farkı GDOP'a bağlıyor. Doğrulayıcıya göre bu H1'i desteklemiyor, yalnızca bağlam: modelde yörünge hatası olmadığı için along-track hatanın ayrışıp ayrışmadığını sınamıyor.
- **Eleştirmen.** Klasik Transit Doppler konumlama yazını, tek geçişli çözümdeki along-track ve zaman belirsizliği için olası bir öncül. Örnek: van Graas'ın PLANS 2023 derlemesi, yalnızca özetinden. Aday bunu, H1'i yeni diye sunmadan önce kontrol etmeli.

**Hüküm:** H1, hangi hata modeli altında sorulduğu belirtilerek yeniden yazılmalı. Önerilen biçim: *"Uydu başına yalnız along-track yörünge hatası modelinde, bu hata ile terminalin yer izi boyunca kayması ancak farklı iz yönlerine sahip düzlemlerden uydu gözlendiğinde ayrışır. Tam RTN hata modelinde ayrışma uydu başına önsel gerektirir ve derecesi önsel gücüne bağlıdır."* Bu yeniden yazım bir karar değil, öneridir; kayda girmesi için adayın onayı gerekir.

### 5.5 H2 ve H3

- **H2.** H2 şunu söylüyor: mesafe ivmesinin yaklaşık sabit olduğu kısa pencerede along-track hata, uyduya özgü frekans ofsetinden ayrılamaz.
  - Bunu sınayan bir kaynak bulunmadı.
  - Emenonye vd.'nin bağlantı başına frekans ofseti modelinde along-track hata yok.
  - Bachl vd. 40° maskeyle uydu başına yayın en çok yaklaşık 100 s sürdüğünü veriyor (330 km). Bu, kısa pencere testlerinin geometrisini sınırlar. Tezin 550 km senaryosunda geçiş daha uzun.
  - Menzione vd. (2026, s. 17–18): ilk kayma kestirimi, FoA hataları ile uydu efemerisinin izdüşüm hatasıyla sınırlanıyor; yani tek epokta efemeris hız hatası ile mesafe hızı ofseti karışıyor. Tek uydu izlendiğinden terminal kayma durumu uyduya özgü frekans ofsetini de emer. Doğrulayıcıya göre H2 ile bağ zayıf: pencere uzunluğu incelenmiyor ve uydu saatinin kararlılığı ihmal ediliyor.
  - Khairallah ve Kassas, tek uyduda alıcı ile uydu arasındaki fark kaymasını (yani uyduya özgü frekans ofsetini) along-track hatayla birlikte kestiriyor, ama konumu bilinen bir alıcıyla ve sıkı bir önselle. Doğrulayıcıya göre H2 orada sınanmıyor: çapa, sıkı frekans ofseti önseli ve ayrılabilirlik analizinin yokluğu yüzünden.
  - 3GPP. TR 38.742 §7.2.2.5'teki karışma (TA kaymasının frekans ayarı davranışından her zaman güvenilir biçimde çıkarılamayabileceği) ağ tarafında, bağlı modda ve terminal osilatörüyle ilgili. Doğrulayıcıya göre H2 ile ilişkisi teğet. TS 38.300 §16.14.2.2 besleyici bağ Doppler'ini ve aktarıcı frekans hatasını ağ uygulamasına bırakıyor. Uydu başına bir frekans ofseti bu yüzden makul bir model seçimi, ama belirtim büyüklüğü hakkında bir şey söylemiyor: H2'nin öncülüyle tutarlı, kanıtı değil.
- **H3.** Saroufim ve Kassas (2025, Teorem 1) efemeris ve zamanlama hatasını ayırıyor, ama konumu bilinen sabit bir alıcıyla. Yani doğrudan fakat çapalı bir öncül var. Tezin H3'ü çapasız durum için anlamlı. Saroufim–Kassas'ın tam metni K2'de A düzeyinde okunmalı. Khairallah ve Kassas'ın çapalı tek geçişinde radyal konum 100 m önselinin altına inmiyor; saat sapması da 5 dakikada yalnızca yaklaşık 300 m'den 100 m'nin altına iniyor (Şekil 4 ve 7, şekilden okuma). Bu, radyal ofset ile zaman ofsetinin tek geçişte zayıf ayrıldığıyla tutarlı, ama makale bunu incelemiyor. Menzione vd.'nin benzetiminde hüzme başına sapma, her hüzme değişiminde yeniden çekiliyor; Dünya'ya göre hareket eden hüzmelerde bu yaklaşık 20 s'de bir oluyor (Şekil 3, doğrulayıcının okuması). H3 için önemli: böyle bir mimaride uydu başına zaman ofseti geçiş boyunca sabit değil, hüzme başına parça parça sabit olabilir. 3GPP'de de bir örnek var: R1-2601963'te 50 ns'lik (yaklaşık 15 m) uydular arası eşzamanlama hatası DL-TDOA hatasına baskın (Bölüm 5.1). Tüm NTN RRM uygunluk testlerinde ise ortak TA parametreleri sıfır; yani uydu başına zaman ofsetinin 3GPP'deki karşılığı testte hiç sınanmıyor (TS 38.133 Tablo A.3.36.5-1).

### 5.6 H4 — Ön-düzeltmede yörünge hatasının sönümlenmesi

**Mekanizmaya en yakın kaynaklar.**

- **Khairallah ve Kassas (2024), §IV-B.** Alıcı, ölçümleri kendi hatalı efemeris modeline uyduracak biçimde durumunu güncelliyor. Bu tek bir NLS adımı: makalenin kendi sözüyle düzeltme, ölçüm farkının H'nin değer uzayına dik izdüşümü (s. 11). Makale yalnızca emilen kısmı, yani konum hatasını hesaplıyor.
  - Doğrulayıcının düzeltmesi: TA pseudorange değil mesafe kullanır. Uydurulan durumda mesafe hatası, uydurma sonrası artık (I − H(HᵀH)⁻¹Hᵀ)Δz ile uydurmanın emdiği saat sapması parçasının (c·Δb̂) toplamıdır. Doppler için benzeri mesafe hızı ve kaymayla kurulur. İkisi de gönderim anında değerlendirilmeli; bu an ölçüm penceresinin dışında olabilir. Makale ikisini de hesaplamıyor.
  - Bölüm V-C'de H4'ün öncülünü sınayacak veri var: SGP4 efemerisli EKF yaklaşık 6,9 km sapıyor ve tutarsız (s. 14). Ama inovasyonlar ya da uydurma sonrası artıklar raporlanmıyor.
- **Ma vd. (2025), §IV-B.** MCRB'nin "sözde-gerçek" parametresi tam olarak, inanılan yörünge altında ölçümleri en iyi yeniden üreten konum ve saat sapması; yani H4'ün mekanizması. Makale yalnızca konum sapmasını veriyor; saat sapmasını ve kalan gecikme ve Doppler uyumsuzluğunu vermiyor (doğrulayıcı bunu doğruladı). Ölçüm kümesinde uydu tarafı AoD de var ve yüksek SNR'de sözde-gerçek uzlaşmayı o belirliyor. Bu yüzden makaledeki km düzeyindeki tabanlar, H4'ün yalnız gecikme ve Doppler kullanan düzenine taşınamaz.
- **Emenonye vd. (2026).** Makale H4'ü ele almıyor. Ek A'daki gradyan yapısından çıkan, bizim çıkarımımız: kullanıcıya ve tüm uydu ofsetlerine uygulanan ortak öteleme ve hız kayması, tüm gecikmeleri ve Doppler'leri değiştirmiyor. Doğrulayıcının notu: makalenin ortak modelinde bu doğrultu konuma emilmiyor, tanımlanamıyor. Emilme ancak terminalin inanılan yörüngeyi kullandığı uyumsuz modelde ortaya çıkar; H4'ün mekanizması budur ve makale bu durumu incelemiyor. Bu yüzden makaleye yalnızca gradyan yapısı için atıf yapılmalı, H4 bağlantısı tezin kendi türetimi olarak sunulmalı.
- **Morrison (MILCOM 2024).** Makale H4'ü ele almıyor: TA, uplink zamanlaması, Doppler ya da yörünge hatası yok. Doğrulayıcının kendi çıkarımı: uydu başına saat ofsetleri (H3'e göre radyal yörünge ofsetlerine denk) önselsiz serbest bırakılırsa, saatin mesafeden ayrılmasından kalan terim görüş doğrultusundaki konum hatası kadar büyük olur. Yani H4'teki sönümlenme, bu terimler üzerinde önsel ya da zamanla değişen geometri gerektirir. Bu, H4'ün `THESIS_PROPOSAL.md` metnindeki çekincesiyle ("artığı, terminal saat sapmasının mesafeden ne kadar iyi ayrıldığı belirler") tutarlı; onu çürütmüyor. Belge A'daki H4 metni bu cümleyi farklı kuruyor; hangi metnin kalacağı K2'de seçilir (DEC-19).
- **Wang vd. (2021).** Yalnızca yörünge hatasız taban durum. Efemeris kusursuz olduğu için Senaryo 1'deki TA hatası, konum hatasının birinci uydu doğrultusundaki bileşeninden ibaret; yörünge hatası sönümlendikten sonra kalan bir artık değil. Doğrulayıcının kendi çıkarımı: tek uydulu TDOA ve FDOA çözümünün yer izine göre neredeyse ayna simetrik bir eşi var ve mesafe geçmişi neredeyse aynı. Bu tür bir hata TA'da pek görünmez, çünkü TA yalnızca konum hatasının görüş doğrultusundaki bileşenine bağlı.
- **TR 38.742.**
  - §7.1.11.3: birçok şirkete göre aşağı bağlantı zaman damgası tek başına kullanıcı saat ofsetini tek yönlü gecikmeden ayıramıyor. Doğrulayıcıya göre bu, H4'ün yalnızca saat kısmıyla tutarlı; yörünge hatasının sönümlenmesi ele alınmıyor. Aynı çözümün metni saat hatası, gecikme ve Doppler'in birlikte kestirimini de anlatıyor; sınırlama yalnızca tek başına kullanılan zaman damgası için.
  - §7.1.9.1, H4'ün düzenini adlandırıyor ama incelemiyor: terminal, kestirdiği konumu efemerisle birlikte uplink zaman ve frekans ön-düzeltmesinde kullanabilir.
  - §7.2.5.1'de bazı şirket girdileri, bağlı modda açık döngü ön-düzeltmenin bir "UE referans konumu ya da UE sözde-konumu"na dayanabileceğini ve bu konumun güncellenebileceğini anıyor. TR sözde-konumu tanımlamıyor. §7.2.5.5'e göre PAC, birleşik TAC ve FAC'tan temelde farklı bir yardım bilgisi vermiyor. Kavram H4'e yakın: önemli olan konumun doğruluğu değil, ön-düzeltmeyi doğru yapması.
  - R1-2603080 (TR'nin [49] numaralı kaynağı; doğrulayıcının okuması). İki uyduyla 1,52 s'de tek yönlü gecikme hatası koşuların %80'inde 0,1 µs'nin altında, konum hatası ise "hemen her durumda" 1,2 km'nin altında. Bu, katkının ilk senaryosu (hüzme merkezi 0°, 0°); ikinci senaryoda (hüzme merkezi 6,6°) gecikme hatası 3,9 µs'ye çıkıyor. İlk senaryo, H4'ün duyarlılık kısmı için deneysel bir öncül. Ama model yalnız gürültü içeriyor; yapılandırılmış yörünge hatası yok, yani sönümlenme mekanizması sınanmıyor. TR'deki "üç uyduyla yaklaşık 570 m" sayısı katkının metninde yok; yalnızca TR'nin ifadesi olarak anılmalı.
- **Zhu vd. (2024).** Frekans tarafında benzer bir yapı var. Uplink frekans hatası 2·Δf_lo; hedef uydunun konum hatasından gelen Doppler hatası sönümleniyor. Ama bu konum hatası için gösteriliyor, yörünge hatası için değil. TA tarafında makale H4'ün tersini yapıyor: TA yalnızca kestirilen konumdan hesaplanıyor.

**Sönümlenmeyi baştan dışlayan bütçeler.** H4'ün sınayacağı karşı varsayım bunlar.

- **He vd. (2026), Denk. 11.** Hataları bağımsız terimler olarak topluyor.
- **Menzione vd. (2026).** TA hatası, kestirilen ile gerçek konumun aynı uyduya olan geometrik gecikme farkı (s. 26). Yörünge hatası eşlemede yer almıyor ve sönümlenme tartışılmıyor (doğrulayıcı).
- **RAN4.** R4-2606933, Tp = Tp,ue + Tp,sat. Eleştirmene göre Huawei, CMCC ve Qualcomm da toplamalı bütçeliyor; Nokia da Te'yi gerçek konuma göre değerlendiriyor.
- **TR 38.742 (§7.2.2.2 ve §7.4).** Efemeris hatası ile uydu konum hatası, toplamalı artık zamanlama kaynakları olarak yazılıyor.
- **RAN4, GNSS'siz işletim (RP-262891).** Uydu konum hatası payı yalnızca Dünya'ya göre hareket eden hücrelerde, "UE kestiriminin ürettiği bir hata olmadığı" için kaldırıldı. Dünya'ya sabit hücrelerin Te_NTN seçenekleri karasal değerden büyük kalıyor (19, 16 ya da 17·64·Tc; karasal 12·64·Tc). Bu, H4'e zıt bir varsayım, ama onu sınamıyor.
- **RAN4, 2021 taslakları (Rel-17; doğrulayıcının okuması, normatif değil).** Xiaomi, Apple, CATT, Huawei, LGE ve Qualcomm uydu efemeris hatasını terminale özgü TA hatasına katıyor. Huawei'ye göre RAN4 bu hatanın ilk iletim zamanlama hatasına sayılmasında anlaştı. Yani Te_NTN, belirtimin ayrıca yazmadığı örtük bir efemeris payı içeriyor olabilir.

**Başarı ölçütü çekincesi.** Okuyucu çıkarımı, eleştirmenin Nokia notuyla tutarlı; ntn doğrulayıcısı da doğruladı. TS 38.133'ün test referansı, TA'yı gerçek kullanıcı konumu ve yayınlanan efemerisle kuruyor (§7.1C.2 ve A.14.3.1.1.2; testte kullanıcı konumu AT komutuyla veriliyor). Uyum bu referansa göre ölçülürse, öz-konumlama kestiriminin emdiği yörünge hatası terminale ceza olarak yazılır. Bu, ağdaki fiziksel uplink hizalaması iyileşse bile olur.

Frekansta da yapı aynı. ±0,1 ppm, terminalin elindeki bilgiyle (konum, efemeris, frekans ayarı komutları) hesaplanan "ideal ön-düzeltilmiş" frekansa göre ölçülüyor ve testte konum önceden veriliyor (TS 38.101-5 §6.4.1 ve Ek G.4.2; RP-262891). Efemeris hatası referansa da girdiği için gereksinimde görünmez; konum hatası ise tümüyle terminale yazılır. Bu yüzden tez iki ölçütü, zamanlama ve frekans için ayrı ayrı raporlamalı:

- **(a) Fiziksel hizalama:** uplink sinyalinin ağın referans noktasındaki zamanlama ve frekans hatası; PRACH toleranslarına ve ağ tarafı sınırlara karşı. H4 bununla ilgili.
- **(b) Test referansından sapma:** Te_NTN (TS 38.133) ve ±0,1 ppm (TS 38.101-5) anlamında uyumluluk.

**Hüküm:** H4'ü kapsayan kaynak yok; eleştirmen ve iki 3GPP doğrulayıcısı da aynı sonuca vardı. Duyarlılık gözleminin (gecikme hatası konum hatasından çok küçük) bir 3GPP katkısının yalnızca ilk senaryosunda deneysel öncülü var; özgünlük sönümlenme mekanizmasında ve onun sınır temelli analizinde. H4 en ayırt edici aday olmaya devam ediyor. SIB19 nicemlemesi (Bölüm 7) H4 için somut bir test durumu sağlıyor: uydudan uyduya bağımsız olduğu için tam sönümlenmesi beklenmez.

**10 Aralık 2026 eki: ilk deneme (DEC-13).** Hesaplanan servis uydusu gecikmesinin hatası iki terimin toplamıdır: saat sapmasının kestirim hatası ve, ters işaretle, o uydunun uydurma artığı. Asistan bunu en basit modelle bir kez denedi (`docs/danisman/h4_mekanizma_denemesi.py`): tek an, yalnızca sözde-mesafe, gürültüsüz, 550 km'de 18 uydu, 20° maske, 100 m hata, 2000 rastgele geometrinin RMS'i. Bu bir tez sonucu değildir.

| Hata türü | Konum hatası | Gecikme hatası: öz-konumlayan terminal | Gecikme hatası: konumunu bilen terminal |
|---|---|---|---|
| Bütün uydular aynı vektörle kaymış | 100 m | 0 m | 58 m |
| Bütün mesafelere aynı miktar eklenmiş | 0 m | 100 m | 100 m |
| Uydudan uyduya bağımsız, her uyduda rastgele yatay yönde | 86 m | 65 m | 27 m |

Ortak kaymada H4 tam tutuyor. Bağımsız yatay hatada, servis uydusu en yakın uydu iken tutmuyor ve öz-konumlama, konumunu bilen terminale göre daha kötü. Bu karşılaştırma iki kabule bağlıdır: konumunu bilen terminalin hatası, servis uydusunun kendi yörünge hatasının görüş doğrultusundaki bileşenidir (DEC-19). Değerler tek tohumludur. Çok anlı gözlemin, Doppler'in, uydu sayısının, hata yönünün ve servis uydusu seçiminin etkisi hesaplanmadı. H4 bu yüzden açık bir soru olarak ele alınıyor; S1'de öz-konumlayan terminal konumunu bilen terminalle karşılaştırılacak.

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

**ma2025_orbital_errors (Ma vd., arXiv:2511.06060v2).**

- **İddialar.** 8 iddianın 6'sı doğrulandı, ikisi hafif abartılı bulundu.
  - **Künye.** arXiv v2 (7 Eylül 2026) eşleşiyor. Eş bildiri ICC 2026'da yayımlandı (Crossref ile doğrulandı: "LEO-Based Positioning Under Orbital Errors", s. 1–6; künye `ma2026leobased`). Bildiri v1'in içeriğini taşıyor. v1'in başlığı ve içeriği farklı, bu yüzden atıf açıkça v2'ye yapılmalı.
  - **C4.** Şekil 5'te 12 saatte yalnızca Starlink-187 açıkça yüzlerce metrede (≈620 m). Kuiper ile Starlink-082'nin eğrileri kesişiyor; Kuiper açıkça daha kötü değil.
  - **C7.** MAP kalibrasyonundan sonra konum hatası sınırı her güçte izlemiyor. Yaklaşık 50 dBm'den sonra tabana oturuyor: 80 dBm'de ≈120 m, sınır ≈37 m (Şekil 9). Makalenin kendi "closely aligns" ifadesi de aynı ölçüde abartılı.
- **Bizim cümlelerimiz.** S1, S3 ve S4 destekleniyor. S2 abartılı.
  - Yaklaşık 1,4 km'lik taban metinde yok. Yalnızca Şekil 4'ten okunuyor ve tek bir örnek: T = 24 saat; uydusu ve hata gerçeklemesi belirtilmemiş.
  - Şekil 5'teki TLE örneklemesi ortalamaları 2–20 kat düşük. 14–22 saatte Starlink-187 için ≈0,6 km, Kuiper ve Starlink-082 için ≈0,2–0,27 km, ORBCOMM ve Iridium için 0,1 km'nin altında.
- **İlişki itirazları.**
  - **H1:** "destekler" değil, "kısmen ilgili" (Bölüm 5.4).
  - **G4:** hüküm aynı, gerekçe düzeltilmeli. Ölçüm gürültüsünün CRB düzeyinde Gauss olduğu ve TR 38.811 yol kaybı yalnızca v1'de yazıyor. v2, Σℓ'nin nasıl bulunduğunu belirtmiyor.
- **Tehdit itirazı.**
  - G1 düşük ve G4 düşük hükümlerine katılıyor.
  - G2'nin ilk halkası (yörünge hatasından GNSS'siz konum hatasına) için "düşük" yerine "düşük-orta" diyor. v2 bunu gerçek TLE istatistikleriyle ve bir sınırla yapıyor. Sözde-gerçek parametre ξ0 = [p0, ∆0], bir TA hatasının türetileceği büyüklüğün ta kendisi; aynı grubun kısa bir devam çalışması G2'yi kapatabilir.
  - H4: v1, v2 ve ICC özeti H4'ü ele almıyor.
- **Atlanan noktalar.**
  1. **Önselin etiketi.** Denk. (53)–(54)'teki önsel, metinde Starlink-082 olarak geçiyor. Doğrulayıcıya göre sayıları Şekil 3'teki Starlink-187 eğrileriyle eşleşiyor (a km, açılar radyan). Bu doğrulayıcının çıkarımı; makale söylemiyor. Bu büyüklükler yeniden kullanılmadan önce kontrol edilmeli.
  2. **Kalibrasyon tabanı.** Şekil 9'daki artık taban G2 ve H4 için önemli: kalibrasyon yörünge hatasının etkisini tam gidermiyor.
  3. **Raporlama boşlukları.** v2 pencere süresini ve epok aralığını vermiyor; v1'de pencere yaklaşık 800 s. Pencere tanımı da tutarsız: bir yerde saniyeler, bir yerde görünürlük süresi. Bu yüzden tabanın epok sayısından bağımsız olması, pencere uzunluğundan bağımsız olması diye okunamaz. H1 ve H3'ün mekanizması ise tam olarak geometrinin pencere boyunca değişmesi.
  4. **Duyarlılık tablosu.** Tablo III, kovaryansın karekökü yerine kendisini kullanıyor. ω ile γ arasındaki korelasyon da güçlü (yaklaşık −0,96). Bu yüzden "Doppler en duyarlı" ifadesi bu ölçüte özgü okunmalı; H2'nin öncülüne zayıf destek.
  5. **Ayar simetrisi.** Bölüm 5.1 ve 5.4'teki dönme ekseni notu.

**khairallah_kassas_tracking (Khairallah ve Kassas, IEEE TAES 2024).**

- **İddialar.** 8 iddianın 8'i doğrulandı. Künye eşleşiyor: TAES 60(2):1242–1259, Nisan 2024 (erken erişim Ekim 2023). Okunan sürüm kabul edilmiş yazar kopyası.
- **Bizim cümlelerimiz.** S1 destekleniyor; S2, S3 ve S4 abartılı.
  - **S2.** Makalede Fisher bilgisi, CRB, rank ya da koşul sayısı analizi yok. Ama Denk. (20)'deki gevşek sınır σ_max((HᵀH)⁻¹Hᵀ) = 1/σ_min(H) içeriyor; yani en zayıf yön dolaylı olarak var. Gözlenebilirlik ifadeleri nitel ya da deneysel: cross-track en az gözlenen yön, saat sapması yalnız Doppler ile gözlenemez, yüksek yükseklik açılı tek geçiş tekil duruma yaklaşır.
  - **S3.** Makale uydurma sonrası artığı hiç hesaplamıyor; bu doğru. "TA ve Doppler hatasını bu artık belirler" kısmı ise bizim çıkarımımız ve eksik: saat sapması parçası da eklenmeli (Bölüm 5.6).
  - **S4.** Konum hatası along-track ağırlıklı; hız hatası ise çoğunlukla radyal. Makalenin bu konudaki dayanağı atıfsız bir giriş cümlesi, buna göre seçilmiş benzetim önselleri ve tek bir Orbcomm geçişi. Tipik büyüklük: başlangıçta yaklaşık 1 km, günlük güncellemeyle 1–3 km (Vallado vd.'ye atıfla).
- **İlişki itirazları.** Hükümler ("ilgili") değişmiyor; gerekçeler düzeltildi. Ayrıntı Bölüm 5.4, 5.5 ve 5.6'da.
- **Tehdit.** G1 düşük: her kestirici tek uydulu ve çapalı; tez "çapasız" vurgusunu yapmalı. G4 düşük: gürültü modeli sezgisel. G2 bütünü için orta, ama "yörünge ve saat hatasının GNSS'siz öz-konumlamadan sınırla taşınması" alt iddiası için yüksek. G2 bu yüzden şöyle söylenmeli: önselli istatistiksel sınır (Gauss önselli hibrit CRB, Schur tümleyeni), çok uydu, TA ve Doppler ön-düzeltmesine kadar taşıma ve 3GPP ile karşılaştırma.
- **Atlanan noktalar.**
  1. **Hız hatası radyal.** Doppler nuisance modeli için önemli: Denk. (17)'de hem konum hem hız terimi var. Doğrulayıcının çıkarımı: deneydeki 7,1 km ve 7,3 m/s başlangıç hatası, saf bir along-track zaman kaymasına uyuyor. Yapılandırılmış bir nuisance modeli along-track konumu radyal hızla bağlayabilir; makalenin önselleri ise köşegen.
  2. **Denk. (18) eksen başına en kötü durum sınırı değil.** İç çarpım biçiminde; Monte Carlo ile sınanıyor.
  3. **Çok uydulu ortak işlem yok.** Yalnız çok düzlemli geometri değil, birden çok uydunun birlikte işlenmesi de yok.
  4. **Bölüm V-C'deki veri.** H4'ün öncülünü sınayabilecek EKF sonuçları var, ama inovasyonlar raporlanmıyor.
  5. **Okuyucu dosyasındaki küçük hatalar.** Biri: s. 14'teki karşılaştırma gerçek Jacobian'larla değil, izlenen efemerisli EKF ile yapılıyor. Kontrol edilen bütün sayılar metin ve şekillerle eşleşiyor.

**mit_jcls (Morrison vd., MILCOM 2024; Morrison, MIT yüksek lisans tezi 2025).**

- **İddialar.** 8 iddianın 8'i doğrulandı. Okuyucunun kendi hesapları da (FIM'in tekilliği, paralaksla sınırlı sınır, Denk. 27'deki σ, Şekil 2–5 okumaları) altı ek kontrolde doğrulandı. Künye Crossref ile eşleşiyor: MILCOM 2024, s. 318–323. Okunan sürüm NSF PAR'daki yazar kopyası. Bu kaynak için doğrulayıcıya kontrol edilecek bir cümlemiz verilmedi.
- **Tehdit.** Doğrulayıcı okuyucunun puanlarını korudu: G1 orta, G2 yok, G4 düşük. Makalede TA, uplink zamanlaması, Doppler ölçümü ve yörünge hatası yok; H4 ele alınmıyor. Kalan risk okunamayan 2025 tezinde (Bölüm 5.1 ve 8).
- **Düzeltmeler ve ek bulgular.**
  1. **Yan bağlantı gürültüsü.** Denk. (27)'deki 0,3795 m, 40 MHz ve 5 dB için değil, 50 MHz ve 5 dB için tam olarak çıkıyor. Okuyucunun önerdiği 6,9 dB SNR yerine bir bant genişliği yazım hatası daha olası.
  2. **Şekil 2.** 10 uydulu ortak çözümde ortalama hata yaklaşık 61 m. Metindeki "10 uyduyla 50 m altı" ifadesi şekille okuyucunun dediğinden de açık biçimde çelişiyor. 7 uyduda ortak çözüm, ortak olmayandan kötü.
  3. **Şekil 3.** Şekil 8 kullanıcıda bitiyor. Metindeki "9 ve üstü kullanıcıda metre düzeyi" hiç gösterilmiyor.
  4. **Şekil 4 ve 5.** Hata ile CRLB oranı 2,5–3,5 kat; makalenin "CRLB'ye sıkı" ifadesi cömert. Şekil 5'teki CRLB, yan bağlantı σ'sı 1000 kat değişirken neredeyse düz. Doğrulayıcının FIM'i aynı aralıkta 40–180 kat değişiyor; çizilen eğri tanımlanan modelin sınırına benzemiyor.
  5. **Çift fark yapısı ve sayım koşulu.** Bölüm 5.1'de.
  6. **H4 ile ilişki.** Bölüm 5.6'da.
  7. **Örtük önseller.** Ortak olmayan çözümün yaklaşık 85–95 m tabanı ve ortak çözümün yaklaşık 44–61 m hataları, benzetimdeki (yazılmamış) uydu saat ofsetlerinin onlarca metre, yani yaklaşık 100 ns olduğunu düşündürüyor. Doğrulayıcıya göre bu, uydu saat artıklarına önsel koyan hibrit CRB'yi destekliyor.

**loc_based_ta_2105 (Wang vd., IEEE TVT 2021).**

- **İddialar.** 8 iddianın 7'si doğrulandı. Künye arXiv, Crossref ve OpenAlex ile eşleşiyor: TVT 70(6):6002–6017, Haziran 2021. Okunan sürüm arXiv v1; yayımlanan sürüm biraz farklı olabilir (bir kaynak fazla).
  - **Çürütülen (C6).** Okuyucu, makalenin 3GPP kaynaklarının yalnızca TR 38.811 ve TR 38.821 olduğunu yazmıştı. Makale ayrıca TS 38.213, TS 38.104, TS 38.300 ve üç RAN1 belgesine atıf yapıyor. Doğru ifade: NTN'ye özgü 3GPP kaynakları TR 38.811, TR 38.821 ve 2019 tarihli üç RAN1 belgesi; Rel-17 belirtimine atıf yok.
- **Bizim cümlelerimiz.** S1 ve S2 destekleniyor; S3 ve S4 abartılı.
  - **S2'ye çekince.** Makale sabit bir verici-alıcı osilatör ofsetini modelliyor ve FDOA farkıyla eliyor. "Kayma modeli yok" ifadesi zamanlama modeli için doğru, ama bir danışman itiraz edebilir.
  - **S3.** Sınır yalnızca konum için değil, konum ve hız için (Denk. 34). TA için sınır yok; TA hatası Monte Carlo ile ve 3GPP gereksinimiyle değil, 0,67 ms'lik önekle karşılaştırılıyor.
  - **S4.** Tek bir örnek var (dört uydu, hatasız efemeris, 1 s pencere). Makale yalnızca "daha iyi" diyor ve farkı GDOP'a bağlıyor; büyüklük doğrulayıcının şekil okumasından geliyor.
- **İlişki itirazları.** Hükümler ("ilgili") değişmiyor, gerekçeler daralıyor. H1 yalnızca bağlam (Bölüm 5.4); H4 için makale yalnızca yörünge hatasız taban durum (Bölüm 5.6).
- **Tehdit.** Doğrulayıcı puanlara katıldı: G1 düşük, G2 orta, G4 düşük. Yazımda iki şey yönetilmeli. Birincisi, özet "TA'nın kısıtlı CRLB'si" diyor ama sınır konum ve hız için. İkincisi, Senaryo 2 "yörünge belirsizliğinden TA'ya" gibi görünebilir, ama GNSS gerektiriyor. Kabul ölçütü olarak 0,67 ms'lik önek, tezin gereksinim tarafında ayrıştığını gösteriyor (Bölüm 5.2).
- **Atlanan noktalar.**
  1. Yazarlar çıktıyı kendileri "kaba" TA diye niteliyor (s. 3).
  2. TA, yayınlanan ortak kısım ile kullanıcıya özgü kısma ayrılıyor. Bu, Rel-17'deki N_TA,adj^common ve N_TA,adj^UE ayrımının karşılığı; G2 ve H4 anlatımı için doğru bağlantı noktası.
  3. Sınır yeniden üretilemiyor: CRLB eğrilerinde kullanılan sayısal Q_t ve Q_f değerleri ve Şekil 10–11'in dB referansı verilmiyor (G4 ile ilgili).
  4. Yanlılık benzeri hatalar yorumsuz geçiyor: Şekil 9'da bir konum dikey bir çizgi (yaklaşık 7,5 km), Şekil 13'teki hatalar hiçbir Şekil 9 eğrisiyle eşleşmiyor.
  5. Doğrulayıcının çıkarımı: Senaryo 2'nin Doppler modelinde Dünya'nın dönüşünden gelen hız terimi açıkça yok.
  6. Atıf yapan iki yakın çalışma (Qin vd. 2026; Yeo ve Lee 2024) Bölüm 5.2'de.

**menzione2026_sensors (Menzione vd., Sensors 2026; iki okuma kaydı: vsat_rach_2609 ve jrc147995_single_sat).**

- **İddialar.** VSAT okumasında 8 iddianın 7'si, JRC okumasında 8'in 8'i doğrulandı. Künye Crossref ile eşleşiyor: Sensors 26(20), 6414, 10 Ekim 2026. Okunan sürüm arXiv v1, yani hakeme gönderilen metin. Yayımlanan sürüm okunamadı; kaynakça numaraları iki sürümde farklı.
  - **Çürütülen (V-C8).** VSAT okuyucusu ToA, FoA ve AoA CRLB'lerinin hepsinin SSB/PSS/SSS yapısından ve C/N0'ın fonksiyonu olarak türetildiğini yazmıştı. Yalnızca ToA CRLB'si türetiliyor; FoA önceki bir çalışmadan alınıyor, AoA genel bir dizi CRB'si. Bu sınırlar yalnızca alıcı gürültüsü terimlerini belirliyor; ölçüm kovaryansı R, çok daha büyük sistematik terimleri de içeren bir üst sınır.
- **Bizim cümlelerimiz.** S1, S2 ve S3 destekleniyor; S4 aynı nedenle abartılı.
  - **S3'e kesinlik.** Şekil 4'te kestirici çıktısı "CRLB" diye etiketli, ama bu matris hiç türetilmiyor ya da hesaplanmıyor. "Konum düzeyinde sınır yok" ifadesi "türetilmiyor ya da hesaplanmıyor" diye yazılmalı.
- **İlişki itirazları.** H1 için JRC okuyucusu "ilgili" demişti; doğrulayıcıya göre "ele alınmıyor". H2 için VSAT okuyucusu "ele alınmıyor" demişti; doğrulayıcıya göre "zayıf biçimde ilgili" (Bölüm 5.5). G2 ve G4 hükümleri değişmiyor, gerekçeleri düzeltildi (Bölüm 5.2 ve 5.3).
- **Tehdit.** Puanlar değişmiyor: G1 düşük, G2 orta, G4 orta. H4 ele alınmıyor. G2 için ifade önemli: tez "yörünge ve saat hatasını GNSS'siz konumlamadan TA'ya taşımak" için tek başına özgünlük iddia edemez (Bölüm 5.2).
- **Atlanan noktalar.**
  1. **Şekil 14.** Gidiş-dönüş gecikmesini çiziyor ve sınır çizgisi yok. Doğrulayıcının hesabına göre J3 Best 8,11 µs'yi her yükseklik açısında geçiyor; bu, metindeki "Nominal ve Best için gevşetme gerekir" ifadesiyle çelişiyor. J3 Nominal 8,11 µs'yi yaklaşık 64,6°'de, J2 Nominal yaklaşık 72,4°'de geçiyor.
  2. **Sistematik hatalar beyaz gürültü gibi.** Uydu tarafı hatalar "sistematik" diye adlandırılıyor ama filtreye beyaz gürültü olarak giriyor; zaman korelasyonları yazılmıyor. Her epokta yeniden çekiliyorlarsa 1200 s'lik filtreleme onları ortalayıp yok eder. Bu, sapma benzeri yörünge ve saat hatalarına göre iyimser; yapılandırılmış nuisance gerekçesini (G1, G2) destekliyor.
  3. **Hüzme başına sapma** yaklaşık 20 s'de bir değişiyor (Bölüm 5.5).
  4. **Uydu saati önseli.** σ = 6,5 m, TS 38.104'teki anten hizalama gereksiniminden geliyor; uydu saati belirtimi değil (Bölüm 7).
  5. **Doppler** ihmalinin dayanağı tek bir cümle (Bölüm 5.2).
  6. **Çok uydulu ölçüm** Ku/Ka terminallerinde bugün desteklenmiyor (Bölüm 5.1).
  7. **Yayımlanan sürümün kaynakçası** bazı kaynakları çıkarıp başkalarını ekliyor. Eklenenlerin hiçbiri konum sınırı ya da yörünge hatası modeliyle ilgili değil. Doğrulayıcıya göre bu, yayımlanan metne bunların eklenmediğini düşündürüyor; doğrulanmadı.

**3gpp_rel20_gnss_resilient (TR 38.742 V20.0.0; RP-261568; RP-262891).**

- **İddialar.** 8 iddianın 6'sı doğrulandı. Künye eşleşiyor: TR 38.742 V20.0.0 (2026-06), RAN#112'de onaylandı (RP-261093); 9 Aralık 2026'da daha yeni sürüm yok. Çalışma kalemi RP-261568 aynı toplantıda onaylandı; RP-261631 yalnızca başlığı ve destekçi listesini değiştiriyor.
  - **Çürütülen (C3, ifade düzeyinde).** Okuyucu bir şirket gözlemini kesin bir ifadeye çevirmişti. TR'de "bazı şirketlere göre" tek uydulu DL-TDOA uzun süre gerektirebilir ve ancak birkaç km doğruluk verebilir.
  - **Çürütülen (C7).** TR, TA kaymasının frekans ayarından "her zaman güvenilir biçimde çıkarılamayabileceğini" söylüyor; saat ofsetinin bu kestirimi bozduğu ise okuyucunun mekanizması. "Standartlaştı" demek de erken: RAN1#127 belirtime eklemeye karar verdi, değişiklik istekleri RAN#114'e sunuldu.
- **Bizim cümlelerimiz.** S2, S3 ve S6 destekleniyor; S1, S4 ve S5 abartılı. Üçü de düzeltildi (Bölüm 5.2).
  - S1: çok uydulu yaklaşık 1 km gözlemi ile başarım düşüşü uyarısı iki ayrı şirket grubunun. İkincisi tek uydulu DL-TDOA ile ilgili.
  - S4: "konumlama hatası sınırlanabilir mi" koşulu yalnızca ±0,1 ppm başlangıç frekans doğruluğu gereksinimi için konuldu; genel olarak yeni gereksinimler için değil. TR'nin cümlesi iki ayrı görüş aktarıyor: gevşetme ya da yeniden tanımlama önerenler ve gereksinimin gerekliliğini konum hatasının sınırlanabilmesine bağlayanlar (10 Aralık 2026 düzeltmesi).
  - S5: ilk yarı doğru: TR'de Fisher bilgisi ya da CRB yok, uydu saati artığı hiç geçmiyor. İkinci yarı yanlış: ilk erişim sonuçları analitik bir en kötü durum hesabı, şirket benzetimlerinin özeti değil.
- **İlişki itirazları.**
  - G2: "kısmen" kalıyor. Okuyucunun "X = 5 km'de neredeyse hiçbir format çalışmıyor" ifadesi yalnızca kısa formatlar için doğru (Bölüm 5.2).
  - H4: "destekler" değil, "kısmen tutarlı (yalnızca saat kısmı)". TR yörünge hatasını toplamalı sayıyor (Bölüm 5.6).
  - H2: "ilgili" değil, "teğet" (Bölüm 5.5).
- **Tehdit.** G2 "düşük"ten "düşük-orta"ya çıktı: TR ve çalışma kalemi, konum hatasını artık zamanlama ve Doppler hatasına PRACH toleranslarına karşı nitel olarak ve şirket sayılarıyla zaten eşliyor. G1 TR için düşük, ama şirket katkıları kavramı yeni olmaktan çıkarıyor (Bölüm 5.1). G4 düşük.
- **Atlanan noktalar.** Seçilmiş olanlar:
  1. TR'nin ilk erişim tablolarındaki Doppler değerleri Dünya'nın dönüşünü içermiyor.
  2. Çalışma kaleminin parametre aralıkları TR tablolarından boyutlanmış. Msg2 TAC aralığı [−2903,8; +2·2903,8] µs, GEO S bandı Set-2'nin 12,5°'deki diferansiyel gidiş-dönüş gecikmesine eşit. S ve L bandı için FAC ±15,44 kHz, LEO-1200 S bandı Set-2 başucu değerine; RAN1#126-bis'in ±127,08 kHz çalışma varsayımı ise LEO-600 Ka bandı Set-2 başucu değerine eşit.
  3. R1-2602939 (ESA, [45]): efemeris destekli PRS aramasında kalan frekans belirsizliğini esas olarak efemeris hatası ve terminal osilatör hatası belirliyor. FR2 VSAT için çok epoklu tek uydulu konumlama daha gerçekçi yol (H3, G1).
  4. §6.1.2.2 tam yükseklik açısı sonuçları için "eke" gönderme yapıyor; ama V20.0.0'da yalnızca Ek A (değişiklik geçmişi) var.
  5. Crossref ve OpenAlex'ten yalnızca başlık olarak görülen ipuçları: 10.1002/sat.1535 ("5G-NR GNSS Independent Time and Frequency Synchronization in NTN Scenarios"), 10.1109/MVT.2026.3680471, 10.1109/VTC2026-FALL68024.2026.11758154 ve 10.1109/ICTC71249.2026.11797073. Hiçbiri okunmadı (Bölüm 8).

**3gpp_ntn_requirements (TS 38.133, TS 38.101-5, TS 38.300, TS 38.211, TS 38.213).**

- **İddialar.** 8 iddianın 8'i doğrulandı. Künyeler belgelerin kapak sayfalarıyla eşleşiyor (2026-09 kümesi; 3GPP belirtimlerinin DOI'si yok). §7.1C ve T_GNSS_margin, Rel-17 (V17.23.0), Rel-19 ve Rel-20 (V20.1.0) sürümlerinde aynı.
- **Bizim cümlelerimiz.** S1–S5 destekleniyor.
  - **S4'e çekince (T_GNSS_margin).** 327,68·Tc = 166,7 ns; ışık hızıyla çarpılınca 49,97 m, yani yaklaşık 50 m. 2021 RAN4 tartışmalarında (normatif değil) CMCC en kötü GNSS hatası olarak 50 m önerdi. Qualcomm payı tek yönlü eşlemeyle "50 m'lik servis bağı mesafe kestirim hatası" diye yazdı; CATT ise iki yönlü "Te + 2·ΔKonum/c" önerdi. RAN4 "50 m" demek istemiş olabilir; belirtim bunu çözmüyor. Bizim iki yönlü okumamız (yaklaşık 25 m) TS 38.213 §4.2 ile tutarlı, ama bir hakem payı "50 m" diye okuyabilir. Belgelerde ikisi birlikte yazılmalı (Bölüm 7).
- **İlişki itirazları.**
  - H2: "ilgili" kalıyor; belirtim öncülle tutarlı, ama kanıtı değil (Bölüm 5.5).
  - H4: "ilgili, ele alınmıyor". Test referansının yapısı okuyucunun dediği gibi (Bölüm 5.6).
- **Tehdit.** G1 "yok"tan "düşük"e çıktı: ağın UE konumunu çoklu RTT ile doğrulaması zaten belirtimde (Bölüm 5.1). G2 düşük: Rel-19'da hiçbir şey yörünge ve saat belirsizliğini GNSS'siz konumlamadan TA ya da Doppler hatasına taşımıyor; karşılaştırma hedefleri Rel-20'de değişmedi. G4 düşük: yalnızca gereksinim tabloları var.
- **Atlanan noktalar.**
  1. Zamanlama ve frekans asimetrik bütçeleniyor (Bölüm 5.2).
  2. Fizik katmanı belirtimleri "UE konumu" diyor, GNSS demiyor. GNSS koşulu yalnızca TS 38.300'deki "bu sürümde" kuralından geliyor (Özet).
  3. Efemeris güncellemesindeki TA sıçramaları zamanlama sınırlarından muaf (Bölüm 5.2).
  4. TS 38.300 §16.14.10'daki "doğru uydu konumu ve hızı" ifadesi, ağ yönteminin yayınlanan SIB19 efemerisinden daha doğru yörünge verisi varsaydığını gösteriyor.
  5. NTN ölçüm gecikmelerine TTFF (ilk konum bulma süresi) ekleniyor ve değeri tanımsız bırakılıyor (TS 38.133 §4.2.2.12): bir başka GNSS bağımlılığı.
  6. Tüm NTN RRM testlerinde ortak TA parametreleri sıfır; ortak TA artığı uygunluk testinde sınanmıyor (Bölüm 5.5).

### 6.2 Toplam

| Ölçü | Sayı |
|---|---|
| Doğrulayıcı | 10; 11 okuma kaydını kapsıyor (Menzione vd. iki kayıtta) |
| Okuyucu iddiası | 88: 82 doğrulandı, 6 çürütüldü (5 ifade düzeyinde abartı, 1 küçük olgu hatası: Wang vd. C6). |
| Ek kontrol (mit_jcls) | 6: hepsi doğrulandı |
| Bizim cümlelerimiz | 39: 26 destekleniyor, 13 abartılı; birinin ikinci yarısı yanlış (TR 38.742 S5). 13'ü de düzeltildi. |
| İlişki itirazı | 22. Yedisi hükmü değiştirdi (matriste yıldızlı); diğerleri yalnızca gerekçeyi düzeltti. |

Hiçbir doğrulayıcı, bir hedefi tam kapsayan ya da bir hipotezle çelişen bir kaynak bulmadı. Doğrulayıcıların yükselttiği tehdit hükümleri:

- G4: Bachl vd., "orta-yüksek".
- G2: Khairallah ve Kassas, yörünge ve saat hatasının konum hatasına taşınması alt iddiası için "yüksek"; TR 38.742, "düşük-orta".
- G1: TS 38.300'de ağın UE konumunu doğrulaması, "düşük".

Doğrulayıcıların ham çıktıları `okuma_kayitlari.json` içinde.

## 7. Standarttan çıkan sayılar ve model girdileri

| Büyüklük | Değer | Kaynak | Tezde kullanımı |
|---|---|---|---|
| İlk uplink iletimi zamanlama hatası Te_NTN (FR1-NTN) | 22·64·Tc ile 29·64·Tc arası: 716–944 ns. SCS 30/30 için 716, 15/30 ve 30/15 için 781, 15/15 için 944 ns. Karasal değerlerin 2,4–3 katı. Son 160 ms'de SSB alınmışsa ilk iletimler için geçerli; Rel-17'den Rel-20'ye değişmedi | TS 38.133 V19.6.0 Tablo 7.1C.2-1 ve 7.1.2-1 | G2/S1 test referansı ölçeği (referans: gerçek konum ve yayınlanan efemeris) |
| GNSS konum tanımı hatası payı T_GNSS_margin | 327,68·Tc = 166,7 ns (FR2-NTN: 98,304·Tc). c·T = 50 m; TA iki yönlü olduğundan görüş doğrultusunda yaklaşık 25 m. 2021 RAN4 tartışmalarında 50 m'lik en kötü GNSS hatası anılıyor; pay "50 m" diye de okunabilir | TS 38.133 A.14.3.1.1.2 ve A.14.3.1.2.2. Metreye çevirme bizim yorumumuz; belirtim metre vermiyor | GNSS'li durumla karşılaştırma ölçeği; iki okuma birlikte verilmeli |
| Uplink frekans hatası | ±0,1 ppm, 1 ms üzerinden; ideal ön-düzeltilmiş referansa göre. 2 GHz'te ±200 Hz; mesafe hızında ±30 m/s. Konum hatası payı yok; efemeris hatası referansa da girdiği için gereksinimde görünmez | TS 38.101-5 V19.6.0 §6.4.1; referansın tanımı RP-262891 (RAN4#120-bis) | G2/S1 test referansı ölçeği; fiziksel hizalama için tek başına yeterli değil (Bölüm 5.6) |
| GNSS'siz işletimde Te_NTN (Rel-20, çalışma sürüyor) | Dünya'ya göre hareket eden hücreler: karasal değerler (15 kHz'te 12·64·Tc ≈ 391 ns), kabul edildi. Dünya'ya sabit hücreler: 19, 16 ya da 17·64·Tc (≈ 618, 521 ve 553 ns), açık | RP-262891, RAN4#121 (doğrulayıcının okuması) | G2/S1 karşılaştırma hedefi; RAN4 kararı izlenmeli |
| Efemeris güncellemesi (test değerleri) | LEO: efemeris çağı 2,56 s'de bir, geçerlilik 5 s; ortak TA parametreleri sıfır. Uydu konumu güncellenince TA sıçraması zamanlama sınırlarından muaf | TS 38.133 Tablo A.3.36.5-1, §7.1C.2.1, §7.3C.2.2 | N2 aşamasında efemeris yaşı modeli |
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
- Menzione vd.'nin uydu saati önseli (σ = 6,5 m), TS 38.104'teki 65 ns'lik anten bağlantı noktası hizalama gereksiniminden (TAE) geliyor. Bu, bir uydu saati ya da yörünge belirleme belirtimi değil; nuisance önseli olarak kullanılacaksa dikkatli olunmalı. Doğrulayıcı, bu önsellerin kaynağının Picchi vd., PLANS 2025'e kadar izlenmesini öneriyor.
- Operatör kalitesindeki yörünge ve saat modellerinin düzeyi için okunacak bir kaynak var: Morgan vd., arXiv 2611.13655 (eleştirmen, okunmadı). Önsel düzeylerini seçmekte işe yarar.

## 8. Eksik kaynaklar ve K2 okuma listesi

Öncelik, kaynağın bir hükmü değiştirme olasılığına göre verildi. "Künye" sütunu `kaynaklar.bib` anahtarıdır.

| Öncelik | Eser | Neden | Bugünkü düzey | Künye |
|---|---|---|---|---|
| 1 | Chandrika vd., SPIN, IEEE IoTJ 2023 | G2 zincirini CRLB düzeyinde içeriyor olabilir | B | chandrika2023spin |
| 1 | Liu vd., SN2, SIGCOMM 2025 | GNSS'siz doğrudan hücreye bağlantı; G2'yi daraltabilir | B | liu2025directtocell |
| 1 | Zhou vd., SPOC, IEEE TIM 2025 | Çapasız eşzamanlı konumlama ve yörünge düzeltmesi; G1 | B | zhou2025simultaneous |
| 1 | Saroufim ve Kassas, IEEE TAES 2025 | H3'ün çapalı öncülü (Teorem 1) | B, bir alıntı doğrulandı | saroufim2025ephemeris |
| 1 | Morrison, MIT yüksek lisans tezi 2025 | Çok epoklu işbirlikli sınırlar içeriyorsa G1 ve H3'ü daraltabilir; MIT DSpace bu ortamdan CAPTCHA döndürüyor | B | morrison2025joint |
| 2 | Dureppagari vd., arXiv 2410.18301 | 3GPP uyumlu LEO konumlama; denetimin ilk on iki listesinde | okunmadı | dureppagari2024leo |
| 2 | Psiaki, NAVIGATION 2021 | LEO Doppler navigasyonu; denetimin listesinde | okunmadı | psiaki2021navigation |
| 2 | Reid vd., NAVIGATION 2018 | Geniş bant LEO ile navigasyon; denetimin listesinde | okunmadı | reid2018broadband |
| 2 | Graff ve Humphreys, IEEE TWC 2026 | OFDM'de bilinmeyen veriyle sınırlar ve eşik etkisi; G4 | B | graff2026ofdm |
| 2 | Binder vd., ION ITM 2026, s. 60–75 | 5G NTN sinyallerinin GNSS alıcısıyla izlenmesi: CRLB ve C/N0 kestirimi; Menzione vd.'nin FoA sınırının kaynağı; G4 | okunmadı | binder2026remarks |
| 2 | Edjekouane vd., IEEE OJ-COMS 2025 | PRS ve SSB ile ToA tabanlı tekniklerde kullanıcı eşdeğer mesafe hatası; G4. Doğrulayıcı yalnızca yazar ve dergiyi verdi; başlık Crossref aramasıyla eşleştirildi | okunmadı | edjekouane2025user |
| 2 | Fan vd., IEEE OJCOMS 2026 | Efemeris belirsizliği altında ağırlıklı en küçük kareler; hibrit sınır türü | B | fan2026mitigating |
| 2 | 3GPP RAN4#119 belgeleri | Toplamalı bütçeler ve "sınırlanabilir mi" sorusu; G2 ve H4 | dört alıntı doğrulandı | 3gpp_r4_2606933, 3gpp_r4_2607873 |
| 2 | 3GPP RAN1 katkıları R1-2603080 (TR 38.742 [49]), R1-2601963 ([16]) ve R1-2602939 ([45]) | Çok uydulu zaman damgasıyla konum ve saat; uydular arası eşzamanlama hatasının etkisi; efemeris hatasının PRS aramasına etkisi. G1, H3 ve H4'ün duyarlılık kısmı | doğrulayıcı okudu, asistan okumadı | künyesi doğrulanmadı |
| 3 | RAN4 2021 e-posta tartışma özetleri [98-bis-e][223] ve [99-e][230] | T_GNSS_margin'in kökeni (50 m) ve efemeris hatasının TA hatasına katılması | doğrulayıcı okudu, asistan okumadı | künyesi doğrulanmadı |
| 3 | Crossref ipuçları: 10.1002/sat.1535 ve üç 2026 bildirisi (Bölüm 6.1) | GNSS'siz zaman ve frekans eşzamanlaması | yalnızca başlık | künyesi doğrulanmadı |
| 2 | Transit dönemi Doppler konumlama yazını; örnek: van Graas, PLANS 2023 derlemesi | H1'in olası öncülü | okunmadı | künyesi doğrulanmadı |
| 3 | Qi vd., Symmetry 2025 | NB-IoT için konuma dayalı uplink eşzamanlaması; G2 | B | qi2025positioning |
| 3 | Yeo ve Lee, IEEE Access 12, 2024 | Aşağı bağlantı zaman kaymasından EKF ile GNSS'siz uplink TA; G2 ve H4 | özet (OpenAlex) | yeo2024uplink |
| 3 | Qin, Li ve Cheng, CISCE 2026 | Tek uydudan konum, saat ofseti ve kayması; yükseklik açısına göre ağırlık; G1 ve G4 | özet (OpenAlex) | qin2026elevation |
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

**K2 sorusu** (Belge A §7 ve Ek D): Tanımlanabilirlik (G1) ya da uplink senkronizasyonu (G2) boşluğu, tam metin okumadan sonra ayakta mı?

**Asistanın ön değerlendirmesi.** Karar adayındır.

1. **G2'nin özü ayakta, ama daraldı.** Yörünge ve saat hatasından konum hatasına sınır temelli ilk halkayı iki çalışma tek uydu için kurdu: Khairallah ve Kassas deterministik, Ma vd. MCRB ile. 3GPP de konum hatasından artık zamanlama ve Doppler hatasına giden zinciri nitel olarak ve şirket sayılarıyla kuruyor (TR 38.742). Öz şu: önselli istatistiksel sınırla ve çok uyduyla TA ve Doppler ön-düzeltme hatasına taşıma, doğru seçilmiş gereksinimle karşılaştırma ve H4. 3GPP RAN4'ün başlangıç frekans doğruluğu sorusuyla örtüşüyor. Daraltma riski taşıyan kaynaklar SPIN, SN2 ve Ma vd.'nin grubunun olası devam çalışmaları.
2. **G1 ayakta, ama daraltılmalı.** Nuisance'sız gözlemler, hibrit CRB türü ve ağ tarafında gecikme ve hız ölçümüyle konum doğrulaması (TS 38.300 §16.14.10) yeni değil. Ayar simetrileri yüzünden soru "hangi önsel ve geometride iyi koşullu" biçiminde sorulmalı. Emenonye vd.'nin tek uydu sonucunun fiziksel olmayan geometriye dayanması, Kepler geometrisinde bir harita için iyi bir gerekçe. Daraltma riski taşıyan kaynaklar SPOC ve Morrison'un MIT tezi.
3. **G4 destek işi.** N0, Bachl vd.'ye atıfla kurulur.
4. **Hipotezler.**
   - H1 yeniden yazılmalı (öneri Bölüm 5.4'te).
   - H3'ün çapalı öncülü var.
   - H2 ve H4 açık. H4'ün duyarlılık kısmının bir 3GPP katkısının ilk senaryosunda deneysel öncülü var; özgünlük sönümlenme mekanizmasında. İlk denemeye göre H4'ün yönü belli değil (Bölüm 5.6; DEC-13).
5. **Plan değişikliği önerilmiyor.** PLAN.md'deki M3–M5 bu bulgularla uyumlu. H1'in yeniden yazımı ve G4'ün daraltılması K2'de karar kaydına girer.

**Adayın K2 için en az okuması.** Önerilen sıra:

1. Emenonye vd. TIT 2025: §I–II, §IV'ün başı, §V-A ve Tablo V.
2. Bachl vd. 2026: tamamı, 7 sayfa.
3. Khairallah ve Kassas 2024: §IV-B.
4. Ma vd. 2025, arXiv v2: §IV-B, Şekil 5 ve 9, Ek B.
5. TR 38.742: §6.1.5 (Tablo 6.1.5-7 ve 6.1.5-8), §7.1.9, §7.1.11.3, §7.2.5, §7.4 ve §8; TS 38.300 §16.14.
6. Zhu vd. 2024: §III.
7. SPIN ve SN2 tam metni ile Morrison'un MIT tezi: kütüphane erişimiyle.
8. Saroufim ve Kassas 2025: §IV.

**Önerilen ek okuma (DEC-20; K2 koşulu değildir).** 10 Aralık taramasında bulunan üç çalışma. Asistan bunları tam metinden okumadı; aşağıdaki konu tanımları arama özetlerinden gelir ve künyeleri K2'de aday doğrular:

- arXiv:2607.00967: SSB ile fırsatçı Starlink konumlaması.
- arXiv:2603.18360: taşıyıcı fazlı LEO konumlaması.
- arXiv:2501.13488: karasal ve karasal olmayan ağlarda konumlama derlemesi.

**Hükmü değiştirecek bulgu.** Şu iki işi birlikte yapan bir çalışma H4'ü ve G2'nin özünü geçersiz kılar:

- öz-konumlamayla aynı inanılan efemerisi kullanarak TA ya da Doppler ön-düzeltme hatasını hesaplaması;
- bunu yaparken ölçüm uydurmasından sonra kalan artığı (post-fit residual) ya da MCRB sözde-gerçek parametresinin gecikme tahmin hatasını vermesi.

Aday K2'de bu türden bir çalışmayı özellikle aramalı; Ma vd.'nin grubu bu adıma en yakın olan. Önerilen anahtar sözcükler: "self-consistent ephemeris error timing advance", "pseudo-true parameter delay prediction", "post-fit residual uplink pre-compensation".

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
