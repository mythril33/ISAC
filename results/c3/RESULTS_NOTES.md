# C3 — Sonuçların yorumu

> **Bu dosya nasıl üretildi.** Sonuç sayıları `scripts/c3_notes.py` tarafından `results/c3/summary.json` ve yanındaki sonuç dosyalarından alınır. Senaryo değerleri (dizi, kullanıcı sayısı, 24 dB) ve kaynaklardan alınan değer (−45 dB) elle yazılmıştır. Çevresindeki cümleler yorumdur; doğruluğu sayılara bağlı olanlar sayılara göre seçilir. Aday ve danışman bu yorumu henüz kontrol etmedi. İncelemelerin durumu: `docs/c3/VALIDATION.md`, Bölüm 4.

Tablolar ve şekiller: `RESULTS.md`. Tanımlar: `docs/c3/FORMULATION.md`. Sorular ve kontrol listesi: `docs/c3/QUESTIONS.md`.

Bütün farklar desibel cinsindendir ve **eşit en düşük kullanıcı hızında** algılama yönündeki aydınlatma farkıdır. Üçlü değerler sırasıyla iki tasarımın birlikte ulaştığı hız aralığının başı, ortası ve sonu içindir. Sondaki değer cephelerden birinin bittiği yerdedir. “En çok” ve “içinde” diyen değerler yukarı yuvarlanır. “Ana durum”: 8 × 8 dizi, dört elde taşınır kullanıcı, nadir hücre, Rapp yükselteç (s = 2); yayın kuralları: en az 24 dB komşu kanal sızıntı oranı, bant dışı yayın maskesi ve her kullanıcıda en çok %17,5 hata vektörü büyüklüğü (EVM).

Ortak hız aralığı: iki cephe, ikisinin de o hızda ya da altında saklanan bir noktasının bulunduğu son hıza kadar karşılaştırılır. Oradan kısa cephenin son noktasına kadar uzun cephe yalnızca iki nokta arasındaki kirişle bilinir; bu parça aralığa dahil değildir. Uzun cephe bu kirişten okunursa, kısa cephenin son noktasındaki uzaklık şu karşılaştırmalarda aralığın içindeki en büyük uzaklıktan fazla: D4 − D3, 8 × 8, nadir hücre, Rapp s = 2, K = 2: en çok 7,29 dB; D4 − D3, darbe biçimlendirmeden sonra, 8 × 8, nadir hücre, Rapp s = 2, K = 2: en çok 3,82 dB. “En az” ve “en çok”, uzun cephe iki noktası arasında aşağı büküldüğünde geçerlidir.

Cephelerin okunması: bir SINDR hedefi için yapılmış tasarım daha düşük her hedefe de hizmet eder; kullanıcılar istenenden fazlasını alır. Hata vektörü büyüklüğü kuralının bağladığı yerde böyle bir tasarım, düşük hedef için yapılmış olandan daha çok aydınlatabilir, çünkü istenen sinyal büyüdükçe bağıl hata küçülür ve dizi daha çok güç yayabilir. Bu yüzden D2, D2c, D3 ve D4 cepheleri her hedefte, o hedef ve daha yüksek hedefler için saklanmış uygun tasarımlar içinde en çok aydınlatanı alır. D2c için D2 tasarımları da sayılır (raporlanan bloklarında sızıntı oranını ve maskeyi de tutuyorlarsa): kırpılmamış D2c sinyali o türden bir tasarımdır ve D2c araması ona yalnızca bir pay ızgarası üzerinde ulaşır. Nokta, hedef için yapılmış tasarımın hızına, alınan tasarımın hızı daha düşükse ona çizilir. Bir tasarım daha düşük her hıza da hizmet ettiği için bu cephelerin her biri, durumun en düşük hedefinde istenen hızdan, en çok aydınlatan uygun tasarımla başlar. Bu okuma şu cepheleri yükseltiyor: 8 × 8, nadir hücre, Rapp s = 2, K = 4: D2c 6 hedefte, en çok 0,55 dB; D4 2 hedefte, en çok 0,74 dB. 8 × 8, Ku bandı, nadir hücre, Rapp s = 2, K = 4: D2c 9 hedefte, en çok 0,27 dB; D4 4 hedefte, en çok 1,00 dB. 8 × 8, Ku bandı, nadir hücre, Rapp s = 3, K = 4: D2c 5 hedefte, en çok 0,18 dB; D4 1 hedefte, en çok 0,21 dB. 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 3 dB: D2c 6 hedefte, en çok 0,96 dB; D4 2 hedefte, en çok 0,65 dB. 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 7 dB: D2c 6 hedefte, en çok 0,27 dB; D4 2 hedefte, en çok 0,74 dB. Bu durumların başka hiçbir cephesi 0,05 dB ya da daha fazla değişmiyor.

## 1. Tek paragrafta

Yükselteç modelini eniyilemeye katan doğrusal tasarım (D3), iyi ayarlanmış sıradan tasarıma (D2) göre düşük ve orta hızlarda en çok 1,42 dB kazandırıyor (hesaplanan 8 yayın sınırlı durum). Sertifikalı bir üst sınır (D1g), iki tasarımın da ulaştığı hızlarda daha iyi bir eniyileyicinin en çok ne ekleyebileceğini gösteriyor (D1g, EVM kuralını bilmez; kural buradaki hedeflerin bir kısmında bağladığı için bu uzaklık kuralın bedelini de içerir); hız aralığının uzayıp uzamayacağı hakkında bir şey söylemiyor. Sabit zarflı gönderim (D4) ana durumda darbe biçimlendirmeden sonra orta hızda yaklaşık 0,9 dB daha fazla aydınlatma veriyor. Darbe biçimlendirilmiş iki sinyalin izinli ortalama çıkış güçleri arasındaki oran 1,84 dB. Düşük ve orta hızlarda fark bu oranın en çok 1,31 dB altında. Sapmaya katkısı olabilecekler: bu oranın içermediği EVM kuralı ana durumda bağlıyor (D4: 11 noktanın 11 tanesinde); D4 1 noktada izin verilen genliğin altında gönderiyor. Ters yönde etkileyenler: kural ana durumda bağlıyor (D3: 11 noktanın 6 tanesinde). Kırpma ve süzme eklenmiş sıradan doğrusal tasarım (D2c) ana durumda ortak hız aralığının tamamında D4'e 1,53 dB içinde kalıyor; öbür 3 durumda orta hızda D4 − D2c +0,89 ile +1,40 dB. Sonuç başta umduğumuzdan zayıf.

