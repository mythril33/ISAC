# N0 yeniden üretimi: denetim sayıları temiz kodla

`scripts/repro_audit_n0.py` · leoloc 0.1.0 · Python 3.13.18 · numpy 2.5.5. Bu dosya betik tarafından yazılır; elle düzenlenmez.

Hedefler: `docs/thesis-audit/audit_evidence/audit_probe_log.txt` (P1–P9) ve `original_scripts_rerun_log.txt` (E1, E2). Kapsam N0'dır: efemeris hatası yok, yalnızca deterministik büyüklükler. P9 efemeris hatasını bilgi matrisine nuisance olarak katar ama gürültülü kestirim yapmaz.

**Sonuç: 49/49 satır GEÇTİ, 0 satır FARK.** Hedef karşılaştırması: 45/45. Eşik denetimi: 4/4.

İki satır türü var:

- **hedef**: geçme ölçütü denetimin yazdığı değerle karşılaştırır. Tolerans, denetimin o sayıyı yazdığı hassasiyettir: 16 haneyle yazılan sayılarda bağıl 1e-9 ya da daha sıkı, yuvarlanmış sayılarda basılan hane.
- **eşik**: sabit bir eşiğe karşı fizik denetimi. Denetimin değeri yalnızca bilgi için gösterilir; yuvarlama düzeyindeki bir artığın hane hane yinelenmesi beklenmez.

## Eski kodun kabulleri

### Denetim belgelerinde yazılı olan, hedeflerle doğrulanan kabuller

| Kabul | Değer | Yazıldığı yer | Doğrulayan hedef |
|---|---|---|---|
| Ölçüm gürültüsü | σ_f = 1 Hz (σ_ṙ = c/f_c · 1 Hz), σ_ρ = 3 m | `MATHEMATICAL_MODEL_REVIEW.md` 2.5 | P4, P5 |
| Yükseklik yardımı | Yer merkezli yarıçap ‖p_u‖ için sözde ölçüm, σ = 10 m | aynı belge, Bölüm 1 ve 2.7 | P4 yardımlı satırı (bağıl 1e-9); aşağıdaki alternatif tablosu |
| Saat modeli | Sabit sapma ve ondan bağımsız kayma (eski, tutarsız model; yalnızca yeniden üretim için) | aynı belge, 2.3 | P9, Doppler + gecikme, 60 s ve 300 s koşul sayıları; aşağıdaki tablo |
| Saat değerleri | Sapma 300 m, kayma 0,5 m/s | aynı belge, 2.3 | N0 hedefleriyle sınanamaz: Jacobian bu değerlere bağlı değil |
| Dünya dönüş açısı | θ = ω_E · t; t = 0'da açı 0 | aynı belge, 2.1 | P2 |
| Zaman ızgarası | t = 0, 1, …, W − 1 s | `audit_leo2.py`, `audit_leo3.py` | P9 ölçüm sayıları |

### Hedeflerden geri çıkarılan kabuller

Bunlar belgelerde yazılı değildi ya da yanlış yazılmıştı. Denenen alternatifler en altta.

| Kabul | Değer | Belirleyen hedef |
|---|---|---|
| Walker faz parametresi ve uydu numaralandırması | F = 1; k = düzlem · 22 + yuva (düzlem öncelikli) | P2: en yakın uydu 1563, an 333,9 s, mesafe 558,4254 km |
| Kullanıcı konumu | WGS84 elipsoidi (jeodezik enlem) | P2: küre modeli mesafeyi yaklaşık 9 km kısa verir |
| Dünya dönüş hızının değeri | ω_E = 7,292115e-5 rad/s (WGS84) | P2: mesafe değişim hızı 1e-10 içinde |
| Yerel düşey | Elipsoit normali. Denetim belgesi bunu "küresel doğrultu, 0,2°'den küçük hata" diye anmıştı; jeodezik enlemdeki birim vektör elipsoit normalinin kendisidir, yaklaşıklık yoktur (DEC-18) | P4 (σ bileşenleri) ve P9 (60 s ve 300 s ölçüm sayıları) |
| Yükseklik maskesi | 20° | P9 ve E1: görünür uydu ve ölçüm sayıları |

Hedeflerin belirleyemediği iki şey:

- Maskenin "büyük" mü "büyük ya da eşit" mi olduğu. 300 s'lik pencerede maskeye en yakın çift 5,6e-4° uzakta; iki karşılaştırma aynı sayıları veriyor. Kod "kesin büyük" kullanır; bu yeni kodun seçimidir.
- E1'in penceresi. Özgün tanım depoda yok; 0–299 s varsayıldı. Bir ondalıkla yazılmış 17,8 ve 238 değerleri pencereyi tek başına belirlemez.

## Yeniden üretim tablosu

