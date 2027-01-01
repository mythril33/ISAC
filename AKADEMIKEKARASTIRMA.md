# AKADEMIKEKARASTIRMA

31 Aralık 2026. Bu belge, C3 çalışmasına eklenebilecek akademik kaynakları toplar: makaleler, tezler ve makalelerle birlikte yayımlanan veri ve kod. Yazılım paketleri ayrı belgededir (`EKARASTIRMA.md`). **Okuma düzeyi** kaynağın bu tarama için nereye kadar okunduğunu söyler: *tam* (metnin tümü), *kısmen* (yalnızca belirtilen ya da belirleyici bölümler), *özet* (özet, bazen giriş). Adı geçen depo dosyalarının bir bölümü şimdilik yalnızca çalışma dalındadır. Öğrenci bu kaynakları henüz okumadı; bir kaynak teze ancak öğrenci okuduktan sonra girer. Buradaki her şey öneridir. Bizim iddialarımızla yapılan karşılaştırmaların hepsi geçicidir.

## 1. BULUNANLAR

56 madde var. "Boşluk" sütunu, projede dışarıdan malzemenin yardım edebileceği yeri gösterir:

| No | Boşluk |
|---|---|
| 1 | Radyo ile kayıt alma ve ölçüm yöntemi |
| 2 | Ayrı iki radyo arasında taşıyıcı ve örnekleme saati kayması |
| 3 | Yükselteç modeli: Rapp s = 2 değerinin kaynağı yok; faz kayması (AM/PM), bellek ve ölçülmüş eğri yok |
| 4 | OFDM, tepe azaltma, ön bozma; dalga biçimi ile sızıntı ilişkisi |
| 5 | Kendi hesabımızın bağımsız denetimi |
| 6 | Uydu geometrisi, kanal, atmosfer |
| 7 | Yankı tespiti, alıcının referansı, doğrudan yol bastırma |
| 8 | D4 ve öteki tasarımlar için çözücüler, rakip tasarımlar |
| 9 | Dizi etkileri: elemanlar arası etkileşim, eleman farkı, havada sızıntı |
| G3 | Eşit DC güç sorusu (kapının üçüncü ölçütü) |

Lisans sütununda "—" yazıyorsa lisans okunmadı. Okunabilir olması, şekil ya da verinin kopyalanabileceği anlamına gelmez.

### 1.1 Yükselteç eğrileri ve ölçüm verisi