## 2. Bulgular

### B1. Aynı yayın sınırı iki sinyal ailesine farklı çıkış gücü bırakıyor

- Ana durumun kuralları: en az 24 dB komşu kanal sızıntı oranı, bant dışı yayın maskesi ve her kullanıcıda en çok %17,5 hata vektörü büyüklüğü (EVM). İlk ikisi elemanın sürüşünü sınırlar. Sonuncusu kullanıcının aldığı sinyalle ilgilidir; tasarımları sınırlar, aşağıdaki iki sürüşe girmez.
- Gauss benzeri sinyal (D2, D3): sürüş en çok −0,91 dB (doyma giriş gücüne göre); eleman başına çıkış gücünün simge hızındaki tasarım değeri P_g = 0,49 P_sat.
- Sabit zarflı sinyal (D4): 0,89 dB çıkış geri çekilmesi; simge hızındaki tasarım değeri P_c = 0,81 P_sat.
- Tasarım değerlerinin oranı 2,23 dB. Bu değer zarfı her an sabit sayar; simge hızı modelinin varsayımı budur.
- Sızıntısı ölçülen darbe biçimlendirilmiş sinyallerin ortalama çıkış gücü doymaya göre −3,14 dB (Gauss) ve −1,30 dB (simge anlarında sabit zarf). Oran: **1,84 dB**. Güç ölçerin göstereceği oran budur.
- İki oran aynı sinyallere ve aynı sürüşlere aittir. Yükseltecin, darbenin ve sınırın özelliğidir; ön kodlayıcıya bağlı değildir.
- Ayarlama: D2, D3 ve D4 darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerine göre ayarlanır. Aynı hedef için yapılan tasarımların ölçülen SINDR değerleri ayarlamanın 0,1 dB'lik penceresi içinde eşittir; 321 noktanın 37 tanesi hedefini bundan fazla aşıyor (D2: 37). Ayar ölçümünde en küçük SINDR ile hedef arasındaki fark −0,01 ile +17,39 dB arasında (321 nokta, DC sınırlılar dahil). Pencerenin üstünde kalan noktaların 37 tanesinde tasarımı artık SINDR nişanı belirlemiyor; nişanı düşürmek noktayı hedefe geri getirmez (EVM kuralının bağladığı D2 noktası: 37; D2'nin hatasını yalnızca daha büyük geri çekilme ya da pay düşürür). Aynı hedefteki bir karşılaştırmada pencere içindeki bir SINDR farkının yol açacağı aydınlatma farkı ayırt edilemez (bu cephelerde en çok 0,57 dB); hedefini bundan fazla aşan nokta başka bir SINDR değerindedir. Cepheler ise hedefte değil, ulaşılan eşit hızda karşılaştırılır; hedefini aşan nokta kendi cephesi boyunca kayar. EVM sınırının saklanan tasarımı belirlediği yerde ayarlama kuralın en çok %3 altında bitebilir; bunun karşılığı bu cephelerde en çok 0,14 dB aydınlatmadır ve tasarımlar arasında bu büyüklükteki farklar ayırt edilemez. 321 noktanın 3 tanesinde EVM kuralı bağlıyor, ama saklanan tasarım kuralın %3'ten fazla altında: ya sınır o tasarımı belirlemiyor ya da tasarım bütçesi bitti (hedef, parantezde ölçülen değer): 8 × 8, 45° hücre, Rapp s = 2, K = 4, D4: −24,13 dB (%16,9); 8 × 8, nadir hücre, sabit terminaller, Rapp s = 2, K = 4, D4: 13,71 dB (%14,9); 8 × 8, nadir hücre, Rapp s = 2, K = 2, D4: −0,80 dB (%15,8). Nokta başına tasarım sayısı: 1 ile 13. D2 ve D3 için darbe biçimlendirmeden sonra gösterilen değerler daha kısa bir bloktandır; oradaki en küçük SINDR ayarlanandan 0,40 dB'ye kadar farklı.
- Ayarlama penceresinin dışında biten tasarım: 321 noktanın 2 tanesi. Oralarda aynı türden daha iyi bir tasarım bulunabilir.
- D2, D3'ün adaylarından biridir; 111 D3 noktasının 18 tanesi aynı noktanın D2 tasarımıdır.
- Darbe biçimlendirmeden sonra SINDR hedefini tutan tasarımı bütçe içinde bulunmayan hedef sayısı. D2: 9; D3: 10; D4: 12; D2 (DC yükü ≤ 0,45): 2; D3 (DC yükü ≤ 0,45): 2; D2 (DC yükü ≤ 0,6): 3; D3 (DC yükü ≤ 0,6): 4.
- Kendi simge hızı modelinin koşullarını bile tutan tasarımı bulunmayan hedef sayısı. D4 (DC yükü ≤ 0,45): 12; D4 (DC yükü ≤ 0,6): 10; D2 (DC yükü ≤ 0,45): 6; D3 (DC yükü ≤ 0,45): 6; D2: 3; D2 (DC yükü ≤ 0,6): 1; D3: 2.
- İzin verilen genlikte bütçe içinde kabul edilebilir D4 tasarımı bulunmayan, daha düşük genlikte saklanan noktalar (hedef, parantezde genliğin payı). 8 × 8, 45° hücre, Rapp s = 2, K = 4, D4: −24,13 dB (0,95); 8 × 8, nadir hücre, Rapp s = 2, K = 4, D4: −14,79 dB (0,95); 8 × 8, nadir hücre, sabit terminaller, Rapp s = 2, K = 4, D4: −6,29 dB (0,95); 8 × 8, nadir hücre, Rapp s = 2, K = 7, D4: −12,13 dB (0,925). Denenen bir üst genlik çıkış gücünde 0,23 dB yukarıdadır; D4 orada ancak bu adım kadar çözünürlükle bilinir.
- 99 D4 noktasının 3 tanesinde blok çözücüsü bir blokta kendi nişanını ya da sınırını tutturamadı. Bunlar ayarlamanın düğmeleridir, koşul değildir; noktalar ölçülen değerleriyle kabul edilebilir.
- Rapp s = 3 için tasarım değerleri: P_g = 0,52, P_c = 0,89, oran 2,33 dB.
- Güven: sürüş sınırları zaman bölgesinde, darbe biçimlendirilmiş sinyalin sızıntı oranı ve maske payı ölçülerek bulunur (`study.drive_limits`). Tek bir yükselteç ve bir spektrum ölçümüyle sınanabilecek olan, darbe biçimlendirilmiş sinyallerin oranıdır (`QUESTIONS.md`, K7).

