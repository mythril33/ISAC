# M2 baseline: kestirici, Monte Carlo ve saat modeli

`scripts/baseline_m2.py` · leoloc 0.1.0 · Python 3.13.18 · numpy 2.5.5. Bu dosya betik tarafından yazılır; elle düzenlenmez.

Geçme kuralları `docs/thesis-audit/DECISION_LOG.md` içindedir (DEC-14 ve DEC-22). Sıra şöyleydi: DEC-14, yeni baseline'ın (C ve E tabloları) hiçbir sonucu üretilmeden önce yazıldı; ondan önce yalnızca başka tohumlarla, bellekte prototip koşuları yapılmıştı. DEC-22, bu betiğin ilk koşusundan ve D tablosunun herhangi bir Monte Carlo koşusundan önce yazıldı; o sırada D için yalnızca 0,5 m/s ve 300 s gürültüsüz yanlılığı (3,268 m) biliniyordu. A tablosunun hedef satırları ise denetim kaydında zaten duruyordu. Yeni satırların taban tohumu 20261210; her satırın ve her koşunun kendi bağımsız akışı var. Kalan bir satır için eşik ya da tohum değiştirilmez.

Senaryo önceki simülasyonun senaryosudur (Walker 72×22, 550 km, 53°; Ankara; 11,325 GHz; maske 20°; aksi yazılmadıkça 1 Hz Doppler ve 3 m gecikme gürültüsü). Bu gürültü değerleri kaynaklı değildir (DEC-17): tablolar kestiriciyi kendi sınırına karşı sınar, başarım sonucu değildir.

Terimler. *Pencere*: gözlem süresi; ölçümler t = 0'dan başlar ve saniyede birdir. *Çift*: bir anda bir uydunun ölçümü, (an, uydu) çifti. *RMSE*: konum hatasının karekök ortalama karesi (üç boyut). *Sınır* ya da *CRB*: Cramér-Rao sınırı; konum için kovaryansın konum bloğunun izinin karekökü. *NEES*: normalize edilmiş kestirim hatası karesi eᵀP⁻¹e; beklenen değeri durum sayısıdır. *SSR/sd*: ağırlıklı artık kareleri toplamı bölü serbestlik derecesi; beklenen değeri 1'dir. *MC*: Monte Carlo. *se*: standart hata. *z*: istatistiğin, beklenen değerinden standart sapma cinsinden uzaklığı. *Yanlılık*: kestiricinin ortalama hatası (bias); saatin *sapması* (b) ile karıştırılmamalıdır.

**Sonuç: 46/46 satır GEÇTİ.** A: 18/18 (55 sayı). C: 6/6. D: 5/5. E: 17/17. B bilgi tablosudur.

## A. Denetimin Monte Carlo tabloları, denetimin kendi akışlarıyla

Her satır denetim betiklerinin yazdırma biçimiyle yeniden üretilir ve `audit_evidence/audit_probe_log.txt` içinde harfi harfine (satır sonu boşlukları dışında) aranır. Bunun için önceki kodun kabulleri gerekir: tablo hücresi başına tek sıralı rastgele akış, koşu içinde sabit çekiliş sırası (1584 uydunun yörünge-boyu hatası, Doppler gürültüsü, gecikme gürültüsü, başlangıç tahmini), inanılan geometriye uygulanan maske, yükseklik yardımı ve eski saat modeli (`src/leoloc/legacy.py`).

**18/18 satır kayıtta harfi harfine bulundu** (bulunan satırlarda 55 sayı).

