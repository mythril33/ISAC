# Danışman Görüşmesi: Tez Konusu Önerisi

> Bu dosya, danışmana verilecek belgenin depodaki kopyasıdır (11 Aralık 2026 sürümü). PDF ve Word sürümleri adaydadır. Ad alanları bilerek boştur: depo herkese açıktır. Görüşmenin yanıtları [`GORUSME_KAYIT_FORMU.md`](GORUSME_KAYIT_FORMU.md) ile kayda girer.

11 Aralık 2026 · Aday: \_\_\_\_\_\_\_\_ · Danışman: \_\_\_\_\_\_\_\_

*Bu belgeyi ve dayandığı çalışmayı aday ile yapay zekâ asistanı (Claude) birlikte yürütüyor. Denetimi, kod çekirdeğini, literatür ön okumasını ve bu belgenin taslağını asistan yaptı; yön önerisi de bu denetimden çıktı. Aday işi yönlendirdi, kararları verdi ve yönü koşullu onayladı. Literatür değerlendirmeleri, aday tam metinleri okuyana kadar geçicidir.*

## Kararlar ve sorular

İlk altı madde karar gerektirir; 7–9 yayın ve çalışma düzeniyle ilgilidir.

1.  **Çerçeve (asıl soru).** Terminalin kendi konumunu haberleşme sinyalinden kestirmesi ve bunun uplink senkronizasyonuna etkisi ISAC tezi sayılır mı? Bölüm 5'teki A, B, C ve D seçeneklerinden hangisi uygun? Alan uyduyla sınırlı mı kalmalı (Ek F)?

2.  **Yön, kapsam ve katkı.** Birincil yön, yedek yön ve kapsam dışı listesi uygun mu? Bölüm 1'deki üç hedef yüksek lisans için yeterli mi; bir genişleme eklenmeli mi? Uydu saat artıkları (N4–N5; H2 ve H3 için gerekli) asgari teze girmeli mi?

3.  **Bant ve senaryo.** S-bant NTN birincil senaryo, Ku-bant büyük takımyıldız (önceki simülasyon) duyarlılık durumu olabilir mi? Gerekçe Ek A'dadır.

4.  **Takvim.** Ön seminerin tarihi ve biçimi; tez teslim tarihi. Haftada yaklaşık 10 saatle 24–30 hafta (Bölüm 7) gerçekçi mi?

5.  **Yönetmelik ve şablon.** Tez dili, enstitü şablonu ve yazım kuralları.

6.  **Yapay zekâ politikası.** Kurumun ve sizin bakışınız nedir? Bu çalışmadaki kullanım (yukarıdaki not) tezde nasıl beyan edilmeli?

7.  **Yayın hedefi.** Bildiri ya da makale hedeflenmeli mi? Hangi mecralar uygun?

8.  **Görüşme düzeni.** Ne sıklıkla, hangi biçimde görüşelim? İlerleme nasıl raporlansın?

9.  **Depo görünürlüğü.** Çalışma deposu herkese açık. Yayın önceliği açısından sakıncası var mı?

## 1. Önerilen konu

**Çalışma başlığı.** LEO karasal olmayan ağlarda (NTN) yörünge ve saat belirsizliği altında haberleşme sinyaliyle terminal konumlama: tanımlanabilirlik, hibrit Cramér-Rao sınırları ve uplink senkronizasyon doğruluğu. İngilizcesi Ek A'dadır.

**Hedeflenen sonuçlar.** Katkı beyanı literatür kapısından (K2, 30 Aralık) sonra yazılacak. O zamana kadar üç hedef var:

1.  Yapılandırılmış yörünge ve saat belirsizliği altında, konumu bilinmeyen terminal için koşullanma haritası.

2.  Bu ortamda konumun hibrit Cramér-Rao sınırı (CRB) ve sınıra ulaşıldığının Monte Carlo ile gösterilmesi.

3.  Konum, saat ve yörünge hatasının uplink ön-düzeltme hatasına taşınması, 3GPP gereksinimleriyle karşılaştırılması ve H4'ün sınanması. Ana hedef budur.

İki olası genişleme masada: ağın terminal konumunu doğrulamasının sınırları (TS 38.300 §16.14.10) ve NTN sinyalleriyle GNSS aldatmasının tespiti. İkisi de aynı altyapıyı kullanır ve 2–3 hafta ek iş ister; özgünlükleri henüz taranmadı.

**Kapsam dışı:** uç hesaplama (edge), OTFS/AFDM dalga biçimleri, hüzme optimizasyonu, öğrenme tabanlı yöntemler ve Kasım 2026'da yazılan Plan 01–07.

## 2. Problem ve önemi

Bugün NR-NTN terminali, servis bağlantısının gidiş-dönüş gecikmesini ve Doppler kaymasını kendi konumundan ve SIB19 efemerisinden hesaplayıp uplink'i ön-düzeltir (zamanlama: TS 38.211 §4.3.1 ve TS 38.213 §4.2; Doppler: TS 38.300 §16.14.2.2). Geçerli GNSS konumu yoksa iletim yapmaz (aynı madde; GNSS yeteneği varsayımı §16.14.1).

İlk iletimin zamanlama hatası 0,72–0,94 µs'yi geçemez. Bunun 0,17 µs'si GNSS konum hatası payıdır (TS 38.133) ve uydu doğrultusunda yaklaşık 25 m eder (bizim yorumumuz). Uplink frekansı, ideal ön-düzeltilmiş referansın ±0,1 ppm içinde kalmalıdır; 2 GHz'te ±200 Hz (TS 38.101-5). Ayrıntı Ek B'dedir.

GNSS karıştırmaya ve aldatmaya açıktır, kapalı alanda da yoktur. O zaman terminal konumunu aşağı bağlantı gecikme ve Doppler ölçümlerinden kestirebilir; ama bu kestirim de kusurlu efemerise ve saatlere dayanır. 3GPP bunu Rel-20'de inceledi (TR 38.742, Haziran 2026). Birçok şirkete göre çok uydulu öz-konumlama (DL-TDOA) elverişli koşullarda yaklaşık 1 km ya da daha iyi kaba doğruluk verebilir; bazılarına göre tek uyduyla birkaç km'de kalabilir (§7.1.9.3). RAN1 sonunda öz-konumlamayı değil, ağ destekli ön-düzeltmeyi önerdi; rapora göre bu öneri 3GPP çalışma kaleminin bir tasarım kısıtına dayanır (§8).