### B2. Yükselteç-farkında eniyilemenin kazancı (Soru 1)

- Ana durumda D3 − D2: +1,06 / +0,22 / +0,20 dB.
- 8 yayın sınırlı durumda: düşük ve orta hızda en çok 1,42 dB, ortak hız aralığının tamamında en çok 1,54 dB.
- D3'ün D2'nin altında kaldığı nokta sayısı: bu durumlarda 55 noktada 0; ayrı sayılan öbür karşılaştırmalarda Ku bandında 15 noktada 0, Ku bandında DC sınırı altında 16 noktada 0, DC sınırı altında 36 noktada 0, yayın sınırı yokken 20 noktada 0, referans geri çekilme 3 dB iken 10 noktada 0, referans geri çekilme 7 dB iken 11 noktada 0, sınır taramasında 15 noktada 0. D2 aynı hedefte D3'ün adaylarından biridir, bu yüzden D3 orada D2'nin altında olamaz; bu durumlarda 55 noktanın 4 tanesinde D3, D2 tasarımının kendisidir.
- D1g − D2 (aynı sürüş sınırıyla, Gauss sinyalli bir doğrusal tasarımın iki tasarımın da ulaştığı hızlarda kazanabileceği en büyük pay): ana durumda 1,22 / 0,52 / 2,14 dB; 8 durumda orta hızda 0,28 ile 0,88 dB, farkın en büyük olduğu hızda 1,08 ile 5,82 dB.
- Karşılaştırmanın kapsamadığı aralık: ana durumda D1g, D2'nin son noktasından (6,6 dB SINDR) sonra 7,1 dB'ye kadar tasarım veriyor. Daha uzun bir hız aralığı bu sınırla dışlanmıyor.
- EVM kuralının bağladığı noktalar. D2: 55 noktanın 32 tanesinde; D3: 55 noktanın 33 tanesinde.
- D1c ve D1g sınırları bu kuralı bilmez. Kuralın bağladığı yerde tasarımın sınırına uzaklığı kuralın bedelini de içerir.
- Güven: D1g bir önermeye (Önerme 1) dayanır ve her noktada ikili sertifikayla denetlenir (ikili boşluk −2,4 × 10^−6 ile 1,0 × 10^−3 dB arasında; DC sınırı olmayan 246 noktada 0 ihlal).

### B3. Sabit zarf doğrusal tasarımın üstünde (Soru 2)

- Ana durumda, simge hızında D4 − D3: +0,89 / +1,44 / +4,19 dB.
- D4'ün kendi üst sınırına uzaklığı (D1c − D4): 1,51 / 1,48 / 2,42 dB.
- Darbe biçimlendirmeden sonra D4 − D3: +0,53 / +0,94 / +2,66 dB; 8 durumda orta hızda +0,68 ile +2,12 dB. Karşılaştırılacak oran, darbe biçimlendirilmiş sinyallerin güç oranıdır (1,84 dB). Simge hızı modeli sabit zarflı sinyalin gücünü yalnızca simge anlarındaki değeriyle sayar; ölçümde beklenecek olan ikinci değerdir.
- EVM kuralının bağladığı noktalar. D4: 54 noktanın 50 tanesinde.
- EVM kuralını tutan tasarımı bütçe içinde bulunmayan hedef sayısı. D4: 1. Buralarda SINDR hedefini tutan tasarım var, kuralı tutan bulunmadı (tablolarda `EVM`).
- D1c ve D1g sınırları bu kuralı bilmez. Kuralın bağladığı yerde tasarımın sınırına uzaklığı kuralın bedelini de içerir.
- D4'ün hata vektörü büyüklüğü kullanıcılar arası girişimi de sayar, çünkü D4'ün simge akışları yoktur; doğrusal tasarımlarınki saymaz.
- Düşük ve orta hızlarda fark bu oranın en çok 1,31 dB altında. Sapmaya katkısı olabilecekler: bu oranın içermediği EVM kuralı ana durumda bağlıyor (D4: 11 noktanın 11 tanesinde); D4 1 noktada izin verilen genliğin altında gönderiyor. Ters yönde etkileyenler: kural ana durumda bağlıyor (D3: 11 noktanın 6 tanesinde).
- Bedeli: blok başına dışbükey olmayan eniyileme, bloğun bütün simgelerini önceden bilme, CP-OFDM ile uyumsuzluk, aynı donanımda daha yüksek DC tüketimi.

### B4. Kırpma ve süzme eklenmiş doğrusal tasarım (D2c)

