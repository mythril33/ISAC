# E6'nın kuru provası: yazılımda eklenen yankı

`scripts/c3_echo_dryrun.py` ile üretildi. **Donanım yok; hiçbir satır ölçüm değildir.**
Yükselteç, radyo ve yankı benzetimdir; “ölçülen” sözcüğü burada benzetilmiş kayıttan okunan
demektir. Tanımlar ve eşikler: `docs/c3/EXPERIMENT_PLAN.md`, Bölüm 2, E6. Hesap:
`scripts/c3_echo.py` ve `src/satisac/post/echo.py`.

Aile başına 8 sinyal, sinyal başına 4096 sembol, kayıt başına 5 çerçeve, tek tohum kümesi (seed 20261222). Tipik radyo: `results/c3/bench_dryrun.md` ile aynı varsayımlar.

## 1. Beklenen değerler (Rapp s = 2, tipik radyo)

Γ [dB]: eğriden öngörülen / benzetilmiş kayıttan ölçülen ± kayıtlar üzerinden standart hata. Sızıntı
oranı 24 dB; sütunlar doğrudan yolun sembol başına düzeyidir. Tire: referans çıkışın tamamını
açıklıyor.

| Aile | Referans | Yol yok | 12 dB | 22 dB | Açıklanamayan pay [dB] | Artığın gürültüye eşit olduğu yol [dB] |
|---|---|---|---|---|---|---|
| Gauss | İ | 12,87 / 12,85 ± 0,04 | 11,40 / 11,39 ± 0,03 | 5,87 / 5,85 ± 0,04 | −15,29 / −15,27 | 15,97 / 15,95 |
| Gauss | M | 13,00 / 12,98 ± 0,04 | 13,00 / 12,98 ± 0,04 | 13,00 / 12,90 ± 0,04 | −75,95 / −39,10 | 76,85 / 39,16 |
| Gauss | K | 13,00 / 12,98 ± 0,04 | 13,00 / 12,98 ± 0,04 | 13,00 / 12,94 ± 0,04 | – / −41,78 | – / 42,10 |
| Sabit zarf | İ | 14,83 / 14,82 ± 0,01 | 14,31 / 14,29 ± 0,01 | 11,26 / 11,21 ± 0,01 | −21,63 / −21,57 | 22,81 / 22,73 |
| Sabit zarf | M | 14,86 / 14,85 ± 0,01 | 14,86 / 14,84 ± 0,01 | 14,86 / 14,75 ± 0,01 | −80,32 / −40,01 | 81,33 / 40,20 |
| Sabit zarf | K | 14,86 / 14,85 ± 0,01 | 14,86 / 14,84 ± 0,01 | 14,86 / 14,79 ± 0,01 | – / −42,17 | – / 42,48 |
| Kırpma −6 dB | İ | 15,07 / 15,06 ± 0,01 | 14,58 / 14,56 ± 0,01 | 11,65 / 11,59 ± 0,02 | −22,42 / −22,35 | 23,30 / 23,21 |
| Kırpma −6 dB | İ-v | 14,30 / 14,29 ± 0,01 | 7,65 / 7,65 ± 0,05 | −1,41 / −1,41 ± 0,06 | −7,79 / −7,79 | 8,50 / 8,50 |
| Kırpma −6 dB | M | 15,10 / 15,09 ± 0,01 | 15,10 / 15,08 ± 0,01 | 15,10 / 14,98 ± 0,01 | −79,97 / −39,98 | 80,95 / 39,97 |
| Kırpma −6 dB | K | 15,10 / 15,09 ± 0,01 | 15,10 / 15,08 ± 0,01 | 15,10 / 15,02 ± 0,01 | – / −41,95 | – / 42,25 |

Aynı kayıtlarda aileler arasındaki farklar (ölçülen, ortalama ± standart hata) [dB]:

