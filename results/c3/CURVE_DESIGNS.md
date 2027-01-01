# D2 ve D3, daha yumuşak yükselteç eğrileriyle

`scripts/c3_curve_designs.py` üretir; elle değiştirilmez. Kurallar koşudan önce yazılıp gönderildi (DEC-59). Bu bir duyarlılık
sınamasıdır: Rapp s = 2 ana durum olarak kalıyor, saklanan hiçbir sonuç değişmedi.

**Soru.** D3'ün üstünlüğü, yani diziden çıkan bozulmayı hesaba katmanın kazancı, varsaydığımız yükselteç eğrisine mi bağlı?

## Ku bandı: makalenin iddiası (G1'in kuralı)

Aydınlatmada D3 eksi en iyi rakip, dB; beş kullanıcı yerleşiminin ortancası (en az – en çok). Kural: her hedefte ortanca en az
0,5 dB.

| Eğri | 2,4 dB | 4,4 dB | 5,9 dB | G1 kuralı |
|---|---|---|---|---|
| Rapp s = 2 (ana durum) | +1,50 (+1,23 – +2,17) | +1,32 (+1,13 – +1,70) | +1,14 (+0,97 – +1,25) | **tuttu** |
| Rapp s = 1 | +2,27 (+1,94 – +2,96) | +2,04 (+1,78 – +2,40) | +1,79 (+1,61 – +1,88) | **tuttu** |
| GaN, pay 3,9 dB | +2,09 (+1,82 – +2,78) | +1,87 (+1,67 – +2,23) | +1,62 (+1,48 – +1,67) | **tuttu** |

Yalnızca D2'ye göre (dB, aynı biçimde):

| Eğri | 2,4 dB | 4,4 dB | 5,9 dB |
|---|---|---|---|
| Rapp s = 2 (ana durum) | +1,53 (+1,25 – +2,19) | +1,35 (+1,16 – +1,77) | +1,16 (+1,00 – +1,34) |
| Rapp s = 1 | +2,36 (+1,99 – +3,05) | +2,11 (+1,82 – +2,48) | +1,85 (+1,64 – +1,96) |
| GaN, pay 3,9 dB | +2,19 (+1,87 – +2,90) | +1,94 (+1,69 – +2,29) | +1,68 (+1,50 – +1,70) |

DC yükü en çok 0,60 iken D3 eksi D2 (hüküm verilmez):

| Eğri | 2,4 dB | 4,4 dB | 5,9 dB |
|---|---|---|---|
| Rapp s = 2 (ana durum) | +0,06 (+0,01 – +0,11) | 0,00 (0,00 – +0,05) | 0,00 (0,00 – +0,11) |
| Rapp s = 1 | +1,06 (+0,94 – +1,16) | +0,67 (+0,58 – +0,77) | +0,30 (+0,14 – +0,36) |
| GaN, pay 3,9 dB | +0,90 (+0,72 – +1,04) | +0,51 (+0,38 – +0,64) | +0,06 (0,00 – +0,12) |

**Bu sınır eşit güç demek değildir.** D2'yi DC sınırından önce hata vektörü kuralı durdurabilir; D3 sınıra kadar kullanır.
D2'nin sınırın altında kaldığı Ku noktaları: s = 2 için 3/15, s = 1 için 14/15, GaN (3,9 dB) için 6/15. Aşağıda D3, aynı arama ve kalibrasyonla,
D2'nin gerçek DC yükünde yeniden tasarlandı. Bu hesap sonuçlar görüldükten sonra eklendi; hüküm verilmez.

| Eğri | D2'nin yükü | 2,4 dB | 4,4 dB | 5,9 dB |
|---|---|---|---|---|
| Rapp s = 2 (ana durum) | 0,59 – 0,60 | +0,02 (0,00 – +0,03) | 0,00 (0,00 – +0,05) | 0,00 (0,00 – +0,11) |
| Rapp s = 1 | 0,52 – 0,60 | +0,22 (+0,05 – +0,94) | +0,12 (+0,01 – +0,53) | +0,04 (−0,01 – +0,13) |
| GaN, pay 3,9 dB | 0,57 – 0,60 | +0,71 (+0,49 – +0,84) | +0,38 (+0,13 – +0,47) | +0,06 (0,00 – +0,12) |

Aynı hesapta D2 de yeniden tasarlandı ve saklanan D2'den en çok 0,06 dB ayrıldı. Bundan küçük farklar
anlam taşımaz.

## S bandı: tek yerleşim, hüküm yok

Hücre: D3 eksi D2 / D3 eksi en iyi rakip, dB. **\*** : s = 2'deki değerden 0,5 dB'den çok uzak.

| Eğri | −14,8 dB | −2,8 dB | 1,7 dB | 5,2 dB |
|---|---|---|---|---|
| Rapp s = 2 (ana durum) | +1,06 / +0,89 | +0,64 / +0,56 | +0,20 / +0,17 | +0,01 / 0,00 |
| Rapp s = 1 | +1,19 / +1,12 | +0,70 / +0,63 | 0,00 / 0,00 | +0,06 / 0,00 |
| GaN, pay 3,9 dB | +1,06 / +0,99 | +0,60 / +0,54 | 0,00 / 0,00 | +0,04 / 0,00 |
| GaN, pay 2,0 dB | +1,09 / +1,04 | +0,69 / +0,63 | +0,08 / +0,04 | +0,01 / 0,00 |

## Saklanan yerleşimde değerler

Aydınlatma, doyumda çalışan ideal diziye göre dB. DC yükü tam sürüşe göre. Son sütun: girişin ölçülen aralığın üstüne çıkan payı (D2 / D3).