- Ana durumda D2c − D3 (dalga biçimi düzeyinde): −0,99 / −0,20 / +2,10 dB.
- Ana durumda D4 − D2c: +1,52 / +1,14 / +0,52 dB. Ortak hız aralığının tamamında en küçük +0,52, en büyük +1,52 dB. **İki cephe birbirine 1,53 dB içinde.**
- D2c'nin hesaplandığı 4 yayın sınırlı durumda orta hızda: D2c − D3 −0,46 ile −0,05 dB; D4 − D2c +0,89 ile +1,40 dB.
- 8 × 8, nadir hücre, sabit terminaller, Rapp s = 2, K = 4: D4 − D2c +1,36 / +1,40 / +3,07 dB; ortak aralıkta en büyük +3,07 dB.
- 8 × 8, nadir hücre, Rapp s = 3, K = 4: D4 − D2c +1,35 / +1,13 / +0,91 dB; ortak aralıkta en büyük +1,36 dB.
- 8 × 8, nadir hücre, yumuşak sınırlayıcı, K = 4: D4 − D2c +1,16 / +0,89 / +0,65 dB; ortak aralıkta en büyük +1,16 dB.
- Yorum: sabit zarfın adil rakibi D2 değil, tepe azaltması yapılmış doğrusal tasarımdır.
- Uyarılar. (1) D2c tasarım payı, kırpma düzeyi ve sürüş üzerinde bir aramadır. Arama bir simge bloğunda yapılır; nokta ikinci bir blokta kabul edilir ve o ikinci bloktan raporlanır, yani raporlanan blok seçime katılır. 31 noktadan 31 tanesi ikinci blokta geçti. Raporlama bloğunda 31 noktadan 0 tanesi sızıntı oranı kuralının altında okunuyor, 0 tanesi SINDR hedefini kaçırıyor. Eksiklerin büyüklüğü ve bedeli Bölüm 4'te. (2) Karşılaştırma hedefte değil, ulaşılan hızdadır: SINDR hedefini kaçıran nokta ulaştığı hızda çizilir. (3) Bir D2c noktasının aydınlatması bloktan bloğa 0,06 dB'ye kadar değişiyor; bu büyüklükteki farklar ayırt edilemez.
- Bakılacak yer: `RESULTS.md`, D2c için seçilen çalışma noktaları ve arama sağlığı tabloları; `fig_fronts_shaped.png` (içi boş işaret: SINDR hedefini ya da EVM kuralını kaçıran, sızıntı oranı ya da yayın maskesi kuralının ne kadar az olursa olsun altında okunan, ya da bir kural için ölçülmüş değeri olmayan nokta).

### B5. Eşit DC güç

- Yükselteçler sabit, ortalama DC yükü en çok 0,60, simge hızı: D4 − D3 = −1,75 / −2,10 / −3,07 dB; D3 − D2 orta hızda +0,04 dB.
- Yükselteçler sabit, ortalama DC yükü en çok 0,60, darbe biçimlendirmeden sonra: D4 − D3 = −1,77 / −2,26 / −3,36 dB; D3 − D2 orta hızda +0,04 dB.
- Aynı DC sınırında D2c − D3 (dalga biçimi düzeyinde): −0,43 / −0,04 / +0,03 dB.
- Yükselteçler sabit, ortalama DC yükü en çok 0,45, simge hızı: D4 − D3 = −1,96 / −2,42 / −3,09 dB; D3 − D2 orta hızda +0,11 dB.
- Yükselteçler sabit, ortalama DC yükü en çok 0,45, darbe biçimlendirmeden sonra: D4 − D3 = −1,86 / −2,41 / −3,14 dB; D3 − D2 orta hızda +0,12 dB.
- Aynı DC sınırında D2c − D3 (dalga biçimi düzeyinde): +0,01 / −0,12 / −0,12 dB.
- EVM kuralının bağladığı noktalar. D2 (DC yükü ≤ 0,6): 10 noktanın 4 tanesinde; D3 (DC yükü ≤ 0,6): 10 noktanın 5 tanesinde; D4 (DC yükü ≤ 0,6): 7 noktanın 7 tanesinde; D2 (DC yükü ≤ 0,45): 7 noktanın 2 tanesinde; D3 (DC yükü ≤ 0,45): 7 noktanın 2 tanesinde; D4 (DC yükü ≤ 0,45): 5 noktanın 5 tanesinde.
- EVM kuralını tutan tasarımı bütçe içinde bulunmayan hedef sayısı. D4 (DC yükü ≤ 0,45): 1. Buralarda SINDR hedefini tutan tasarım var, kuralı tutan bulunmadı (tablolarda `EVM`).
- D4'ün hata vektörü büyüklüğü kullanıcılar arası girişimi de sayar, çünkü D4'ün simge akışları yoktur; doğrusal tasarımlarınki saymaz.
- Birim DC güç başına aydınlatma, darbe biçimlendirmeden sonra, düşük / orta hız: D4 − D3 = −0,65 / −0,19 dB.
- Yükselteçler yeniden boyutlanırsa, gürültüyle sınırlı bağlantı için kestirim, düşük / orta hız: D4 − D3 = −0,65 / −0,47 dB.
- Birinci ölçüt yalnızca aydınlatmayı ölçekler; yeniden boyutlanmış yükselteç karşılaştırması değildir. İkincisi kullanıcıların SINDR değerini de aynı oranda ölçekler. Buradaki bağlantılar ne yalnız gürültüyle ne yalnız girişimle sınırlı; gerçek değer ikisinin arasındadır. Hız arttıkça ikisi ayrışıyor; yüksek hız için ne değer ne işaret veriyoruz. Bunun için yeniden boyutlanmış yükselteçlerle bir tasarım koşusu gerekir.
- Yorum: B sınıfı yasada DC güç zarfın ortalamasını, yayılan güç karesinin ortalamasını izler; aynı DC güçte dalgalı zarf daha çok güç yayar.
- Hangi tanımın geçerli olduğu bir faydalı yük sorusudur: `QUESTIONS.md`, K3.

### B6. Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor

