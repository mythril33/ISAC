# M2 baseline raporu: kestirici ve sınırları

`scripts/m2_baseline.py` · leoloc 0.1.0 · Python 3.13.18 · numpy 2.5.5 · temel tohum 20261210 · süre 6.8 dk. Bu dosya betik tarafından yazılır; elle düzenlenmez.

Kurallar: DEC-14 (kabul kuralı), DEC-15 (irtifa yardımı yok), DEC-16 (maske inanılan yörüngede), DEC-22 (A, B, D tabloları ve E'nin üç satırı), DEC-23 (C ve E'nin satır listesi).

**Özet:** A 18/18 satır birebir · C 6/6 · D 5/5 · E 17/17 satır geçti. Kalan satırlar DEC-14'e göre eşik ve tohum değiştirilmeden incelenir.

## Tablo A — Denetimin Monte Carlo tabloları, denetimin akışlarıyla (DEC-22)

Geri çıkarılan çekiş sırası (koşu başına): takımyıldızın 1584 uydusunun tamamı için bir yörünge-boyu çekişi (σ = 0 olsa bile), sonra tüm mesafe hızı gürültüsü, tüm sözde mesafe gürültüsü, en son başlangıç noktası. Bu sıra olmadan P5'in ilk satırı RMSE = 1,212 verir (hedef 1,170).

```
GEÇTİ   use_pr=False W= 10s RMSE=1.170 CRB=1.171 ratio=0.999 NEES=4.17 (dim 4) |bias|=0.100
GEÇTİ   use_pr=False W= 60s RMSE=0.488 CRB=0.487 ratio=1.002 NEES=4.02 (dim 4) |bias|=0.026
GEÇTİ   use_pr=True  W= 10s RMSE=0.830 CRB=0.793 ratio=1.046 NEES=5.47 (dim 5) |bias|=0.035
GEÇTİ   use_pr=True  W= 60s RMSE=0.339 CRB=0.325 ratio=1.040 NEES=5.03 (dim 5) |bias|=0.015
GEÇTİ   use_pr=False eph=    10 m  RMSE@10/60/300 s =     9.3     9.4    -  
GEÇTİ   use_pr=False eph=   100 m  RMSE@10/60/300 s =    92.2    93.9    42.8
GEÇTİ   use_pr=False eph=  1000 m  RMSE@10/60/300 s =   921.9   939.4    -  
GEÇTİ   use_pr=True  eph=    10 m  RMSE@10/60/300 s =     5.0     4.9    -  
GEÇTİ   use_pr=True  eph=   100 m  RMSE@10/60/300 s =    48.8    49.1    28.3
GEÇTİ   use_pr=True  eph=  1000 m  RMSE@10/60/300 s =   488.1   490.9    -  
GEÇTİ   sig_fd=     1 Hz: RMSE eph100=    94.0 m | RMSE eph0=    0.49 m (CRB 0.49)
GEÇTİ   sig_fd=    10 Hz: RMSE eph100=    91.7 m | RMSE eph0=    4.76 m (CRB 4.79)
GEÇTİ   sig_fd=   100 Hz: RMSE eph100=    86.4 m | RMSE eph0=   37.59 m (CRB 38.87)
GEÇTİ   sig_fd=  1000 Hz: RMSE eph100=   396.1 m | RMSE eph0=  374.52 m (CRB 376.91)
GEÇTİ   eph0 RMSE=2.75 CRB=2.74; eph100 RMSE=91.2
GEÇTİ   W= 10s drift=0.5 m/s: RMSE sim-as-is=0.85 m | with consistent clock truth=0.86 m
GEÇTİ   W= 60s drift=0.5 m/s: RMSE sim-as-is=0.34 m | with consistent clock truth=0.38 m
GEÇTİ   W=300s drift=0.5 m/s: RMSE sim-as-is=0.15 m | with consistent clock truth=3.28 m
```

## Tablo B — Bulgu F-15: Doppler + gecikme, 10 s satırının NEES fazlası (bilgi amaçlı)

Denetimin kestiricisi ve senaryosu (sabit sapma, irtifa yardımı). Beklenen NEES 5, oran 1.