| # | Kaynak | Nedir | Kimlik, lisans | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 1 | [Thys vd., Comparative Analysis and Behavioral Modelling of Power Amplifiers in FR3](https://arxiv.org/abs/2610.19889) ve [ölçüm verisi](https://doi.org/10.48804/306IIM) | 7–15 GHz'te iki güç yükseltecinin ve bir alıcı yükseltecinin ölçümü. Belleksiz modelin katsayıları tablo olarak var. Veri: hizalanmış giriş ve çıkış IQ kayıtları, 323 dosya (sürüm 4.0) | arXiv 2610.19889; veri CC BY 4.0 (veri sayfasında yazıyor) | 2026; veri dosyaları 19 Ekim 2026 | makale tam; veri yalnızca sayfası, dosyalar açılmadı | 3, 1, 5 |
| 2 | [Nagasaka vd., 120-W Ku-Band GaN SSPA with Diode Linearizer](https://doi.org/10.1587/transele.2019mmp0006) | Yayın uydusu için 12 GHz GaN yükselteç. Genlik ve faz eğrileri grafik olarak var; tüp yükselteçle karşılaştırma var | IEICE Trans. Electron. E102.C(10), 717–724; lisans — | 2019 | tam | 3 |
| 3 | [Maaßen, GaN-HEMT power amplifiers and smart transmitters for Ku-band satellite communication](https://depositonce.tu-berlin.de/bitstream/11303/8531/5/maassen_daniel.pdf) | Doktora tezi. 12,75–14,5 GHz GaN yükselteçler; modülasyonlu sinyalle eğri ve komşu kanal ölçümleri | DOI 10.14279/depositonce-7665; CC BY-ND (OpenAlex) | 2018 | kısmen (ölçüm bölümleri) | 3, 4 |
| 4 | [Jantunen, Modelling of Nonlinear Power Amplifiers for Wireless Communications](http://legacy.spa.aalto.fi/sig-legacy/spit/publications/2004t1.pdf) | Yüksek lisans tezi. Model derlemesi (Rapp, Saleh, Ghorbani, White) ve konektörlü hazır ZVE-8G yükseltecinin ölçümü | DOI yok; lisans — | 2004 | kısmen (Bölüm 4 ve 6) | 3, 1 |
| 5 | [Kavuştu, S-band GaN high power amplifier design and implementation](https://hdl.handle.net/11693/50631) | Yüksek lisans tezi (Bilkent). 3 GHz GaN yükselteç; kutuplamanın eğriye etkisi, sürekli ve darbeli ölçüm | hdl 11693/50631; lisans — | 2019 | kısmen (ölçüm bölümleri) | 3 |
| 6 | [Lei, Behavioural modelling of RF nonlinear power amplifiers in OFDM transmitter systems](https://doi.org/10.34961/4106) | Doktora tezi. 2,15 GHz GaN eğrisi; EVM ile komşu kanal oranı arasında bağıntı | DOI 10.34961/4106; lisans — | 2010 | kısmen (3.1, 4.5, 5) | 3, 4 |
| 7 | [Samara vd., Sub-THz Power Amplifiers](https://arxiv.org/abs/2508.09545) | 300 GHz yükselteçte faz terimli Rapp modelinin ölçüme uydurulması | arXiv 2508.09545 | 2025 | kısmen | 3 |

### 1.2 Sızıntının kestirilmesi ve ölçülmesi

| # | Kaynak | Nedir | Kimlik, lisans | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 8 | [Cullen vd., Noise Power Ratio Prediction and Measurement of a Ku band GaN Power Amplifier](https://doi.org/10.1109/arftg.2019.8739219) | 0,5 W Ku GaN yükselteçte, ölçülen statik eğriden gürültü güç oranı (NPR) kestirimi ve ölçümle karşılaştırma | ARFTG; kapalı | 2019 | özet | 3, 5 |
| 9 | [Kumar, Theoretical Analysis of the Noise Power Ratio of Nonlinear Power Amplifiers](https://doi.org/10.1155/2016/8710860) | Gauss girişte yükselteç çıkış tayfının kapalı biçimi | J. Appl. Math.; CC BY 4.0 (Crossref) | 2016 | tam (bazı denklemler metin çıktısında boş) | 5 |
| 10 | [Santamaría vd., Modeling Nonlinear Power Amplifiers in OFDM Systems from Subsampled Data](https://doi.org/10.1155/s1110865703306067) | 1,45 GHz GaAs yükselteçte beş modelin ölçülmüş komşu kanal oranını ne kadar tutturduğu | EURASIP JASP 2003(12); CC BY (OpenAlex) | 2003 | tam | 3, 5 |
| 11 | [Bachir, Duvanaud, Real-valued MIMO Hammerstein DPD](https://doi.org/10.11591/ijece.v16i6.pp2999-3011) | ADALM-PLUTO ile 10 W GaN yükseltecin sızıntı ölçümü ve ön bozma | IJECE 16(6); CC BY-SA 4.0 (Crossref) | 2026 | tam | 1, 3, 4 |
| 12 | [Venkataramani vd., Low-Cost Measurement Setup for Power Amplifier Characterization](https://doi.org/10.1109/radarconf2458775.2024.10549147) | USRP N320 ve ZVE-8G+ ile yükselteç ölçümü; on iki adımlı ayar | IEEE RadarConf; kapalı | 2024 | özet ve giriş | 1 |
| 13 | [Jaeger vd., OwnDPDLab](https://arxiv.org/abs/2607.11612) ve [kodu](https://github.com/MarvinJaegerIng/OwnDPDLab) | RFSoC kartıyla ölçüm ve ön bozma düzeni. Depoda ölçüt kodu (`Metrics.py`) var. README iki ölçüm kaydından söz ediyor, ama dosyalar depoda yok (31 Aralık 2026) | DOI 10.1109/tim.2026.3767322; kod Apache-2.0 (depo sayfası) | 2026; depo 27 Haziran 2026'da açılmış | makale tam; kod README | 1 |
| 14 | [Aubry vd., Assessing Power Amplifier Impairments and Digital Predistortion on Radar Waveforms](https://doi.org/10.1109/taes.2021.3103712) | Tayf sınırına göre tasarlanmış radar işaretlerinin gerçek yükselteçten sonra ölçümü | IEEE TAES 58(1), 635–650; kapalı | 2022 | özet | 4, 1 |
| 15 | [Temiz vd., FMCW-Based Integrated Sensing and Communication System](https://arxiv.org/abs/2605.23564) | 2,4 GHz'te kablolu ISAC ölçümü; gürültü yazılımda ekleniyor | arXiv 2605.23564; DOI 10.1109/tcomm.2026.3706482 | 2026 | kısmen (düzenek, sonuç) | 1 |

### 1.3 Alıcının referansı, yankı ve eşzamanlama

| # | Kaynak | Nedir | Kimlik, lisans | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 16 | [Michev vd., Enhancing the Dynamic Range of OFDM Radars Using Non-Linear Operation](https://doi.org/10.1109/jmw.2023.3247128) | 78 GHz OFDM radar ölçümü: ideal referans ile ölçülmüş bozulmuş referans karşılaştırılıyor | IEEE J. Microwaves 3(2), 614–624; CC BY-NC-ND 4.0 (Crossref) | 2023 | tam | 7, 1 |
| 17 | [Akca, güç yükselteci destekli ISAC, yüksek lisans tezi (İTÜ)](https://hdl.handle.net/11527/27367) | Alıcının referansına yükselteç modelini koyan iki benzetim çalışması | hdl 11527/27367; lisans — | 2024 | kısmen (2.2–2.4, 3.2, 4.1, 4.2'nin başı, 5) | 7 |
| 18 | [Khan, Hanzo, The ISAC Tradeoff Cliff](https://doi.org/10.1109/ojvt.2026.3736703) ([açık kopya](https://arxiv.org/abs/2609.25589)) | Alıcının çözdüğü veriden kurduğu referanstaki hatanın kestirim başarımına etkisi | IEEE OJVT 7, 3188–3205; CC BY 4.0 (Crossref) | 2026 | kısmen (I–IV.A) | 7 |
| 19 | [Kang, Han, Hong, Sensing-Aided Distortion Estimation for OFDM Radar](https://doi.org/10.1109/trs.2024.3452868) | Yükselteç bozulmasını ilk bulunan hedeflerin yankısından kestirme | IEEE TRS 2, 821–831; kapalı | 2024 | özet | 7 |
| 20 | [Searle, Lechner, Doğançay, Clutter Cancellation in Passive Bistatic Radar With Transmitter Nonlinearity](https://doi.org/10.1109/trs.2024.3462471) | Verici doğrusalsızlığı varken doğrudan yol ve durağan yankı bastırma | IEEE TRS 2, 979–990; kapalı | 2024 | özet, giriş | 7 |
| 21 | [Searle, Doğançay, The Effect of Transmitter Nonlinearity on Passive Radar Ambiguity Processing](https://doi.org/10.1109/radar54928.2023.10371134) | Bir öncekinin öncülü: modellenmeyen doğrusalsızlığın pasif radara etkisi | IEEE RADAR; kapalı | 2023 | özet | 7 |
| 22 | [Bączyk, Malanowski, Reconstruction of the Reference Signal in DVB-T-based Passive Radar](https://journals.pan.pl/Content/86719/PDF/06.pdf) | Çözülüp yeniden üretilen referans; bit hatası ve saat hatasının etkisi | DOI 10.2478/v10177-011-0006-y; lisans — | 2011 | tam | 7, 2 |
| 23 | Searle, Doğançay: [saat kayması altında pasif radar](https://doi.org/10.1109/taes.2021.3069048) ve [yöntemin iyileştirilmesi](https://doi.org/10.1109/taes.2022.3145757) | Yeniden üretilen referansta örnekleme saati kaymasının kestirimi | IEEE TAES 57(5), 3029–3041 ve 58(4), 3678–3685; kapalı | 2021, 2022 | özet | 2 |
| 24 | [Giroto vd., Reference-based Synchronization in Bistatic ISAC](https://arxiv.org/abs/2612.07030) | Ayrı saatli iki istasyon arasında eşzamanlamanın saha ölçümü | arXiv 2612.07030 | 2026 | kısmen | 2 |
| 25 | [Jonsson, Direct Signal Interference Suppression … Low-cost SDR-based Passive Bistatic Radar](https://www.diva-portal.org/smash/get/diva2:1675823/FULLTEXT01.pdf) | Yüksek lisans tezi (Linköping). Ucuz radyoyla beş doğrudan yol bastırma yöntemi | diva2:1675823; lisans — | 2022 | kısmen (3.1, 5.4, sonuç) | 7 |
| 26 | [He, Zhang, Exact Bistatic Detection With Dual-Use AF Relays in SAGINs](https://arxiv.org/abs/2610.38771) | LEO bistatik tespitte sonlu örnek için tam olasılık formülleri | arXiv 2610.38771 (IEEE WCL'ye kabul) | 2026 | kısmen | 5, 7 |

### 1.4 Yükselteci hesaba katan ve sabit zarflı verici tasarımları

| # | Kaynak | Nedir | Kimlik, lisans | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 27 | [Tsinos vd., Constant-Envelope Precoding for Satellite Systems](https://doi.org/10.1109/icassp40776.2020.9053717) ([açık metin](https://orbilu.uni.lu/bitstream/10993/46216/1/ICASSP2020_Constant_Envelope_Precoding.pdf)) | Uydu için sabit zarflı ön kodlama; tüp yükselteçle değerlendirme | ICASSP, 8807–8811; açık sürüm CC BY-NC-SA (OpenAlex) | 2020 | tam | 8, 3 |
| 28 | [Cordova, Rate-Invariant Precoding: Chebyshev-Flat Per-Antenna Power](https://arxiv.org/abs/2612.45147) | Kullanıcıların SINR değerini değiştirmeden eleman güçlerini düzleştiren doğrusal ön kodlayıcı | arXiv 2612.45147, hakemsiz | 2026 | kısmen (I–IV.B, VI'nın sonu, VII) | 5, 8 |
| 29 | [Vidal Alegría vd., Zero-Forcing MU-MIMO Precoding under Power Amplifier Non-Linearities](https://arxiv.org/abs/2512.02573) | Eleman kazancı güce bağlıyken iki kullanıcı arasındaki girişimi sıfırlayan çözüm | arXiv 2512.02573 | 2025 | tam | 5 |
| 30 | [Liu, Schaefer, Fettweis, Beam-Space Intermodulation Suppression for LoS MIMO](https://doi.org/10.1109/icc52391.2025.11162094) | Görüş hattında bozulma hüzmelerinin yönü ve bastırılması | IEEE ICC, 6245–6250; kapalı | 2025 | özet | 5, 9 |
| 31 | [M. Zhang vd., PA-Aware Partially-Connected Hybrid Beamforming … ISAC](https://doi.org/10.1109/jmw.2026.3728101) | Her kolun çalışma bölgesini istatistiksel bir kısıtla sınırlayan ISAC tasarımı | IEEE J. Microwaves 6(5), 1285–1298; CC BY 4.0 (Crossref) | 2026 | özet | 8, 3 |
| 32 | [Hu vd., Energy Efficiency Analysis of Multi-Beam Satellite Systems With Nonlinear Power Amplifiers](https://doi.org/10.1109/tcomm.2026.3712560) | Çok hüzmeli uyduda bozulma ve tüketilen güç birlikte | IEEE TCOM 74, 11757–11770; kapalı | 2026 | özet | G3, 3 |
| 33 | [Deng vd., Statistical Modeling of Memory Nonlinearity in mmWave Multi-Beam LEO Satellite Phased Arrays](https://doi.org/10.1109/tcomm.2026.3677151) | Her elemanında yükselteç olan LEO dizisinde bellekli bozulma modeli | IEEE TCOM 74, 6627–6642; kapalı | 2026 | özet | 3, 9 |
| 34 | [Ghasemi Alavicheh vd., When Distortion Helps: Secure GNN Precoding](https://arxiv.org/abs/2606.23141) | Bozulmayı dinleyicilere yönlendiren öğrenmeli ön kodlayıcı | DOI 10.1109/twc.2026.3766642; IEEE TWC 26, 918–933 | 2026 | kısmen | 5 |
| 35 | [Song vd., Sum Rate Maximization for Distortion-Aware RSMA System](https://doi.org/10.1109/tcomm.2026.3693188) | Bozulmayı bilen, ortak akışlı ön kodlayıcı | IEEE TCOM 74, 8885–8899; kapalı | 2026 | özet | 8 |
| 36 | [Langborn vd., Distortion Shaping in Space and Frequency Using Digital Predistortion](https://doi.org/10.1109/lcomm.2026.3719126) | Bozulmayı yöne ve frekansa göre biçimlendiren ön bozma | IEEE COMML 30, 2770–2774; CC BY 4.0 (Crossref) | 2026 | özet | 4, 9 |

### 1.5 Dalga biçimi

| # | Kaynak | Nedir | Kimlik, lisans | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 37 | [Kim vd., An X-Band Dual Function Transceiver Utilizing Digital Predistortion](https://doi.org/10.1109/access.2025.3577194) | Ölçülmüş X bandı GaN radar ve haberleşme yongası | IEEE Access 13, 101415–101429; CC BY-NC-ND (Crossref) | 2025 | özet | 3, 4 |
| 38 | [Kim, Park, A Waveform Optimization for an X-Band GaN Dual-Function Front-End](https://doi.org/10.1109/tmtt.2025.3648110) | Devam çalışması; DFT ile yayılmış OFDM | IEEE TMTT 74(3), 2499–2513; kapalı | 2026 | özet | 4 |
| 39 | [Shi vd., CE-OFDM With Phase Rotation and Pulse Shaping](https://doi.org/10.1109/tcomm.2026.3731793) | Sabit zarflı OFDM'in menzil yan loblarını azaltma | IEEE TCOM 74, 14086–14102; kapalı | 2026 | özet | 4, 8 |
| 40 | [Long vd., Reduce Instantaneous Power Variance in ISAC Waveform and Precoding Design](https://doi.org/10.1109/wcnc61545.2025.10978607) | Tepe oranı yerine anlık güç değişintisini azaltan tasarım | IEEE WCNC; kapalı | 2025 | özet | 4, 8 |
| 41 | [Gunasekaran, Sakalani, Distortion-Aware Power Allocation for 6G MIMO Transmitters](https://lup.lub.lu.se/student-papers/record/9240762) | Yüksek lisans tezi (Lund). Kırpılmış OFDM'de bozulmanın yönü ve kullanıcıdaki EVM | LUP 9240762; lisans — | 2026 | tam (şekiller ve bir tablo görülmedi) | 4, 9 |
| 42 | [Shaïek vd., Analytical Analysis of SER for Beyond 5G Post-OFDM Waveforms](https://doi.org/10.1109/access.2019.2900977) | OFDM ve türevlerinde bant içi bozulma için kapalı biçim | IEEE Access 7, 29441–29452; IEEE açık erişim lisansı (Crossref) | 2019 | kısmen | 4 |
| 43 | [Duong vd., Energy-Efficient Waveform Design for ISAC Systems](https://arxiv.org/abs/2609.05390) | Tepe oranı sınırı altında en az enerjili ISAC işareti | arXiv 2609.05390 | 2026 | kısmen | 8 |
| 44 | [Bazzi, Chafii, Designing Waveforms with Adjustable PAPR for ISAC](https://arxiv.org/abs/2502.17938) | Tepe oranı ayarlanabilen ISAC işareti, ADMM çözümü | arXiv 2502.17938 | 2025 | kısmen | 8, 4 |
| 56 | [Gourar vd., Impact of PA Nonlinearities on AFDM Sensing](https://arxiv.org/abs/2609.14030) | Yükselteç sıkışmasının AFDM ve OFDM ile hedef tespitine etkisi; Bussgang ayrıştırması | arXiv 2609.14030; IEEE ISAC konferansında sunulmuş | 2026 | özet | 7, 4 |

### 1.6 DC güç ve verim

| # | Kaynak | Nedir | Kimlik | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 45 | [Zou vd., Energy-Efficient Beamforming Design for ISAC](https://arxiv.org/abs/2307.04002) | Verimi büyüten ISAC tasarımı; yükselteç verimi sabit (0,35) | DOI 10.1109/tcomm.2024.3369696; IEEE TCOM 72(6), 3766–3782 | 2024 | kısmen | G3 |
| 46 | [Nguyen vd., Energy Efficiency for Massive MIMO ISAC](https://arxiv.org/abs/2509.10290) | Çok antenli ISAC'ta verim; donanım kusurları gelecek iş | arXiv 2509.10290 (IEEE JSAC'a kabul) | 2025 | kısmen | G3 |
| 47 | [Peschiera vd., A Parametric Power Model of Upper Mid-Band (FR3) Base Stations](https://arxiv.org/abs/2510.10647) | Sayısal, analog ve yükselteç tüketimini ayıran güç modeli | arXiv 2510.10647; DOI 10.1109/icassp55912.2026.11464669 | 2025 | kısmen | G3 |
| 48 | [Öncü, Tutgun, Aktaş, On the design considerations of solid-state power amplifiers for satellite communications](https://doi.org/10.1002/sat.1483) | Besleme noktası ve sürüşü DC gücü en aza indirecek biçimde seçme | IJSCN 41(6), 589–598; dergi sürümü kapalı, OpenAlex [açık bir ön baskı](https://www.authorea.com/doi/pdf/10.22541/au.167051196.61026174) gösteriyor (açılmadı) | 2023 | özet | G3, 3 |
| 49 | [Demir, Kosasih, Learning Energy-Efficient Modular Arrays under Hardware Non-linearities](https://arxiv.org/abs/2605.22067) | Hangi alt dizinin ne güçte çalışacağını öğrenen yöntem | arXiv 2605.22067 | 2026 | kısmen | G3 |

### 1.7 Dizi, uydu, kanal

| # | Kaynak | Nedir | Kimlik | Yıl | Okuma | Boşluk |
|---|---|---|---|---|---|---|
| 50 | [Cailleux vd., Modeling RF Front End of Active Integrated Antenna Array for Direct-to-Device](https://doi.org/10.1109/taes.2025.3648691) | LEO'dan telefona haberleşmede dizi ve yükselteç modeli, kullanıcıda EVM | IEEE TAES 62, 3522–3535; kapalı | 2026 | özet | 9, 3 |
| 51 | [Asimonis vd., Electromagnetically Consistent Monostatic ISAC Beamforming](https://arxiv.org/abs/2611.08331) | Elemanlar arası etkileşimi hüzme tasarımına katma | arXiv 2611.08331, hakemsiz | 2026 | kısmen | 9 |
| 52 | [Kim, Shin, A Chirp Never Sent: Virtual FMCW Sensing via Rainbow Beamforming](https://arxiv.org/abs/2612.42124) | LEO haberleşme işaretiyle bistatik algılama; 8 x 8 verici dizi, yerde alıcı | arXiv 2612.42124, hakemsiz | 2026 | kısmen (model, parametre tablosu) | 6, 7 |
| 53 | [Dong vd., Rain Rate Estimation Bounds … LEO Satellite ISAC](https://arxiv.org/abs/2604.10830) | Ku bandında yağmur zayıflaması; ITU-R önerilerine dayanan model | arXiv 2604.10830, hakemsiz | 2026 | özet | 6 |
| 54 | [Mhlope Ziwenjere vd., Impact of Phase Noise and Power Amplifier Nonlinearity on Realistic ISAC Networks](https://doi.org/10.1109/pimrc69400.2026.11711946) | 3,5–60 GHz'te faz gürültüsü ve yükselteç etkisi, benzetim | IEEE PIMRC; kapalı | 2026 | özet | 3 |
| 55 | [Pinto vd., Parametric Channel Estimation with Hardware Impaired Hybrid Beamformers](https://arxiv.org/abs/2606.11829) | Yükselteç ve nicemleyici kusurlarıyla algılama ve tüketim | arXiv 2606.11829, hakemsiz | 2026 | kısmen | 3, G3 |

Standart belgeleri burada listelenmedi. Biri özellikle önemli: 3GPP R4-165901 ve TR 38.803 Ek A, **2,1 GHz'te ölçülmüş** bir GaN modelinin katsayılarını verir; S bandı durumumuza (2 GHz) 8 GHz'lik Thys eğrisinden daha yakındır. Bağlantı ve kopyalama kısıtı `EKARASTIRMA.md` 1.1'de. Katsayılar depoya aktarılmadı. Yağmur ve gaz için ITU-R önerileri açılmadı.

### 1.8 En önemli çalışmaların bizim için belirleyici içeriği

Aşağıdakiler kaynağın kendi metninden, bölüm numarasıyla alındı.

**Thys vd. 2026 (madde 1).**
- GaN yükselteç Qorvo TGA3042, 8 GHz, 100 MHz, 11 sürüş seviyesi. İşaret tek taşıyıcılı 64-QAM, yuvarlatma 0,35, tepe-ortalama oranı yaklaşık 7 dB (Bölüm II).
- Çıkıştaki 1 dB sıkışma noktası (P1dB) 24,5–25,0 dBm; üretici belgesindeki doyumun (36,4 dBm) yaklaşık 11 dB altında (III-A).
- Faz kayması P1dB'de +5,2 derece, ölçüm sınırında +16,1 derece. İkinci yükselteçte (TLPA) 1 derecenin içinde (III-B).
- Belleksiz 11. derece model −39,4 dB, 64 katsayılı bellekli model −40,8 dB hata veriyor (Tablo I). Katsayılar Tablo III'te; yalnızca normalleştirilmiş giriş genliği 1'e kadar geçerli (III-F).
- Sürüş arttıkça küçük işaret kazancı 1,4 dB düşüyor; yani seviyeler tek bir eğri üstünde değil (III-A).

**Michev vd. 2023 (madde 16).**
- 250 MHz OFDM, 78 GHz, tek verici, aynı yerde alıcı. Geri çekme girişteki 1 dB sıkışma noktasına göre (Şekil 2 ve çevresi).
- Geri çekme 10 dB'den 0 dB'ye inince bant içi SNR 15,84 dB'den 11,82 dB'ye düşüyor (IV-C).
- İdeal referansta gürültü tabanı duran hedefte 13 dB, hareketli hedefte yaklaşık 6 dB yükseliyor. Ölçülmüş referansta taban geri iniyor. Duran hedefte SNR kazancı en az yaklaşık 5,8 dB (V).
- Tabanı en güçlü yol belirliyor (III-C). Yazarlar komşu kanal oranı ve tayf maskesine değil bant içine baktıklarını yazıyor (IV-B).

**Khan, Hanzo 2026 (madde 18).**
- Referans, gönderilen işaret artı hata (denklem 3). Etkin gürültü N0 + |h|² x hata gücü (denklem 6). Fisher bilgisi buna göre ölçekleniyor (Teorem 2, denklem 11).
- Aynı biçimin yükselteç doğrusalsızlığına da uygulanabileceği yazıyor; incelenen yalnızca veri çözme hatası (I ve II).

**Tsinos vd. 2020 (madde 27).**
- Belleksiz Saleh tüp modeli var. Geri çekme, doyumdaki giriş gücüne göre. 30 anten, 10 kullanıcı, 8-PSK (Bölüm 4).
- Sabit zarf, doğrusal MMSE ile **aynı 10 dB geri çekmede** karşılaştırılıyor. Doğrusal tasarımda hata tabanı oluşuyor. Ölçüt kodsuz sembol hata oranı (Bölüm 4).

**Akca 2024 (madde 17).**
- Birinci çalışma: aynı yerde alıcı, 28 GHz, 122,88 MHz, 16-QAM, Saleh modeli. Model referansa konunca dört hedefte SINR kazancı 1,36 / 1,08 / 0,65 / 0,56 dB; tespit eğrisinde yaklaşık 1,1 dB (s. 44–47).
- İkinci çalışma: ayrı alıcı, tek anten. Yükselteç modeli alıcıda biliniyor, eşzamanlama kusursuz kabul ediliyor, yükselteç çıkışı birim ortalama güce getiriliyor (Bölüm 3, s. 37).

**Cordova 2026 (madde 28).**
- Kanalın sıfır uzayına eklenen terim SINR'leri değiştirmiyor (Lemma 1). En büyük eleman gücünü küçültmek dışbükey bir problem (Teorem 1).
- 64 anten, 8 kullanıcı: tepe düşüşü 2,3–3,1 dB. 4 kullanıcıda (bizim sayımız) yaklaşık 3,4 dB. Yazar sabit donanımda bir kazanç iddia etmediğini yazıyor (IV-A).

**Bachir, Duvanaud 2026 (madde 11).**
- Tek ADALM-PLUTO gönderip alıyor; 3,65 GHz, 61,44 MHz örnekleme, 5/10/20 MHz OFDM.
- Ön bozma olmadan komşu kanal oranı 31,9–33,9 dB. Ön bozmayla 5 MHz'te 48,05 dB, 20 MHz'te 44,83 ve 45,59 dB (Tablo 3; işaret bizim tanımımıza çevrildi).
- Yazarlar 48 dB'lik sınırı esas olarak Pluto alıcısının gürültüsüne bağlıyor. Yükselteçsiz ayrı bir ölçüm vermiyorlar.

### 1.9 Kısa olgular (öteki maddeler)

- **2, Nagasaka:** 120 W (50,8 dBm), verim (PAE) %31. Yalnız GaN katının eğrisi Şekil 10'da. 2,2 dB çıkış geri çekmesi GaN'da 2,50 dB, tüpte 4,43 dB giriş geri çekmesi demek.
- **3, Maaßen:** AB sınıfı GaN'da kazanç erken ve yumuşak sıkışıyor. Faz değişimi en çok 1,6 derece/dB. Tablo 3.5: QPSK ile 30 W'ta 30–35 dBc, 64APSK ile 16 W'ta 22–26 dBc.
- **4, Jantunen:** 5 GHz'te kazanç 28,2 dB, çıkış P1dB 27,2 dBm. 1 dB sıkışmada faz kayması "tipik en çok 10 derece" sınırının içinde. 1 W katı hal yükselteci için Rapp'tan s = 3 aktarılıyor (ikincil aktarım).
- **8, Cullen:** ölçülen eğriden kestirilen NPR, ölçümle 11 dB'lik giriş aralığında 0,5 dB içinde uyuşuyor.
- **10, Santamaría:** ortalama komşu kanal hatası (Tablo 1): Saleh 1,83 dB; polinom 0,70 dB; Volterra 0,63 dB; sinir ağı 0,55 dB. Yazarlar tek tonla uydurulan modelleri geniş bantlı OFDM için yetersiz buluyor.
- **12, Venkataramani:** 200 kHz 16-QAM, doyuma sürülen yükselteç; on iki adımlı ayar **ve ön bozmadan** sonra komşu kanal oranı 32 dB, EVM −35 dB. Bu, ayarlı düzeneğin kendi kalitesi değildir.
- **13, OwnDPDLab:** ZHL-42-SMA yükselteç, 900 MHz ve 3915,2 MHz, 196,608 MHz OFDM. Ön bozmasız komşu kanal oranı 41,75 ve 44,97 dB. Hizalama, sinyalin önüne konan bir diziyle ve örnek altı gecikme kestirimiyle yapılıyor.
- **19, Kang:** ek geri besleme yolu gerekmiyor; önce bilinen simgelerle ilk hedefler bulunuyor, sonra yankı bu hedeflere göre çözülüp bozulmuş simgeler kestiriliyor.
- **21, Searle 2023:** modellenmeyen doğrusalsızlık belirsizlik yüzeyini doğrudan az etkiliyor. Sıfır Doppler bastırma yapılınca tepe-taban oranı bozuluyor. Gerçek veride iyileşme küçük.
- **22, Bączyk:** doğrudan yolu 40 dB bastırmak için bit hata oranı yaklaşık 10⁻⁴, 60 dB için 10⁻⁶ olmalı. İlinti ise 10⁻² bit hatasında bile az değişiyor.
- **24, Giroto:** 3,93 GHz, yaklaşık 600 m. Frekans hatası 1 Hz'in altında; faz yaklaşık 0,6 saniyede bir tam tur kayıyor.
- **26, He:** QPSK benzetimi Gauss formülüyle ±0,001 içinde uyuşuyor. Artık doğrudan yol, karar eşiğinin yönünü bile değiştirebiliyor.
- **34, Ghasemi Alavicheh:** −1 dB geri çekmede gizli hız, basit doğrusal tasarımlara göre %35–40 daha yüksek; üstünlük doğrusal bölgede azalıyor.
- **41, Lund tezi:** tek kullanıcıda bozulma hüzmeyi izliyor (kol EVM'si %2,55, kullanıcı %2,54). Sekiz kullanıcıda dağılıyor (%2,34'e karşı %1,17–1,26).
- **52, Kim, Shin:** 20 GHz, 340 km, 100 MHz; alıcı 1024 eleman, 150 K; hedef 100 m²; toplama süresi en çok 0,32 s. Ağ geçidi, gönderilen işareti alıcıya veriyor.

## 2. DEGERLENDIRME

### 2.1 Üç sonuç

1. **En değerli bulgu yükselteç eğrisi.** Rapp s = 2 varsayımımızın kaynağı yok. Artık açık lisanslı (CC BY 4.0), 8 GHz'te ölçülmüş bir GaN eğrisi ve kayıtları var; 2,1 GHz için de 3GPP'nin ölçüme dayalı GaN katsayıları kullanılabilir (kopyalama kısıtıyla).
2. **Referans iddiamız daraltılmalı.** "Tespit, alıcının referansına bağlıdır" düşüncesi genel olarak Michev, Khan ve Hanzo, Akca, Searle ve Kang'da farklı biçimlerde yer alıyor.
3. **Tez iskeletindeki açık okuma sorularından üçünün metni açık** (Michev, Akca, Tsinos). Aşağıdaki yanıtlar öğrencinin okumasıyla doğrulanmalı.

### 2.2 İddialarımızla karşılaştırma (geçici)

| Çalışma | Bizde de olan | Onda olmayan (okunan kısımda) | Sonuç |
|---|---|---|---|
| Michev 2023 | Sıkışmış yükselteç; ideal ve kaydedilmiş referans (bizde R1 ve R3) farkı; ölçülmüş. Referans yankıyla birlikte kaydedilmiyor: önceden, 8 sembol için ayrı bir düzenekte ölçülüp 100 yinelemeyle ortalanıyor; öğrenci bunu bizim R3 ile karşılaştırmalı | Eşit sızıntı, sabit zarf, dizi, ayrı yerde alıcı, tespit olasılığı | Kazanç **farklı sürüşte** (0 dB ile 10 dB geri çekme) veriliyor, eşit sızıntıda değil. İskeletteki 3 numaralı sorunun yanıtı budur |
| Khan, Hanzo 2026 | Referans hatası etkin gürültü olarak yazılıyor | Yükselteç hesabı, işaret ailesi karşılaştırması, tespit olasılığı, güçlü doğrudan yol | Genel düşünce burada var; ilgili çalışmalarda anılmalı |
| Akca 2024 | Yükselteç modeli referansta (bizde R2), tespit eğrisi | Eşit sızıntı, sabit zarf, dizi, ölçüm, güçlü doğrudan yol | İskeletteki 2 numaralı sorunun yanıtı: okunan bölümlerde ikisi de yok |
| Kang 2024 | Bozulmayı alıcıda kestirme | Özetten anlaşılmıyor | R1 ile R3 arasında ek bir yol; tam metin gerekli |
| Searle 2023, 2024 | Doğrudan yolun açıklanamayan parçasının taban oluşturması | Özette işaret ailesi ve eşit sızıntı geçmiyor | Modelimizdeki taban terimiyle aynı yönde |
| Tsinos 2020 | Uydu, sabit zarf, yükselteç modeli | Sızıntı, maske, algılama; doğrusal rakibin geri çekmesi ayrıca aranmıyor | İskeletteki 15 numaralı sorunun yanıtı: model var; rakip aynı geri çekmede |
| Cordova 2026 | Eleman güçlerini düzleştirme | Bozulma, yayın sınırı, algılama | G1 için bağımsız bir rakip olabilir; ama bkz. 2.4 |
| Lund tezi 2026 | Yükselteç bozulmasının yönü ve kullanıcıdaki etkisi | Uydu, algılama, sabit zarf | Makale için gönderim metni yazılmadan önce tam okunması gereken iki kaynaktan biri (DEC-56); öteki Tsinos 2020 |
| Gourar 2026 | Yükselteç sıkışması altında iki işaret ailesinin tespitte karşılaştırılması | Özette eşit sızıntı, sabit zarf, dizi ve uydu geçmiyor | Karşılaştırma düşüncesine yakın; aynı ekibin önceki çalışması iskelette 9 numara. Tam metin okunmalı |
| Vidal Alegría 2025 | Eleman sıkışmasının ön kodlayıcıda giderilmesi | Yayın sınırı, algılama; çözüm iki kullanıcı için | Bizim kazanç giderme adımımıza yakın |
| Liu 2025 | Bozulma hüzmelerini bastırma | Özette algılama, yayın sınırı ve uydu geçmiyor | D3'ün kazanç nedenine yakın; tam metin gerekli |
| Hu 2026 | Uydu, çok hüzme, bozulma, tüketilen güç | Özette algılama geçmiyor | G3 yazılacaksa okunmalı |

Taranan sorgularda şu ikisi görülmedi: yükselteç bozulmasını eleman düzeyinde tasarıma katan bir uydu ISAC vericisi; işaret ailelerini eşit ölçülmüş sızıntıda yankı tespitiyle karşılaştıran bir çalışma. Bu, böyle çalışmaların olmadığını göstermez.

### 2.3 Rapp s = 2 varsayımı: küçük bir deneme hesabı

Bu hesap bu belge için yapıldı; depoya kaydedilmedi ve sonuç sayılmaz.

Rapp eğrisinde 1 dB sıkışma noktası doyumun s = 2 için 2,2 dB, s = 1 için 6,9 dB altındadır. Thys'ın GaN yükseltecindeki 11 dB'lik fark s ≈ 0,7'ye karşılık gelir. Ama aynı makaledeki en yüksek sürüş noktası (34,5 dBm'de 5,2 dB sıkışma) s ≈ 0,9 verir. Yani tek bir s değeri bu eğriyi tutmuyor; s = 0,73 kötümser bir uçtur ve doyum değeri üretici belgesinden alınmıştır. Yine de eğri s = 2'den çok daha yumuşaktır ve kuru provadaki taramanın (s = 1 … 5) yumuşak ucuna yakın ya da onun biraz dışındadır. Ölçülmüş polinom, uydurulmuş bir s'ye yeğlenmelidir.

İzinli güç oranı (sabit zarfın Gauss'a göre fazladan verebildiği ortalama çıkış gücü), 8192 sembol, S bandı kanal doluluğu ile:

| Yükselteç | 24 dB sınırında | 30 dB sınırında |
|---|---|---|
| Rapp s = 3 | 1,86 dB | 2,83 dB |
| Rapp s = 2 (ana varsayım) | 1,83 dB | 2,70 dB |
| Rapp s = 1 | 1,94 dB | 2,64 dB |
| Rapp s = 0,73 | 2,14 dB | 2,77 dB |
| Rapp s = 0,73, faz kayması 20 dereceye kadar | 2,26 dB | 2,80 dB |
| Thys'ın GaN polinomu | 2,22 dB (güvenilmez) | 3,21 dB |

24 dB satırında polinom, geçerli olduğu genliğin üstüne çıkıyor: örneklerin Gauss'ta yaklaşık %11'i, sabit zarfta %39'u genlik 1'i aşıyor. Bu değer kırpma varsayımına dayanır. 30 dB'de aşma yok denecek kadar az.

Ne söylüyor: E1'in beklediği oran (yaklaşık 1,85 dB) eğri yumuşayınca kaybolmuyor, biraz büyüyor. Ne söylemiyor: **G1 için bir şey söylemez.** G1, D3 ile D2'nin dizideki farkıdır ve eğriye duyarlılığı ayrıca hesaplanmalıdır. Mutlak çıkış gücü ise belirgin düşüyor: 24 dB'de Gauss için doyumun 3,1 dB altından 5,6 dB altına.

### 2.4 Nitelik, lisans ve örtüşme

- **Thys verisi (1).** En iyi durumda olan kaynak: açık lisans, güncel, Python ile okunabilir olduğu yazıyor. CC BY 4.0 kopyalamaya izin verir; kaynak gösterilir ve değişiklik belirtilir. Depomuzun kendi lisans dosyası yok; alınan dosyanın lisansı ayrı bir notla yazılmalı. Zayıf yanı: tek örnekler, yer donanımı, 8 GHz (bizde 2 ve 11 GHz).
- **OwnDPDLab (13).** Apache-2.0 kopyalamaya izin verir, ama lisans ve bildirimler korunmalıdır. Kopyalamak yerine yanında çalıştırmak daha temizdir. Depo genç (31 Aralık 2026'da 16 kayıt); sürdürüleceği belli değil. Ölçüm kayıtları depoda olmadığı için şimdilik yalnızca kodu incelenebilir.
- **Yalnızca okunacaklar.** CC BY-NC-ND (16, 37) ve CC BY-ND (3) kaynaklarının değiştirilmiş şekli dağıtılamaz. Lisansı yazmayanlarda (2, 4, 5, 6, 17, 22, 25, 41) şekil kopyalanmamalı; sayı, kaynak gösterilerek yazılabilir. Grafikten okunan sayı "şekilden okundu" diye belirtilmeli.
- **E3 eşiği.** Cullen'de statik eğriden kestirilen oran ölçümle 0,5 dB içinde uyuşuyor. Santamaría'da belleksiz Saleh modelinin hatası 1,83 dB; en iyi değer (0,55 dB) bellekli bir sinir ağınındır. Bunlar **sızıntı oranının** hatalarıdır; bizim 0,2 dB'lik eşiğimiz ise **izinli çıkış gücünün** hatasıdır. Kuru provada (s = 2, 24'ten 30 dB'ye) 1 dB'lik oran farkı güçte Gauss için yaklaşık 0,39, sabit zarf için 0,25 dB eder. Buna göre 0,5 dB'lik oran hatası güçte 0,2 ve 0,12 dB'dir: eşiğin çok üstünde değil, dolayında. E3'ün kalması yine de olağan bir sonuç olabilir. Eşik değişmez; bu bilgi yalnızca yorumda kullanılır.
- **Radyo yeterliliği.** Deney planı radyonun kendi sızıntı oranının sınırdan en az 10 dB iyi olmasını istiyor: 24 dB için 34, 30 dB için 40 dB. Bachir'in 45–48 dB'si bunun Pluto ile erişilebilir göründüğünü düşündürür. Kanıt değildir: frekans, sinyal ve oran tanımı farklı. Kendi radyomuz Adım 1'de ölçülür.
- **Cordova'nın değeri sınırlı.** Eleman gücünü düzleştirir. G1 raporunda D2'nin eleman sürüşleri zaten eşit (yayılım 0,0 dB) ve eleman güçlerini değiştiren rakipler D2'yi en çok 0,09 dB iyileştirdi. Bu yüzden büyük bir fark beklenmez. Yararı, rakiplerimizdeki "dizi merkezine göre simetrik" kısıtını kaldırmasıdır.
- **He, Zhang (26).** Tespit formüllerimizin denetimi için açık bir dayanak. Çok dar bant ve tek antenli röle; yükselteç yok.

### 2.5 Sıralama

Ölçütler 0–3 arası: **Yarar** (bir iddiayı ya da deneyi ne kadar etkiler), **Kanıt** (ne kadar okundu, ölçüm var mı), **Kolaylık** (erişim, lisans, emek), **Kapsam** (DEC-51'in daraltılmış kapsamına uyum). Puanlar yargıdır, ölçüm değildir.

| Sıra | Madde | Yarar | Kanıt | Kolaylık | Kapsam | Toplam |
|---|---|---|---|---|---|---|
| 1 | Michev 2023 (16) | 3 | 3 | 3 | 3 | 12 |
| 2 | Thys 2026, eğri ve veri (1) | 3 | 3 | 2 | 3 | 11 |
| 3 | Akca 2024 tezi (17) | 3 | 2 | 3 | 3 | 11 |
| 4 | Tsinos 2020 (27) | 2 | 3 | 3 | 3 | 11 |
| 5 | Khan, Hanzo 2026 (18) | 3 | 2 | 3 | 2 | 10 |
| 6 | Bachir 2026 (11) | 2 | 3 | 3 | 2 | 10 |
| 7 | Nagasaka, Maaßen: Ku GaN (2, 3) | 2 | 3 | 2 | 2 | 9 |
| 8 | Santamaría, Cullen: E3 yorumu (10, 8) | 2 | 2 | 3 | 2 | 9 |
| 9 | Kumar: Gauss tayfı (9) | 2 | 2 | 2 | 2 | 8 |
| 10 | Searle 2023 ve 2024 (21, 20) | 3 | 1 | 1 | 3 | 8 |
| 11 | Venkataramani 2024 (12) | 2 | 1 | 1 | 3 | 7 |
| 12 | Kang 2024 (19), Aubry 2022 (14) | 2 | 1 | 1 | 2 | 6 |
| 13 | Bączyk; saat kayması yayınları (22, 23) | 1 | 2 | 2 | 1 | 6 |
| 14 | OwnDPDLab kodu (13) | 1 | 1 | 2 | 1 | 5 |
| 15 | Liu 2025, He 2026, Cordova 2026 (30, 26, 28) | 1 | 2 | 1 | 1 | 5 |

Lund tezi (41) puanlanmadı: makale yazılacaksa okunması zaten karara bağlıdır (DEC-56).

### 2.6 Şimdilik alınmayanlar ve nedeni

- **Ön bozma ve bozulma biçimlendirme (36, ayrıca 11 ve 13'ün ön bozma bölümleri).** Yeni bir çalışma kolu açar; `OZGUNLUK.md` ön bozmayı zaten önermiyor.
- **Öğrenmeli, ortak akışlı ya da yeni çözücülü tasarımlar (34, 35, 43, 44, 49).** Yeni tasarım geliştirmek kapsam dışında. 34 yalnızca bir cümleyle anılabilir.
- **Yeni işaret aileleri (38, 39, 40).** Aile sayısını artırmak bütün deneyleri çoğaltır.
- **Dizi etkileşimi ve bellekli dizi modeli (51, 33).** Eleman tasarımı bilinmeden sonuç vermez. Model sınırı olarak yazılır.
- **Yağmur modeli (53).** Madde bir ön baskı ve özet düzeyinde okundu; ITU-R belgeleri açılmadı. İşaret aileleri aynı yolu gördüğü için karşılaştırmayı az etkilemesi beklenir (çıkarım).
- **Tüketim modelleri (45–48, 32).** G3 zaten sağlanmıyor; ana iddiaya katkısı az. Tezde eşit DC güç bölümü büyürse yeniden bakılır.
- **7, 37, 42, 46, 50, 54, 55.** Bant, yapı ya da soru uzak; yerleri doldurulmuş ya da okuma düzeyi düşük.
- **6 (Lei).** Bağıntısı yalnızca üçüncü derece terim baskınken geçerli ve metinde bir sayı tutarsız (8,9 ve 9,8 dB). Eğrisi yedek olarak durabilir.
- **25 (Jonsson).** Bit başına kayıp değeri metin içinde tutarsız; sayı alınmamalı. Bastırma yönteminin türetimi yardımcı olabilir.
- **52 (Kim, Shin).** Parametre karşılaştırması için bir satır olabilir; hakemsizdir.

### 2.7 Riskler

- 2026 sonunda çıkan ön baskılar değişebilir. Atıf vermeden önce son sürüme bakılmalı.
- "Özet" düzeyindeki maddelerin bir şeyi içermediği söylenemez; yalnızca özette görülmediği söylenebilir.
- Okuma listesi büyürse daraltılmış kapsam bozulur. Her ekleme için bir kaynak çıkarılmalı ya da kaynak "ilgili çalışmalar"da tek cümle kalmalı.

## 3. ENTEGRASYON

Kurallar: Süreler tahmindir ve öğrencinin çalışma saatidir. Kayıtlı sonuçlar, `src/satisac` klasörünün `post/` dışındaki dosyalarının özetine (hash) bağlıdır. Bu yüzden aşağıdaki hiçbir adım o dosyalara dokunmaz; yeni kod `src/satisac/post/`, `scripts/` ya da `tests/` altına girer. Yankı deneyinin (E6) öngörü dosyası ise `post/` dahil bütün paketin özetini taşır: E-4, E-9 ve E-10'un `post/` dosyaları E6 öngörüsü yazılmadan önce ya da E6 değerlendirmesinden sonra eklenmelidir. Deney eşikleri değişmez. Kapsam DEC-51'dir.

### 3.1 Okuma kayıtları ve ilgili çalışmalar

**E-1. Üç açık metin (16, 17, 27).**
- *Ne, nereye:* `docs/c3/literature/records/` altına `michev2023.md` ve `akca2024tez.md`; var olan `tsinos2020.md` özet düzeyinden tam metin düzeyine çıkarılır. `docs/c3/TEZ_ISKELETI.md` Bölüm 6'da 2, 3 ve 15 numaralı satırların düzeyi ve yanıtı; `docs/c3/OZGUNLUK.md` Bölüm 5; `docs/c3/QUESTIONS.md` A5.
- *Denetim:* öğrenci 2.2'deki üç yanıtı metinde kendisi bulur ve sayfa numarasını yazar.
- *Emek:* okuma 8–10 saat, kayıt 2 saat.
- *Karar:* gerekmez; üçü de listede. Yükselteç siparişinden önce okunması istenen beş çalışmanın ikisi böylece kapanır. Kalan üçü (Akca vd. bildirisi, Michev'in TMTT makalesi, Searle 2024) kapalıdır.

**E-2. Referans iddiasının sınırı (18, 19, 21, 56).**
- *Ne, nereye:* `docs/c3/DETECTION_MODEL.md` Bölüm 12'ye üç satır; künyeler `docs/c3/literature/L6.bib` dosyasına; `docs/c3/OZGUNLUK.md` Bölüm 3 ve "söylenmemesi gerekenler" kısmına bir madde.
- *Önerilen cümle:* "Referanstaki hatanın algılamayı bozduğu bilinmektedir. Burada incelenen, yükselteç bozulmasının referansta bulunup bulunmamasının, eşit yayın sınırında işaret ailelerinin sırasını değiştirip değiştirmediğidir." Geçicidir.
- *Denetim:* makaledeki ve tezdeki referans cümleleri bu metinle tek tek karşılaştırılır.
- *Emek:* 3–4 saat (Khan ve Hanzo'nun ilk dört bölümü dahil).
- *Karar:* öğrenci ve danışman, bu çalışmalardan hangisinin tezin 28 kaynağına gireceğine karar verir. Öneri: Khan ve Hanzo girsin; ötekiler yalnızca ilgili çalışmalarda kalsın.

**E-3. Kütüphaneden istenecek metinler.**
- *Ne:* zorunlu: Akca vd. ICCSPA 2024 ([10.1109/iccspa61559.2024.10794378](https://doi.org/10.1109/iccspa61559.2024.10794378)), Michev vd. TMTT 2024 ([10.1109/tmtt.2023.3285438](https://doi.org/10.1109/tmtt.2023.3285438)), Searle vd. 2024 (20). Ek: Venkataramani (12), Kang (19), Aubry (14). İstenirse: Cullen (8), Liu (30).
- *Nereye:* istek listesi `docs/c3/OZGUNLUK.md` Bölüm 5'e.
- *Önce denenebilir:* Searle 2024 için OpenAlex [açık bir kopya adresi](https://hdl.handle.net/11541.2/43171) gösteriyor; adres açılıp denetlenmedi.
- *Emek:* 1 saat. *Karar:* öğrenci ister.

### 3.2 Yükselteç eğrisine duyarlılık (1, 2, 3, 4)

**E-4. İzinli güç oranı için eğri denemesi.**
- *Ne, nereye:* yeni `src/satisac/post/pa_curves.py`: Thys Tablo III'ün polinomu, 3GPP'nin 2,1 GHz GaN eğrisi (katsayıların açık depoya konması danışmana sorulduktan sonra), s = 0,73 ve s = 1 Rapp, istenirse Nagasaka Şekil 10'dan okunan Ku eğrisi. Yeni `scripts/c3_pa_curve_check.py`: 2.3'teki tablo, 16, 24 ve 30 dB sınırları için. Çıktı ayrı bir klasöre: `results/c3/pa_curves/`.
- *Nasıl:* `bench` modülündeki eğri arayüzü ölçülmüş eğri kabul ediyor; `scripts/c3_bench_dryrun.py` de ek biçimleri böyle tanımlıyor. `src/satisac/pa.py` değişmez.
- *Denetim:* s = 2 satırı kuru provadaki değeri (yaklaşık 1,85 dB) vermeli. Polinom genlik 1'in üstünde kullanılmamalı; aşan örneklerin payı her satırda yazılmalı. Thys'ın P1dB'deki 5,2 derecesi polinomdan yeniden çıkmalı (deneme hesabında 5,3 derece çıktı).
- *Emek:* 5–7 saat; Nagasaka eğrisini şekilden okumak 2 saat daha.
- *Karar:* gerekmez. Kayıtlı sonuçlara dokunmaz; E1'in beklenen değeri ve eşiği değişmez.
- *Metinde yeri:* `docs/c3/PARAMETERS.md` P1 satırına not; yalnızca-benzetim tezinde Bölüm 7 ("Yükselteç eğrisine duyarlılık").

**E-5. G1'in yumuşak eğride yeniden denenmesi.**
- *Ne:* D2, D3 ve en iyi rakip, Ku ana durumunda, bir hedefte, s = 1 ile (ya da ölçülmüş eğriyle) yeniden tasarlanır.
- *Neden:* G1 yalnızca varsayılan eğriyle gösterildi. Bir hakemin ilk soracağı sorulardan biri budur.
- *Nereye:* yeni bir koşu betiği (`scripts/c3_g1_curve.py`) ve `results/c3/pa_curves/`. Var olan kapı sonuçlarının üstüne yazılmaz.
- *Denetim:* önce s = 2 ile bir yerleşimde kayıtlı G1 değeri yeniden elde edilir. Kabul ölçütü koşudan önce yazılır.
- *Emek:* 8–12 saat ve hesap süresi. Polinomla tasarım için D3'ün gerek duyduğu türevlerin uygunluğu ayrıca incelenmeli; bu yüzden ilk adım s = 1'dir.
- *Karar:* **gerekir** (öğrenci ve danışman). Yeni benzetim koşusudur ve sonuç G1'i zayıflatabilir; çıkan sonuç her durumda yazılmalıdır.

### 3.3 Hesabın bağımsız denetimi

**E-6. Gauss ailesinin sızıntı oranı (9).**
- *Ne, nereye:* yeni `tests/test_c3_gauss_spectrum.py`. Çıkış tayfı, giriş tayfının 1, 3, 5, … katlı evrişimlerinin toplamı olarak hesaplanır ve `waveform` modülünün benzetimle bulduğu oranla karşılaştırılır.
- *Dikkat:* formül durağan Gauss işaret içindir. Bizim darbe biçimlendirilmiş işaretimizin gücü sembol içinde değişir (çevrimsel durağan). Bu yüzden önce durağan Gauss gürültüsüyle denenir; bizim işaretle kalan fark ayrıca raporlanır. Yazarın gerçel taşıyıcı bant formülü karmaşık zarfa çevrilmelidir.
- *Denetim:* üçüncü derece eğride durağan girişte fark 0,1 dB'nin altında olmalı (öneri; test yazılmadan önce sabitlenir).
- *Emek:* 4–6 saat. *Karar:* gerekmez.

**E-7. Gerçek kayıtla çözümleme denemesi (1).**
- *Ne, nereye:* Thys verisinden bir GaN kaydı indirilir; veri depoya konmaz, kaynak ve sağlama toplamı yazılır. Yeni `scripts/c3_external_capture_check.py`: statik eğri çıkarma, eğriden sızıntı öngörme, kayıtla karşılaştırma. Bu, E3'ün işlem yolunun aynısıdır.
- *Denetim:* belleksiz model hatası makaledeki −39,4 dB'ye yakın çıkmalı; koşullar aynı olmalı: −20 dBm sürüş seviyesi, 11. derece, uydurmada kullanılmayan kayıt. OwnDPDLab ile ikinci bir karşılaştırma ancak yazarlardan ölçüm kayıtları alınırsa yapılabilir.
- *Emek:* 6–8 saat.
- *Sınır:* bu kayıtlarda bizim çerçeve ve pilot yapımız yok. Yalnızca eğri ve sızıntı hesabı sınanır, kayıt eşzamanlaması sınanmaz. Sonuç E3 yerine geçmez.
- *Karar:* veriyi indirmek öğrencinin işidir; CC BY 4.0 gereği kaynak gösterilir.

### 3.4 Ölçümden önce deney planına notlar (8, 10, 11, 12)

**E-8. Üç kısa not.**
- *Nereye:* `docs/c3/EXPERIMENT_PLAN.md`.
  - Bölüm 4.5 ya da Adım 1: Pluto ile yayımlanmış 45–48 dB'lik oran, koşullarıyla. 34 ve 40 dB koşulu aynen kalır.
  - E3, "Beklenen": Cullen'in 0,5 dB'lik uyumu, 2.4'teki dönüşümle birlikte (oranda 0,5 dB, izinli güçte yaklaşık 0,1–0,2 dB). 0,2 dB eşiği aynen kalır.
  - Adım 2: Michev'in önlemleri (yinelemeli kayıtların ortalaması, alıcıyı doğrusal tutan zayıflatma) bizim adımlarla karşılaştırılır.
- *Sonra:* Venkataramani'nin tam metni gelince on iki ayar adımı Adım 1–3 ile yan yana konur; eksik adım varsa eklenir.
- *Denetim:* değişiklikten önceki ve sonraki eşik değerleri karşılaştırılır; hiçbiri değişmemeli.
- *Emek:* 2–3 saat; ayar listesiyle 2 saat daha. *Karar:* yalnızca adım eklenirse öğrenci onaylar.

### 3.5 Koşula bağlı işler

**E-9. Ayrı saatli iki radyo (22, 23, 24).** Yalnızca vericisi ve alıcısı aynı radyoda olan düzen kullanılamazsa ve iki B210'a ortak 10 MHz referans da verilemezse gerekir. Bączyk'ın iki adımı (taşıyıcı kayması için faz, saat farkı için yeniden örnekleme) `scripts/` ya da `src/satisac/post/` altına yazılır; `tests/` altında bilinen kaymalı yapay kayıtla sınanır. `src/satisac/bench.py` değişmez. Emek 12–18 saat. Karar: danışmanla radyo düzeni.

**E-10. Yankıdan düzeltilen referans (19).** Kang'ın yöntemi R1 ile R3 arasına ek bir referans türü olabilir. Bizde güçlü ilk hedefin yerini doğrudan yol tutabilir (çıkarım). Yeri `src/satisac/post/`. Emek 10–15 saat. Önce tam metin okunmalı. Kapsamı büyüttüğü için karar gerekir; öneri, tezde gelecek iş olarak yazmak.

**E-11. Küçük ek denetimler.** Tespit olasılığı için He ve Zhang'ın ki-kare formülü (`tests/`, 3 saat). Bozulma yönleri için Liu 2025 (tam metin gelirse, 4 saat). G1 rakibi olarak Cordova: D2'nin sıfır uzayında, algılama yönü ek satır yapılarak (6–8 saat, sonuçları değiştirmeyen ayrı betik). Karar: yalnızca hakem ya da danışman sorarsa.

**E-12. OFDM denetimi (41, 42).** Tezin sınırlarında "OFDM hesaplanmadı" yazıyor. Lund tezi ve Shaïek, bant içi bozulma için başlangıç olur. Lund tezinin okunması ise bu işe bağlı değildir (bkz. E-13). Tam bir OFDM kolu kapsam dışıdır. Emek 15 saatten çok olabilir. Karar gerekir.

**E-13. Lund tezini tam okumak (41).** Makale için gönderim metni yazılmadan önce **zorunlu** (DEC-56); Tsinos 2020 ile birlikte. Tezin PDF'i kayıt sayfasından indirilir. Bakılacak soru: makaledeki ana cümle bu tezde var mı? Kayıt `docs/c3/literature/records/` altına yazılır. Emek 4–6 saat. Karar: gerekmez.

### 3.6 Sıralı liste

**Şimdi**
1. E-1: Michev, Akca tezi ve Tsinos'u okumak (10–12 saat).
2. E-3: üç zorunlu kapalı metni istemek (1 saat).
3. E-2: referans iddiasını daraltmak (3–4 saat).
4. E-4: eğri denemesini kayda geçirmek (5–7 saat).

**İlk ölçümden önce**

5. E-8: deney planına notlar (2–3 saat).
6. E-7: çözümlemeyi gerçek bir GaN kaydıyla denemek (6–8 saat).
7. E-6: Gauss tayfı testi (4–6 saat).
8. E-5: G1'i yumuşak eğride denemek; karar verilirse (8–12 saat). Yalnızca-benzetim yayını seçilirse bu iş öne alınır.

**Sonra**

9. E-13: Lund tezi; makale yazılacaksa ilk satırdan önce (4–6 saat).
10. E-9: yalnızca iki ayrı radyo kullanılır ve ortak referans verilemezse.
11. E-11: soru gelirse.
12. E-10 ve E-12: karar verilirse; yoksa gelecek iş olarak yazılır.

**Önerilmiyor**

Ön bozma kolu, öğrenmeli ya da ortak akışlı tasarımlar, yeni işaret aileleri, elemanlar arası etkileşim modeli, yağmur modeli, eleman kapatma, bellekli dizi modeli. Nedenleri 2.6'dadır.

**Toplam (tahmin):** "Şimdi" 19–24 saat (E-13 dışında), "ilk ölçümden önce" karar gerektirmeyen işler 12–17 saat. Haftada 10 saatle toplam üç-dört hafta.

### 3.7 Beklenen kararlar

| Karar | Kim | Öneri |
|---|---|---|
| Khan ve Hanzo 28 kaynağa girsin mi, hangisi çıksın? | Öğrenci, danışman | Girsin; çıkacak kaynak danışmanla seçilsin |
| G1 yumuşak bir eğriyle yeniden koşulsun mu? | Öğrenci, danışman | Evet; tek durum, tek hedef, ölçütü önceden yazılarak |
| Ek kapalı metinler istensin mi (Venkataramani, Kang, Aubry)? | Öğrenci | Evet, zorunlu üçten sonra |
| OFDM denetimi ve yankıdan düzeltilen referans kapsama girsin mi? | Danışman | Hayır; gelecek iş |

### 3.8 Açılamayan ve denetlenmeyenler

- Kapalı oldukları için tam metni okunmayanlar tablolarda "özet" olarak duruyor.
- Thys verisinin dosyaları indirilmedi. OwnDPDLab'in ölçüm kayıtları depoda bulunamadı.
- M. Zhang vd. 2026 (31) açık lisanslı, ama tam metin sayfası açılmadı. Listede zaten var (iskelette 13 numara); öğrenci doğrudan okuyabilir.
- Akca tezinin ikinci çalışmasında, yükselteç modelini kullanan kestirici **bit hata oranında** yaklaşık 8 dB SNR'den (1. ve 2. yükselteç) ve 5 dB'den (3. yükselteç) sonra üstün, altında daha kötü (s. 49). Bu geçiş algılama ölçütü için geçerli değildir: kanalın ortalama karesel hatasında metin bir geçiş vermez; şekil betimlemesine göre yöntem 1. yükselteçte 0 ve 5 dB'de, 3. yükselteçte 0 dB'de daha kötüdür (s. 50; şekil görülmedi). Kayıt: `docs/c3/literature/records/akca2024tez.md`. İncelenen metinde "DRAFT" işareti var; onaylı sürümle karşılaştırılmalı.
- Şu alt başlıklar için uygun bir kaynak görülmedi: S ya da Ku bandı GaN için ölçümden çıkarılmış hazır Rapp değeri (3GPP'nin 2,1 GHz GaN modeli Rapp değil, polinomdur); B210'un kendi sızıntı tabanını veren hakemli ölçüm.
