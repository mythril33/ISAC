# C3 — Sonuçların yorumu

> **Bu dosya nasıl üretildi.** Sayıların tamamı `scripts/c3_notes.py` tarafından `results/c3/summary.json` dosyasından alınır; elle yazılmış sayı yoktur. Çevresindeki cümleler asistanın yorumudur. Aday ve danışman bu yorumu henüz kontrol etmedi; bağımsız bir inceleme de yapılamadı (`docs/c3/VALIDATION.md`, Bölüm 4).

Tablolar ve şekiller: `RESULTS.md`. Tanımlar: `docs/c3/FORMULATION.md`. Sorular ve kontrol listesi: `docs/c3/QUESTIONS.md`.

Bütün farklar desibel cinsindendir ve **eşit en düşük kullanıcı hızında** algılama yönündeki aydınlatma farkıdır. Üçlü değerler sırasıyla iki tasarımın birlikte ulaştığı en düşük, orta ve en yüksek hız içindir. “Ana durum”: 8 × 8 dizi, dört elde taşınır kullanıcı, nadir hücre, Rapp yükselteç (s = 2), 24 dB sızıntı sınırı.

## 1. Tek paragrafta

Yayın sınırı altında belirleyici olan ön kodlayıcının inceliği değil, sinyal ailesinin yükselteçten çıkarmasına izin verilen güçtür. Yükselteç modelini eniyilemeye katan doğrusal tasarım (D3), iyi ayarlanmış sıradan tasarıma (D2) göre en çok 0,01 dB kazandırıyor (düşük ve orta hız, sekiz durum) ve sertifikalı bir üst sınır (D1g) bunun eniyileyicinin değil problemin özelliği olduğunu gösteriyor. Sabit zarflı gönderim (D4) darbe biçimlendirmeden sonra orta hızda yaklaşık 2,0 dB daha fazla aydınlatma veriyor; bu fark izinli çıkış gücü oranından (2,37 dB) geliyor ve sert kırpma ile süzme eklenmiş sıradan bir doğrusal tasarım (D2c) düşük ve orta hızlarda aynı sonuca ulaşıyor. Eşit DC güçte sonucun işareti, “eşit”in tanımına bağlı. Sonuç başta umduğumuzdan zayıf, ama daha sağlam temelli.

## 2. Bulgular

### B1. Aynı yayın sınırı iki sinyal ailesine farklı çıkış gücü bırakıyor

- Gauss benzeri sinyal (D2, D3): sürüş en çok −1,52 dB (doyma giriş gücüne göre); eleman başına çıkış gücü P_g = 0,45 P_sat.
- Sabit zarflı sinyal (D4): 1,08 dB çıkış geri çekilmesi; P_c = 0,78 P_sat.
- Oran: **2,37 dB**. Bu sayı yükseltecin, darbenin ve sınırın özelliğidir; ön kodlayıcıya bağlı değildir.
- Rapp s = 3 için: P_g = 0,49, P_c = 0,86, oran 2,48 dB.
- Güven: bu sayılar zaman bölgesinde, darbe biçimlendirilmiş sinyalin sızıntı oranı ölçülerek bulunur (`study.drive_limits`). Tek bir yükselteç ve bir spektrum ölçümüyle sınanabilecek olan sayı budur (`QUESTIONS.md`, K7).

### B2. Yükselteç-farkında eniyileme kazandırmıyor; üst sınır da yer bırakmıyor (Soru 1)

- Ana durumda D3 − D2: 0,00 / 0,00 / 0,00 dB.
- Sekiz yayın sınırlı durumda: düşük ve orta hızda en çok 0,01 dB, en yüksek hızda en çok 0,31 dB. 108 noktanın hiçbirinde D3, D2'nin altında değil.
- D1g − D2 (herhangi bir Gauss sinyalli doğrusal tasarımın kazanabileceği en büyük pay): ana durumda 0,00 / 0,11 / 0,48 dB; sekiz durumda orta hızda 0,08 ile 0,24 dB, en yüksek hızda 0,18 ile 2,78 dB.
- Yorum: 24 dB sızıntı sınırını tutan sürüşte yükselteç Gauss sinyali o kadar az bozuyor ki, bozulmayı yok sayıp geri çekilmesini ve payını iyi seçen tasarım neredeyse hiçbir şey kaybetmiyor. Yüksek hız ucundaki büyük değerler bir cephenin bittiği yeri gösterir, tipik kazancı değil.
- Güven: D1g bir önermeye (Önerme 1) dayanır ve her noktada ikili sertifikayla denetlenir (en büyük ikili boşluk 6,3 × 10^−4 dB; 230 noktada 0 ihlal).

### B3. Sabit zarf üstte; üstünlüğü izinli güç oranı kadar (Soru 2, simge hızı)