| Akış | Koşu | Ortalama NEES | RMSE / CRB |
|---|---|---|---|
| tohum 10 (denetim) | 400 | 5,469 | 1,0464 |
| tohum 10 (denetim) | 2000 | 5,194 | 1,0132 |
| tohum 10 (denetim) | 4000 | 5,119 | 1,0154 |
| tohum 11 | 2000 | 4,975 | 0,9986 |
| tohum 12 | 2000 | 5,064 | 0,9984 |
| tohum 13 | 2000 | 5,055 | 1,0012 |
| tohum 14 | 2000 | 4,864 | 0,9861 |
| tohum 15 | 2000 | 4,957 | 0,9942 |
| tohum 16 | 2000 | 5,045 | 1,0071 |
| tohum 17 | 2000 | 4,992 | 0,9926 |
| tohum 18 | 2000 | 5,068 | 0,9974 |
| tohum 19 | 2000 | 4,934 | 0,9819 |
| tohum 20 | 2000 | 4,939 | 0,9879 |
| tohum 21 | 2000 | 4,929 | 0,9824 |
| tohum 22 | 2000 | 4,864 | 0,9949 |

Denetimin ilk 400 veri kümesi, dört kestirici:

| Kestirici | Ortalama NEES | RMSE / CRB |
|---|---|---|
| Denetimin kestiricisi (10 km uzaktan, irtifa satırı ile) | 5,469 | 1,0464 |
| Gerçek değerden başlatılmış | 5,469 | 1,0464 |
| İrtifa satırı olmadan | 5,473 | 1,0477 |
| Tek doğrusal adım (gerçek değerde) | 5,469 | 1,0464 |

## Tablo C — Eşleşen model (DEC-14, satırlar DEC-23)

Tutarlı saat (b0 = 300 m, d = 0,5 m/s, t0 = 0), irtifa yardımı yok, yörünge hatası yok. Koşu başına başlangıç noktası: gerçek konum + N(0, 10 km), saat durumları sıfır. Tutarlılık testleri Šidák düzeyinde (18 test; her test için α = 0,00285).

| Satır | Ölçüm | N | Yakınsamayan | RMSE [m] | Sınır [m] | Oran (95 % GA) | SE öngörülen / deneysel | NEES (z) | SSR/dof (z) | Ort. hata p | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Doppler, 10 s | 174 | 4000 | 0 | 1,1856 | 1,1722 | 1,0114 (0,9976–1,0252) | 0,0071 / 0,0070 | 4,047 / 4 (+1,04) | 1,0008 (+0,49) | 0,747 | GEÇTİ |
| Doppler, 60 s | 1041 | 4000 | 0 | 0,4861 | 0,4873 | 0,9975 (0,9837–1,0113) | 0,0070 / 0,0069 | 3,988 / 4 (-0,27) | 1,0012 (+1,80) | 0,566 | GEÇTİ |
| Doppler, 300 s | 5354 | 4000 | 0 | 0,2187 | 0,2191 | 0,9980 (0,9844–1,0116) | 0,0069 / 0,0068 | 3,976 / 4 (-0,54) | 0,9999 (-0,26) | 0,305 | GEÇTİ |
| Doppler + gecikme, 10 s | 174 | 4000 | 0 | 0,7969 | 0,7938 | 1,0038 (0,9885–1,0191) | 0,0078 / 0,0079 | 4,951 / 5 (-0,98) | 1,0006 (+0,47) | 0,473 | GEÇTİ |
| Doppler + gecikme, 60 s | 1041 | 4000 | 0 | 0,3234 | 0,3251 | 0,9950 (0,9798–1,0102) | 0,0077 / 0,0076 | 5,012 / 5 (+0,25) | 0,9999 (-0,18) | 0,260 | GEÇTİ |
| Doppler + gecikme, 300 s | 5354 | 4000 | 0 | 0,1409 | 0,1415 | 0,9959 (0,9804–1,0115) | 0,0079 / 0,0079 | 5,020 / 5 (+0,41) | 1,0001 (+0,36) | 0,013 | GEÇTİ |

## Tablo D — Saat modeli uyumsuzluğu (DEC-22)

Veri tutarlı saatle (b(t) = b0 + d·t), kestirici sabit sapma modeliyle. Hatalar aynı kestiricinin gürültüsüz veriden verdiği kestirime göre merkezlenir ve o noktadaki sabit sapma modelinin ters Fisher bilgisine karşı DEC-14'ün eşleşen satır kuralıyla değerlendirilir (artık testi yok; 10 test, her biri α = 0,00512). Birinci mertebe kapalı biçimli sapma bilgi içindir, eşiği yoktur.

