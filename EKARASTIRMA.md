# EKARASTIRMA

31 Aralık 2026. Kapsam: C3 projesine (yükselteçleri doyan bir LEO dizisinde ortak haberleşme ve algılama) eklenebilecek açık kaynak yazılım, açık veri ve donanım belgeleri. Makaleler ayrı belgede: `AKADEMIKEKARASTIRMA.md`. Okuma düzeyleri: **denendi** = kuruldu ya da verisi indirildi, bizim kodla bir sayı karşılaştırıldı (Bölüm 1.8); **kaynak** = kaynak dosya okundu; **belge** = README, kılavuz ya da makale metni okundu; **üstveri** = yalnızca PyPI ya da OpenAlex kaydı; **arama özeti** = sayfa açılmadı. Denenmeyen her öğe "denenmedi" sayılır. **Buradaki her şey öneridir:** depoda hiçbir kod, sonuç ya da eşik değişmedi; aday bu kaynakları henüz okumadı. Adı geçen depo dosyalarının bir bölümü şimdilik yalnızca çalışma dalındadır.

## 1. BULUNANLAR

"Boşluk" sütunundaki numaralar:

| No | Projedeki boşluk |
|---|---|
| B1 | Radyo kaydı, kalibrasyon, kayıt biçimi |
| B2 | İki ayrı radyo arasında taşıyıcı ve örnekleme saati kayması |
| B3 | Yükselteç modeli: Rapp yumuşaklığı s = 2'nin kaynağı yok; faz bozulması (AM/PM) ve bellek yok |
| B4 | Çok taşıyıcılı (OFDM) sinyal, 3GPP benzeri dalga biçimi, tepe azaltma, ön bozma (DPD) |
| B5 | Kendi kodumuzun bağımsız karşılaştırması |
| B6 | Uydu geometrisi, kanal, atmosfer |
| B7 | İki konumlu tespit, doğrudan yolun bastırılması |
| B8 | Sabit zarflı tasarım D4 için dış çözücü |
| B9 | Dizide karşılıklı kuplaj ve eleman farkları |
| B10 | Yeniden üretilebilirlik, kaynakça, tez yazımı |

B1'in bir kısmı kapandı: B210 kayıt betiği `scripts/c3_bench_capture.py` yazıldı (DEC-57), ama radyoda henüz çalıştırılmadı. Pluto desteği yok.

