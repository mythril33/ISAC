# N0 yeniden üretimi: denetim sayıları temiz kodla

Üretildi: 2026-12-09 · `scripts/repro_audit_n0.py` · leoloc 0.1.0 · Python 3.13.18 · numpy 2.5.5. Bu dosya betik tarafından yazılır; elle düzenlenmez.

Hedefler: `docs/thesis-audit/audit_evidence/audit_probe_log.txt` (P1–P9) ve `original_scripts_rerun_log.txt` (E1). Kapsam N0'dır: efemeris hatası yok, yalnızca deterministik büyüklükler. P9 efemeris hatasını bilgi matrisine nuisance olarak katar ama gürültülü kestirim yapmaz.

**Sonuç: 39/39 satır GEÇTİ, 0 satır FARK.**

## Geri çıkarılan kabuller

Eski kodun bu kabulleri belgelerde yazılı değildi. Her biri aşağıdaki hedeflerden belirlendi; denenen alternatifler en altta.

| Kabul | Değer | Belirleyen hedef |
|---|---|---|
| Walker faz parametresi ve uydu numaralandırması | F = 1; k = düzlem · 22 + yuva (düzlem öncelikli) | P2: en yakın uydu 1563, an 333,9 s, mesafe 558,4254 km |
| Kullanıcı konumu | WGS84 elipsoidi (jeodezik enlem) | P2: küre modeli mesafeyi yaklaşık 9 km kısa verir |
| Yerel düşey | Elipsoit normali | P4 (σ bileşenleri) ve P9 (görünürlük sayıları) |
| Dünya dönüş hızı ve başlangıç açısı | ω_E = 7,292115e-5 rad/s (WGS84); t = 0'da açı 0 | P2: mesafe değişim hızı 1e-10 içinde |
| Yükseklik maskesi | 20° (kesin büyük) | P9 ve E1: görünür uydu ve ölçüm sayıları |
| Ölçüm gürültüsü | σ_f = 1 Hz (σ_ṙ = c/f_c · 1 Hz), σ_ρ = 3 m | P4, P5 (denetim belgelerinde de yazılı) |
| Yükseklik yardımı | Yer merkezli yarıçap ‖p_u‖ için sözde ölçüm, σ = 10 m | P4 (yardımlı satır), P5 |
| Saat | Sabit sapma 300 m, kayma 0,5 m/s (eski, tutarsız model; yalnızca yeniden üretim için) | P3, P9 (durum boyutu) |
| Zaman ızgarası | t = 0, 1, …, W − 1 s | P9 ölçüm sayıları |

## Yeniden üretim tablosu