| Bant | Hedef | Eğri | D2 | En iyi rakip | D3 | DC yükü, D2 / D3 | Aralık üstü örnek |
|---|---|---|---|---|---|---|---|
| Ku | 2,4 | Rapp s = 2 (ana durum) | −4,31 | −4,30 | −3,07 | 0,60 / 0,77 | – |
| Ku | 2,4 | Rapp s = 1 | −5,74 | −5,69 | −3,74 | 0,59 / 0,76 | – |
| Ku | 2,4 | GaN, pay 3,9 dB | −5,45 | −5,40 | −3,58 | 0,62 / 0,76 | %50 / %75 |
| Ku | 2,4 | GaN, pay 2,0 dB | −4,71 | −4,69 | −3,12 | 0,63 / 0,77 | %26 / %55 |
| Ku | 4,4 | Rapp s = 2 (ana durum) | −4,43 | −4,40 | −3,27 | 0,62 / 0,79 | – |
| Ku | 4,4 | Rapp s = 1 | −5,74 | −5,70 | −3,92 | 0,59 / 0,77 | – |
| Ku | 4,4 | GaN, pay 3,9 dB | −5,45 | −5,43 | −3,76 | 0,62 / 0,77 | %50 / %77 |
| Ku | 4,4 | GaN, pay 2,0 dB | −4,71 | −4,69 | −3,31 | 0,63 / 0,78 | %26 / %58 |
| Ku | 5,9 | Rapp s = 2 (ana durum) | −4,55 | −4,51 | −3,54 | 0,64 / 0,79 | – |
| Ku | 5,9 | Rapp s = 1 | −5,74 | −5,72 | −4,10 | 0,59 / 0,79 | – |
| Ku | 5,9 | GaN, pay 3,9 dB | −5,46 | −5,43 | −3,95 | 0,62 / 0,79 | %50 / %80 |
| Ku | 5,9 | GaN, pay 2,0 dB | −4,72 | −4,70 | −3,56 | 0,65 / 0,80 | %30 / %61 |
| S | −14,8 | Rapp s = 2 (ana durum) | −4,35 | −4,18 | −3,29 | 0,60 / 0,65 | – |
| S | −14,8 | Rapp s = 1 | −5,79 | −5,72 | −4,60 | 0,57 / 0,57 | – |
| S | −14,8 | GaN, pay 3,9 dB | −5,53 | −5,46 | −4,47 | 0,58 / 0,58 | %40 / %40 |
| S | −14,8 | GaN, pay 2,0 dB | −4,72 | −4,66 | −3,63 | 0,63 / 0,63 | %27 / %27 |
| S | −2,8 | Rapp s = 2 (ana durum) | −4,36 | −4,27 | −3,72 | 0,60 / 0,65 | – |
| S | −2,8 | Rapp s = 1 | −5,81 | −5,74 | −5,11 | 0,57 / 0,57 | – |
| S | −2,8 | GaN, pay 3,9 dB | −5,55 | −5,48 | −4,95 | 0,58 / 0,58 | %40 / %40 |
| S | −2,8 | GaN, pay 2,0 dB | −4,74 | −4,68 | −4,05 | 0,63 / 0,63 | %27 / %27 |
| S | 1,7 | Rapp s = 2 (ana durum) | −4,51 | −4,48 | −4,31 | 0,64 / 0,65 | – |
| S | 1,7 | Rapp s = 1 | −5,96 | −5,96 | −5,96 | 0,57 / 0,57 | – |
| S | 1,7 | GaN, pay 3,9 dB | −5,79 | −5,79 | −5,79 | 0,58 / 0,58 | %40 / %40 |
| S | 1,7 | GaN, pay 2,0 dB | −4,73 | −4,70 | −4,66 | 0,63 / 0,63 | %27 / %27 |
| S | 5,2 | Rapp s = 2 (ana durum) | −6,32 | −6,31 | −6,31 | 0,65 / 0,65 | – |
| S | 5,2 | Rapp s = 1 | −9,75 | −9,69 | −9,69 | 0,57 / 0,57 | – |
| S | 5,2 | GaN, pay 3,9 dB | −9,21 | −9,17 | −9,17 | 0,58 / 0,58 | %40 / %40 |
| S | 5,2 | GaN, pay 2,0 dB | −7,01 | −7,00 | −6,99 | 0,63 / 0,63 | %27 / %27 |

## Kontroller ve sınırlar

- s = 2 ile koşulan beş noktada D2 ve D3 saklanan değerlerden en çok 0,000 dB ayrılıyor (izin verilen 0,05 dB).
- Her tasarımda çözümsel aydınlatma ve SINDR, eğrinin benzetimiyle en çok 0,04 dB ayrılıyor (izin verilen 0,1 dB).
- D2 de D3 de yükselteç eğrisini tam bilir. Eğrinin yanlış bilinmesi ve bellek etkisi burada yoktur.
- Ku'da GaN satırları ölçülmüş bir yükselteci sınamaz: D3'ün girişinin çoğu ölçülen aralığın üstündedir, orada varsayılan
  devam geçerlidir. Bu satırlar faz kaydıran yumuşak bir eğrinin sonucudur.
- GaN eğrisi 8 GHz'te ölçülmüş bir yer yükselteci örneğidir; uydu yükselteci değildir (`PA_SENSITIVITY.md`).
- Yayın sızıntısı ve maske her elemanda aynı kuralla sınırlıdır; sürüş tavanı ana durumlardaki gibi 10 dB'dir. Ku'da
  yumuşak eğrilerde sürüşü yayın kuralı değil bu tavan keser; s = 2'de sızıntı kuralı 9,8 dB'de durdurur. Tavana yalnızca
  D3'ün elemanları değer, yani tavan D3'ün lehine çalışmaz.