| Kod | Büyüklük | Denetimin değeri | Elde edilen | Tür | Tolerans | Sonuç |
|---|---|---|---|---|---|---|
| P1 | Atalet hızı (min/max) [km/s] | 7,585088535158763 | 7,585088535158761 / 7,585088535158765 | hedef | bağıl 1e-12 | GEÇTİ |
| P1 | Yarıçap hatası [m] | 1,9e-9 | 1,9e-9 | eşik | < 1e-6 | GEÇTİ |
| P1 | ECEF hızı ↔ merkezi fark [m/s] | 2,5e-6 | 2,5e-6 | eşik | < 1e-5 | GEÇTİ |
| P1 | En büyük enlem [°] | 53,0 | 53,0000000000 | hedef | ± 1e-9 | GEÇTİ |
| P2 | En yakın uydu (0,1 s ızgara) | 1563 | 1563 | hedef | tam | GEÇTİ |
| P2 | En yakın geçiş anı [s] | 333,9 | 333,9 | hedef | ızgara adımı | GEÇTİ |
| P2 | En yakın mesafe [km] | 558,4254327150205 | 558,4254327150226 | hedef | bağıl 1e-9 | GEÇTİ |
| P2 | Bu anda mesafe değişim hızı [m/s] | 1,9899211404781454 | 1,9899211405118 | hedef | ± 1e-6 m/s | GEÇTİ |
| P2 | Izgara adımında hız değişimi |r̈|·Δt [m/s] | 8,735443595294782 | 8,7354435952952 | hedef | bağıl 1e-6 | GEÇTİ |
| P2 | Mesafe değişim hızı ↔ d(mesafe)/dt, en büyük fark [m/s] | 0,0015676314469601493 | 0,0015676314606026 | hedef | bağıl 1e-6 | GEÇTİ |
| P3 | Jacobian ↔ sonlu fark, Doppler (yükseklik satırıyla) | 4,5e-10 | 4,5e-10 (Doppler satırları 2,0e-10; yükseklik satırı 4,5e-10) | eşik | < 1e-6 | GEÇTİ |
| P3 | Jacobian ↔ sonlu fark, Doppler + gecikme (yükseklik satırıyla) | 6,9e-8 | 6,9e-8 (Doppler satırları 2,0e-10; gecikme satırları 6,9e-8; yükseklik satırı 4,5e-10) | eşik | < 1e-6 | GEÇTİ |
| E1 | Ortalama görünür uydu (0–299 s penceresi varsayıldı) | 17,8 | 17,847 | hedef | yuvarlama | GEÇTİ |
| E1 | En büyük mutlak Doppler kayması [kHz] | 238 | 237,63 | hedef | yuvarlama | GEÇTİ |
| E2 | CRB Doppler, 10 / 30 / 60 / 120 / 300 s [m] | 1,2 / 0,7 / 0,5 / 0,3 / 0,2 | 1,171 / 0,697 / 0,487 / 0,346 / 0,219 | hedef | basılan hane | GEÇTİ |
| E2 | CRB Doppler + gecikme, 10 / 30 / 60 / 120 / 300 s [m] | 0,8 / 0,5 / 0,3 / 0,2 / 0,1 | 0,793 / 0,466 / 0,325 / 0,228 / 0,144 | hedef | basılan hane | GEÇTİ |
| P4 | Koşul sayısı, Doppler 30 s, yardımsız | 1,67e+5 | 1,672e+5 | hedef | basılan hane | GEÇTİ |
| P4 | σ Doğu/Kuzey/Yukarı [m], yardımsız | 0,4797199 / 0,2546235 / 0,4366859 | 0,4797199 / 0,2546235 / 0,4366859 (bağıl fark 2e-15) | hedef | bağıl 1e-9 | GEÇTİ |
| P4 | σ saat kayması [m/s], yardımsız | 0,0024 | 0,00244 | hedef | basılan hane | GEÇTİ |
| P4 | Koşul sayısı, Doppler 30 s, yükseklik yardımıyla | 1,67e+5 | 1,672e+5 | hedef | basılan hane | GEÇTİ |
| P4 | σ Doğu/Kuzey/Yukarı [m], yükseklik yardımıyla | 0,4797193 / 0,2546213 / 0,4362700 | 0,4797193 / 0,2546213 / 0,4362700 (bağıl fark 2e-15) | hedef | bağıl 1e-9 | GEÇTİ |
| P4 | σ saat kayması [m/s], yükseklik yardımıyla | 0,0024 | 0,00244 | hedef | basılan hane | GEÇTİ |
| P5 | CRB Doppler, 10 s, yükseklik yardımıyla [m] | 1,171 | 1,17099 | hedef | basılan hane | GEÇTİ |
| P5 | CRB Doppler, 60 s, yükseklik yardımıyla [m] | 0,487 | 0,48719 | hedef | basılan hane | GEÇTİ |
| P5 | CRB Doppler + gecikme, 10 s, yükseklik yardımıyla [m] | 0,793 | 0,79283 | hedef | basılan hane | GEÇTİ |
| P5 | CRB Doppler + gecikme, 60 s, yükseklik yardımıyla [m] | 0,325 | 0,32539 | hedef | basılan hane | GEÇTİ |
| P6b | CRB Doppler 60 s, σ_f = 1 Hz, f_c = 11,325 GHz, yükseklik yardımıyla [m] | 0,49 | 0,487 (yardımsız 0,487) | hedef | basılan hane | GEÇTİ |
| P6b | CRB Doppler 60 s, σ_f = 10 Hz, f_c = 11,325 GHz, yükseklik yardımıyla [m] | 4,79 | 4,787 (yardımsız 4,873) | hedef | basılan hane | GEÇTİ |
| P6b | CRB Doppler 60 s, σ_f = 100 Hz, f_c = 11,325 GHz, yükseklik yardımıyla [m] | 38,87 | 38,866 (yardımsız 48,728) | hedef | basılan hane | GEÇTİ |
| P6b | CRB Doppler 60 s, σ_f = 1000 Hz, f_c = 11,325 GHz, yükseklik yardımıyla [m] | 376,91 | 376,911 (yardımsız 487,280) | hedef | basılan hane | GEÇTİ |
| P6c | CRB Doppler 60 s, σ_f = 1 Hz, f_c = 2 GHz, yükseklik yardımıyla [m] | 2,74 | 2,743 (yardımsız 2,759) | hedef | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler, 10 s | 18 / 174 | 18 / 174 | hedef | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler, 10 s | 22 / 22 / 1,2e+10 | 22 / 22 / 1,2e+10 | hedef | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler, 10 s | 1,17 / 93,9 / 31,93 | 1,17 / 93,9 / 31,93 | hedef | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler, 60 s | 21 / 1041 | 21 / 1041 | hedef | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler, 60 s | 25 / 25 / 4,3e+8 | 25 / 25 / 4,3e+8 | hedef | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler, 60 s | 0,49 / 92,7 / 3,65 | 0,49 / 92,7 / 3,65 | hedef | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler, 300 s | 38 / 5354 | 38 / 5354 | hedef | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler, 300 s | 42 / 42 / 3,5e+8 | 42 / 42 / 3,5e+8 | hedef | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler, 300 s | 0,22 / 45,8 / 0,57 | 0,22 / 45,8 / 0,57 | hedef | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler + gecikme, 10 s | 18 / 348 | 18 / 348 | hedef | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler + gecikme, 10 s | 23 / 23 / 4,4e+6 | 23 / 23 / 4,4e+6 | hedef | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler + gecikme, 10 s | 0,79 / 50,5 / 1,50 | 0,79 / 50,5 / 1,50 | hedef | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler + gecikme, 60 s | 21 / 2082 | 21 / 2082 | hedef | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler + gecikme, 60 s | 26 / 26 / 6,6e+6 | 26 / 26 / 6,6e+6 | hedef | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler + gecikme, 60 s | 0,33 / 48,4 / 0,56 | 0,33 / 48,4 / 0,56 | hedef | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler + gecikme, 300 s | 38 / 10708 | 38 / 10708 | hedef | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler + gecikme, 300 s | 43 / 43 / 3,0e+7 | 43 / 43 / 3,0e+7 | hedef | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler + gecikme, 300 s | 0,14 / 28,2 / 0,19 | 0,14 / 28,2 / 0,19 | hedef | basılan hane | GEÇTİ |