| Kod | Büyüklük | Hedef (denetim) | Elde edilen | Tolerans | Sonuç |
|---|---|---|---|---|---|
| P1 | Atalet hızı (min/max) [km/s] | 7,585088535158763 | 7,585088535158761 / 7,585088535158765 | bağıl 1e-12 | GEÇTİ |
| P1 | Yarıçap hatası [m] | 1,9e-9 | 1,9e-9 | < 1e-6 | GEÇTİ |
| P1 | ECEF hızı ↔ merkezi fark [m/s] | 2,5e-6 | 2,5e-6 | < 1e-5 | GEÇTİ |
| P1 | En büyük enlem [°] | 53,0 | 53,000 | ± 0,05 | GEÇTİ |
| P2 | En yakın uydu (0,1 s ızgara) | 1563 | 1563 | tam | GEÇTİ |
| P2 | En yakın geçiş anı [s] | 333,9 | 333,9 | ızgara adımı | GEÇTİ |
| P2 | En yakın mesafe [km] | 558,4254327150205 | 558,4254327150226 | ± 0,01 km | GEÇTİ |
| P2 | Bu anda mesafe değişim hızı [m/s] | 1,9899211404781454 | 1,9899211405118 | ± 0,01 m/s | GEÇTİ |
| P3 | Jacobian ↔ sonlu fark, Doppler | 4,5e-10 | 2,0e-10 | < 1e-6 | GEÇTİ |
| P3 | Jacobian ↔ sonlu fark, Doppler + gecikme | 6,9e-8 | 6,9e-8 | < 1e-6 | GEÇTİ |
| E1 | Ortalama görünür uydu (0–299 s) | 17,8 | 17,847 | yuvarlama | GEÇTİ |
| E1 | En büyük mutlak Doppler kayması [kHz] | 238 | 237,63 | yuvarlama | GEÇTİ |
| P4 | Koşul sayısı, Doppler 30 s, yardımsız | 1,67e+5 | 1,672e+5 | %1 | GEÇTİ |
| P4 | σ Doğu/Kuzey/Yukarı [m], yardımsız | 0,4797 / 0,2546 / 0,4367 | 0,4797 / 0,2546 / 0,4367 (bağıl fark 2e-15) | %1 | GEÇTİ |
| P4 | σ saat kayması [m/s] | 0,0024 | 0,00244 | yuvarlama | GEÇTİ |
| P4 | Koşul sayısı, Doppler 30 s, yükseklik yardımıyla | 1,67e+5 | 1,672e+5 | %1 | GEÇTİ |
| P4 | σ Doğu/Kuzey/Yukarı [m], yükseklik yardımıyla | 0,4797 / 0,2546 / 0,4363 | 0,4797 / 0,2546 / 0,4363 (bağıl fark 2e-15) | %1 | GEÇTİ |
| P5 | CRB Doppler, 10 s [m] | 1,171 | 1,1710 | %0,5 | GEÇTİ |
| P5 | CRB Doppler, 60 s [m] | 0,487 | 0,4872 | %0,5 | GEÇTİ |
| P5 | CRB Doppler + gecikme, 10 s [m] | 0,793 | 0,7928 | %0,5 | GEÇTİ |
| P5 | CRB Doppler + gecikme, 60 s [m] | 0,325 | 0,3254 | %0,5 | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler, 10 s | 18 / 174 | 18 / 174 | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler, 10 s | 22 / 22 / 1,2e+10 | 22 / 22 / 1,2e+10 | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler, 10 s | 1,17 / 93,9 / 31,93 | 1,17 / 93,9 / 31,93 | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler, 60 s | 21 / 1041 | 21 / 1041 | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler, 60 s | 25 / 25 / 4,3e+8 | 25 / 25 / 4,3e+8 | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler, 60 s | 0,49 / 92,7 / 3,65 | 0,49 / 92,7 / 3,65 | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler, 300 s | 38 / 5354 | 38 / 5354 | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler, 300 s | 42 / 42 / 3,5e+8 | 42 / 42 / 3,5e+8 | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler, 300 s | 0,22 / 45,8 / 0,57 | 0,22 / 45,8 / 0,57 | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler + gecikme, 10 s | 18 / 348 | 18 / 348 | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler + gecikme, 10 s | 23 / 23 / 4,4e+6 | 23 / 23 / 4,4e+6 | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler + gecikme, 10 s | 0,79 / 50,5 / 1,50 | 0,79 / 50,5 / 1,50 | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler + gecikme, 60 s | 21 / 2082 | 21 / 2082 | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler + gecikme, 60 s | 26 / 26 / 6,6e+6 | 26 / 26 / 6,6e+6 | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler + gecikme, 60 s | 0,33 / 48,4 / 0,56 | 0,33 / 48,4 / 0,56 | basılan hane | GEÇTİ |
| P9 | Görünür uydu K ve ölçüm sayısı, Doppler + gecikme, 300 s | 38 / 10708 | 38 / 10708 | tam | GEÇTİ |
| P9 | Boyut, rank, koşul sayısı, Doppler + gecikme, 300 s | 43 / 43 / 3,0e+7 | 43 / 43 / 3,0e+7 | boyut ve rank tam; koşul 2 hane | GEÇTİ |
| P9 | CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], Doppler + gecikme, 300 s | 0,14 / 28,2 / 0,19 | 0,14 / 28,2 / 0,19 | basılan hane | GEÇTİ |

## Bu artışın dışında kalanlar

- P5'in RMSE ve NEES sütunları, P6 (efemeris hatalı Monte Carlo), P7 (tutarlı saat modelinin etkisi) bir kestirici ve Monte Carlo gerektirir. Sonraki artışta yeniden üretilecek: #16 (Gauss-Newton, Monte Carlo, NEES) ve #13 (saat modeli).
- E2–E6 tabloları: E2'nin CRB sütunu P5 ve P9 ile örtüşür; RMSE sütunları Monte Carlo'dur. E3–E6 konumlama dışıdır.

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

| ω_E | En yakın geçiş anı [s] | Mesafe [km] | Mesafe değişim hızı [m/s] |
|---|---|---|---|
| WGS84 7,292115e-5 | 333,9 | 558,4254327150226 | 1,9899211405118 |
| IERS 7,2921159e-5 | 333,9 | 558,4254331539590 | 1,9897755572906 |
| Hedef (P2) | 333,9 | 558,4254327150205 | 1,9899211404781454 |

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