| Tablo | Yeniden üretilen satır | Kayıtta |
|---|---|---|
| P5 | `use_pr=False W= 10s RMSE=1.170 CRB=1.171 ratio=0.999 NEES=4.17 (dim 4) \|bias\|=0.100` | var |
| P5 | `use_pr=False W= 60s RMSE=0.488 CRB=0.487 ratio=1.002 NEES=4.02 (dim 4) \|bias\|=0.026` | var |
| P5 | `use_pr=True  W= 10s RMSE=0.830 CRB=0.793 ratio=1.046 NEES=5.47 (dim 5) \|bias\|=0.035` | var |
| P5 | `use_pr=True  W= 60s RMSE=0.339 CRB=0.325 ratio=1.040 NEES=5.03 (dim 5) \|bias\|=0.015` | var |
| P6 | `use_pr=False eph=    10 m  RMSE@10/60/300 s =     9.3     9.4    -` | var |
| P6 | `use_pr=False eph=   100 m  RMSE@10/60/300 s =    92.2    93.9    42.8` | var |
| P6 | `use_pr=False eph=  1000 m  RMSE@10/60/300 s =   921.9   939.4    -` | var |
| P6 | `use_pr=True  eph=    10 m  RMSE@10/60/300 s =     5.0     4.9    -` | var |
| P6 | `use_pr=True  eph=   100 m  RMSE@10/60/300 s =    48.8    49.1    28.3` | var |
| P6 | `use_pr=True  eph=  1000 m  RMSE@10/60/300 s =   488.1   490.9    -` | var |
| P6b | `sig_fd=     1 Hz: RMSE eph100=    94.0 m \| RMSE eph0=    0.49 m (CRB 0.49)` | var |
| P6b | `sig_fd=    10 Hz: RMSE eph100=    91.7 m \| RMSE eph0=    4.76 m (CRB 4.79)` | var |
| P6b | `sig_fd=   100 Hz: RMSE eph100=    86.4 m \| RMSE eph0=   37.59 m (CRB 38.87)` | var |
| P6b | `sig_fd=  1000 Hz: RMSE eph100=   396.1 m \| RMSE eph0=  374.52 m (CRB 376.91)` | var |
| P6c | `eph0 RMSE=2.75 CRB=2.74; eph100 RMSE=91.2` | var |
| P7 | `W= 10s drift=0.5 m/s: RMSE sim-as-is=0.85 m \| with consistent clock truth=0.86 m` | var |
| P7 | `W= 60s drift=0.5 m/s: RMSE sim-as-is=0.34 m \| with consistent clock truth=0.38 m` | var |
| P7 | `W=300s drift=0.5 m/s: RMSE sim-as-is=0.15 m \| with consistent clock truth=3.28 m` | var |