- SINDR hedefi 3 dB, ana durum, simge hızı: D4 − D3 sınır yokken +0,64 dB, 16 dB sınırında +1,28 dB, 18 dB sınırında +1,34 dB, 21 dB sınırında +1,38 dB, 24 dB sınırında +1,40 dB, 27 dB sınırında +2,07 dB, 30 dB sınırında +2,86 dB.
- D2: 35 dB sınırında yapılan tasarımların hiçbiri darbe biçimlendirmeden sonra hedefi tutmadı.
- D3: 35 dB sınırında yapılan tasarımların hiçbiri darbe biçimlendirmeden sonra hedefi tutmadı.
- EVM kuralının bağladığı noktalar. D2: 13 noktanın 7 tanesinde; D3: 13 noktanın 7 tanesinde; D4: 14 noktanın 14 tanesinde.
- D1c ve D1g sınırları bu kuralı bilmez. Kuralın bağladığı yerde tasarımın sınırına uzaklığı kuralın bedelini de içerir.
- D4'ün hata vektörü büyüklüğü kullanıcılar arası girişimi de sayar, çünkü D4'ün simge akışları yoktur; doğrusal tasarımlarınki saymaz.
- Ayarlama: D2, D3 ve D4 darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerine göre ayarlanır. Aynı hedef için yapılan tasarımların ölçülen SINDR değerleri ayarlamanın 0,1 dB'lik penceresi içinde eşittir; 46 noktanın 4 tanesi hedefini bundan fazla aşıyor (D2: 4). Ayar ölçümünde en küçük SINDR ile hedef arasındaki fark −0,01 ile +2,41 dB arasında (46 nokta). Pencerenin üstünde kalan noktaların 4 tanesinde tasarımı artık SINDR nişanı belirlemiyor; nişanı düşürmek noktayı hedefe geri getirmez (EVM kuralının bağladığı D2 noktası: 4; D2'nin hatasını yalnızca daha büyük geri çekilme ya da pay düşürür). Aynı hedefteki bir karşılaştırmada pencere içindeki bir SINDR farkının yol açacağı aydınlatma farkı ayırt edilemez; hedefini bundan fazla aşan nokta başka bir SINDR değerindedir. Nokta başına tasarım sayısı: 1 ile 11. D2 ve D3 için darbe biçimlendirmeden sonra gösterilen değerler daha kısa bir bloktandır; oradaki en küçük SINDR ayarlanandan 0,08 dB'ye kadar farklı.
- D2, D3'ün adaylarından biridir; 15 D3 noktasının 5 tanesi aynı noktanın D2 tasarımıdır.
- Darbe biçimlendirmeden sonra SINDR hedefini tutan tasarımı bütçe içinde bulunmayan hedef sayısı. D2: 1; D3: 1.
- İzin verilen genlikte bütçe içinde kabul edilebilir D4 tasarımı bulunmayan, daha düşük genlikte saklanan noktalar (hedef, parantezde genliğin payı). sınır taraması, 16 dB sınırı, D4: −3,00 dB (0,95); sınır taraması, 18 dB sınırı, D4: −3,00 dB (0,95). Denenen bir üst genlik çıkış gücünde 0,23 dB yukarıdadır; D4 orada ancak bu adım kadar çözünürlükle bilinir.
- 8 × 8, nadir hücre, Rapp s = 2, K = 4, yayın sınırı yok: D3 − D2 0,00 / 0,00 / +0,32 dB, ortak aralıkta en çok 0,33 dB; D1g − D2 orta hızda 0,86, en çok 3,99 dB.
- 8 × 8, nadir hücre, sabit terminaller, Rapp s = 2, K = 4, yayın sınırı yok: D3 − D2 0,00 / +0,56 / +0,22 dB, ortak aralıkta en çok 0,82 dB; D1g − D2 orta hızda 1,76, en çok 6,86 dB.
- Yayın sınırı yokken D1g ile D2 arasında kalan yerin ne kadarının gerçek olduğu bu deneylerle ayırt edilemiyor: sınır yükselteç sert sürüldüğünde gevşek olabilir (bozulmayı yok sayar) ya da D3 zayıf bir durağan noktada kalıyor olabilir.

### B7. İkinci durum: Ku bandı