### 1.1 Yükselteç eğrileri ve verileri

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [3GPP R4-165901](https://www.3gpp.org/ftp/TSG_RAN/WG4_Radio/TSGR4_80/Docs/R4-165901.zip), aynı değerler [TR 38.803 V14.5.0](https://www.3gpp.org/ftp/Specs/archive/38_series/38.803/38803-e50.zip) Ek A | Dört yükselteç için belleksiz ve bellekli polinom katsayıları. 2,1 GHz GaAs ve 2,1 GHz GaN ölçümden; 28 GHz CMOS ve GaN devre benzetiminden | Açık lisans yok; TR metninde çoğaltma yasağı var (belgenin içi) | 2016 | denendi | B3, B5 |
| [FR3 yükselteç verisi, KU Leuven](https://doi.org/10.48804/306IIM); makale [arXiv 2610.19889](https://arxiv.org/abs/2610.19889) | 7–15 GHz'te ölçülmüş giriş ve çıkış IQ örnekleri; makalenin Tablo III'ü belleksiz katsayıları verir. GaN yükselteç 8 GHz'te 100 MHz tek taşıyıcılı sinyalle ölçülmüş | Veri CC BY 4.0 (OpenAlex kaydı ve veri sayfasının arama özeti; sayfa açılmadı) | Veri Mart 2026, makale Ekim 2026 | makale: belge, katsayılar denendi; veri dosyası: denenmedi | B3, B5 |
| [Poznan ölçümleri](https://doi.org/10.5281/zenodo.10519547); makale [arXiv 2503.03648](https://arxiv.org/abs/2503.03648) | Mini-Circuits ZFL-2000+, ZX60-2534 ve ZX60-5916 yükselteçlerinin OFDM sinyaliyle ölçümü; farklı frekans ve besleme gerilimleri; her noktada Rapp uydurması | OpenAlex kaydına göre kamu malı; Zenodo sayfası açılmadı | Veri 2024, makale 2025 | makale: belge; veri: üstveri | B3 |
| [OpenDPD](https://github.com/lab-emi/OpenDPD) | Yükselteç modelleme ve ön bozma için PyTorch çatısı; zaman hizalı, ölçülmüş giriş ve çıkış dosyaları depoda | Kod Apache-2.0 (LICENSE; PyPI alanı "Apache-2.0 AND MIT"). Veri klasöründe ayrı lisans yok | 2.5.0, Aralık 2026 | veri: denendi; yazılım: belge | B3, B4 |
| [PA Standard Signal Library](https://github.com/noyades/PA-standard-sig) | Yükselteç ölçümü için hazır sinyaller: 5G NR, WiFi, tepe değeri seçilmiş tek taşıyıcılı QAM; örnekler float32 IQ | MIT (LICENSE) | 2026 | belge | B4 |
| [ILA-DPD](https://github.com/ctarver/ILA-DPD), [phypy](https://pypi.org/project/phypy/) | Bellekli polinomla ön bozma örnekleri (MATLAB ve Python) | MIT (LICENSE; PyPI) | 2020; 2019 | belge; üstveri | B4 |
| [pyRFWebLab](https://github.com/ivannz/pyRFWebLab) | Chalmers'ın uzaktan yükselteç ölçüm hizmetinin Python arayüzü. Sinyal gönderilir, gerçek yükseltecin çıkışı alınır | Arayüz MIT (LICENSE); hizmetin koşulları okunmadı | 2019 (arama özeti) | belge; hizmetin çalıştığı doğrulanmadı | B3 |

Sayılar:

- 3GPP modellerinin belgede yazan hatası (NMSE): GaN belleksiz −34,5 dB, bellekli −40,6 dB; GaAs −31,5 ve −38,1 dB. İkisinde de 40 MHz sinyal.
- FR3 makalesi, 8 GHz GaN: belleksiz −39,4 dB, bellekli −40,8 dB.
- Poznan makalesi: denenen bütün noktalarda uydurulan p en çok 3,0. Her noktaya ayrı uydurulan Rapp modelinin hatası, ZX60-2534 için en çok %0,6. Buradaki p, bizim s ile aynı üstür. Tek tek p değerleri yalnızca renk haritasında; tablo yok.

### 1.2 Radyo, kayıt ve kalibrasyon

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [UHD](https://github.com/EttusResearch/uhd) ve [PyPI paketi](https://pypi.org/project/uhd/) | USRP B210 sürücüsü ve Python arayüzü. Kılavuzunda dBm cinsinden güç kalibrasyonu var ([power.dox](https://github.com/EttusResearch/uhd/blob/UHD-4.9/host/docs/power.dox)) | GPL-3.0-or-later (PyPI, LICENSE.md) | 4.11.0.0, Eylül 2026 | kaynak; çalıştırılmadı | B1 |
| [pyadi-iio](https://github.com/analogdevicesinc/pyadi-iio) | ADALM-Pluto için Python arayüzü; döngüsel verici arabelleği | ADI BSD: kullanımı Analog Devices parçasına bağlayan koşul var (LICENSE) | 0.0.21, Mayıs 2026 | kaynak (örnek dosya) | B1 |
| [SigMF](https://sigmf.org/) | IQ kaydı için açık üstveri biçimi: bir veri dosyası, bir JSON dosyası | Kitaplık LGPL-3.0-or-later (PyPI); belirtim CC BY-SA 4.0 (LICENSE.md) | 1.17.0, Aralık 2026 | denendi | B1, B10 |
| [NTIA sdrcalibrator](https://github.com/NTIA/sdrcalibrator) | SDR alıcılarını tek tonla kalibre eden araç; B210 ve Pluto sürücüleri var | ABD'de telif yok; başka ülkelerde çoğaltma ve türetme izni, değişiklik notu isteniyor (LICENSE.md) | 2024 (arama özeti) | belge | B1 |
| [ODR-DabMod ön bozma aracı](https://github.com/Opendigitalradio/ODR-DabMod) | USRP B200 ile yükselteç ölçüp genlik ve faz modeli çıkaran araç; ölçüm düzeni anlatılıyor | GPL-3.0 (COPYING) | okunamadı | belge | B1, B4 |
| [Pluto donanım belgesi](https://github.com/analogdevicesinc/documentation/blob/main/docs/tools/pluto/hacking/hardware.rst) | Rev D kartında iç U.FL bağlantılarla dış saat girişi | okunmadı | okunamadı | belge | B2 |
| [PySDR](https://pysdr.org/) | Python ile SDR ders kitabı; eşleme, USRP ve Pluto bölümleri | CC BY-NC-SA 4.0 (README) | okunamadı | belge (kısmen) | B1, B2 |
| [NI-B210-Sync](https://github.com/techtile-by-dramco/NI-B210-Sync) | Birden çok B210'u ortak referansla eşleme denemeleri | Lisans dosyası bulunamadı | okunamadı | belge | B2 |
| [SoapySDR](https://github.com/pothosware/SoapySDR) | Farklı radyolar için ortak sürücü katmanı | Boost 1.0 (lisans dosyası) | 0.9.0, Ekim 2026 | belge | B1 |
| [PyVISA](https://pypi.org/project/PyVISA/), [scikit-rf](https://pypi.org/project/scikit-rf/) | Ölçü aleti denetimi; S-parametresi dosyalarını okuma | MIT; BSD (PyPI) | Şubat ve Aralık 2026 | üstveri | B1 |

UHD hakkında üç olgu:

- **PyPI'daki bütün `uhd` paketleri yalnızca Windows içindir.** 4.8, 4.9, 4.10 ve 4.11 sürümlerinin dosya listesine bakıldı. Linux'ta kurulum denendi ve "uygun paket yok" hatası verdi. 4.11 paketleri Python 3.10, 3.12 ve 3.13 için. Kılavuz `pip install uhd` yolunu yalnızca Windows bölümünde anlatıyor ve paket sürümünün kurulu UHD sürümüyle eşleşmesini istiyor.
- **Windows paketlerinden yalnızca 4.11, Python 3.13 ile, numpy 2 kabul ediyor** (PyPI üstverisi). 4.8–4.10 ve Python 3.12 altındaki 4.11 numpy'nin 2'den eski olmasını istiyor. Projemiz ise `numpy>=2.0` istiyor (`pyproject.toml`).
- B210'da güç kalibrasyonu destekleniyor, ama verici için kalibre bir güç ölçer gerekiyor (power.dox).

### 1.3 İki radyo arasında saat ve eşleme

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [NTN_ISAC_GRCON26](https://github.com/soham12112/NTN_ISAC_GRCON26); [arXiv 2610.11307](https://arxiv.org/abs/2610.11307) | LEO kanal benzeticisi ve kabloyla bağlı iki USRP ile algılama zinciri. Doğrudan yol bastırma ölçümde 34,8 dB, benzetimde 37,6 dB | GPL-3.0-or-later (LICENSE) | Ekim 2026 | belge | B2, B7 |
| [OpenISAC](https://github.com/zhouzhiwen2000/OpenISAC); [arXiv 2601.03535](https://arxiv.org/abs/2601.03535) | USRP üstünde gerçek zamanlı OFDM haberleşme ve algılama | BSD 2-Clause (LICENSE) | 2026 | belge (makale kısmen) | B2, B4 |
| [sdr](https://github.com/mhostetter/sdr) | Python haberleşme kitaplığı: kesirli gecikme, saat kayması benzetimi, tespit olasılığı | MIT (PyPI) | 0.0.30, Mayıs 2026 | belge | B2, B5 |
| [python-soxr](https://github.com/dofuuz/python-soxr), [samplerate](https://pypi.org/project/samplerate/), [liquid-dsp](https://pypi.org/project/liquid-dsp/) | Yeniden örnekleme ve sayısal işaret işleme | LGPL-2.1-or-later; MIT; MIT | 2026 | üstveri | B2 |

İlk iki kaynak aynı olguya dayanıyor. Radyoda taşıyıcı ve örnekleme saati aynı kaynaktan üretilirse tek bir göreli saat hatası ε ikisini birden belirler: taşıyıcı ε·f_c kadar kayar, gecikme saniyede −ε kadar sürüklenir.

### 1.4 Dalga biçimi ve bağlantı benzeticileri

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [HermesPy](https://github.com/Barkhausen-Institut/hermespy) | Ortak haberleşme-algılama benzeticisi; Rapp, Saleh, bellekli polinom ve kuplaj sınıfları | AGPL-3.0, bağlantı istisnasıyla (LICENSE) | 1.6.0, Nisan 2026 | kaynak (yükselteç ve kuplaj dosyaları) | B5, B9 |
| [Sionna](https://github.com/NVlabs/sionna) | PyTorch tabanlı fiziksel katman benzeticisi; OFDM ve 5G NR çıkış yönü | Apache-2.0 (LICENSE) | 2.2.1, Aralık 2026 | belge, kaynak kısmen | B4 |
| [OpenNTN](https://github.com/ant-uni-bremen/OpenNTN) | Sionna için TR 38.811 uydu kanal modelleri; S (1,9–4 GHz) ve Ka (19–40 GHz). Ku yok | MIT ve Apache-2.0 (README, PyPI) | 2.2.0, Aralık 2026 | belge | B6 |
| [py3gpp](https://github.com/catkira/py3gpp) | 5G NR iniş yönü işlevleri; yalnızca numpy ve scipy ister | AGPL-3.0 (README, PyPI) | 0.6.0, Ekim 2024 | belge | B4 |
| [m-mimo-ofdm-with-nonlinear-pa-sim](https://github.com/MarcinWachowiak/m-mimo-ofdm-with-nonlinear-pa-sim) | Her antende Rapp yükselteci bulunan çok antenli OFDM benzetimi; Bussgang kazancı işlevi | CC BY-NC-SA 4.0 (LICENSE) | 2021'den beri | kaynak (`distortion.py`) | B4, B5 |
| [srsRAN](https://github.com/srsran/srsRAN_Project) | Tam 5G baz istasyonu yazılımı | AGPL-3.0 (LICENSE) | Geliştirme Aralık 2025'te başka depoya taşınmış | belge | B4 |

### 1.5 Uydu, atmosfer ve gerçek uydu işaretleri

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [ITU-Rpy](https://github.com/inigodelportillo/ITU-Rpy) | ITU-R önerileriyle yağmur, gaz, bulut ve sintilasyon kaybı | MIT (LICENSE.txt) | 0.5.1, Aralık 2026 | denendi | B6 |
| [Skyfield](https://pypi.org/project/skyfield/), [sgp4](https://pypi.org/project/sgp4/) | Yörünge verisinden uydu konumu, yükseliş, uzaklık | MIT (PyPI) | 2026 | belge | B6 |
| [Starlink ve OneWeb iniş kayıtları, UT Austin](https://rnl-data.ae.utexas.edu/datastore/supplementaryMaterial/qin-starlink-pilots/GUIDE.txt) | Ku bandında yerden alınmış gerçek LEO işaretleri; Starlink kümesinde 1009 çözülmüş çerçeve ([arXiv 2602.02627](https://arxiv.org/abs/2602.02627)) | Starlink kümesi: kod MIT, veri CC BY 4.0 (GUIDE.txt). OneWeb klasöründe lisans yazmıyor | 2024–2026 | belge; veri indirilmedi | B7 |

### 1.6 Tespit, eniyileme ve dizi

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [pyAPRiL](https://pypi.org/project/pyapril/) | Pasif radar: doğrudan yol bastırma, çapraz ilinti, CFAR | GPLv3 (PyPI) | 1.7.6, Ekim 2023 | denendi | B5, B7 |
| [blah2](https://github.com/30hours/blah2), [passiveRadar](https://github.com/Max-Manning/passiveRadar) | İki kanallı pasif radar yazılımları; blah2'nin USRP desteği yalnızca B210'da denenmiş | MIT (LICENSE) | okunamadı; 2019–2020 | belge | B7 |
| [RadarSimPy](https://github.com/radarsimx/radarsimpy) | Radar benzetimi, Swerling tespit eğrileri | GPL-3.0 (LICENSE) | okunamadı | belge | B5 |
| [Pymanopt](https://github.com/pymanopt/pymanopt) | Manifold üstünde eniyileme; "karmaşık çember" kümesi birim genlikli vektörler içindir | BSD 3-Clause (LICENSE) | 2.2.1, Eylül 2024 | denendi | B8 |
| [cvxpy çözücüleri](https://www.cvxpy.org/): SCS ve Clarabel | Aynı yarı kesin programı iki ayrı yöntemle çözer; ikisi de ortamımızda kurulu | cvxpy ve Clarabel Apache-2.0; SCS MIT (PyPI) | Aralık 2026 (cvxpy, SCS) | denendi | B5 |
| [QICS](https://pypi.org/project/qics/) | Karmaşık Hermityen koniyi doğrudan destekleyen çözücü | MIT (PyPI) | 1.1.3, Şubat 2025 | belge | B5 |
| [optax](https://pypi.org/project/optax/), [JAXopt](https://github.com/google/jaxopt) | JAX eniyileme kitaplıkları. JAXopt README'si bakımın bittiğini yazıyor | Apache-2.0 (PyPI) | 2026; bitti | belge | B8 |
| [DFRC-Waveform-Design](https://github.com/fan-liu-sustech/DFRC-Waveform-Design) | F. Liu ve ark. 2018 makalesinin MATLAB kodu; makalenin kaydı bizde var (`fliu2018`) | Lisans dosyası bulunamadı | okunamadı | belge | B8 |
| [1bit_precoding](https://github.com/quantizedmassivemimo/1bit_precoding), [3bit_CM_precoding](https://github.com/quantizedmassivemimo/3bit_CM_precoding) | Az bitli ve sabit genlikli ön kodlama (MATLAB) | Lisans dosyası bulunamadı | 2018 | belge | B8 |
| [GNN ön kodlama (Feys vd.)](https://github.com/thomasf10/Graph-Neural-Network-Precoding-for-Mitigating-Non-Linear-PA-Distortion); [arXiv 2312.04591](https://arxiv.org/abs/2312.04591) | Yükselteç bozulmasını hesaba katan öğrenmeli doğrusal ön kodlama; D3 ile aynı problem sınıfı | Lisans dosyası bulunamadı | okunamadı | belge | B5 |
| [MIMOSA](https://github.com/ctarver/MIMOSA), [distortion-correlation](https://github.com/emilbjornson/distortion-correlation) | MATLAB: anten başına bellekli yükselteçli benzetici; antenler arası bozulma ilintisi | GPL-3.0; GPLv2 | okunamadı | belge | B4, B5 |
| [16 x 16 yama dizisi](https://github.com/SWANLabHub/stacked-patch-array-16x16) ([DOI](https://doi.org/10.5281/zenodo.23912674)) | Tam dalga benzetimiyle bulunmuş 256 kapılı S-matrisi ve her elemanın gömülü ışıma deseni; aralık yarım dalga boyu | Veri CC BY 4.0, kod MIT (LICENSE, LICENSE-CODE) | Kasım 2026 | denendi | B9 |
| [phased-array-modeling](https://github.com/jman4162/Phased-Array-Antenna-Model) | Dizi deseni, dipol kuplajı, eleman arızası | MIT (LICENSE) | 1.9.0, Kasım 2026 | belge | B9 |

### 1.7 Kaynakça, lisans ve arşiv

| Ad | Nedir | Lisans (okunduğu yer) | Tarih | Düzey | Boşluk |
|---|---|---|---|---|---|
| [academic-refchecker](https://pypi.org/project/academic-refchecker/) | `.bib` künyelerini Crossref, OpenAlex, Semantic Scholar ve DBLP ile karşılaştırır | MIT (PyPI) | 3.1.27, Aralık 2026 | belge | B10 |
| [bibtexparser](https://pypi.org/project/bibtexparser/), [habanero](https://pypi.org/project/habanero/) | `.bib` okuma; Crossref sorgusu | MIT (PyPI) | 2026 | üstveri | B10 |
| [REUSE](https://pypi.org/project/reuse/), [cffconvert](https://pypi.org/project/cffconvert/) | Dosya başına lisans bilgisi; atıf dosyası `CITATION.cff` | karma; Apache-2.0 (PyPI) | 2026; 2021 | üstveri | B10 |
| [DVC](https://pypi.org/project/dvc/) | Büyük dosya sürümleme | Apache-2.0 (PyPI) | 3.68.0, Aralık 2026 | üstveri | B10 |

Bizim depomuz herkese açık, ama lisans dosyası yok.

### 1.8 Bu taramada koşulan denemeler

Denemeler depo dışında, ayrı ortamlarda yapıldı; depo yalnızca okundu. Deneme betikleri depoda değil. D-1, D-2, D-3, D-5, D-6 ve D-7 ikinci kez koşuldu, ama aynı betiklerin kopyalarıyla; yöntemdeki ortak bir hata böyle görülmez. Sayılar tezde kullanılmadan önce ayrı yazılmış kodla yeniden üretilmeli.

**D-1. Ölçülmüş eğrilerle izinli güç oranı.** Bizim `compliant_drive` ve `shaped_output_power` işlevleri yayımlanmış eğrilerle koşuldu. Değer, sabit zarflı sinyalin izinli çıkış gücünün Gauss benzeri sinyalinkine oranıdır (S bandı, 24 dB sızıntı oranı, 16 384 simge). Eğrilerin bittiği yerin üstünde çıkış genliği ve fazı sabit tutuldu; bu bir varsayımdır.

| Yükselteç | Eğrinin sonunda sıkışma | Faz kayması | Oran, eğrinin kendisiyle | Oran, faz olmadan | Oran, uydurulan Rapp ile |
|---|---|---|---|---|---|
| Rapp s = 2 (bugünkü model) | – | 0 | 1,84 dB | 1,84 dB | – |
| 2,1 GHz GaAs (3GPP) | 1,9 dB | 14,3° | 1,99 dB | 1,94 dB | 1,84 dB (s = 2,10) |
| 2,1 GHz GaN (3GPP) | 2,2 dB | 2,6° | 1,99 dB | 1,98 dB | 2,25 dB (s = 0,65) |
| 8 GHz GaN (FR3) | 4,0 dB | 18,7° | 2,26 dB | 2,04 dB | 2,93 dB (s = 0,40) |

- 1,84 dB, `QUESTIONS.md` K7'deki değerle aynı. Bu, bugünkü kodun aynı biçimde çağrıldığını gösterir; bağımsız bir doğrulama değildir.
- İzinli sürüşte Gauss benzeri sinyalin örneklerinin %10–16'sı, sabit zarflı sinyalinkilerin %38–48'i eğrinin ölçülen aralığının üstünde kalıyor.
- Uydurulan s, kullanılan aralığa çok bağlı. GaN eğrisi 0,60 genliğe kadar kullanılınca s = 1,51, 0,75'e kadar 1,11, 0,95'e kadar 0,65. GaAs'ta aynı işlem 0,78 ile 2,10 arasında değer veriyor.
- Ku bandında (16 dB) sabit zarflı sinyalin sürüşü ölçülen aralığın çok üstüne çıkıyor. Bu eğriler Ku sonucunu sınamıyor.

**D-2. Geniş bantta belleksiz model yeter mi.** OpenDPD'nin üç ölçülmüş veri kümesinde (160–200 MHz bant) dört model en küçük karelerle uyduruldu. Hata, uydurmada kullanılmayan bölümde ölçüldü:

| Veri kümesi | Yalnızca kazanç | Belleksiz polinom | Doğrusal süzgeç (7 katsayı) | Bellekli polinom |
|---|---|---|---|---|
| DPA_200MHz | −19,8 dB | −20,8 dB | −25,2 dB | −30,0 dB |
| APA_200MHz | −19,7 dB | −22,2 dB | −22,5 dB | −31,5 dB |
| DPA_160MHz | −19,3 dB | −19,7 dB | −28,9 dB | −36,7 dB |

**D-3. D4 için dış çözücü.** Aynı problem Pymanopt'un eşlenik gradyan yöntemiyle ve ayrı yazılmış bir türevle çözüldü: 64 eleman, 128 simge, hata vektörü sınırı yok, S (`s8_mid`, −2,79 dB) ve Ku (`k8_vsat`, 4,44 dB) hedefleri, ikişer simge dizisi, ikişer başlangıç. Sekiz çözümün altısı bizim çözümümüzle 0,001 dB içinde aynı aydınlatmayı verdi. Öteki ikisi (Ku, rastgele başlangıç) kullanıcı koşulunu sağlayamadan takıldı. Daha iyi geçerli çözüm bulunmadı.

**D-4. Yarı kesin programda iki çözücü.** Toplam güç sınırıyla 8 x 8 dizide SCS ve Clarabel'in aydınlatması göreli olarak yaklaşık 10⁻⁶ ya da daha iyi uyuşuyor (S, `s8_mid`, −2,79 ve −4 dB; Ku, `k8_vsat`, 4,44 dB hedefi). Eleman başına güç sınırıyla 4 x 4 dizi, iki kullanıcı ve Ku durumunda fark 10⁻⁹'un altında. Uygun olmayan hedefi ikisi de reddetti.

**D-5. Gerçek dizi deseniyle kontrol.** 16 x 16 dizinin ortasındaki 8 x 8 blok, ideal dizi için hesaplanan doğrusal ön kodlayıcıyla sürüldü (Rapp s = 2; ön kodlayıcı yeniden tasarlanmadı; yönler 2 derecelik ızgaraya yuvarlandı). Eleman başına güç S'te 0,6, Ku'da 0,4 (doyuma göre). Hedefler: `s8_mid` için −4 dB (D-3'teki −2,79 dB değil), `k8_vsat` için 4,44 dB. Desen farkı ve kuplaj birlikte görülüyor:

| Durum | En kötü kullanıcının SINDR değişimi | Hedef yönü gücünün değişimi | Etkin yansıma, ortanca / en büyük |
|---|---|---|---|
| Ana S durumu (`s8_nadir`), 0 dB ve −2,79 dB hedefi, hüzmeler 4–22° | −0,24 ve −0,25 dB | −0,03 dB | −17,8 / −12,3 dB |
| Ana Ku durumu (`k8_vsat`), hüzmeler 4–22° | −0,24 dB | −0,04 dB | −17,7 / −12,8 dB |
| S, 50° yükselişli hücre (`s8_mid`; ana durum değil), hüzmeler 14–54° | −0,58 dB | −1,01 dB | −8,5 / −5,9 dB |

README'deki komşu kuplajlar da indirilen S-matrisinden aynı çıktı (−15,4 / −17,3 / −22,0 dB).

**D-6. Atmosfer kaybı.** ITU-Rpy ile 40° K, 30° D noktası için toplam kayıp (gaz, bulut, yağmur, sintilasyon); 2 GHz'te 1,2 m, 11 GHz'te 0,6 m anten:

| Taşıyıcı | Yükseliş | Zamanın %1'inde aşılan | Zamanın %0,1'inde aşılan |
|---|---|---|---|
| 2 GHz | 85° | 0,07 dB | 0,09 dB |
| 11 GHz | 85° | 0,22 dB | 0,64 dB |
| 11 GHz | 30° | 0,46 dB | 1,20 dB |
| 11 GHz | 10° | 1,37 dB | 2,94 dB |

**D-7. Tespit oranı.** E6'nın formülü (`src/satisac/post/echo.py`), pyAPRiL'in bastırma ve ilinti işlevleriyle karşılaştırıldı: ideal referans, sekiz dalga biçimi, her birinde 60 gürültü örneği. pyAPRiL eksi formül, üç ayrı rastgele tohumla: doğrudan yol yokken −0,23 / −0,15 / −0,17 dB; 12 dB'de −0,45 / −0,18 / −0,21 dB; 22 dB'de −0,18 / −0,23 / −0,33 dB. Yaklaşık −0,2 dB, pyAPRiL'in dairesel olmayan ilintisinden bekleniyor. 12 dB'deki −0,45 dB öteki iki tohumda yinelenmedi. Paket, kendi listesinde yazmayan `pyfftw` olmadan çalışmadı.

**D-8. Kayıt biçimi.** Kayıt betiğimizin benzetilmiş radyosundan alınan 18 432 örnek SigMF'e yazıldı, biçim denetiminden geçti ve bire bir geri okundu. Aile, kazanç ve seviye gibi alanlarımız ayrı bir ad alanına (`c3:`) sığıyor.

### 1.9 Bulunamayan ve açılamayanlar

- S ya da Ku bandında çalışan bir **uydu** yükselteci için açık ölçüm verisi bulunamadı. Sonuç yapılan aramalarla sınırlıdır.
- Sabit zarflı LEO ISAC tasarımı için açık kod bulunamadı.
- Zenodo sayfaları ve UHD'nin çevrimiçi kılavuzu açılmadı. Poznan verisinin lisansı ve dosya listesi veri sayfasında doğrulanmalı; FR3 verisi için sayfanın yalnızca arama özeti görüldü.
- Chalmers uzaktan ölçüm hizmetinin sayfası açılmadı.
- GitHub depolarının çoğunda son işlem tarihi okunamadı.

## 2. DEGERLENDIRME

### 2.1 Denemelerden çıkan üç sonuç

1. **S bandındaki beklenen oran, ölçülmüş eğrilerle de aynı büyüklükte.** Eğrilerin kendisiyle 1,99–2,26 dB, bugünkü modelle 1,84 dB. Ama s = 2 bununla kanıtlanmış olmaz. Doyuma ulaşmayan bir eğriden s güvenilir biçimde bulunamıyor; "ölçülmüş s değeri şudur" denmemeli. Doğru yol, eğrinin kendisini kullanmak ve aralığın üstü için iki varsayımı yan yana vermektir (sabit tutma ve Rapp). Kendi ölçümümüzün de doyuma kadar sürülmesi bu yüzden önemli.
2. **Bellek, geniş bantta küçük bir düzeltme değil.** 160–200 MHz'te belleksiz model yaklaşık −20 dB'de kalıyor. Farkın bir bölümü ölçüm düzeninin doğrusal süzgeç etkisi olabilir; veri bunu ayırmıyor. Bizim ana S durumumuz 20 MHz ve yükselteçler farklı. Bu yüzden sonuç bizim deneye taşınamaz; E3'ün neden gerekli olduğunu gösterir.
3. **Kendi çözücülerimizde hata bulunmadı.** D4 ve yarı kesin program dış çözücülerle aynı değeri verdi. Bu küçük bir örneklemdir ve en iyi çözümün bulunduğunu kanıtlamaz.

### 2.2 Sıralama

Ölçütler 0–3 puan: **G** bilinen bir boşluğu ne kadar kapatıyor; **K** kanıt (3 = denendi, 2 = kaynak ya da tam belge okundu, 1 = kısmen); **M** emek azlığı (3 = birkaç saat); **R** lisans ve bakım riskinin azlığı. Puanlar yargıdır.

| Sıra | Öğe | G | K | M | R | Toplam |
|---|---|---|---|---|---|---|
| 1 | 3GPP R4-165901 ve FR3 eğrileri | 3 | 3 | 2 | 2 | 10 |
| 1 | SCS ve Clarabel karşılaştırması | 1 | 3 | 3 | 3 | 10 |
| 1 | SigMF dışa aktarma | 1 | 3 | 3 | 3 | 10 |
| 4 | Pymanopt ile D4 denetimi | 2 | 3 | 2 | 2 | 9 |
| 4 | 16 x 16 dizi verisi | 3 | 3 | 1 | 2 | 9 |
| 4 | ITU-Rpy kayıp tablosu | 1 | 3 | 3 | 2 | 9 |
| 4 | UHD kurulumu ve güç kalibrasyonu | 3 | 2 | 2 | 2 | 9 |
| 8 | Tek parametreli saat modeli (yöntem) | 3 | 2 | 1 | 2 | 8 |
| 8 | Poznan ölçümleri | 3 | 1 | 2 | 2 | 8 |
| 8 | Kaynakça denetimi | 2 | 1 | 3 | 2 | 8 |
| 11 | OpenDPD verisi | 2 | 3 | 1 | 1 | 7 |
| 11 | PA Standard Signal Library | 2 | 1 | 2 | 2 | 7 |
| 11 | pyAPRiL ile karşılaştırma | 1 | 3 | 2 | 1 | 7 |
| 14 | Starlink kayıtları | 2 | 1 | 0 | 2 | 5 |
| 14 | OpenNTN, Sionna | 2 | 1 | 0 | 2 | 5 |

### 2.3 Öğe öğe gerekçe

- **3GPP ve FR3 eğrileri.** K5'te açık kalan "kamuya açık AM/AM ve AM/PM verisi" isteğine kısmen yanıt verirler. Üstünlükleri: kaynaklı, ölçülmüş, fazı da içeren eğriler. Zayıf yanları: yersel yükselteçler, tipten bir örnek, doyumun altında biten eğriler.
- **Poznan ölçümleri.** Deney adayımızla (ZFL-500LN+) aynı üreticinin benzer küçük yükselteçleri. p'nin besleme ve frekansla değişmesi, kendi eğrimizi yalnızca kullanılan besleme ve frekans için geçerli saymamız gerektiğini gösterir. Veri sayfası açılmadan kullanılamaz.
- **16 x 16 dizi verisi.** En bilinen model eksiğimize ilk sayıyı verdi. İki ana durumda etki küçük (en çok 0,25 dB). 50° yükselişli S hücresinde hedefte 1 dB; bu, tasarımlar arasında aranan 0,5 dB'den büyük. Ama aynı hata bütün tasarımlara benzer biçimde girebilir; D2, D3 ve D4 **arasındaki** farkın değişip değişmediği denenmedi. Veri benzetimdir ve bizim dizimiz değildir. Yükseltecin yük empedansıyla değişmesi de bunun dışında kalır.
- **UHD.** Sürücü olarak seçildi (DEC-57). Paketlerin yalnızca Windows için olması ve numpy koşulu, laboratuvar bilgisayarı için verilen kararı destekler: Windows, UHD 4.11.0.0, Python 3.13 (DEC-57). Windows'ta uyumlu tek hazır paket UHD 4.11 ve Python 3.13'tür. Linux'a geçilirse Python arayüzü UHD'nin kendi kurulumuyla gelmelidir; bu yol denenmedi.
- **Tek parametreli saat modeli.** Yazılmamış iki düzeltmeyi (taşıyıcı ve örnekleme saati) tek bilinmeyene indirir. İki bağımsız kaynakta var. Yalnızca iki radyo kullanılırsa gerekir. İlk denenecek düzen tek B210 ve ortak saattir.
- **SigMF.** Kayıt betiğimiz `.npz` ve `.json` yazıyor, analiz bunları okuyor. Biçimi değiştirmek için neden yok; veri paylaşılacaksa dışa aktarma yeter.
- **ITU-Rpy.** Ana durumlarımızda atmosfer kaybı yok (`PARAMETERS.md`). Ku ana durumunda 85° yükselişte kayıp %1 için 0,2 dB; sonucu değiştirecek büyüklükte görünmüyor. Bir cümle ve bir tablo yeter.
- **OpenDPD.** Verisi yararlı, yazılımı ağır (PyTorch). Verinin lisansı ayrıca yazılmamış; depomuza kopyalanmamalı. Belgesi "APA"yı yardımcı yükselteç diye açıyor, eşlik eden makalenin özeti ise GaN Doherty diyor. Yükselteç türü yazılacaksa önce netleşmeli.
- **pyAPRiL.** Karşılaştırma işini gördü. 2023'ten beri sürüm çıkmamış; bağımlılık olarak alınmamalı.
- **Kaynakça denetimi.** Teslimden önce künye hatası bulmanın ucuz yolu. Aracın dil modeli seçenekleri kapalı kalmalı; ona tez metni değil yalnızca `.bib` dosyası verilmeli. PyPI'daki `refchecker` başka bir projedir.
- **Starlink kayıtları, OpenNTN, Sionna.** Konuya yakın ve ilgi çekici, ama daraltılmış kapsamı (DEC-51) aşar. Kayıtlarda hedef yankısı yok; algılama başarısını göstermez.

### 2.4 Lisansların sonucu

Aşağıdaki, lisans metinlerinin okunuşudur; hukuki görüş değildir.

| Lisans | Kod kopyalamak | Bağımlılık olarak kullanmak | Yanında çalıştırmak |
|---|---|---|---|
| MIT, BSD, Apache-2.0 (Pymanopt, ITU-Rpy, cvxpy) | Olur; bildirim korunur | Olur | Olur |
| LGPL (SigMF, soxr) | Kaçınılmalı | Olur | Olur |
| GPL, AGPL (UHD, pyAPRiL, NTN_ISAC, HermesPy, py3gpp) | Hayır: depomuzun lisansını belirler | Dikkat: `import uhd` eden betiği dağıtırken GPL uyumu gerekebilir | Olur |
| CC BY 4.0 veri (dizi, FR3) | Olur; kaynak gösterilir | – | Olur |
| CC BY-NC-SA (PySDR, OFDM benzetimi) | Hayır | Hayır | Okumak ve karşılaştırmak için |
| Lisans yok (NI-B210-Sync, DFRC kodu, 1bit_precoding) | Hayır | Hayır | Önce izin sorulmalı |
| 3GPP belgeleri | Metin ve tablo kopyalanmaz | – | Sayılar kaynak gösterilerek kullanılır; katsayıların depoya konması danışmana sorulmalı |

UHD yalnızca `scripts/c3_bench_capture.py` içinde, radyo açılırken yükleniyor. Bu ayrım korunmalı. Depomuzda lisans dosyası olmaması ayrı bir sorundur: başkaları kodumuzu kullanamaz.

### 2.5 Elenenler

| Öğe | Neden |
|---|---|
| srsRAN | Tam 5G yığını gerekmiyor; depo taşınmış |
| Feys vd., MIMOSA, distortion-correlation | Feys kodunda lisans yok ve amaç yalnızca haberleşme hızı; öteki ikisi MATLAB ve GPL. D3 için dış bir karşılaştırma istenirse ilk bakılacak yer Feys kodudur |
| JAXopt | Bakımı bitmiş; bugünkü L-BFGS-B zinciri çalışıyor |
| OpenDPD yazılımı, ILA-DPD, phypy | Ön bozma kapsamda değil; veri ile yazılım ayrı değerlendirildi |
| HermesPy | Ağır bağımlılıklar ve AGPL (bağlantı istisnası, depomuzun lisansı olmadığı için işe yaramaz); aynı Rapp denetimi elle yapılabilir |
| RadarSimPy, QICS | Aynı denetim scipy ve kurulu çözücülerle yapılıyor |
| SoapySDR | Pluto'nun döngüsel arabelleği ve B210 kalibrasyonu için doğrudan sürücüler daha uygun |
| DVC | Bu boyuttaki veri için fazla |
| Uzaktan yükselteç ölçümü (pyRFWebLab) | Çalıştığı doğrulanmadı; yayımlanmamış sinyali dış sunucuya yüklemek danışman onayı ister. Yalnızca donanım gecikirse yeniden bakılmalı |
| MATLAB ön kodlama kodları | Lisans yok; Pymanopt denetimi aynı işi gördü |

## 3. ENTEGRASYON

Genel kurallar:

- Saklanan sonuçlar `src/satisac` altındaki dosyaların (`post/` dışında) özetine bağlı. Aşağıdaki hiçbir öğe bu dosyalara dokunmaz. `bench.py` da buna girer. **Ayrı bir durum:** yankı deneyinin (E6) öngörü dosyası `post/` dahil bütün paketin özetini taşır. `post/` altına dosya ekleyen E-1, E-6 ve E-7, E6 öngörüsü yazılmadan önce ya da E6 değerlendirmesi bittikten sonra eklenmelidir; yoksa rapor "kaynaklar farklı" der. Yeni kod `src/satisac/post/`, `scripts/` ve `tests/` altına konur.
- Kapsam DEC-51'dir. Eşikler ve kabul ölçütleri değişmez. Yeni sonuçlar ana sonucun yerine geçmez, yanında "duyarlılık" diye verilir.
- Yeni paketler ana bağımlılıklara eklenmez; isteğe bağlı bir grupta ya da ayrı ortamda durur.
- Saatler **tahmindir** (adayın çalışma saati; inceleme ve belge dahil).

### 3.1 Kabul edilen öğeler

**E-1. Ölçülmüş yükselteç eğrileriyle duyarlılık** (4–8 saat; tasarımlar yeniden koşulursa 10–20 saat daha)

- *Eklenecek:* `src/satisac/post/pa_curves.py`. Katsayılardan genlik ve faz eğrisi kuran sınıf; aralığın üstü için iki seçenek (sabit tutma, Rapp). `scripts/c3_pa_sensitivity.py` D-1 tablosunu üretir; çıktı `results/c3/PA_SENSITIVITY.md`.
- *Kontrol:* Rapp s = 2 satırı 1,84 dB vermeli. Kazanç ve faz, kaynak belgedeki şekillerle karşılaştırılmalı. Aralık dışında kalan örneklerin payı her satırda yazılmalı.
- *Dikkat:* D3'ü bu eğrilerle tasarlamak için sınıf JAX ile de çalışmalı; bugünkü `bench.Tabulated` yalnızca numpy ile çalışır. İlk adımda yalnızca oran hesaplanmalı.
- *Karar:* 3GPP katsayılarının açık depoya konması için danışman. D2/D3/D4'ün yeniden koşulması için aday ve danışman.

**E-2. Laboratuvar bilgisayarı ve UHD** (1–2 saat)

- *Durum:* Karar verildi (DEC-57) ve kurulum kılavuzu yazıldı: `docs/c3/KURULUM_WINDOWS.md`. Kalan iş, denenmemiş adımları laboratuvar bilgisayarında uygulamak. Önce 4.11.0.0 Windows kurucusunun yayında olduğuna bakılmalı; bu doğrulanmadı.
- *Kontrol:* `python -c "import uhd"` ve radyonun görünmesi; sonra betiğin ilk çalıştırması yükselteçsiz, en düşük kazançta, 40 dB zayıflatmayla.
- *Bozmaması gereken:* Projenin `numpy>=2.0` koşulu; eski UHD sürümü için düşürülmemeli.
- *Karar:* Gerekmez; 4.11 kurucusu yoksa başka bir kurulum yolu seçilir.

**E-3. Kapı gücünün kalibrasyonu** (3–6 saat; güç ölçer gerekir)

- *Eklenecek:* Yeni kod gerekmiyor. Betiğin `tone` komutu kapı gücü tablosunu zaten çıkarıyor. UHD'nin kendi kalibrasyonu ikinci ölçüm olarak plana not edilir.
- *Kontrol:* İki tablonun farkı yazılır; fark kapı gücü payından büyükse yükselteç takılmaz.
- *Bozmaması gereken:* Bölüm 5'teki güvenlik kuralları ve `port_cap_dbm`.
- *Karar:* Laboratuvarda kalibre güç ölçer var mı (aday).

**E-4. İki çözücüyle test** (1–2 saat)

- *Eklenecek:* `tests/test_c3_solver_check.py`. `solve_sdr` işlevinin `solver` seçeneği hazır; küçük bir dizide SCS ve Clarabel karşılaştırılır.
- *Kontrol:* Göreli fark 10⁻⁵'in altında (öneri); uygun olmayan hedefi ikisi de reddeder. 8 x 8 dizide eleman başına sınır Clarabel ile denenmedi; testte küçük dizi kullanılmalı.
- *Karar:* Gerekmez.

**E-5. D4 için dış çözücü denetimi** (4–6 saat)

- *Eklenecek:* `scripts/c3_d4_crosscheck.py` ve isteğe bağlı `pymanopt` grubu. Sonuç `docs/c3/VALIDATION.md` içinde bir satır.
- *Kontrol:* Aynı simgeler ve amaç; koşulu sağlayan çözümlerde fark en çok 0,01 dB (öneri). Takılan başlangıçlar da sayılıp yazılmalı. Hata vektörü sınırlı hâl denenmedi; eklenmeli.
- *Karar:* Gerekmez.

**E-6. Gerçek dizi deseniyle tek bölüm** (8–14 saat)

- *Eklenecek:* `src/satisac/post/embedded.py` (verilen tasarımı gömülü desenle yeniden değerlendirir) ve `scripts/c3_array_check.py`. 45 MB'lık veri depoya konmaz; betik DOI ve SHA-256 ile denetler.
- *Kontrol:* README'deki kuplaj ve kazanç değerleri; ideal desen verildiğinde bugünkü değerler geri gelmeli.
- *Bakılacak soru:* D2, D3 ve D4 arasındaki fark kaç dB değişiyor? Eşik önceden yazılmalı (öneri: 0,5 dB).
- *Karar:* Tezde bir paragraf mı, bir şekil mi olacağı (danışman).

**E-7. İki radyo için saat düzeltmesi** (12–20 saat; yalnızca gerekirse)

- *Eklenecek:* `src/satisac/post/clock.py`. Kaydı `bench.align` çağrılmadan önce düzeltir: tek ε ile taşıyıcı ve zaman ekseni birlikte. Yöntem baştan yazılır; GPL kod okunup uyarlanmaz.
- *Kontrol:* Önce kuru provada bilinen ε (en az 0,5 ile 25 ppm arası). Düzeltmeden sonra sızıntı oranı, kaymasız kayıttakiyle aynı olmalı; `sdr` paketi bağımsız deneme verisi üretebilir.
- *Bozmaması gereken:* `align` işlevinin bozuk kaydı reddetme kuralları. İki alıcı-vericide taşıyıcı ile örnekleme saatinin aynı kaynaktan geldiği doğrulanmalı.
- *Karar:* Tek B210'un iç yalıtımı yetmezse (Adım 1 sonucu). O durumda ortak 10 MHz referans daha ucuz olabilir. Pluto'da bu, kartın Rev D olmasına bağlı.

**E-8. Kaynakça denetimi** (2–4 saat)

- *Eklenecek:* Depoya kod eklenmez. `docs/c3/literature/L1.bib` … `L8.bib` ayrı ortamda denetlenir; bulunan hatalar elle düzeltilir.
- *Kontrol:* Her uyarı kaynağın kendi sayfasında doğrulanır; araç otomatik düzeltme yapmaz.
- *Karar:* Gerekmez.

**E-9. Atmosfer kaybı notu** (2–3 saat)

- *Eklenecek:* `docs/c3/PARAMETERS.md` içinde bir tablo ve "ana durumlara eklenmedi" cümlesi. Benzetime parametre eklenmez.
- *Kontrol:* Bir satır ITU'nun yayımladığı doğrulama örneğiyle karşılaştırılır.
- *Karar:* Hangi yer noktası ve hangi zaman yüzdesi (danışman).

**E-10. SigMF dışa aktarma** (2–3 saat)

- *Eklenecek:* `scripts/c3_export_sigmf.py`. `.npz` ana biçim olarak kalır.
- *Kontrol:* Geri okunan örnekler bire bir aynı. Seri numarası ve kişi adı yazılmaz.
- *Karar:* Kayıtlar paylaşılacak mı (aday ve danışman).

**E-11. Poznan verisiyle E3 provası** (4–8 saat)

- *Eklenecek:* `scripts/c3_public_pa_data.py`. Veri depoya konmaz. Kayıt bizim `gain_curve` ve `fit_characteristic` işlevlerinden geçirilir.
- *Kontrol:* Uydurulan p, makalenin sınırı (en çok 3,0) içinde mi; belleksiz modelin hatası ne kadar?
- *Karar:* Önce Zenodo sayfasında lisans ve dosya biçimi doğrulanmalı.

**E-12. Tek bir 5G NR sinyali** (6–10 saat)

- *Eklenecek:* PA Standard Signal Library'den tek dosya; örnekleme hızı 20 MS/s düzene uydurulur. Ana karşılaştırmaya girmez.
- *Kontrol:* Dosyanın kendi sızıntı oranı yükselteçsiz ölçülür; 24 dB sınırından en az 10 dB iyi olmalı (öneri).
- *Karar:* Kapsama eklenip eklenmeyeceği (danışman); DEC-51'de yok.

**E-13. Lisans ve atıf dosyası** (1–2 saat)

- *Eklenecek:* `LICENSE` ve `CITATION.cff`.
- *Karar:* Lisansı aday ve danışman seçer; kurumun kuralı da sorulmalı. GPL'li UHD kullanan betik seçimi etkileyebilir.

### 3.2 Sıra

1. **Şimdi:** E-4 (iki çözücü testi), E-8 (kaynakça denetimi), E-1'in ilk adımı (yalnızca oran tablosu). E-13 için karar.
2. **İlk ölçümden önce:** E-2 (UHD kurulumu), E-3 (kapı gücü). Adım 1'de tek B210'un yalıtımı yetmezse E-7 ya da ortak referans. Vakit kalırsa E-11.
3. **Sonra:** E-5 (D4 denetimi), E-6 (dizi deseni), E-9 (atmosfer notu), E-10 (dışa aktarma), E-12 (5G sinyali), E-1'in ikinci adımı (tasarımların yeniden koşulması; kendi eğrimiz ölçülürse onunla birlikte).
4. **Önerilmez:** Sionna, OpenNTN ya da HermesPy'yi projeye bağlamak; ön bozma eklemek; Starlink kayıtlarını tez kapsamına almak; GPL ya da lisanssız kod kopyalamak; yayımlanmamış sinyalleri dış bir ölçüm hizmetine yüklemek; tek bir uydurmaya bakıp Rapp s değerini değiştirmek.

"Şimdi" grubu yaklaşık 7–14, "ilk ölçümden önce" grubu E-7 ve E-11 dışında 4–8 saattir (tahmin).

### 3.3 Adaydan ve danışmandan beklenen kararlar

| Karar | Kim |
|---|---|
| Kalibre güç ölçer var mı | Aday |
| 3GPP katsayılarının açık depoya konması | Danışman |
| Ölçülmüş eğrilerle tasarımların yeniden koşulması | Aday ve danışman |
| Dizi denetiminin ve 5G sinyalinin tezdeki yeri | Danışman |
| Depo lisansı | Aday ve danışman |