Tohumlar: P5 10; P6 20; P6b 30 (100 m) ve 31 (0 m); P6c 40 ve 41; P7 5. Koşu sayıları: P5 400; P6 300 (300 s'de 120); P6b ve P6c 200; P7 100. P7 gerçek değerden başlatılır ve ikinci sütunda aynı çekilişlerin sözde-mesafelerine d·t eklenir.

## B. Bulgu F-15: ortalama NEES 5,47 (beş durum, 400 koşu)

Bilgi tablosu; geçme ölçütü yok (DEC-22). Satır: Doppler + gecikme, 10 s, denetimin kestiricisi (yükseklik yardımlı). z değerleri beklenen değer 5 alınarak hesaplanır. Yükseklik yardımının referansı gürültüsüz olduğu için bu kestiricinin beklenen değeri tam 5 değil, 4,996'dır; fark en büyük örnekte (24000 koşu) 0,2 standart sapmadır.

| Sınama | Ortalama NEES | z |
|---|---|---|
| Denetimin akışı (tohum 10), koşu 1–400 | 5,47 | +2,89 |
| Aynı akışın devamı, 400'lük bloklar | 5,47 / 5,22 / 5,42 / 4,88 / 4,99 / 5,17 / 5,00 / 4,86 / 5,12 / 5,06 | — |
| Aynı akış, koşu 1–1200 | 5,369 | +3,95 |
| Aynı akış, koşu 401–4000 | 5,080 | +1,51 |
| Aynı akış, koşu 1201–4000 | 5,012 | +0,20 |
| Aynı akış, koşu 1–4000 | 5,119 | +2,36 |
| Başka 12 tohum (101–112), her biri 2000 koşu: ortalama (en az; en çok) | 4,988 (4,875; 5,100) | -0,57 |

Tek bir tohumda 2000 koşu için %95 aralığı 5 ± 0,139. 12 tohumun 0 tanesi bu aralığın dışında. İlk 400 koşunun z değeri iki yanlı 0,0039 olasılığa karşılık gelir. Denetim dört P5 satırı yazdırdı ve F-15 bunlardan biridir; dört satırın en az birinde bu büyüklükte bir sapmanın olasılığı en çok 0,016 (Bonferroni üst sınırı; dört satır aynı tohumu paylaşır). 1–1200 ve 1201–4000 gibi aralıkların sınırları sonuca bakılarak seçildi; onların z değerleri bir sınama değil, fazlalığın akışın neresinde olduğunun betimlemesidir.

Aynı 400 veri kümesinde (tohum 10) başka kestiriciler:

| Kestirici | Ortalama NEES |
|---|---|
| Denetimin kestiricisi (10 km'lik başlangıç hatası) | 5,469 |
| Aynı kestirici, gerçek değerden başlatılmış | 5,469 |
| Gerçek değer çevresinde tek doğrusal adım (yineleme yok) | 5,469 |
| Yükseklik yardımı olmadan (kendi kovaryansıyla) | 5,473 |

Okuma: aynı veri kümelerinde dört kestirici de aynı değeri veriyor (5,47); fazlalık yinelemeden, başlangıç tahmininden ya da yükseklik yardımından gelmiyor, gürültü çekilişlerinin kendisinde. Aynı akışta ilk 1200 koşunun ortalaması 5,37, sonraki 2800 koşununki 5,01. Bağımsız 12 tohumun 24000 koşusunda ortalama 4,99; bu tohumların 0 tanesi %95 aralığının dışında. C tablosunun bağımsız akışlarında da fazlalık yok. Buna göre kestiricide sistematik bir kusura kanıt yoktur ve 5,47, 10 numaralı tohumun ilk koşularındaki bir örnekleme dalgalanmasıyla uyumludur. Bu bir kanıt değil, kalan en olası açıklamadır: dalgalanma küçük değildir (yukarıdaki olasılıklar) ve aynı akışta 1200 koşu boyunca sürmüştür.

## C. Yeni baseline: tutarlı saat modeli, yükseklik yardımı yok

Eşleşen model: veriyi üreten model kestiricinin modelidir, b(t) = b0 + d·(t − t0). Satır başına 4000 koşu. Başlangıç tahmini: konumda eksen başına 10 km standart sapma, saat durumları sıfır. Kural (DEC-14): oranın %95 aralığı 0,95–1,05 içinde; NEES, artık (SSR) ve ortalama hata testleri tablodaki 18 test için Šidák düzeyinde (test başına 2,85e-3; |z| ≤ 2,98); yakınsamayan koşu yok.

Sütunlar: *se*, oranın standart hatasıdır; ilki öngörülen kovaryanstan, ikincisi örnekten hesaplanır. *%95'i aşan test*, satırın tutarlılık testlerinden (NEES, SSR, ortalama hata) kaçının tek başına %95 düzeyini aştığını sayar; bilgi içindir, geçme ölçütü Šidák düzeyidir.

**6/6 satır GEÇTİ.**

| Ölçüm | Pencere | Çift | RMSE [m] | Sınır [m] | Oran [%95 aralığı] | se (öngörü / örnek) | NEES (z) | SSR/sd (z) | Ort. hata p | Yakınsamayan | En çok yineleme | %95'i aşan test | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Doppler | 10 s | 174 | 1,1651 | 1,1722 | 0,994 [0,980; 1,007] | 0,0069 / 0,0069 | 3,954 (-1,04) | 1,00022 (+0,13) | 0,92 | 0 | 4 | 0 | GEÇTİ |
| Doppler | 60 s | 1041 | 0,4934 | 0,4873 | 1,013 [0,999; 1,027] | 0,0071 / 0,0071 | 4,047 (+1,06) | 1,00078 (+1,12) | 0,58 | 0 | 4 | 0 | GEÇTİ |
| Doppler | 300 s | 5354 | 0,2177 | 0,2191 | 0,994 [0,980; 1,007] | 0,0069 / 0,0067 | 3,963 (-0,82) | 0,99935 (-2,13) | 0,69 | 0 | 4 | 1 | GEÇTİ |
| Doppler + gecikme | 10 s | 174 | 0,7945 | 0,7938 | 1,001 [0,986; 1,016] | 0,0078 / 0,0076 | 5,007 (+0,15) | 0,99953 (-0,39) | 0,09 | 0 | 4 | 0 | GEÇTİ |
| Doppler + gecikme | 60 s | 1041 | 0,3296 | 0,3251 | 1,014 [0,999; 1,030] | 0,0079 / 0,0077 | 5,076 (+1,51) | 1,00098 (+2,00) | 0,41 | 0 | 4 | 1 | GEÇTİ |
| Doppler + gecikme | 300 s | 5354 | 0,1430 | 0,1415 | 1,011 [0,995; 1,026] | 0,0080 / 0,0081 | 5,017 (+0,35) | 0,99974 (-1,18) | 0,54 | 0 | 4 | 0 | GEÇTİ |

Eşleşen tutarlı modelde konum hatası saat kaymasının değerine bağlı değildir (model d ve b0'da doğrusaldır); bu, `tests/test_baseline.py` içinde bir değişmezlik testiyle gösterilir.

## D. Saat modeli uyumsuzluğu: sabit-sapma kestiricisi, tutarlı saatli veride (#13)

Önceki simülasyonun kestiricisi saat sapmasını pencere boyunca sabit sayar; gerçekte sapma d·(t − t0) kadar büyür. Sonuç bir varyans artışı değil, kestirimde bir yanlılıktır (bias). Tabloda üç değer yan yana durur: gürültüsüz veriden kestirimin konum hatası, kapalı biçimli birinci derece ifade (HᵀWH)⁻¹HᵀW·Δ ve Monte Carlo ortalaması. *Bağıl fark*, ilk ikisinin konum vektörleri arasındaki farkın normunun gürültüsüz yanlılığın normuna oranıdır. Satır başına 4000 koşu, Doppler + gecikme, yükseklik yardımı yok.

Kural (DEC-22): hatalar gürültüsüz kestirime göre ortalanır ve eşleşen satır kuralıyla sınanır (artık testi hariç). Ortalanmış oranın paydası sabit-sapma modelinin kendi sınırıdır (o modelin gürültüsüz kestirimdeki Fisher bilgisinin tersi); tutarlı modelin sınırı karşılaştırma için ayrı sütundadır. Šidák düzeyi 10 test için 5,12e-3 (|z| ≤ 2,80). Kapalı biçimin eşiği yoktur.

**5/5 satır GEÇTİ.**

| Kayma d [m/s] | Pencere | Gürültüsüz yanlılık [m] | Kapalı biçim [m] | Bağıl fark | MC ortalama hata [m] | Sabit-sapma modelinin sınırı [m] | Ortalanmış oran [%95 aralığı] | se (öngörü / örnek) | Ortalanmış NEES (z) | Ortalanmış ort. hata p | %95'i aşan test | Toplam RMSE [m] | Tutarlı modelin sınırı [m] | Yakınsamayan | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0,5 | 10 s | 0,0771 | 0,0771 | 3,6e-9 | 0,0702 | 0,794 | 1,009 [0,993; 1,024] | 0,0078 / 0,0079 | 5,092 (+1,83) | 0,36 | 0 | 0,804 | 0,794 | 0 | GEÇTİ |
| 0,5 | 60 s | 0,1449 | 0,1449 | 1,3e-9 | 0,1463 | 0,325 | 1,009 [0,993; 1,024] | 0,0078 / 0,0078 | 5,049 (+0,98) | 0,59 | 0 | 0,359 | 0,325 | 0 | GEÇTİ |
| 0,5 | 300 s | 3,2684 | 3,2684 | 4,5e-6 | 3,2686 | 0,144 | 0,998 [0,982; 1,013] | 0,0078 / 0,0077 | 4,956 (-0,88) | 0,80 | 0 | 3,272 | 0,141 | 0 | GEÇTİ |
| 30 | 300 s | 196,0586 | 196,1044 | 2,7e-4 | 196,0586 | 0,144 | 1,001 [0,986; 1,017] | 0,0078 / 0,0077 | 5,071 (+1,42) | 0,57 | 0 | 196,059 | 0,141 | 0 | GEÇTİ |
| 300 | 300 s | 1956,4727 | 1961,0435 | 2,7e-3 | 1956,4722 | 0,144 | 1,008 [0,992; 1,023] | 0,0078 / 0,0079 | 5,023 (+0,47) | 0,92 | 0 | 1956,472 | 0,141 | 0 | GEÇTİ |

0,5 m/s 1,7e-9 kesirli frekans hatasıdır; 30 ve 300 m/s (1e-7 ve 1e-6) örnek değerlerdir. Gerçekçi osilatör aralığının kaynağı K2 okumasında doğrulanacak (açık madde, #13).

Yanlılığın metre değeri iki gürültü değerinin oranına bağlıdır: kestirici Doppler ile gecikme arasındaki çelişkiyi ağırlıklarına göre paylaştırır. 300 s ve 0,5 m/s için gürültüsüz yanlılık: 1 Hz ve 3 m ile 3,27 m; 10 Hz ve 3 m ile 9,61 m; 1 Hz ve 30 m ile 0,08 m. Bu gürültü değerleri kaynaklı olmadığı için (DEC-17) tablodaki metre değerleri bir başarım sonucu değil, kusurun bu senaryodaki büyüklüğüdür; kalıcı olan, yanlılığın pencereyle ve kaymayla büyümesi ve tutarlı modelde hiç bulunmamasıdır.

## E. Yörünge hatasını yok sayan kestirici, birinci derece öngörüye karşı

Her uydunun gerçek yörüngesi inandığımız yörüngeden yörünge boyunca kaydırılır (uydular arasında bağımsız, sıfır ortalamalı Gauss); ölçümler kaydırılmış yörüngeden doğrusal olmayan modelle üretilir. Kestirici bu hatayı bilmez. Öngörü: P = (HᵀWH)⁻¹ + A·Σ·Aᵀ. Satır başına 2000 koşu, yükseklik yardımı yok. Kural (DEC-14): oranın %95 aralığı 0,90–1,10 içinde. NEES, ortalama hata testi ve yakınsamayan koşu sayısı yazılır ama bu tabloda geçme ölçütü değildir: öngörü kovaryansı bir yaklaşıklıktır ve DEC-14 yakınsama koşulunu yalnızca eşleşen satırlar için koyar. Son 3 satır (σ_f = 10, 100 ve 1000 Hz) DEC-22 ile eklendi.

**17/17 satır GEÇTİ.**

| Ölçüm | σ_f [Hz] | Yörünge hatası [m] | Pencere | RMSE [m] | Öngörü [m] | Oran [%95 aralığı] | se (öngörü / örnek) | NEES (z) | Ort. hata p | %95'i aşan test | Hatasız sınır [m] | Yakınsamayan | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Doppler | 1 | 10 | 10 s | 9,25 | 9,46 | 0,978 [0,959; 0,996] | 0,0095 / 0,0100 | 3,89 (-1,8) | 0,66 | 0 | 1,17 | 0 | GEÇTİ |
| Doppler | 1 | 10 | 60 s | 9,34 | 9,28 | 1,006 [0,986; 1,026] | 0,0102 / 0,0104 | 4,01 (+0,1) | 0,99 | 0 | 0,49 | 0 | GEÇTİ |
| Doppler | 1 | 100 | 10 s | 92,67 | 93,91 | 0,987 [0,968; 1,006] | 0,0096 / 0,0097 | 3,91 (-1,4) | 0,11 | 0 | 1,17 | 0 | GEÇTİ |
| Doppler | 1 | 100 | 60 s | 91,21 | 92,70 | 0,984 [0,965; 1,004] | 0,0100 / 0,0095 | 3,94 (-1,0) | 0,72 | 0 | 0,49 | 0 | GEÇTİ |
| Doppler | 1 | 100 | 300 s | 45,87 | 45,80 | 1,002 [0,982; 1,021] | 0,0100 / 0,0103 | 4,04 (+0,7) | 0,08 | 0 | 0,22 | 0 | GEÇTİ |
| Doppler | 1 | 1000 | 10 s | 935,77 | 939,03 | 0,997 [0,978; 1,016] | 0,0097 / 0,0094 | 4,03 (+0,5) | 0,84 | 0 | 1,17 | 0 | GEÇTİ |
| Doppler | 1 | 1000 | 60 s | 927,53 | 926,94 | 1,001 [0,981; 1,020] | 0,0101 / 0,0100 | 3,95 (-0,8) | 0,52 | 0 | 0,49 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 10 | 10 s | 5,23 | 5,11 | 1,024 [1,002; 1,045] | 0,0110 / 0,0111 | 5,14 (+1,9) | 0,73 | 0 | 0,79 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 10 | 60 s | 4,83 | 4,85 | 0,997 [0,976; 1,018] | 0,0107 / 0,0104 | 4,92 (-1,1) | 0,70 | 0 | 0,33 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 100 | 10 s | 50,36 | 50,51 | 0,997 [0,976; 1,018] | 0,0107 / 0,0107 | 4,88 (-1,7) | 0,55 | 0 | 0,79 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 100 | 60 s | 47,91 | 48,36 | 0,991 [0,970; 1,011] | 0,0106 / 0,0107 | 4,95 (-0,7) | 0,30 | 0 | 0,33 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 100 | 300 s | 28,33 | 28,34 | 1,000 [0,982; 1,018] | 0,0093 / 0,0096 | 4,94 (-0,8) | 0,11 | 0 | 0,14 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 1000 | 10 s | 507,07 | 505,02 | 1,004 [0,983; 1,025] | 0,0107 / 0,0110 | 4,92 (-1,2) | 0,61 | 0 | 0,79 | 0 | GEÇTİ |
| Doppler + gecikme | 1 | 1000 | 60 s | 487,80 | 483,59 | 1,009 [0,987; 1,030] | 0,0108 / 0,0115 | 5,02 (+0,3) | 0,63 | 0 | 0,33 | 0 | GEÇTİ |
| Doppler | 10 | 100 | 60 s | 93,78 | 92,82 | 1,010 [0,990; 1,030] | 0,0102 / 0,0101 | 4,10 (+1,5) | 0,96 | 0 | 4,87 | 0 | GEÇTİ |
| Doppler | 100 | 100 | 60 s | 103,58 | 104,72 | 0,989 [0,970; 1,009] | 0,0099 / 0,0099 | 3,99 (-0,2) | 0,12 | 0 | 48,73 | 0 | GEÇTİ |
| Doppler | 1000 | 100 | 60 s | 499,50 | 496,02 | 1,007 [0,987; 1,027] | 0,0100 / 0,0098 | 4,10 (+1,6) | 0,64 | 0 | 487,28 | 0 | GEÇTİ |

### Denetimin P6b satırları: yükseklik yardımıyla ve yardımsız (DEC-15)

Doppler, 60 s. Denetimin sütunları yükseklik yardımlı kestiriciden gelir ve yardımın referansı gerçek yarıçapın kendisidir; bu yüzden yüksek gürültüde iyimserdir. Denetim sayıları A tablosunun kayıtta bulunan satırlarından okunur. Yardımsız sütunlar yukarıdaki E tablosunun satırlarıdır; denetimle aynı akışta değildir. Son sütun iki Monte Carlo değerinin oranıdır: 1'e yakınsa yardımın etkisi yok, 1'in altındaysa denetimin değeri yardım yüzünden daha küçük.

| σ_f [Hz] | Sınır, yardımsız [m] | Sınır, yardımlı [m] | Denetim: CRB / hatasız RMSE [m] | Denetim: 100 m hatada RMSE [m] | Yardımsız öngörü, 100 m [m] | Yardımsız MC, 100 m [m] | Denetim ÷ yardımsız MC |
|---|---|---|---|---|---|---|---|
| 1 | 0,49 | 0,49 | 0,49 / 0,49 | 94,0 | 92,7 | 91,2 | 1,03 |
| 10 | 4,87 | 4,79 | 4,79 / 4,76 | 91,7 | 92,8 | 93,8 | 0,98 |
| 100 | 48,73 | 38,87 | 38,87 / 37,59 | 86,4 | 104,7 | 103,6 | 0,83 |
| 1000 | 487,28 | 376,91 | 376,91 / 374,52 | 396,1 | 496,0 | 499,5 | 0,79 |