- Kurallar: en az 16 dB komşu kanal sızıntı oranı, bant dışı yayın maskesi ve her kullanıcıda en çok %17,5 hata vektörü büyüklüğü (EVM). Bu durumun sayıları S bandı cümlelerinin hiçbirine girmez.
- Sürüşü durduran kural (Rapp s = 2 deneme sinyalleri): Gauss sinyalde sızıntı oranı (+9,81 dB sürüş), sabit zarfta yayın maskesi (+9,55 dB).
- İzinli çıkış güçlerinin oranı: tasarım değeri 0,38 dB, darbe biçimlendirilmiş sinyallerde 0,26 dB.
- 8 × 8, Ku bandı, nadir hücre, Rapp s = 2, K = 4, düşük / orta hız: D3 − D2 +1,40 / +1,17 dB; darbe biçimlendirmeden sonra D4 − D3 +0,40 / +0,73 dB, D4 − D2c +1,70 / +1,79 dB.
- 8 × 8, Ku bandı, nadir hücre, Rapp s = 3, K = 4, düşük / orta hız: D3 − D2 +1,22 / +0,92 dB; darbe biçimlendirmeden sonra D4 − D3 +0,30 / +0,74 dB, D4 − D2c +1,42 / +1,57 dB.
- EVM kuralının bağladığı noktalar. D2: 15 noktanın 13 tanesinde; D3: 15 noktanın 13 tanesinde; D4: 16 noktanın 16 tanesinde.
- D1c ve D1g sınırları bu kuralı bilmez. Kuralın bağladığı yerde tasarımın sınırına uzaklığı kuralın bedelini de içerir.
- D4'ün hata vektörü büyüklüğü kullanıcılar arası girişimi de sayar, çünkü D4'ün simge akışları yoktur; doğrusal tasarımlarınki saymaz.
- Ayarlama: D2, D3 ve D4 darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerine göre ayarlanır. Aynı hedef için yapılan tasarımların ölçülen SINDR değerleri ayarlamanın 0,1 dB'lik penceresi içinde eşittir; 90 noktanın 11 tanesi hedefini bundan fazla aşıyor (D2: 11). Ayar ölçümünde en küçük SINDR ile hedef arasındaki fark −0,01 ile +9,89 dB arasında (90 nokta, DC sınırlılar dahil). Pencerenin üstünde kalan noktaların 11 tanesinde tasarımı artık SINDR nişanı belirlemiyor; nişanı düşürmek noktayı hedefe geri getirmez (EVM kuralının bağladığı D2 noktası: 11; D2'nin hatasını yalnızca daha büyük geri çekilme ya da pay düşürür). Aynı hedefteki bir karşılaştırmada pencere içindeki bir SINDR farkının yol açacağı aydınlatma farkı ayırt edilemez (bu cephelerde en çok 0,24 dB); hedefini bundan fazla aşan nokta başka bir SINDR değerindedir. Cepheler ise hedefte değil, ulaşılan eşit hızda karşılaştırılır; hedefini aşan nokta kendi cephesi boyunca kayar. EVM sınırının saklanan tasarımı belirlediği yerde ayarlama kuralın en çok %3 altında bitebilir; bunun karşılığı bu cephelerde en çok 0,56 dB aydınlatmadır ve tasarımlar arasında bu büyüklükteki farklar ayırt edilemez. 90 noktanın 1 tanesinde EVM kuralı bağlıyor, ama saklanan tasarım kuralın %3'ten fazla altında: ya sınır o tasarımı belirlemiyor ya da tasarım bütçesi bitti (hedef, parantezde ölçülen değer): 8 × 8, Ku bandı, nadir hücre, Rapp s = 2, K = 4, D4: 10,94 dB (%12,9). Nokta başına tasarım sayısı: 1 ile 12. D2 ve D3 için darbe biçimlendirmeden sonra gösterilen değerler daha kısa bir bloktandır; oradaki en küçük SINDR ayarlanandan 0,13 dB'ye kadar farklı.
- D2, D3'ün adaylarından biridir; 31 D3 noktasının 4 tanesi aynı noktanın D2 tasarımıdır.
- Darbe biçimlendirmeden sonra SINDR hedefini tutan tasarımı bütçe içinde bulunmayan hedef sayısı. D2 (DC yükü ≤ 0,45): 1; D3 (DC yükü ≤ 0,45): 1; D2 (DC yükü ≤ 0,6): 2; D3 (DC yükü ≤ 0,6): 2; D2: 2; D3: 2.
- Kendi simge hızı modelinin koşullarını bile tutan tasarımı bulunmayan hedef sayısı. D4 (DC yükü ≤ 0,45): 7; D4 (DC yükü ≤ 0,6): 5; D2 (DC yükü ≤ 0,45): 4; D3 (DC yükü ≤ 0,45): 4; D2: 1; D3: 1; D4: 2; D2 (DC yükü ≤ 0,6): 1; D3 (DC yükü ≤ 0,6): 1.
- İzin verilen genlikte bütçe içinde kabul edilebilir D4 tasarımı bulunmayan, daha düşük genlikte saklanan noktalar (hedef, parantezde genliğin payı). 8 × 8, Ku bandı, nadir hücre, Rapp s = 2, K = 4, D4: −9,56 dB (0,9), −4,56 dB (0,9), −0,56 dB (0,95), 2,44 dB (0,975); 8 × 8, Ku bandı, nadir hücre, Rapp s = 3, K = 4, D4: −4,54 dB (0,95), 2,46 dB (0,975). Denenen bir üst genlik çıkış gücünde 0,22 ile 0,24 dB yukarıdadır; D4 orada ancak bu adım kadar çözünürlükle bilinir.
- 28 D4 noktasının 1 tanesinde blok çözücüsü bir blokta kendi nişanını ya da sınırını tutturamadı. Bunlar ayarlamanın düğmeleridir, koşul değildir; noktalar ölçülen değerleriyle kabul edilebilir.

### B8. Doyma gücüne duyarlılık