- Ana durumda D4 − D3: +2,37 / +2,51 / +3,79 dB. En düşük hızdaki değer izinli güç oranına (2,37 dB) eşit.
- D4'ün kendi üst sınırına uzaklığı (D1c − D4): 0,00 / 0,50 / 2,63 dB.
- Darbe biçimlendirmeden sonra D4 − D3: +2,03 / +2,00 / +2,72 dB; sekiz durumda orta hızda +1,86 ile +2,17 dB. Biçimlendirme sabit zarflı simge dizisine zarf dalgalanması kazandırdığı için üstünlüğün bir kısmı gidiyor.
- Bedeli: blok başına dışbükey olmayan eniyileme, bloğun bütün simgelerini önceden bilme, CP-OFDM ile uyumsuzluk, aynı donanımda daha yüksek DC tüketimi.

### B4. Kırpma ve süzme eklenmiş doğrusal tasarım (D2c)

- Ana durumda D2c − D3 (dalga biçimi düzeyinde): +2,25 / +1,88 / +2,39 dB.
- Ana durumda D4 − D2c: −0,22 / +0,13 / +0,02 dB. **İki cephe birbirine 0,22 dB içinde.**
- D2c'nin hesaplandığı 4 yayın sınırlı durumda orta hızda: D2c − D3 +1,09 ile +1,88 dB; D4 − D2c +0,13 ile +0,78 dB.
- Sabit terminallerle (cephe yüksek hızlara uzanıyor) D4 − D2c: −0,23 / +0,78 / +2,48 dB. D2c düşük hızda D4'ü izliyor, yüksek hızda düz doğrusal tasarıma dönüyor.
- Neden: arama ana durumun 11 noktasından 8 tanesinde ızgarasındaki en sert kırpma düzeyini seçiyor (etkin değerin 6 dB altı). Süzmeden sonra tepe-ortalama oranı yaklaşık 2,1 dB olan bir sinyal kalıyor: doğrusal ön kodlayıcının sinyalinin fazı, neredeyse sabit zarfla. Yani hiçbir eniyileme yapmadan elde edilmiş kaba bir sabit zarflı gönderim. Düşük SINDR hedefleri kırpma bozulmasını kaldırıyor; yüksek hedefler kaldırmıyor.
- Yorum: sabit zarfın adil rakibi D2 değil, tepe azaltması yapılmış doğrusal tasarımdır. Bu bulgu B2'yi tamamlıyor: yalnızca D3'ün yükselteç farkındalığı değil, D4'ün blok düzeyindeki eniyilemesi de, sert kırpma ve süzmenin verdiğinin üstüne az şey ekliyor. Belirleyici olan zarfın biçimi ve onun izin verdiği çıkış gücü.
- Üç uyarı. (1) En sert kırpma düzeyi arama ızgarasının kenarıdır; D2c kırpmanın yapabileceğinin alt kestirimidir. Ana durumun beş hedefinde ızgarayı −12 dB'ye kadar genişleten ayrı bir deneme aydınlatmayı 0,10–0,24 dB artırdı (şekillere girmedi; `VALIDATION.md` Bölüm 3). (2) D2c üç parametreli bir ızgara aramasıdır; bir simge bloğunda kabul edilir, başka bir blokta ölçülüp raporlanır. Raporlama bloğunda 31 D2c noktasından 5 tanesi sızıntı sınırını 0,3 dB'den fazla kaçırıyor (en kötü değer 23,5 dB); hepsi düşük hız ucunda. Bu yüzden düşük hız ucundaki farklar D2c lehine biraz iyimser. (3) Karşılaştırma hedefte değil, ulaşılan hızdadır: raporlama bloğunda SINDR hedefini kaçıran nokta ulaştığı hızda çizilir.
- Bakılacak yer: `RESULTS.md`, “Operating points chosen for D2c” tabloları ve `fig_fronts_shaped.png` (içi boş işaretler sınırı kaçıran noktalardır).

### B5. Eşit DC güçte işaret tanıma bağlı

- Yükselteçler sabit, ortalama DC yükü en çok 0,60: D4 − D3 = −0,66 / −1,21 / −2,30 dB; D3 − D2 orta hızda +0,05 dB.
- Yükselteçler sabit, ortalama DC yükü en çok 0,45: D4 − D3 = −0,89 / −1,78 / −4,04 dB; D3 − D2 orta hızda +0,13 dB.
- Birim DC güç başına aydınlatma (yükselteç tasarıma göre boyutlanır), darbe biçimlendirmeden sonra: D4 − D3 = +0,79 / +0,77 / +1,50 dB.
- Aynı ölçütte D4 − D2c = −0,05 / +0,29 / 0,00 dB.
- Yorum: B sınıfı yasada DC güç zarfın ortalamasını, yayılan güç karesinin ortalamasını izler; aynı DC güçte dalgalı zarf daha çok güç yayar. Sabit donanımda DC sınırı sabit zarfı geri çeker; yükselteç yeniden boyutlandırılabiliyorsa sabit zarf öne geçer. İkinci ölçüt yalnızca kullanıcı bağlantıları alıcı gürültüsüyle sınırlı değilken tamdır.
- Hangi tanımın geçerli olduğu bir faydalı yük sorusudur: `QUESTIONS.md`, K3.