| Aileler | Referans | yol yok | 12 dB | 22 dB |
|---|---|---|---|---|
| Sabit zarf − Gauss | İ | +1,96 ± 0,04 | +2,90 ± 0,03 | +5,36 ± 0,04 |
| Sabit zarf − Gauss | M | +1,86 ± 0,04 | +1,86 ± 0,04 | +1,85 ± 0,04 |
| Sabit zarf − Gauss | K | +1,86 ± 0,04 | +1,86 ± 0,04 | +1,84 ± 0,04 |
| Kırpma −6 dB − Gauss | İ | +2,21 ± 0,03 | +3,17 ± 0,03 | +5,74 ± 0,04 |
| Kırpma −6 dB − Gauss | İ-v | +1,44 ± 0,02 | −3,74 ± 0,02 | −7,26 ± 0,05 |
| Kırpma −6 dB − Gauss | M | +2,10 ± 0,03 | +2,10 ± 0,03 | +2,08 ± 0,03 |
| Kırpma −6 dB − Gauss | K | +2,10 ± 0,03 | +2,10 ± 0,03 | +2,08 ± 0,03 |
| Kırpma −6 dB − Sabit zarf | İ | +0,25 ± 0,02 | +0,27 ± 0,02 | +0,38 ± 0,03 |
| Kırpma −6 dB − Sabit zarf | İ-v | −0,52 ± 0,02 | −6,64 ± 0,05 | −12,62 ± 0,06 |
| Kırpma −6 dB − Sabit zarf | M | +0,24 ± 0,02 | +0,24 ± 0,02 | +0,23 ± 0,02 |
| Kırpma −6 dB − Sabit zarf | K | +0,24 ± 0,02 | +0,24 ± 0,02 | +0,23 ± 0,02 |

**Yazılım denetimi (sayısal yankı).** Kayıt başına 400 gürültü çekimi, yankı düzeyi 7, 10, 13, 16 ve 19 dB. Γ ≥ 7 dB olan 130 hücrede formülden en büyük fark +0,10 dB (Kırpma −6 dB, M, 22 dB, yankı 7 dB; eşik 0,2 dB). Bu, tek bir kayıt kümesinin sonucudur. Radyonun taşıyıcı sızıntısı farkı
kümeden kümeye değiştirir; denetim yazılım doğruyken de kalabilir (plan, Bölüm 2, E6).

## 2. Radyonun tek başına payı

Yükselteç yok; sabit zarflı bir sinyal, 3–5. çerçeveler. Açıklanamayan pay [dB]. Sürüş, doyuma göre
dB (doyum tam ölçeğin 15,9 dB altında). Yükselteç olmayınca çıkış doymaz; alıcı en üst seviyelerde
taşmasın diye alıcı kazancı 5 dB düşüktür. Verici kazancının altı değeri benzetilmedi.

| Radyo | −2,5 dB | −0,5 dB | +1,5 dB | +3,5 dB |
|---|---|---|---|---|
| tipik radyo | −39,4 | −39,9 | −39,8 | −38,6 |
| sızıntısı 34 dB olan radyo | −37,2 | −35,7 | −33,3 | −30,7 |
| tipik radyo, bağlantıda 0,2 yankı | −15,6 | −15,6 | −15,6 | −15,6 |
| tipik radyo, bağlantıda 0,1 yankı | −21,3 | −21,3 | −21,3 | −21,2 |

Adım 1'in sayısal seviyelerinde (tam ölçeğe göre):

| Radyo | −17 dB | −16 dB | −15 dB | −14 dB | −13 dB | −12 dB | −11 dB |
|---|---|---|---|---|---|---|---|
| tipik radyo | −39,8 | −39,9 | −39,8 | −39,6 | −39,2 | −38,4 | −37,5 |
| sızıntısı 34 dB olan radyo | −36,2 | −35,2 | −34,1 | −32,8 | −31,4 | −30,1 | −28,8 |
| tipik radyo, bağlantıda 0,2 yankı | −15,6 | −15,6 | −15,6 | −15,6 | −15,6 | −15,6 | −15,5 |
| tipik radyo, bağlantıda 0,1 yankı | −21,3 | −21,3 | −21,3 | −21,3 | −21,2 | −21,2 | −21,1 |

E6c kalırsa yükselteç hakkında yazabilmek için (sabit zarf, 22 dB):

| Radyo | Öngörülen seviyede payı [dB] | M'nin payı en az [dB] | Karşılığı olan kayıp [dB] |
|---|---|---|---|
| tipik radyo | −39,7 | −29,7 | 1,0 |
| sızıntısı 34 dB olan radyo | −33,3 | −23,3 | 3,2 |

E6b'nin ön koşulu Rapp s = 2 için en çok −31,6 dB pay ister; bu pay 22 dB'lik doğrudan yolda tek başına 0,65 dB kaybettirir.