- Doyma gücünün kaynağı yok: 3GPP EIRP değerinin doymanın ne kadar altında yayıldığı varsayımından gelir. Ana durum başka referans geri çekilmelerle yinelendi; sürüş sınırları değişmez.
- 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 3 dB (1,96 W), düşük / orta hız: D3 − D2 +1,14 / +0,22 dB; darbe biçimlendirmeden sonra D4 − D3 +0,53 / +0,93 dB. Bu durum kendi varsayımıyla 0,13 dB çelişiyor: sürüş sınırları Gauss sinyalden referans geri çekilmeden fazlasını istiyor.
- 8 × 8, nadir hücre, Rapp s = 2, K = 4 (3,10 W), düşük / orta hız: D3 − D2 +1,06 / +0,22 dB; darbe biçimlendirmeden sonra D4 − D3 +0,53 / +0,94 dB.
- 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 7 dB (4,91 W), düşük / orta hız: D3 − D2 +1,00 / +0,27 dB; darbe biçimlendirmeden sonra D4 − D3 +0,54 / +0,96 dB.
- EVM kuralının bağladığı noktalar. D2: 32 noktanın 18 tanesinde; D3: 32 noktanın 18 tanesinde; D4: 33 noktanın 33 tanesinde.
- D4'ün hata vektörü büyüklüğü kullanıcılar arası girişimi de sayar, çünkü D4'ün simge akışları yoktur; doğrusal tasarımlarınki saymaz.
- Ayarlama: D2, D3 ve D4 darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerine göre ayarlanır. Aynı hedef için yapılan tasarımların ölçülen SINDR değerleri ayarlamanın 0,1 dB'lik penceresi içinde eşittir; 64 noktanın 12 tanesi hedefini bundan fazla aşıyor (D2: 12). Ayar ölçümünde en küçük SINDR ile hedef arasındaki fark +0,01 ile +14,98 dB arasında (64 nokta). Pencerenin üstünde kalan noktaların 12 tanesinde tasarımı artık SINDR nişanı belirlemiyor; nişanı düşürmek noktayı hedefe geri getirmez (EVM kuralının bağladığı D2 noktası: 12; D2'nin hatasını yalnızca daha büyük geri çekilme ya da pay düşürür). Aynı hedefteki bir karşılaştırmada pencere içindeki bir SINDR farkının yol açacağı aydınlatma farkı ayırt edilemez (bu cephelerde en çok 0,24 dB); hedefini bundan fazla aşan nokta başka bir SINDR değerindedir. Cepheler ise hedefte değil, ulaşılan eşit hızda karşılaştırılır; hedefini aşan nokta kendi cephesi boyunca kayar. EVM sınırının saklanan tasarımı belirlediği yerde ayarlama kuralın en çok %3 altında bitebilir; bunun karşılığı bu cephelerde en çok 0,12 dB aydınlatmadır ve tasarımlar arasında bu büyüklükteki farklar ayırt edilemez. 64 noktanın 2 tanesinde EVM kuralı bağlıyor, ama saklanan tasarım kuralın %3'ten fazla altında: ya sınır o tasarımı belirlemiyor ya da tasarım bütçesi bitti (hedef, parantezde ölçülen değer): 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 3 dB, D4: 4,89 dB (%16,5); 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 7 dB, D4: 8,32 dB (%16,9). Nokta başına tasarım sayısı: 1 ile 10. D2 ve D3 için darbe biçimlendirmeden sonra gösterilen değerler daha kısa bir bloktandır; oradaki en küçük SINDR ayarlanandan 0,07 dB'ye kadar farklı.
- Ayarlama penceresinin dışında biten tasarım: 64 noktanın 1 tanesi. Oralarda aynı türden daha iyi bir tasarım bulunabilir.
- D2, D3'ün adaylarından biridir; 21 D3 noktasının 4 tanesi aynı noktanın D2 tasarımıdır.
- Darbe biçimlendirmeden sonra SINDR hedefini tutan tasarımı bütçe içinde bulunmayan hedef sayısı. D2: 3; D3: 3; D4: 2.
- İzin verilen genlikte bütçe içinde kabul edilebilir D4 tasarımı bulunmayan, daha düşük genlikte saklanan noktalar (hedef, parantezde genliğin payı). 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 3 dB, D4: −16,51 dB (0,95); 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 7 dB, D4: −13,08 dB (0,95). Denenen bir üst genlik çıkış gücünde 0,23 dB yukarıdadır; D4 orada ancak bu adım kadar çözünürlükle bilinir.
- 22 D4 noktasının 2 tanesinde blok çözücüsü bir blokta kendi nişanını ya da sınırını tutturamadı. Bunlar ayarlamanın düğmeleridir, koşul değildir; noktalar ölçülen değerleriyle kabul edilebilir.

## 3. İki sorunun yanıtı

- **Soru 1** (yükselteç-farkında tasarım ne kazandırır?): yayın sınırı altında, hesaplanan 8 durumda, düşük ve orta hızlarda en çok 1,42 dB; sertifikalı sınıra göre orta hızda en çok 0,89 dB kazanılabilir (D1g, EVM kuralını bilmez; kural buradaki hedeflerin bir kısmında bağladığı için bu uzaklık kuralın bedelini de içerir). Ortak hız aralığının tamamında bu pay en çok 5,82 dB; hız aralığının uzaması dışlanmıyor. Yayın sınırı yokken D3 en çok 0,82 dB kazandırıyor. Ku bandında iki tasarım ana durumdakinden daha ayrık; D3 − D2, düşük / orta hız, simge hızı modelinde: 8 × 8, Ku bandı, nadir hücre, Rapp s = 2, K = 4: +1,40 / +1,17 dB; 8 × 8, Ku bandı, nadir hücre, Rapp s = 3, K = 4: +1,22 / +0,92 dB.
- **Soru 2** (sabit zarf doğrusal tasarımdan iyi mi?): aynı donanımda ve aynı yayın sınırında, hesaplanan durumlarda evet; darbe biçimlendirmeden sonra ana durumda orta hızda +0,94 dB. Kırpma ve süzme eklenmiş doğrusal tasarım ana durumda D4'e 1,53 dB içinde kalıyor; öbür durumlarda fark hıza ve duruma bağlı (B4).

## 4. Ne kadar güvenilir