### B6. Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor; sınır yokken D3 biraz kazanıyor

- SINDR hedefi 3 dB, ana durum: D4 − D3 sınır yokken 1,13 dB, 24 dB sınırında 2,89 dB.
- D2 hedefi tutamıyor: 30, 35 dB. D3 tutamıyor: 35 dB.
- Yayın sınırı yokken D3 − D2: ana durumda 0,00 / 0,03 / 0,15 dB; sabit terminallerle 0,00 / 0,40 / 0,33 dB.
- Aynı durumlarda D1g − D2 orta hızda 0,81 ve 1,43 dB, en yüksek hızda 3,11 ve 5,68 dB: sınır yer bırakıyor, D3 bunun azını kapatıyor. Nedeni bu deneylerle ayırt edilemiyor: sınır yükselteç sert sürüldüğünde gevşek olabilir (bozulmayı yok sayar) ya da D3 zayıf bir durağan noktada kalıyor olabilir.

## 3. İki sorunun yanıtı

- **Soru 1** (yükselteç-farkında tasarım ne kazandırır?): yayın sınırı altında ölçülebilir bir şey kazandırmıyor ve kazanabileceği pay sertifikalı bir sınırla küçük. Sınır yokken küçük bir kazanç var.
- **Soru 2** (sabit zarf doğrusal tasarımdan iyi mi?): aynı donanımda ve aynı yayın sınırında evet, izinli çıkış gücü oranı kadar; darbe biçimlendirmeden sonra biraz daha az. Ama sert kırpma ve süzme eklenmiş doğrusal tasarım, SINDR hedefinin kırpma bozulmasına yer bıraktığı her yerde aynı sonuca ulaşıyor (B4); eşit DC güçte ise işaret tanıma bağlı (B5).

## 4. Ne kadar güvenilir

- Saklanan 101 çalışma noktasının hepsi tutarlılık denetimlerinden geçiyor: 358 noktada D1c sınırının üstünde nokta yok; 230 noktada D1g sınırının üstünde nokta yok; çözücünün bulduğu D3 noktalarından ortak değerlendiricinin reddettiği 0.
- Aynı tasarımın iki çalışma noktası arasında zaman paylaşımı hiçbir cephede 0,15 dB'den fazla kazandırmıyor.
- Doğrusal tasarımların analitik SINDR değeri zaman bölgesi benzetimiyle 0,01 dB içinde örtüşüyor (iki çalışma noktası).
- Testler, kasıtlı hata denemesi ve D2 aramasının yoğun ızgarayla karşılaştırması: `docs/c3/VALIDATION.md`.
- D3 ve D4 birkaç başlangıçtan bulunan durağan noktalardır; küresel en iyi oldukları gösterilmedi. D3 için D1g, D4 için D1c daha iyi bir eniyileyicinin kazanabileceğini sınırlar.

## 5. Gösterilmeyenler

- Algılama başarımı: yalnızca bir yöne gönderilen güç ölçüldü; alıcı, parazit yankı, tespit ya da kestirim yok.
- Bellekli ya da faz bozulmalı yükselteç; ön bozma; elemanlar arası farklar ve arızalı eleman.
- CP-OFDM; sabit zarflı sinyalin dalga biçimi düzeyinde tasarımı.
- 3GPP bant dışı yayın maskesi; 24 dB değeri 3–20 MHz kanallar için tanımlı, senaryo 30 MHz.
- Donanım ölçümü.
- Literatürde aynı sorunun çalışılmadığı: tarama ön düzeydedir, özgünlük iddiası yoktur.

## 6. Önceki çalışmayla ilişki

Mollén, Larsson ve Eriksson (2016), karasal büyük ölçekli MIMO'da, Rapp yükselteç, B sınıfı tüketim yasası ve çok daha sıkı bir yayın sınırıyla (−45 dB) sabit zarflı ve doğrusal ön kodlamanın tükettiği gücü yaklaşık eşit bulur. Buradaki iki eşit DC karşılaştırması bu sonucun iki yanında kalıyor (sabit donanımda kayıp, birim DC güç başına küçük kazanç). Onların düzenini yeniden üretmedik; bu yalnızca nitelik olarak bir uyumdur. Makale asistan tarafından kısmen okundu; aday tam metni okumadan atıf yapılmamalı.

## 7. Beklenenle fark

Çalışmaya, yükselteç modelini eniyilemeye katmanın belirgin bir kazanç vereceği beklentisiyle başladık. Karşılaştırma adil kurulunca (temel çizgi geri çekilmesini ve payını seçebiliyor, sürüş yayın sınırıyla sınırlı, üst sınır aynı çıkış gücünde) bu kazanç kayboldu. Elde kalan: ortak bir model, sertifikalı bir üst sınır ve “hangi incelik işe yaramıyor, neden” sorusunun sayısal yanıtı. Bunun tez için yeterli olup olmadığı `QUESTIONS.md` içindeki K1 kararıdır.