**Önemi.** Rapor, konum hatasını ön-düzeltmeden sonra kalan uplink hatasına nitel olarak ve şirket sayılarıyla bağlar; yörünge hatası için model ya da Fisher bilgisine dayalı sınır yoktur. Tez şunu sorar: GNSS'siz öz-konumlamanın hatası hangi koşullarda sınırlanabilir ve uplink gereksinimine yeter mi? Olumsuz yanıt da değerlidir: ağ destekli yol için nicel bir ek gerekçe olur.

## 3. Araştırma sorusu ve hipotezler

**Ana soru.** LEO NTN aşağı bağlantısında gecikme ve Doppler ölçen durağan bir terminal düşünelim. Efemeris yapılandırılmış bir yörünge hatası taşıyor ve terminal saati bilinmiyor. Konum ne zaman tanımlanabilir, ulaşılabilir doğruluk nedir ve bu doğruluk GNSS'siz uplink senkronizasyonuna yeter mi?

- **SQ1, tanımlanabilirlik.** Uydu ve yörünge düzlemi sayısının, gözlem penceresinin, ölçüm kümesinin ve önselin hangi bileşimlerinde konum iyi koşullu olarak belirlenir?

- **SQ2, sınır.** Konumun hibrit CRB'si kusursuz efemeris sınırından ne kadar uzaktır; hata modelini kullanan kestirici ona ulaşır mı?

- **SQ3, uplink'e etki.** Bu konum ve efemerisle yapılan ön-düzeltme, uplink zamanlama ve frekans gereksinimlerini karşılar mı?

**Hipotezler** (sınanacak öngörüler, sonuç değil):

- **H1.** Along-track yörünge hatası ile terminalin yer izi boyunca kayması, ancak farklı iz yönlü yörünge düzlemlerinden uydu gözlenince ayrışır.

- **H2.** Mesafe ivmesinin yaklaşık sabit olduğu kısa pencerelerde along-track hata, uyduya özgü frekans ofsetinden ayrılamaz.

- **H3.** Gecikmede radyal yörünge hatası ile uyduya özgü zaman ofseti yalnızca geçiş boyunca değişen geometriyle ayrışır.

- **H4.** Yörünge hatası uplink zamanlamasını, konum kestirimini bozduğundan daha az bozar. Yörünge hatasının bir konum kaymasıyla açıklanabilen kısmı kestirilen konuma geçer ve aynı efemerisle hesaplanan gecikmede söner. Sönmeyen kısım iki terimdir: saat sapmasının kestirim hatası ve uydudan uyduya bağımsız hataların bıraktığı uydurma artığı. H4 gerekçeli bir sanıdır ve yönü belli değildir: tek anlık basit bir denemede, bütün uydular aynı yönde kaymışsa gecikme hatası sıfır, hatalar uydudan uyduya bağımsız ve yatay yöndeyse konum hatasıyla aynı mertebede çıktı (Ek A).

H2 ve H3 uydu saat artıklarını (N5 ve N4) gerektirir. Asgari tezde uydu saatleri bilinen sayılır; bunun değişip değişmeyeceği soru 2'dedir.

## 4. Yöntem

Çalışma yalnızca analiz ve simülasyondur; donanım gerekmez. Denklemler Ek A'dadır.

Uyduya özgü yörünge ve saat hataları, önsel dağılımı olan nuisance parametreleri (bilinmeyen ama ilgilenilmeyen) olarak modellenir. Ölçüm gürültüsü sinyalin bant genişliğinden, süresinden ve C/N0 değerinden türetilir. Eşdeğer Fisher bilgisinin koşul sayısı, en zayıf doğrultusu ve sınırı taranır (SQ1); hatalar N0'dan (hatasız) N5'e aşamalı eklenir. Hata modelini kullanan MAP kestirici Monte Carlo ile sınanır (SQ2). Son adım uplink analizidir (S1; SQ3): konum, saat ve yörünge hatalarının ortak kovaryansı ön-düzeltme hatasına taşınır. Sonuç iki ölçüyle raporlanır: ağdaki fiziksel hizalama (PRACH toleransına karşı) ve 3GPP test referansından sapma.

## 5. ISAC çerçevesi ve seçenekler

**Dar tanım.** 3GPP'nin ISAC çalışması (TR 22.837, 2024) algılamayı, NR sinyalleriyle ortamın ve nesnelerin özelliklerini elde etmek diye tanımlar ve cihazsız nesneleri hedefler (§5.4.5). Terminalin kendi konumu mevcut konumlama hizmetinin konusudur; raporda NTN, LEO ya da GNSS geçmez. Bu tanımla birincil yön bir ISAC algılama çalışması değil, bir NTN konumlama çalışmasıdır.

**Geniş tanım.** Akademik yazında aynı sinyalle haberleşme ve konumlama “bütünleşik haberleşme ve konumlama” (ICAL) adıyla da incelenir (LEO için You vd. 2024). Tezin savı: algılama haberleşmeye hizmet eder; kestirilen konum uplink zamanlamasını ve frekansını belirler, sonuç haberleşme gereksinimleriyle ölçülür. Bunun ISAC tezi sayılıp sayılmayacağına danışman ve bölüm karar verir.

| Seçenek | İçerik ve plana etkisi | Başlıca risk |
|---|---|---|
| A. Birincil yön | Konumlama ve uplink etkisi (S1); bistatik hedef bölümü (S2) isteğe bağlı; plan değişmez | Dar tanım şart koşulursa çerçeve itirazı |
| B. A ve zorunlu S2 | Yaklaşık 2 hafta ek iş | Kısa menzil: akı yoğunluğu sınırına uyulunca 4,5–14 km (Ek C) |
| C. Yedek yön birincil | LEO aydınlatıcılarla bistatik pasif hedef konumlama; dar tanıma girer (TR 22.837 §3.1). M2 aynen kalır, M3–M5 yeniden planlanır | Özgünlüğü taranmadı; kısa menzil |
| D. Uydu dışında bir alan | Ek F'deki beş alandan biri ya da danışmanın önereceği alan. Literatür kapısı baştan yürür, M3–M5 yeniden yazılır; M2'nin sınır, kestirici ve Monte Carlo katmanı kalır | Hiçbiri taranmadı; özgünlük ve yapılabilirlik bilinmiyor |

## 6. Özgünlük durumu