## 3. Kural hatayı yakalıyor mu?

En büyük farklar [dB] (öngörü − ölçüm, kayıt ortalamalarının mutlak değerce en büyüğü). Eşikler: E6a
0,3 / 0,1; E6b 0,5; E6c 0,5; zincir denetimi 0,2.

| Benzetilen zincir | E6a: Γ / η | E6b | E6c | Zincir denetimi | 22 dB'de M − İ, en küçük (ölçülen) |
|---|---|---|---|---|---|
| Rapp s = 2 | 0,02 / 0,00 | 0,06 | 0,12 | 0,07 | 3,39 |
| Rapp s = 1,2, 10° faz | 0,01 / 0,00 | 0,05 | 0,11 | 0,07 | 3,37 |
| Rapp s = 2, 40° faz | 0,00 / 0,00 | 0,06 | 0,13 | 0,08 | 3,66 |
| Rapp s = 2, sızıntısı 34 dB olan radyo | 0,01 / 0,00 | 0,05 | 0,10 | 0,07 | 3,42 |
| Rapp s = 2, 30 dB altta sızma (0°) | 0,02 / 0,00 | 0,04 | 0,09 | 0,07 | 3,41 |
| yükselteçten önce bir sembol gecikmeli 0,2 yankı | 0,68 / 0,19 | 5,25 | 7,00 | 0,08 | 1,71 |
| yükselteçten sonra bir sembol gecikmeli 0,2 yankı | 0,29 / 0,14 | 6,05 | 8,40 | 0,08 | 0,65 |
| yükselteçten sonra bir sembol gecikmeli 0,1 yankı | 0,14 / 0,04 | 2,82 | 4,13 | 0,07 | 1,62 |

Planın kuralıyla verilen hükümler. “Adım 1'de görülüyor”: yankı radyoda ya da kablolarda, yükselteçsiz
kayıtta da var. “Görülmüyor”: yükseltecin kendi belleği ya da yalnızca yükselteçle takılan bir parça.

| Benzetilen zincir | Radyo tek başına [dB] | E6b için en çok [dB] | E6c kalırsa en çok [dB] | E6a | E6b | E6c | Zincir |
|---|---|---|---|---|---|---|---|
| Rapp s = 2 | −39,7 | −31,6 | −50,0 | geçti | geçti | geçti | geçti |
| Rapp s = 1,2, 10° faz | −39,7 | −32,0 | −49,8 | geçti | geçti | geçti | geçti |
| Rapp s = 2, 40° faz | −39,8 | −31,7 | −49,9 | geçti | geçti | geçti | geçti |
| Rapp s = 2, sızıntısı 34 dB olan radyo | −33,3 | −31,7 | −50,1 | geçti | geçti | geçti | geçti |
| Rapp s = 2, 30 dB altta sızma (0°) | −39,7 | −31,7 | −50,2 | geçti | geçti | geçti | geçti |
| yükselteçten önce bir sembol gecikmeli 0,2 yankı; Adım 1'de görülüyor | −15,6 | −31,7 | −27,4 | kaldı | hüküm yok | belirsiz | geçti |
| yükselteçten önce bir sembol gecikmeli 0,2 yankı; Adım 1'de görülmüyor | −39,7 | −31,7 | −27,4 | kaldı | kaldı | kaldı | geçti |
| yükselteçten sonra bir sembol gecikmeli 0,2 yankı; Adım 1'de görülüyor | −15,6 | −31,7 | −25,6 | kaldı | hüküm yok | belirsiz | geçti |
| yükselteçten sonra bir sembol gecikmeli 0,2 yankı; Adım 1'de görülmüyor | −39,7 | −31,7 | −25,6 | kaldı | kaldı | kaldı | geçti |
| yükselteçten sonra bir sembol gecikmeli 0,1 yankı; Adım 1'de görülüyor | −21,3 | −31,7 | −31,3 | geçti | hüküm yok | belirsiz | geçti |
| yükselteçten sonra bir sembol gecikmeli 0,1 yankı; Adım 1'de görülmüyor | −39,7 | −31,7 | −31,3 | geçti | kaldı | kaldı | geçti |

## 4. Denetim

Bütün hükümler planın her durum için yazdığıyla aynı.