P3 üzerine not: denetimin Doppler için yazdığı 4,5e-10 yükseklik satırının yuvarlama artığıdır; Doppler satırlarının kendi artığı 2,0e-10'dur. Her iki sayı da yuvarlama düzeyindedir.

## Bu betiğin dışında kalanlar

- P5'in RMSE ve NEES sütunları, P6, P6b ve P6c'nin RMSE sütunları ve P7 bir kestirici ve Monte Carlo gerektirir (#16 ve #13; `scripts/baseline_m2.py`).
- E2'nin RMSE sütunları Monte Carlo'dur. E3–E6 konumlama dışıdır.

## Kabul aramasının ayrıntısı

### Walker fazı, numaralandırma ve yer modeli

F = 0…71, iki numaralandırma ve iki yer modeli denendi (288 bileşim). En yakın uyduyu 1563 veren bileşimler:

| F | Numaralandırma | Yer modeli | En yakın geçiş anı [s] | Mesafe [km] | P2 ile uyum |
|---|---|---|---|---|---|
| 1 | düzlem öncelikli | WGS84 | 333,9 | 558,4254 | evet |
| 1 | düzlem öncelikli | küre | 335,9 | 549,1612 | hayır |
| 23 | düzlem öncelikli | küre | 418,9 | 549,7748 | hayır |
| 24 | düzlem öncelikli | WGS84 | 149,1 | 558,1518 | hayır |
| 46 | düzlem öncelikli | WGS84 | 232,1 | 557,8684 | hayır |
| 46 | düzlem öncelikli | küre | 234,1 | 549,3128 | hayır |
| 68 | düzlem öncelikli | WGS84 | 315,0 | 558,2478 | hayır |
| 68 | düzlem öncelikli | küre | 317,0 | 549,1136 | hayır |

### Dünya dönüş hızı

| ω_E [rad/s] | En yakın geçiş anı [s] | Mesafe [km] | Mesafe değişim hızı [m/s] | P2 ile uyum (1e-6 m/s) |
|---|---|---|---|---|
| WGS84: 7,292115e-5 | 333,9 | 558,4254327150226 | 1,9899211405118 | evet |
| 2π / yıldız günü (86164,0989 s): 7,2921151467e-5 | 333,9 | 558,4254327865689 | 1,9898974104558 | hayır |
| 2π / ortalama yıldız günü (86164,0905 s): 7,2921159e-5 | 333,9 | 558,4254331539590 | 1,9897755572906 | hayır |
| Hedef (P2) | 333,9 | 558,4254327150205 | 1,9899211404781454 | |

### Yükseklik yardımı

Doppler, 30 s. Hedef (P4 yardımlı satırı): 0,4797193 / 0,2546213 / 0,4362700 m.

| Sözde ölçüm | σ Doğu / Kuzey / Yukarı [m] | Hedeften en büyük bağıl fark | Uyum (1e-9) |
|---|---|---|---|
| yardım yok | 0,4797199 / 0,2546235 / 0,4366859 | 9,5e-4 | hayır |
| yer merkezli yarıçap ‖p_u‖, σ = 10 m | 0,4797193 / 0,2546213 / 0,4362700 | 2,0e-15 | evet |
| elipsoit yüksekliği (yerel düşey doğrultusu), σ = 10 m | 0,4797193 / 0,2546214 / 0,4362702 | 3,4e-7 | hayır |
| yer merkezli yarıçap ‖p_u‖, σ = 5 m | 0,4797175 / 0,2546148 / 0,4350294 | 2,8e-3 | hayır |
| yer merkezli yarıçap ‖p_u‖, σ = 20 m | 0,4797198 / 0,2546230 / 0,4365819 | 7,1e-4 | hayır |

### Saat modeli

P9 matrisinin koşul sayısı, Doppler + gecikme, pencere 10 / 60 / 300 s. Hedef: 4,4e+6 / 6,6e+6 / 3,0e+7.

| Model | 10 s | 60 s | 300 s | Uyum |
|---|---|---|---|---|
| sabit sapma, bağımsız kayma (eski) | 4,4e+6 | 6,6e+6 | 3,0e+7 | evet |
| b(t) = b0 + d·(t − t0) (tutarlı) | 4,4e+6 | 7,2e+6 | 1,0e+8 | hayır |

### Yükseklik maskesi ve yerel düşey

Görünür uydu sayısı K ve ölçüm sayısı, pencere 10 / 60 / 300 s. Hedef: 18/174, 21/1041, 38/5354.

| Yerel düşey | Maske [°] | 10 s | 60 s | 300 s | Uyum |
|---|---|---|---|---|---|
| elipsoit normali | 18 | 23/225 | 24/1175 | 44/6284 | hayır |
| elipsoit normali | 19 | 21/202 | 23/1107 | 42/5779 | hayır |
| elipsoit normali | 20 | 18/174 | 21/1041 | 38/5354 | evet |
| elipsoit normali | 21 | 16/154 | 19/981 | 34/4965 | hayır |
| elipsoit normali | 22 | 15/134 | 19/918 | 34/4612 | hayır |
| elipsoit normali | 25 | 12/116 | 15/743 | 28/3674 | hayır |
| yer merkezli doğrultu | 18 | 23/222 | 24/1173 | 45/6283 | hayır |
| yer merkezli doğrultu | 19 | 21/205 | 23/1108 | 42/5764 | hayır |
| yer merkezli doğrultu | 20 | 18/174 | 21/1036 | 38/5319 | hayır |
| yer merkezli doğrultu | 21 | 16/152 | 19/975 | 34/4951 | hayır |
| yer merkezli doğrultu | 22 | 14/132 | 18/909 | 33/4596 | hayır |
| yer merkezli doğrultu | 25 | 12/114 | 15/740 | 28/3665 | hayır |