| Satır | N | Yakınsamayan | Sapma, gürültüsüz [m] | Sapma, birinci mertebe [m] | Bağıl fark | Merkezli RMSE [m] | Sınır [m] | Oran (95 % GA) | NEES (z) | Ort. hata p | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|
| d = 0,5 m/s, 10 s | 4000 | 0 | 0,0771 | 0,0771 | +0,00 % | 0,7906 | 0,7939 | 0,9958 (0,9807–1,0110) | 5,000 / 5 (-0,00) | 0,894 | GEÇTİ |
| d = 0,5 m/s, 60 s | 4000 | 0 | 0,1449 | 0,1449 | +0,00 % | 0,3259 | 0,3255 | 1,0012 (0,9860–1,0165) | 4,929 / 5 (-1,43) | 0,268 | GEÇTİ |
| d = 0,5 m/s, 300 s | 4000 | 0 | 3,2684 | 3,2684 | +0,00 % | 0,1441 | 0,1440 | 1,0008 (0,9855–1,0161) | 4,994 / 5 (-0,12) | 0,513 | GEÇTİ |
| d = 30 m/s, 300 s | 4000 | 0 | 196,0586 | 196,1044 | +0,02 % | 0,1420 | 0,1440 | 0,9860 (0,9710–1,0011) | 4,944 / 5 (-1,11) | 0,402 | GEÇTİ |
| d = 300 m/s, 300 s | 4000 | 0 | 1956,4727 | 1961,0435 | +0,23 % | 0,1433 | 0,1439 | 0,9962 (0,9810–1,0114) | 5,086 / 5 (+1,71) | 0,676 | GEÇTİ |

## Tablo E — Efemerise kör kestirici (DEC-14, DEC-22, satırlar DEC-23)

Her uydunun yörüngesi her koşuda N(0, σ_eph) büyüklüğünde, pencere boyunca sabit bir yörünge-boyu kaymasıyla bozulur; kestirici yayımlanan yörüngeye güvenir. Sınır birinci mertebe uyumsuzluk kovaryansıdır; bant 0,90–1,10. NEES ve ortalama hata testi yalnızca yazdırılır (DEC-14).