Asistan 26 kaynağı (dokuzu 3GPP belgesi) tam metinden ya da ilgili maddelerinden okudu. Kararları taşıyan 11 kayıt, başka yapay zekâ ajanlarının çürütme okumasından da geçti: 88 iddiadan 82'si doğrulandı (Ek B). Aday, en az okuma listesini (8 kalem) K2'ye kadar kendisi okuyacak; o zamana kadar aşağıdaki hükümler geçicidir.

- **Tanımlanabilirlik.** Emenonye vd. en az uydu ve zaman dilimi sayısını Fisher matrisinin pozitif tanımlılığıyla veriyor; yörüngeler biliniyor ya da baz istasyonlarıyla çapalanıyor. Asistanın hesabına göre aynı tek uydu düzeni, seçilen bir başucu geçişinde (en yüksek nokta 89,6°) 10⁵ ile 4·10¹² arasında koşul sayısı veriyor: pozitif tanımlı olmak iyi koşullu olmak değildir. Açık görünen: yapılandırılmış yörünge hatası ve önsel altında koşullanma haritası.

- **GNSS'siz uplink ve H4.** GNSS'siz konumdan ön-düzeltme birkaç çalışmada var, ama efemeris ya tam biliniyor ya da hatalar bağımsız toplanıyor. H4'ü kapsayan kaynak bulunamadı; en ayırt edici aday budur. Açık görünen: yörünge ve saat hatasını önselli hibrit sınırla, çok uyduyla ön-düzeltme hatasına taşımak.

- **Daralan kısımlar.** Efemeris önselli hibrit CRB türü yeni değil. Sinyalden türetilen gürültüyle CRB'yi Bachl vd. (2026, hakemsiz) vermiş; kusursuz efemeris aşaması katkı sayılmaz. H1 yeniden yazılmalı. Dört çalışmanın tam metnine erişilemedi; K2'de okunacak.

## 7. Plan ve takvim

Plan 9 Aralık 2026'da koşullu başladı; haftada yaklaşık 10 saat varsayılıyor. Kilometre taşlarının süreleri toplanınca 27–32 hafta ediyor. Aşağıdaki 24 haftalık çizim, M0, M1 ve M2'nin ilk üç haftada paralel yürümesine dayanır ve iyimserdir. Gerçekçi aralık 24–30 haftadır; tahmini bitiş Mayıs–Temmuz 2027. Ön seminer hazırlığı (M6, 2 hafta) tarihi bilinmediği için çizilmedi.

*Zaman çizelgesi şekli bu kopyada yoktur; kilometre taşları ve tarihler için [`PLAN.md`](../../PLAN.md) Bölüm 2'ye bakın.*

Kapı tarihleri tahminidir: K1 yön ve çerçeve, K2 literatür, K3 tanımlanabilirlik. Her kapının sorusu ve olumsuz sonuçta yapılacak iş Ek D'dedir.

**Asgari tez:** M0–M4, M5'ten yalnızca uplink analizi (S1), M6 ön seminer ve M7 tez yazımı; yörünge hatası aşamaları N0–N3, sınanan hipotezler H1 ve H4. Süre kalırsa uydu saat artıkları (N4–N5; H2 ve H3), kalibrasyon ve S2 eklenir. Süre yetmezse önce N4–N5 ve kalibrasyon, sonra S2 çıkarılır; gerekirse yörünge hatası modeli N3 yerine N2'de durur.

**Önceki çalışma ve riskler.** Eylül–Kasım 2026 malzemesinin önemli kısmı yapay zekâ yardımıyla yazıldı. Aralık'ta aday ile asistan bu malzemeyi birlikte denetledi (denetimi asistan yürüttü; aday yönlendirdi ve sonuçları onayladı) ve bazı sonuçları kusurlu buldu (Ek C). Kod sıfırdan, testlerle kuruluyor: kusursuz efemeris çekirdeği (N0) hazır ve denetimin deterministik sayılarını yeniden üretiyor (49 karşılaştırma satırının 49'u geçiyor). En büyük risk teknik değil, kapsam kaymasıdır (Ek D).

## Ekler

### Ek A. Konu ve yöntem ayrıntıları

**Çalışma başlığı (İngilizce).** Communication-signal-based terminal positioning in LEO non-terrestrial networks under orbit and clock uncertainty: identifiability, hybrid Cramér-Rao bounds and uplink synchronisation accuracy.

**Hedeflenen sonucun biçimi.** *Şu kadar uydu, şu gözlem süresi, şu sinyal kalitesi ve şu efemeris kalitesiyle terminal konumu x metre içinde belirlenebilir; uplink zamanlama ve frekans hatası y olur ve gereksinimi karşılar ya da karşılamaz.*

**Ölçüm modeli.** Uydu k ve epok t_n için gecikmeden gelen sözde-mesafe ρ ve Doppler'den gelen sözde-mesafe hızı ρ̇:

$$\begin{aligned}
\rho_{k,n} &= \lVert \mathbf p_k(t_n)+\mathbf e_k(t_n)-\mathbf p_u \rVert + b_u(t_n) - b_k(t_n) + \varepsilon_{\rho}\\
\dot\rho_{k,n} &= \big(\mathbf v_k(t_n)+\dot{\mathbf e}_k(t_n)\big)^{\top}\mathbf u_{k,n} + d_u - d_k + \varepsilon_{\dot\rho}\\
b_u(t) &= b_0+d_u\,(t-t_0), \qquad b_k(t)=b_{k,0}+d_k\,(t-t_0)
\end{aligned}$$

Burada p_u terminal konumudur. p_k ve v_k, yayınlanan efemeristen hesaplanan uydu konumu ve hızıdır; e_k bunlara göre yörünge hatasıdır (radyal, along-track ve cross-track bileşenli; along-track bileşeni zamanla büyüyebilir). u\_{k,n}, terminalden gerçek uydu konumuna (p_k + e_k) birim görüş vektörüdür; t_0 referans epoktur. b sapmayı, d kaymayı gösterir; u alt indisi terminal saatini, k alt indisi k'inci uydunun saat artığını belirtir. Önceki koddaki tutarsızlık (Ek C) burada giderilmiştir: iki saat de sapma ve kaymayla birlikte yazılır.

Ölçüm gürültüsü sabit varsayılmaz; referans sinyalin bant genişliği, süresi ve C/N0 değerinden türetilir. Ölçüm sinyali henüz seçilmedi: N0 aşamasının gürültü modeli Bachl vd.'nin SSB modeline dayandırılacak, TR 38.742'nin DL-TDOA değerlendirmesi ise DL-PRS varsayıyor. Hazır olan N0 çekirdeği şimdilik önceki simülasyonun sabit gürültüsüyle (1 Hz, 3 m) yalnızca denetim sayılarını yeniden üretiyor. Bölüm 2'deki 1 km sayısıyla karşılaştırma bu fark belirtilerek yapılacak.