- Saklanan çalışma noktası (bütün durumlar): 145. Tutarsızlık sayısı: 0. DC sınırı olmayan 374 D2, D3 ve D4 noktası D1c ile, 246 D2 ve D3 noktası D1g ile karşılaştırıldı; sınırın üstünde kalan 0. DC sınırlı 141 nokta ayrı sayıldı; orada sınır gevşektir, çünkü DC sınırını bilmez.
- Çözücünün bulduğu bütün noktaların ortak değerlendiricide reddedildiği D3 hedefi: 12 / 217.
- Arama sağlığı (`RESULTS.md`): bütün durumlarda 20 kayıt. 24 dB sınırlı, referans doyma güçlü S bandı durumlarında 0 hedefte nokta eksik, oysa başka bir sonuç noktanın var olduğunu gösteriyor; 67 D2c noktasından 0 tanesi raporlama bloğunda hedefi ya da bir yayın kuralını kaçırıyor; 0 tanesi arama aralığının ucunda. Bunlar aramadan gelir, tasarımın özelliği sayılmaz.
- DC sınırı olmayan ve yeterince noktası bulunan 21 S bandı cephesinde, saklanan noktalarda, aynı tasarımın iki çalışma noktası arasında zaman paylaşımı en çok 0,13 dB kazandırıyor.
- Yayın kurallarına göre okumalar: sürüş sınırları uzun deneme sinyallerinin sızıntı oranını ve maskeyi tutmasını sağlar; saklanan tasarımlar ise kısa olan raporlama bloğunda okunur ve okuma düzeltilmez. DC sınırı olmayan 342 tasarımın 107 tanesi bu iki kuraldan birinin altında okunuyor. Bedel, aynı ailenin deneme sinyalinde, eksiği kazanana kadar sürüşü düşürmenin yaklaşık çıkış gücü kaybıdır. Bedellerin hepsi 0,5 dB'nin altında; tespit raporunun iki tasarımı sıralamak için aradığı en küçük fark budur.
  - 8 × 8, 45° hücre, Rapp s = 2, K = 4: 30 tasarımın 10 tanesi; en büyük eksik 0,04 dB (D4, sızıntı oranı, hedef −12,13 dB), en büyük bedel 0,01 dB çıkış gücü.
  - 8 × 8, nadir hücre, Rapp s = 2, K = 4: 44 tasarımın 17 tanesi; en büyük eksik 0,08 dB (D3, sızıntı oranı, hedef −5,79 dB), en büyük bedel 0,03 dB çıkış gücü.
  - 8 × 8, nadir hücre, sabit terminaller, Rapp s = 2, K = 4: 40 tasarımın 19 tanesi; en büyük eksik 0,10 dB (D3, sızıntı oranı, hedef 2,71 dB), en büyük bedel 0,04 dB çıkış gücü.
  - 8 × 8, nadir hücre, Rapp s = 3, K = 4: 20 tasarımın 7 tanesi; en büyük eksik 0,03 dB (D4, sızıntı oranı, hedef −2,46 dB), en büyük bedel 0,01 dB çıkış gücü.
  - 8 × 8, nadir hücre, yumuşak sınırlayıcı, K = 4: 20 tasarımın 0 tanesi.
  - 8 × 8, nadir hücre, Rapp s = 2, K = 2: 17 tasarımın 8 tanesi; en büyük eksik 0,38 dB (D4, sızıntı oranı, hedef −7,80 dB), en büyük bedel 0,09 dB çıkış gücü.
  - 8 × 8, nadir hücre, Rapp s = 2, K = 7: 15 tasarımın 2 tanesi; en büyük eksik 0,11 dB (D4, sızıntı oranı, hedef −5,13 dB), en büyük bedel 0,03 dB çıkış gücü.
  - 16 × 16, nadir hücre, Rapp s = 2, K = 4: 9 tasarımın 0 tanesi.
  - 8 × 8, Ku bandı, nadir hücre, Rapp s = 2, K = 4: 41 tasarımın 7 tanesi; en büyük eksik 0,35 dB (D4, yayın maskesi, hedef 4,44 dB), en büyük bedel 0,05 dB çıkış gücü.
  - 8 × 8, Ku bandı, nadir hücre, Rapp s = 3, K = 4: 20 tasarımın 3 tanesi; en büyük eksik 0,30 dB (D4, yayın maskesi, hedef 5,96 dB), en büyük bedel 0,03 dB çıkış gücü.
  - 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 3 dB: 42 tasarımın 15 tanesi; en büyük eksik 0,09 dB (D3, sızıntı oranı, hedef −11,51 dB), en büyük bedel 0,03 dB çıkış gücü.
  - 8 × 8, nadir hücre, Rapp s = 2, K = 4, referans geri çekilme 7 dB: 44 tasarımın 19 tanesi; en büyük eksik 0,09 dB (D3, sızıntı oranı, hedef −4,08 dB), en büyük bedel 0,04 dB çıkış gücü.
- Doğrusal tasarımların analitik SINDR değeri zaman bölgesi benzetimiyle 0,01 dB içinde örtüşüyor (2 çalışma noktası).
- Testler, kasıtlı hata denemesi ve D2 aramasının yoğun ızgarayla karşılaştırması: `docs/c3/VALIDATION.md`.
- D3 ve D4 birkaç başlangıçtan bulunan durağan noktalardır; küresel en iyi oldukları gösterilmedi. D3 için D1g, D4 için D1c, aynı hızda daha iyi bir eniyileyicinin kazanabileceğini sınırlar.

## 5. Gösterilmeyenler

- Algılama başarımı: yalnızca bir yöne gönderilen güç ölçüldü; alıcı, parazit yankı, tespit ya da kestirim yok.
- Bellekli ya da faz bozulmalı yükselteç; ön bozma; elemanlar arası farklar ve arızalı eleman.
- CP-OFDM; sabit zarflı sinyalin dalga biçimi düzeyinde tasarımı.
- Yeniden boyutlanmış yükselteçlerle tasarım: eşit DC güçteki o karşılaştırma bir kestirimdir.
- Donanım ölçümü.
- Literatürde aynı sorunun çalışılmadığı: tarama ön düzeydedir, özgünlük iddiası yoktur.

## 6. Önceki çalışmayla ilişki

Mollén, Larsson ve Eriksson (2016), karasal büyük ölçekli MIMO'da, Rapp yükselteç, B sınıfı tüketim yasası ve çok daha sıkı bir yayın sınırıyla (−45 dB) sabit zarflı ve doğrusal ön kodlamanın tükettiği gücü yaklaşık eşit bulur. Buradaki karşılaştırmalar düşük / orta hızda sabit donanım ve DC sınırıyla −1,77 / −2,26 dB, yeniden boyutlanmış yükselteçler için iki kestirimle −0,65 / −0,47 ile −0,19 dB veriyor. Onların düzenini yeniden üretmedik ve onların tüketilen güç tanımı bizimkinden farklı; bu yüzden buradaki sonuç onların bulgusunu ne doğrular ne çürütür. Makalenin yalnızca bir kısmı okundu; tam metin okunmadan atıf yapılmamalı.

## 7. Beklenenle fark

Çalışmaya, yükselteç modelini eniyilemeye katmanın belirgin bir kazanç vereceği beklentisiyle başladık. Karşılaştırma adil kurulunca (temel çizgi geri çekilmesini ve payını seçebiliyor, sürüş yayın sınırıyla sınırlı, üst sınır aynı çıkış gücünde) kazanç düşük ve orta hızlarda en çok 1,42 dB oldu. Elde kalan: ortak bir model, sertifikalı bir üst sınır ve hangi inceliğin ne kadar kazandırdığının sayısal yanıtı. Bunun tez için yeterli olup olmadığı `QUESTIONS.md` içindeki K1 kararıdır.