| Satır | K | N | Yakınsamayan | RMSE [m] | Uyumsuzluk sınırı [m] | Oran (95 % GA) | SE öngörülen / deneysel | Efemerissiz CRB [m] | NEES (z) | Ort. hata p | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Doppler, 10 s, σ_eph = 10 m, σ_f = 1 Hz | 18 | 2000 | 0 | 9,378 | 9,463 | 0,9910 (0,9721–1,0098) | 0,0096 / 0,0096 | 1,172 | 3,94 / 4 (-1,0) | 0,730 | GEÇTİ |
| Doppler, 60 s, σ_eph = 10 m, σ_f = 1 Hz | 21 | 2000 | 0 | 9,438 | 9,282 | 1,0168 (0,9966–1,0369) | 0,0103 / 0,0102 | 0,487 | 4,01 / 4 (+0,1) | 0,856 | GEÇTİ |
| Doppler, 10 s, σ_eph = 100 m, σ_f = 1 Hz | 18 | 2000 | 0 | 94,683 | 93,910 | 1,0082 (0,9890–1,0275) | 0,0098 / 0,0101 | 1,172 | 4,04 / 4 (+0,6) | 0,183 | GEÇTİ |
| Doppler, 60 s, σ_eph = 100 m, σ_f = 1 Hz | 21 | 2000 | 0 | 91,175 | 92,695 | 0,9836 (0,9641–1,0031) | 0,0099 / 0,0098 | 0,487 | 3,88 / 4 (-1,9) | 0,921 | GEÇTİ |
| Doppler, 300 s, σ_eph = 100 m, σ_f = 1 Hz | 38 | 2000 | 0 | 46,009 | 45,795 | 1,0047 (0,9851–1,0242) | 0,0100 / 0,0098 | 0,219 | 3,97 / 4 (-0,4) | 0,826 | GEÇTİ |
| Doppler, 10 s, σ_eph = 1000 m, σ_f = 1 Hz | 18 | 2000 | 0 | 955,289 | 939,028 | 1,0173 (0,9979–1,0367) | 0,0099 / 0,0102 | 1,172 | 4,16 / 4 (+2,4) | 0,560 | GEÇTİ |
| Doppler, 60 s, σ_eph = 1000 m, σ_f = 1 Hz | 21 | 2000 | 0 | 932,820 | 926,941 | 1,0063 (0,9864–1,0263) | 0,0102 / 0,0101 | 0,487 | 4,01 / 4 (+0,1) | 0,868 | GEÇTİ |
| Doppler + gecikme, 10 s, σ_eph = 10 m, σ_f = 1 Hz | 18 | 2000 | 0 | 5,129 | 5,112 | 1,0034 (0,9823–1,0244) | 0,0107 / 0,0105 | 0,794 | 5,04 / 5 (+0,6) | 0,917 | GEÇTİ |
| Doppler + gecikme, 60 s, σ_eph = 10 m, σ_f = 1 Hz | 21 | 2000 | 0 | 4,794 | 4,847 | 0,9892 (0,9684–1,0100) | 0,0106 / 0,0106 | 0,325 | 4,88 / 5 (-1,7) | 0,463 | GEÇTİ |
| Doppler + gecikme, 10 s, σ_eph = 100 m, σ_f = 1 Hz | 18 | 2000 | 0 | 49,488 | 50,508 | 0,9798 (0,9593–1,0004) | 0,0105 / 0,0102 | 0,794 | 4,90 / 5 (-1,5) | 0,661 | GEÇTİ |
| Doppler + gecikme, 60 s, σ_eph = 100 m, σ_f = 1 Hz | 21 | 2000 | 0 | 48,615 | 48,360 | 1,0053 (0,9841–1,0264) | 0,0108 / 0,0110 | 0,325 | 5,00 / 5 (+0,1) | 0,605 | GEÇTİ |
| Doppler + gecikme, 300 s, σ_eph = 100 m, σ_f = 1 Hz | 38 | 2000 | 0 | 28,260 | 28,340 | 0,9972 (0,9789–1,0154) | 0,0093 / 0,0097 | 0,141 | 5,01 / 5 (+0,2) | 0,234 | GEÇTİ |
| Doppler + gecikme, 10 s, σ_eph = 1000 m, σ_f = 1 Hz | 18 | 2000 | 0 | 511,373 | 505,015 | 1,0126 (0,9913–1,0338) | 0,0108 / 0,0109 | 0,794 | 5,00 / 5 (+0,0) | 0,926 | GEÇTİ |
| Doppler + gecikme, 60 s, σ_eph = 1000 m, σ_f = 1 Hz | 21 | 2000 | 0 | 478,329 | 483,589 | 0,9891 (0,9683–1,0100) | 0,0106 / 0,0105 | 0,325 | 4,93 / 5 (-1,0) | 0,723 | GEÇTİ |
| Doppler, 60 s, σ_eph = 100 m, σ_f = 10 Hz | 21 | 2000 | 0 | 94,341 | 92,822 | 1,0164 (0,9962–1,0365) | 0,0103 / 0,0105 | 4,873 | 4,11 / 4 (+1,8) | 0,627 | GEÇTİ |
| Doppler, 60 s, σ_eph = 100 m, σ_f = 100 Hz | 21 | 2000 | 0 | 105,791 | 104,722 | 1,0102 (0,9904–1,0300) | 0,0101 / 0,0104 | 48,728 | 4,07 / 4 (+1,0) | 0,074 | GEÇTİ |
| Doppler, 60 s, σ_eph = 100 m, σ_f = 1000 Hz | 21 | 2000 | 0 | 496,726 | 496,018 | 1,0014 (0,9819–1,0210) | 0,0100 / 0,0096 | 487,280 | 3,99 / 4 (-0,1) | 0,108 | GEÇTİ |

## Satır süreleri

| Satır | Süre [s] |
|---|---|
| C/d/10s | 3.1 |
| C/d/60s | 7.2 |
| C/d/300s | 43.7 |
| C/dd/10s | 3.7 |
| C/dd/60s | 14.0 |
| C/dd/300s | 235.6 |
| D/0.5mps/10s | 6.4 |
| D/0.5mps/60s | 19.5 |
| D/0.5mps/300s | 257.5 |
| D/30mps/300s | 290.8 |
| D/300mps/300s | 323.9 |
| E/d/10m/10s | 11.1 |
| E/d/10m/60s | 19.8 |
| E/d/100m/10s | 9.1 |
| E/d/100m/60s | 16.0 |
| E/d/100m/300s | 53.1 |
| E/d/1000m/10s | 7.6 |
| E/d/1000m/60s | 15.1 |
| E/dd/10m/10s | 7.4 |
| E/dd/10m/60s | 14.3 |
| E/dd/100m/10s | 5.9 |
| E/dd/100m/60s | 17.0 |
| E/dd/100m/300s | 56.7 |
| E/dd/1000m/10s | 8.7 |
| E/dd/1000m/60s | 18.0 |
| E/d/100m/60s/10Hz | 13.7 |
| E/d/100m/60s/100Hz | 10.8 |
| E/d/100m/60s/1000Hz | 10.4 |