**Sınır.** Konum ve terminal saati θ = \[p_u, b_0, d_u\] ilgilenilen parametrelerdir; uyduya özgü yörünge ve saat hataları η, önsel kovaryansı Σ_η olan nuisance parametreleridir. İncelenen büyüklük eşdeğer Fisher bilgisidir:

$$\mathbf J_e=\mathbf J_{\theta\theta}-\mathbf J_{\theta\eta}\big(\mathbf J_{\eta\eta}+\boldsymbol\Sigma_\eta^{-1}\big)^{-1}\mathbf J_{\eta\theta}$$

Σ_η → 0 limiti bütün nuisance'ların bilindiği sınırı verir: kusursuz efemeris ve kusursuz uydu saati. Σ_η → ∞ limiti önselsiz (deterministik nuisance) CRB'yi yalnızca J_e bu limitte tekil değilse verir. İki limit de test olarak yeniden üretilir. Σ_η'nin büyüklüğü bir tarama parametresidir: alt uç SIB19 nicemlemesi (metre düzeyi), üst uç TLE düzeyi (kilometreler). Operatör düzeyindeki efemerisin doğruluğu için okunmuş bir kaynak henüz yok.

**Tanımlanabilirlik haritası (SQ1).** Geçerli bir önsel altında, ölçüm matrisi tam ranklıysa J_e de tam ranklıdır; bu yüzden rank önselin etkisini gösteremez. Önselsiz durumda ölçeklenmiş J_e'nin sayısal rankı ve koşul sayısı, önselli durumda koşul sayısı, en zayıf yön (doğu, kuzey, yukarı) ve sınırın kusursuz efemeris sınırına oranı taranır. Tarama eksenleri uydu sayısı, düzlem sayısı, pencere, ölçüm kümesi ve önselin gücüdür. Nuisance'lar aşamalı eklenir: N0 yok; N1 sabit along-track; N2 zamanla büyüyen along-track; N3 radyal ve cross-track da; N4 uydu zaman artığı; N5 uydu frekans artığı.

**Doğrulama (SQ2).** Hata modelini kullanan Gauss-Newton MAP kestirici Monte Carlo ile çalıştırılır: RMSE/sınır oranı ve NEES tutarlılığı ölçülür. Karşılaştırma yöntemi, efemerise olduğu gibi güvenen ağırlıklı en küçük kareler ve onun birinci mertebe hata öngörüsüdür.

**Haberleşmeye kapalı döngü (S1, SQ3).** Hesaplanan gecikmenin hatası üç terimdir: saat sapmasının kestirim hatası, servis uydusunun uydurma artığı (ters işaretle) ve o ölçümün gürültüsü. Gürültüsüz durumda ilk ikisi kalır. Frekans hatası da iki terimdir: Doppler ön-düzeltme hatası ve terminalin kendi frekans kestirimindeki hata. İki başarı ölçüsü ayrı raporlanır. Ağdaki fiziksel hizalama PRACH toleransıyla karşılaştırılır. 3GPP test referansından sapma ise alt taşıyıcı aralığı başına TS 38.133 ve TS 38.101-5 gereksinimleriyle karşılaştırılır; test referansı gerçek konum ve yayınlanan efemerisle kurulduğundan, kestirimin emdiği yörünge hatası orada terminalin hatası sayılır.

**H4 için ilk deneme.** Asistan mekanizmayı en basit modelle bir kez denedi (`docs/danisman/h4_mekanizma_denemesi.py`): tek an, yalnızca gecikme ölçümü, gürültü yok, 18 uydu, 20° maske, rastgele geometri, 100 m hata; servis uydusu en yakın uydu. Değerler tek tohumla 2000 geometrinin RMS'idir. Bu bir tez sonucu değildir.

| Hata türü | Konum hatası | Gecikme hatası: öz-konumlayan terminal | Gecikme hatası: konumunu bilen terminal |
|---|---|---|---|
| Bütün uydular aynı vektörle kaymış | 100 m | 0 m | 58 m |
| Bütün mesafelere aynı miktar eklenmiş | 0 m | 100 m | 100 m |
| Uydudan uyduya bağımsız, her uyduda rastgele yatay yönde | 86 m | 65 m | 27 m |

Ortak kaymada H4 tam tutuyor. Bağımsız yatay hatada, servis uydusu en yakın uydu iken tutmuyor: öz-konumlayan terminalin gecikme hatası konum hatasıyla aynı mertebede ve konumunu bilen terminalinkinden büyük. Konumunu bilen terminalin 27 m'si bu iki kabule bağlıdır: onun hatası, servis uydusunun kendi yörünge hatasının görüş doğrultusundaki bileşenidir. 20° maskede hatanın büyük kısmı saat sapmasının kestirim hatasından geliyor (49 m; uydurma artığı 29 m); 10° maskede iki terim yakın (35 ve 33 m). Yayınlanan efemerisin hatası büyük ölçüde uydudan uyduya bağımsız olduğu için ikinci durum gerçeğe daha yakındır (bizim değerlendirmemiz). Çok anlı gözlemin, Doppler ölçümünün, uydu sayısının, hata yönünün ve servis uydusu seçiminin bu sonucu nasıl değiştirdiği henüz hesaplanmadı; tezin işidir.

**Bant gerekçesi (soru 3).** Doppler'in hız karşılığı frekansla ölçeklenir: 1 Hz, 2 GHz'te 0,15 m/s, önceki simülasyonun kullandığı 11,325 GHz'te 0,026 m/s eder. Ayrıca Ku/Ka belirtimleri bir terminalin aynı anda birden çok uyduyu dinlemesini desteklemiyor (Menzione vd. 2026). Bu yüzden S-bant birincil senaryo, Ku-bant duyarlılık durumu olarak öneriliyor.

Kod Python ve numpy ile, testli, sabit tohumlu (seed) ve açık kaynak olarak yazılıyor.

### Ek B. Gereksinimler ve özgünlük ayrıntıları

**3GPP gereksinimleri (Bölüm 2'nin ayrıntısı).**

- İlk iletimin zamanlama hatası FR1-NTN'de, alt taşıyıcı aralığına göre 0,72–0,94 µs'yi geçemez (TS 38.133 Tablo 7.1C.2-1). Bu bütçenin içinde GNSS konum hatası için 0,17 µs'lik bir pay vardır (TS 38.133 A.14.3.1.1.2). Belirtim payı metre olarak vermez. Terminal gidiş-dönüş gecikmesini düzelttiği için pay, uydu doğrultusunda yaklaşık 25 m konum hatası eder; tek yönlü okunursa 50 m eder.

- Uplink frekansı, ideal ön-düzeltilmiş frekansın ±0,1 ppm içinde kalmalıdır; 2 GHz'te bu ±200 Hz eder (TS 38.101-5 §6.4.1). Bu gereksinimde konum hatası için ayrı bir pay yoktur. RAN4'ün Release 20 anlaşmasına göre ideal ön-düzeltilmiş frekans, terminalin elindeki konum ve efemerisle hesaplanır (RP-262891); efemeris hatası bu yüzden gereksinimde doğrudan görünmez; GNSS'siz terminalde konum kestirimine geçen kısmı terminalin hatası sayılır.

- Standarttan bir ek girdi: SIB19 efemerisi hızı 0,06 m/s adımla nicemliyor (TS 38.331 §6.3.2). Yörünge belirleme kusursuz olsa bile bu, en uzun geçerlilik süresi olan 900 s'nin sonunda uydu doğrultusunda yaklaşık 16 m RMS hata ve 0,1 µs TA hatası bırakır.

**TR 38.742'den ek noktalar.**

- Birçok şirkete göre çok uydulu aşağı bağlantı ölçümleriyle öz-konumlama (DL-TDOA), elverişli koşullarda yaklaşık 1 km ya da daha iyi kaba doğruluk verebilir. Bazı şirketlere göre tek uyduyla uzun ölçüm gerekebilir ve doğruluk birkaç km'de kalabilir; gerçekçi saat kayması, osilatör hatası ve sınırlı arama pencereleri başarımı ciddi biçimde düşürebilir (§7.1.9.3).

- Birçok şirkete göre bir aşağı bağlantı zaman damgası, terminal saat ofsetini tek yönlü yayılım gecikmesinden tek başına ayıramaz (§7.1.11.3). Bu, H4'ün (Bölüm 3) saat kısmıyla tutarlıdır; rapor ise yörünge hatasını toplamsal bir hata kaynağı sayar.

- RAN1 sonunda öz-konumlamayı önermedi. Referans konuma ya da ağın verdiği TA ve Doppler bilgisine dayalı ön-düzeltmeyi önerdi; rapora göre bu öneri 3GPP çalışma kaleminin (SID) bir tasarım kısıtına dayanır (§8).

- Başlangıç frekans gereksinimi için iki görüş var. Bazı şirketler ±0,1 ppm'in gevşetilmesini ya da yeniden tanımlanmasını önerdi. Diğerlerine göre böyle bir gereksinime gerek olup olmadığı, konum hatasının sınırlanıp sınırlanamayacağına bağlıdır (§7.4).

**Özgünlük tablosu.** Ayrıntı: `docs/literatur/on_okuma_2026-12.md`. G kodları literatür notundaki boşluk numaralarıdır; G3 (aynı aşağı bağlantı için kullanıcı ve pasif hedef sınırı) bu tabloda yer almaz.

| Boşluk | Bilinen (en yakın çalışmalar) | Açık görünen |
|---|---|---|
| G1 Tanımlanabilirlik | Emenonye, Dhillon ve Buehrer (IEEE TIT 2025) ile Emenonye, Hussain, Dhillon ve Buehrer (IEEE TIT 2026): FIM'in pozitif tanımlılığıyla en az uydu ve zaman dilimi sayısı. Yörüngeler ya biliniyor ya da 5G baz istasyonlarıyla çapalanıyor; koşul sayısı analizi yok. Efemeris önselli hibrit CRB türü de yeni değil. 3GPP, ağ tarafında tek uydulu çoklu RTT ile UE konumunun doğrulanmasını tanımlıyor; çekirdek ağa doğru uydu konumu ve hızı verilebiliyor (TS 38.300 §16.14.10). | Konumu bilinmeyen terminal için yapılandırılmış yörünge hatası, saat terimleri ve önsel altında koşullanma haritası. Asistanın hesabına göre aynı tek uydu düzeni, seçilen bir başucu geçişinde (en yüksek nokta 89,6°; dilim aralığı 10 s ve 80 s) 10⁵ ile 4·10¹² arasında koşul sayısı veriyor (`docs/literatur/tek_uydu_kosul.py`). Bu tek bir geçişin değeridir, aralık tahmini değildir; pozitif tanımlı olmak iyi koşullu olmak demek değil. |
| G2 GNSS'siz uplink | Zhu vd. 2024, Wang vd. 2021, Menzione vd. 2026, TR 38.742: GNSS'siz konumdan TA ve Doppler ön-düzeltmesi. Efemeris ya tam biliniyor ya da hatalar bağımsız toplanıyor (He vd. 2026; RAN4 katkıları). Yörünge ve saat hatasını GNSS'siz konum hatasına taşıyan sınır tek uydu için var: Khairallah ve Kassas 2024 (deterministik), Ma vd. 2025 (MCRB). | Bu hatayı önselli hibrit sınırla ve çok uyduyla, korelasyonuyla birlikte TA ve Doppler ön-düzeltme hatasına taşımak; PRACH toleranslarına ve 3GPP gereksinimlerine karşı sınamak. RAN4'ün ±0,1 ppm için sorduğu “konumlama hatası sınırlanabilir mi” sorusu buna bağlanır. |
| G4 Sinyalden türetilen gürültü | Bachl vd. 2026 (hakemsiz ön baskı): SSB'den türetilen varyanslar, saat sapması ve kaymasıyla çok epoklu CRB, Monte Carlo. | Yalnızca eşik etkisi, gerçekçi bağlantı bütçesi ve nuisance'larla etkileşim. Tezin kusursuz efemeris aşaması bu çalışmaya atıf yapar, katkı sayılmaz. |
| H4 Sönümlenme | Mekanizmaya en yakın çalışmalar (Khairallah ve Kassas 2024; Ma vd. 2025, MCRB) ön-düzeltme hatasını hesaplamıyor. TR 38.742 yalnızca saat kısmıyla tutarlı. Bir 3GPP katkısının (R1-2603080) ilk senaryosunda (hüzme merkezi 0°, 0°) iki uyduyla gecikme hatası koşuların %80'inde 0,1 µs'nin, konum hatası 1,2 km'nin altında. İkinci senaryoda (hüzme merkezi 6,6°) gecikme hatası 3,9 µs'ye çıkıyor (yaklaşık 1,2 km). Bu modelde yörünge hatası yalnızca bağımsız zamanlama gürültüsünün içinde (σ = 50 ns); yapılandırılmış yörünge hatası yok. RAN4 bütçeleri hataları topluyor. | Kapsayan kaynak bulunamadı; en ayırt edici aday. Başarı iki ölçüyle raporlanacak (Ek A). |
| H1–H3 | Ma vd. 2025: kullanıcı ile uydu birlikte döndürülünce ölçümler değişmiyor. Tek uyduda along-track hata ile yer izi boyunca kaymanın önselsiz ayrılamayacağı bizim çıkarımımız; makale bu karşılaştırmayı yapmıyor. Saroufim ve Kassas 2025: H3'ün konumu bilinen alıcılı öncülü. | H1, hangi hata modeli altında sorulduğu belirtilerek yeniden yazılmalı. H2 açık. H3, konumu bilinmeyen terminal için açık. |

G2'yi daraltabilecek iki çalışmanın (SPIN 2023, SN2 2025) ve G1'i daraltabilecek iki çalışmanın (SPOC, Zhou vd. 2025; Morrison 2025, MIT tezi) tam metnine erişilemedi; K2'de okunacak.

**Okumanın denetimi.** Asistanın alıntılarının hepsi kaynak metinde bulundu. İkinci okumada çürütülen 6 iddianın beşi abartı, biri küçük bir olgu hatasıydı. Aynı okuma, belgelerimizdeki 39 cümleden 13'ünü abartılı buldu; birinin bir kısmı yanlıştı. Hepsi düzeltildi. ISAC çerçevesini taşıyan iki kayıt (TR 22.837, You vd.) ikinci okumadan geçmedi.

**Yedek yön için not.** Yedek yön için ayrı bir özgünlük taraması yapılmadı. Rastlanan en yakın yöntem komşusu (Fan vd. 2026) pasif bir hedefi değil, yayın yapan bir vericiyi konumluyor ve yalnızca özetinden biliniyor.

### Ek C. Önceki çalışmanın denetimi

Eylül–Kasım 2026'da ISAC üzerine bir öğrenme programı, bir LEO konumlama simülasyonu ve sekiz araştırma planı üretildi; bu malzemenin önemli kısmı yapay zekâ yardımıyla yazıldı. Aralık 2026'da aday ile asistan bu malzemeyi birlikte denetledi: aday işi yönlendirdi ve sonuçları onayladı; asistan elde bulunan kodu yeniden çalıştırdı ve sayıları belgelerle karşılaştırdı. Dört malzeme grubu denetlenemedi (aralarında 27 Ekim tarihli daha olgun kod deposu); türetimler satır satır kontrol edilmedi.

**Doğrulananlar.**

- Yörünge geometrisi ve ölçüm türevleri doğru: uydu hızı √(μ/a) ile aynı (7,585 km/s); Jacobian'lar sonlu farkla uyumlu (en büyük fark 7·10⁻⁸, en büyük eleman 1).

- Eşleşen modelde kestiricinin hatası sınıra çok yakın: 400 Monte Carlo koşusunda RMSE/CRB 0,999–1,046. Doppler ve gecikmeli 10 s durumunda ortalama NEES 5,47 çıktı (beklenen 5); nedeni henüz bilinmiyor, yeni kodda incelenecek.

- Efemerise kör güvenen kestiricinin hatasını birinci mertebe bir formül %7 içinde öngörüyor. Sadeleştirilmiş modelde ve aynı 1 Hz gürültüyle, önselli sınır bu hatanın çok altında: Doppler, 60 s, 100 m yörünge hatasında 3,65 m'ye karşı 93 m. Bu sınıra ulaşan bir kestirici henüz koşturulmadı; farkın büyüklüğü gürültü varsayımına bağlıdır.

**Kusurlu bulunanlar.**

- “Efemeris hatası konum hatasını yaklaşık 100 kat artırır” sonucu, hiçbir sinyal modelinden türetilmemiş 1 Hz Doppler gürültüsü varsayımına bağlı. Oran 1 Hz'te 192, 10 Hz'te 19, 100 Hz'te 2,3, 1 kHz'te yaklaşık 1.

- Saat modeli tutarsız: sabit sapma ile sıfır olmayan kayma bir arada. Veri tutarlı saatle üretilince, sapmayı sabit sayan eski kestiricinin 300 s'lik hatası 0,15 m'den 3,28 m'ye çıkıyor. Bu bir model uyumsuzluğu hatasıdır; tutarlı modelin sınırı yine yaklaşık 0,14 m'dir.

- Yörünge hatası uydu başına tek, sabit bir along-track sayısı. Bu modelde ortak kestirimin tam ranklı çıkması neredeyse modelin kendisinden kaynaklanıyor.

- Pasif algılama bütçesi 55 dBW EIRP varsayıyor; bu, Radyo Tüzüğü Madde 21 akı yoğunluğu sınırının yaklaşık 19 dB üstü. Sınıra uyan EIRP ile algılama menzilleri 41 ve 129 km'den 4,5 ve 14 km'ye düşüyor.

- Çekirdek fikir, yani alıcı durumunu efemeris düzeltmeleriyle birlikte kestirmek, daha önce yayımlanmış; alan yoğun.

**Karar.** Kod tabanı sıfırdan, testlerle kuruluyor. N0 çekirdeği hazır ve denetimin deterministik sayılarını yeniden üretiyor: 49 karşılaştırma satırının 49'u geçiyor; 45'i hedef karşılaştırması, 4'ü eşik denetimi (`results/n0_reproduction.md`). Denetimin doğruladığı sayılar yeni kodun kabul ölçütüdür.

### Ek D. Riskler ve karar kapıları

En büyük risk teknik değil: 11 Ekim ile 9 Kasım 2026 arasında üç farklı konu “ana tez adayı” olarak kayda geçti. Sıralama denetimin risk kaydındandır.

| Risk | Olasılık / etki | Önlem |
|---|---|---|
| Kapsam kayması: yeni bir yön yine yarım kalanın yerini alır | Yüksek / Yüksek | Kapsam donduruldu; her değişiklik önce gerekçesi ve hafta cinsinden maliyetiyle karar kaydına girer |
| Özgünlük: katkı zaten yayımlanmış olabilir | Yüksek / Yüksek | Literatür kapısı K2; gerekirse uplink sonucuna daralma ya da yedek yön |
| Akademik bütünlük: okunmamış kaynaklara atıf ve yapay zekâ yardımlı metin | Yüksek / Yüksek | Aday tam metnini okumadığı kaynağa tezde atıf yapmaz; bu belgede asistanın tam metnini okumadığı kaynaklar Ek E'de ayrıca işaretlidir. Temel türetimler elle yapılır; kurum politikasına uyulur ve kullanım beyan edilir |
| Çerçeve: konumlamanın ISAC tezi sayılmaması | Orta / Yüksek | Bu görüşme (Bölüm 5'teki üç seçenek); yedek yön aynı altyapıyla hazır |

**Karar kapıları.** Tarihler tahminidir; K1 bu görüşmeyle kapanır.

| Kapı (tahmini tarih) | Soru | Olumsuz sonuçta |
|---|---|---|
| K1 · 23 Ara 2026 | Yön, çerçeve ve kod tabanı kararlaştırıldı mı? | Yön yeniden ele alınır |
| K2 · 30 Ara 2026 | Tam okumadan sonra tanımlanabilirlik ya da uplink boşluğu ayakta mı? | Uplink sonucuna daraltma; ikisi de kapalıysa yedek yön |
| K3 · 10 Şub 2027 | Konum gerçekçi hata kümesinde tanımlanabilir mi? | Tanımlanabilirlik sınırı sonuç olur ya da yedek yön |
| K4 · M7 içinde | Her sayı yeniden üretilebiliyor mu? | Tez teslim edilmez |

### Ek E. Terimler ve okunan kaynaklar

| Terim | Anlamı |
|---|---|
| NTN, LEO | Karasal olmayan ağ (uydu üzerinden 5G); alçak Dünya yörüngesi (3GPP'de 300–1500 km) |
| Efemeris, SIB19 | Uydunun yayınladığı yörünge bilgisi; NR-NTN'de SIB19 sistem bilgisiyle gelir |
| Pseudorange (sözde-mesafe) | Ölçülen gecikme çarpı ışık hızı: gerçek mesafe artı saat farkı |
| Doppler, pseudorange hızı | Taşıyıcı frekans kayması; mesafenin değişim hızına karşılık gelir |
| Saat sapması ve kayması | Saatin gerçek zamandan farkı ve bu farkın değişim hızı |
| RTN | Yörünge hatasının radyal, along-track (yörünge boyunca) ve cross-track (yörüngeye dik) bileşenleri |
| TA, ön-düzeltme | Terminalin uplink'i gidiş-dönüş gecikmesi kadar erken ve Doppler kadar kaydırılmış frekansta göndermesi |
| PRACH | Fiziksel rastgele erişim kanalı; terminalin ağa ilk uplink iletimi bu kanaldan gider |
| Te_NTN | TS 38.133'teki ilk uplink iletimi zamanlama hatası sınırı |
| FR1-NTN | TS 38.101-5'te tanımlı NTN frekans aralığı: 410 MHz–14,5 GHz (V19.6.0) |
| RAN1, RAN4, SID | 3GPP radyo erişim ağı çalışma grupları: RAN1 fiziksel katman, RAN4 radyo başarım gereksinimleri ve testleri; SID çalışma kalemi tanımı |
| DL-TDOA, DL-PRS | Aşağı bağlantı varış zamanı farkıyla konumlama; aşağı bağlantı konumlama referans sinyali |
| SSB, RTT | Senkronizasyon sinyali bloğu; gidiş-dönüş süresi |
| C/N0 | Taşıyıcı gücünün gürültü yoğunluğuna oranı; ölçüm gürültüsünü belirleyen sinyal kalitesi |
| FIM, CRB | Fisher bilgi matrisi; yansız kestiricinin varyansına alt sınır olan Cramér-Rao sınırı |
| Hibrit CRB | Bir kısmı bilinmeyen sabit, bir kısmı önsel dağılımlı parametreler için CRB |
| Nuisance parametresi | Bilinmeyen ama ilgilenilmeyen parametre (ör. yörünge hatası, saat artığı) |
| Eşdeğer FIM, Schur tümleyeni | Nuisance parametrelerinin etkisi düşüldükten sonra ilgilenilen parametrede kalan bilgi |
| Tanımlanabilirlik, koşul sayısı | Parametrenin ölçümlerden tek anlamlı belirlenebilmesi (yerelde FIM'in tam ranklı olması); en güçlü ve en zayıf bilgi doğrultusunun oranı |
| Ayar simetrisi | Ölçümleri değiştirmeyen ortak dönüşüm, ör. terminalin ve tüm uyduların birlikte ötelenmesi |
| MAP, RMSE | En büyük sonsal olasılık kestiricisi (ölçümlerle önseli birlikte kullanır); karekök ortalama kare hata |
| MCRB, NEES | Yanlış model altında Cramér-Rao sınırı; kestiricinin kendi belirsizliğini doğru bildirip bildirmediğini ölçen normalleştirilmiş hata |
| EIRP, Madde 21 | Eşdeğer izotropik ışıma gücü; ITU Radyo Tüzüğü'nün uydu yayınlarının yerdeki akı yoğunluğuna sınır koyan maddesi |
| ISAC, ICAL | Bütünleşik algılama ve haberleşme; bütünleşik haberleşme ve konumlama |
| S1, S2 | Tezin iki analiz bölümü: S1 uplink etkisi, S2 bistatik hedef analizi |
| N0–N5 | Hata aşamaları: N0 hatasız, N1–N3 yörünge hatası bileşenleri, N4–N5 uydu saat artıkları (Ek A) |
| M0–M7, K1–K4 | Kilometre taşları ve karar kapıları (Bölüm 7) |

**Asistanın ön okumasındaki kaynaklar.** Düzey A tam metin (3GPP belgelerinde ilgili maddeler), B yalnızca özet. Tam künyeler: `docs/literatur/kaynaklar.bib`.

*Tanımlanabilirlik ve yörünge hatası (G1)*

- Emenonye, Dhillon, Buehrer. Fundamentals of LEO-Based Localization. IEEE Trans. Inf. Theory, 2025. A

- Emenonye vd. Joint 9-D Receiver Localization and Ephemeris Correction Using LEO and 5G Base Stations. IEEE Trans. Inf. Theory, 2026. A (arXiv v4)

- Emenonye vd. Geolocation with Large LEO Constellations: Insights from Fisher Information. arXiv:2502.06083, 2025. A

- Ma vd. Orbital Errors in LEO Satellite Positioning: Modeling, Analysis, and Bayesian Calibration. arXiv:2511.06060, 2025. A

- Thornton. Orbital Plane Geometry and Information Conditioning for Doppler-Only LEO Positioning. IEEE Wireless Commun. Lett., 2026. A (arXiv v2)

- Bader vd. Differential LEO Navigation under Asynchronous Satellite Clocks. arXiv:2606.21621, 2026. A

- Khairallah, Kassas. Ephemeris Tracking and Error Propagation Analysis of LEO Satellites. IEEE Trans. Aerosp. Electron. Syst., 2024. A

- Hayek vd. Ephemeris Error Modeling in Opportunistic LEO Satellite Tracking. ION GNSS+ 2023. A

- Hayek vd. Analysis and Correction of LEO Satellite Propagation Errors. ION GNSS+ 2024. A

*GNSS'siz uplink senkronizasyonu (G2)*

- Zhu vd. Timing Advance Estimation in Low Earth Orbit Satellite Networks. IEEE Trans. Veh. Technol., 2024. A

- Wang vd. Location-Based Timing Advance Estimation for 5G Integrated LEO Satellite Communications. IEEE Trans. Veh. Technol., 2021. A

- He vd. Edge-Side Residual Timing and Frequency Control for Software-Defined Ground Stations in 5G NTN. arXiv:2604.13984, 2026. A

- Menzione vd. Enhancing 5G NTN VSAT RACH in GNSS-Denied Environments. Sensors, 2026. A (arXiv v1)

- Gallardo-Duval vd. Towards GNSS-Free Synchronization: An Improved PSS-Based Frequency Alignment Technique for NTN. IEEE Open J. Commun. Soc., 2026. A

- 3GPP TR 38.742 V20.0.0; RP-261568, RP-262891 (2026). A, ilgili maddeler

- 3GPP TS 38.133 ve TS 38.101-5 V19.6.0; TS 38.211, 38.213, 38.300. A, ilgili maddeler

- 3GPP RP-262190 (yalnız 2.1.1.1) ve TS 38.331 V18.11.0 (yalnız §6.3.2). Birer maddesine bakıldı; alıntı denetimine girmedi

*Sinyal modeli ve çerçeve (G4, ISAC)*

- Bachl, Lei, Nabeel. Achievable Accuracy and Cramér–Rao Bounds for SSB-Based LEO Positioning in NR NTN. arXiv:2608.10270, 2026. A

- You vd. Integrated Communications and Localization for Massive MIMO LEO Satellite Systems. IEEE Trans. Wireless Commun., 2024. A

- Morrison vd. Sidelink-Enabled Cooperative Localization for xG Non-Terrestrial Networks. IEEE MILCOM 2024. A

- Morrison. Joint Localization and Synchronization via User Cooperation in Non-Terrestrial Networks. Yüksek lisans tezi, MIT, 2025. B

- 3GPP TR 22.837 V19.4.0 (2024). A

*Metinde anılan, asistanın tam metnini okumadığı kaynaklar.* Saroufim ve Kassas 2025 (kısmi; bir alıntı doğrulandı); Fan vd. 2026 ve Zhou vd. 2025, SPOC (yalnızca özet); R1-2603080 (yalnızca doğrulayıcı ajan okudu; künye doğrulanmadı); RAN4 katkıları R4-2606933 ve R4-2607873 (ilgili bölümler); SPIN 2023 ve SN2 2025 (erişilemedi).

*Sayılar.* Belgedeki sayılar, çalışma deposundaki denetim kanıtlarına (`docs/thesis-audit/audit_evidence/`) ya da bu belge için çalıştırılan `docs/danisman/sayi_kontrol.py` betiğine bağlıdır.

### Ek F. Uydu dışındaki alan seçenekleri

Aday, alanın uyduyla sınırlı kalıp kalmayacağını danışmana sormak istiyor; aşağıdaki beş alan bu amaçla listelendi (11 Aralık 2026). **Hiçbiri taranmadı:** asistan bu alanlarda literatür okuması yapmadı; özgünlük, yapılabilirlik ve bitirme riski bilinmiyor. “Örnek soru” sütunu yalnızca tezin alabileceği biçimi gösterir, öneri değildir.

| Alan | Ne hakkında | Örnek soru | Mevcut koddan kalan |
| --- | --- | --- | --- |
| Karasal ISAC | Baz istasyonlarıyla araç, insan ya da drone algılama | Çok istasyonlu algılamada istasyonlar arası eşzamanlama hatası altında hedef konumunun sınırı | Sınır hesabı, kestirici, Monte Carlo düzeni |
| Pasif radar | Yayın ya da hücresel sinyalle hedef konumlama; uydu şart değil | Karasal aydınlatıcılarla bistatik hedef konumlamada eşzamanlama ve verici konumu belirsizliğinin etkisi | Aynısı; yedek yön için planlanan bistatik model buraya da uyar |
| Radar ve elektronik harp | İzleme, tespit, karıştırmaya dayanıklılık | Belirlenmedi; önce tek bir soruya indirilmeli | Kestirici ve Monte Carlo düzeni |
| GNSS güvenliği | Karıştırma ve aldatma tespiti | NTN sinyalleriyle GNSS konumunun tutarlılık testi (Bölüm 1'deki olası genişlemenin bağımsız tez olarak ele alınması) | Yörünge ve ölçüm katmanı dahil hepsi |
| İHA haberleşmesi ve konumlaması | İnsansız hava araçlarının haberleşme sinyaliyle konumlanması | Belirlenmedi; önce tek bir soruya indirilmeli | Sınır hesabı, kestirici, Monte Carlo düzeni |

**Ortak bedel.** Bu alanlardan biri seçilirse literatür ön okuması ve literatür kapısı (üç hafta) baştan yürür, M3–M5 yeniden yazılır ve yeni yön aynı ölçütlerle değerlendirilir: özgünlük, laboratuvarsız yapılabilirlik ve bitirme riski. Radar ve elektronik harp ISAC çerçevesinin dışında kalabilir; bu, bölümün beklentisine bağlıdır.

**Danışmandan beklenen.** Alan açık mı, yoksa uydu ya da ISAC mı bekleniyor? Açıksa hangi alanların ön taraması yapılsın? Seçilen alanlar için görüşmeden sonra karşılaştırmalı bir ön tarama hazırlanır.
