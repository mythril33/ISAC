# Yükselteç eğrisine duyarlılık: izinli çıkış gücü

`scripts/c3_pa_sensitivity.py` üretir; elle değiştirilmez. Kurallar koşudan önce yazıldı (DEC-58). Ana sonuçlar
değişmedi: hiçbir tasarım yeniden koşulmadı ve Rapp s = 2 ana durum olarak kalıyor.

**Soru.** Yayın kuralları sabit zarflı sinyale Gauss benzeri sinyalden ne kadar çok ortalama çıkış gücü bırakıyor, ve bu
oran varsaydığımız Rapp eğrisine mi bağlı?

## Sonuç

| Kural | Rapp s = 2 (ana durum) | GaN eğrisi, makalenin verdiği iki doyum düzeyi | En büyük değişim | Ölçülen aralığın üstündeki örnek, Gauss / sabit zarf | 0,5 dB ölçütüne göre |
|---|---|---|---|---|---|
| S, 24 dB ve maske | 1,84 dB | 2,14 – 2,22 dB | 0,38 dB | %24–40 / %74–86 | duyarlı değil |
| Ku, 16 dB ve maske | 0,26 dB | 0,40 – 0,45 dB | 0,20 dB | %85–90 / %96–97 | duyarlı değil |
| 30 dB, yalnız sızıntı | 2,70 dB | 3,11 – 3,11 dB | 0,40 dB | %0 / %0 | duyarlı değil |

GaN satırları doyum payı 2,0 ve 3,9 dB ile, üç ek noktasının hepsini kapsar.

**Nasıl okunmalı.**

- Yalnızca **30 dB** satırı bütünüyle ölçülen aralıkta kalır; ölçülmüş eğrinin doğrudan verdiği sonuç odur.
- **S** satırında sabit zarflı sinyalin çoğu ölçülen aralığın üstündedir. Oran, denenen bütün devamlarda ana duruma
  yakın kalıyor; ama bu, varsayılan devamlar için geçerlidir.
- **Ku** satırında örneklerin neredeyse hepsi aralığın dışındadır ve sürüşü çoğu kez kural değil bizim 10 dB'lik
  tavanımız durdurur. Bu eğri Ku sonucunu **sınamaz**; satır yalnızca varsayılan devamın davranışını gösterir.
- Faz kayması önemlidir: atılırsa 30 dB'de oran 3,11 dB'den 3,61 dB'ye çıkar ve 0,5 dB ölçütünü aşar.
- Oran az değişse de güç düzeyi değişir: S kuralında Gauss sinyalinin izinli çıkışı doyumun 3,14 dB altından
  4,32 dB altına iner (GaN, pay 3,9 dB).

**Söylemedikleri.** Bu tablo tek bir yükselteç elemanına bakar. D2, D3 ve D4 bu eğrilerle tasarlanmadı; D3'ün D2'ye
üstünlüğü ve eşit DC güçteki sonuçlar hakkında bir şey söylemez. Eğriler yer donanımının 7–15 GHz ölçümleridir;
uydu yükselteci değildir ve bizim 2 ve 11 GHz'imizde ölçülmemiştir. Bellek hesaba katılmadı.

## Eğriler ve eksik kalan bölge

Kaynak: arXiv 2610.19889 (2026), Tablo III, belleksiz polinomlar. Yalnızca ölçülen en büyük giriş genliğine kadar
geçerlidir. İzinli sürüşte sinyalin bir bölümü bunun üstüne çıkar; orada yükseltecin ne yaptığını polinom söylemez.
Bu yüzden **doyum payı** ayrı bir parametredir: doyum çıkışının, eğrinin bittiği yerdeki çıkışın kaç dB üstünde olduğu.
Pay 0 ise çıkış orada sabit tutulur. Pay artıysa polinom aralığın 0,9'una kadar kullanılır; sonrası, orada aynı
değeri ve aynı eğimi olan ve verilen düzeyde doyan bir Rapp eğrisidir. Polinomun bittiği yerden sonra faz sabit tutulur.

GaN yükselteç için pay makaleden hesaplandı. Eğrinin sonu, 1 dB sıkışma noktasındaki çıkışın 7,7 dB üstündedir;
o nokta 24,5–25,0 dBm olduğuna göre eğri yaklaşık 32,5 dBm'de biter (±0,25 dB). Makalede ölçülen en büyük tepe
34,5 dBm (pay 2,0 dB), üretici belgesindeki doyum 36,4 dBm'dir (pay 3,9 dB). Demek ki pay 0 bu yükselteç
için gerçekçi değildir: yükseltecin ölçülmüş tepeleri bunun üstündedir.

*Yoklama.* Pay 3,9 dB ile kurulan eğri 34,5 dBm çıkışta 5,5 dB sıkışıyor; makale en yüksek sürüşte 5,2 dB
yazıyor. O ölçüm başka bir sürüş düzeyindedir ve küçük işaret kazancı düzeyler arasında 1,4 dB değişir; uyum bu
yüzden ancak kabaca beklenebilir.

## Bütün satırlar

Değer: sabit zarf eksi Gauss, izinli ortalama çıkış gücü, dB. **\*** : iki sinyalden en az birinin örneklerinin %1'inden
fazlası ölçülen aralığın üstünde; değer seçilen devama bağlıdır.

| Yükselteç | Doyum payı | S, 24 dB ve maske | Ku, 16 dB ve maske | 30 dB, yalnız sızıntı |
|---|---|---|---|---|
| Rapp s = 1 | – | 1,95 | 0,38 | 2,63 |
| **Rapp s = 2 (ana durum)** | – | 1,84 | 0,26 | 2,70 |
| Rapp s = 3 | – | 1,87 | 0,25 | 2,84 |
| ideal kırpıcı | – | 2,02 | 0,24 | 3,24 |
| GaN, 8 GHz | 0,0 dB | 2,24* | 0,30* | 3,11 |
| GaN, 8 GHz | 1,0 dB | 2,17* | 0,35* | 3,11 |
| GaN, 8 GHz | 2,0 dB | 2,15* | 0,40* | 3,11 |
| GaN, 8 GHz | 3,0 dB | 2,16* | 0,44* | 3,11 |
| GaN, 8 GHz | 3,9 dB | 2,19* | 0,45* | 3,11 |
| GaN, 8 GHz | 6,0 dB | 2,31* | 0,47* | 3,11 |
| GaN, 8 GHz, faz kayması atılmış | 0,0 dB | 2,04* | 0,30* | 3,64 |
| GaN, 8 GHz, faz kayması atılmış | 1,0 dB | 2,01* | 0,35* | 3,61 |
| GaN, 8 GHz, faz kayması atılmış | 2,0 dB | 2,00* | 0,40* | 3,61 |
| GaN, 8 GHz, faz kayması atılmış | 3,0 dB | 2,02* | 0,44* | 3,61* |
| GaN, 8 GHz, faz kayması atılmış | 3,9 dB | 2,06* | 0,45* | 3,61* |
| GaN, 8 GHz, faz kayması atılmış | 6,0 dB | 2,21* | 0,47* | 3,61* |
| TLPA, 7,225 GHz, 200 MHz | 0,0 dB | 1,97* | 0,24* | 3,21* |
| TLPA, 7,225 GHz, 200 MHz | 2,0 dB | 1,91* | 0,27* | 3,10* |
| TLPA, 7,225 GHz, 200 MHz | 4,0 dB | 1,88* | 0,35* | 3,06* |
| TLPA, 15 GHz, 100 MHz | 0,0 dB | 1,95* | 0,24* | 3,05* |
| TLPA, 15 GHz, 100 MHz | 2,0 dB | 1,85* | 0,28* | 2,72* |
| TLPA, 15 GHz, 100 MHz | 4,0 dB | 1,89* | 0,36* | 2,58* |
| TLPA, 15 GHz, 200 MHz | 0,0 dB | 1,95* | 0,24* | 2,98* |
| TLPA, 15 GHz, 200 MHz | 2,0 dB | 1,84* | 0,31* | 2,67* |
| TLPA, 15 GHz, 200 MHz | 4,0 dB | 1,90* | 0,37* | 2,55* |

TLPA'nın doyum çıkışı makalede yok; 0, 2 ve 4 dB yalnızca örnektir.

## Ayrıntı: GaN ve ana durum

Sürüş ve çıkış doyuma göre dB; sürüşün 0 dB'si, doğrusal bir yükseltecin doyuma ulaşacağı düzeydir. Tavan 10 dB'dir.

| Yükselteç | Kural | Sinyal | Sürüş | Çıkış | Durduran | Aralık üstü örnek |
|---|---|---|---|---|---|---|
| Rapp s = 2 | S | Gauss | −0,9 | −3,14 | sızıntı | – |
| Rapp s = 2 | S | sabit zarf | 1,5 | −1,30 | sızıntı | – |
| Rapp s = 2 | Ku | Gauss | 9,8 | −0,41 | sızıntı | – |
| Rapp s = 2 | Ku | sabit zarf | 9,6 | −0,15 | maske | – |
| Rapp s = 2 | 30 dB | Gauss | −4,6 | −5,51 | sızıntı | – |
| Rapp s = 2 | 30 dB | sabit zarf | −1,7 | −2,80 | sızıntı | – |
| GaN, pay 0 | S | Gauss | 0,5 | −3,07 | sızıntı | %10,7 |
| GaN, pay 0 | S | sabit zarf | 3,4 | −0,83 | sızıntı | %38,4 |
| GaN, pay 0 | Ku | Gauss | 10,0 | −0,42 | sürüş tavanı | %77,6 |
| GaN, pay 0 | Ku | sabit zarf | 10,0 | −0,12 | maske | %92,6 |
| GaN, pay 0 | 30 dB | Gauss | −6,9 | −8,30 | sızıntı | %0,0 |
| GaN, pay 0 | 30 dB | sabit zarf | −3,3 | −5,19 | sızıntı | %0,0 |
| GaN, pay 2,0 | S | Gauss | 0,8 | −3,49 | sızıntı | %26,9 |
| GaN, pay 2,0 | S | sabit zarf | 3,9 | −1,33 | sızıntı | %77,3 |
| GaN, pay 2,0 | Ku | Gauss | 10,0 | −0,65 | sürüş tavanı | %85,2 |
| GaN, pay 2,0 | Ku | sabit zarf | 10,0 | −0,25 | sürüş tavanı | %95,5 |
| GaN, pay 2,0 | 30 dB | Gauss | −8,9 | −10,30 | sızıntı | %0,0 |
| GaN, pay 2,0 | 30 dB | sabit zarf | −5,3 | −7,19 | sızıntı | %0,0 |
| GaN, pay 3,9 | S | Gauss | 0,5 | −4,32 | sızıntı | %40,3 |
| GaN, pay 3,9 | S | sabit zarf | 3,8 | −2,13 | sızıntı | %86,4 |
| GaN, pay 3,9 | Ku | Gauss | 10,0 | −1,08 | sürüş tavanı | %90,1 |
| GaN, pay 3,9 | Ku | sabit zarf | 10,0 | −0,63 | sürüş tavanı | %97,1 |
| GaN, pay 3,9 | 30 dB | Gauss | −10,8 | −12,20 | sızıntı | %0,0 |
| GaN, pay 3,9 | 30 dB | sabit zarf | −7,2 | −9,09 | sızıntı | %0,0 |

## Sağlamlık

**Ek noktası.** Polinomdan Rapp eğrisine geçilen yer (S kuralı, dB):

| Doyum payı | 0,8 | 0,9 | 0,95 |
|---|---|---|---|
| 2,0 dB | 2,14 | 2,15 | 2,15 |
| 3,9 dB | 2,22 | 2,19 | 2,21 |

**Simge dizisi.** Altı başka rastgele dizi, yalnız 24 dB sızıntı kuralı, 16 384 simge:

| Yükselteç | Ortalama | En küçük – en büyük |
|---|---|---|
| GaN, pay 0,0 dB | 2,22 dB | 2,16 – 2,26 dB |
| GaN, pay 2,0 dB | 2,14 dB | 2,07 – 2,19 dB |
| GaN, pay 3,9 dB | 2,17 dB | 2,10 – 2,24 dB |
| Rapp s = 2 | 1,82 dB | 1,77 – 1,87 dB |

**Tek bir s değeri var mı?** Rapp eğrisi GaN polinomunun yalnızca bir bölümüne uydurulunca:

| Kullanılan aralık (en büyük girişin payı) | Uydurulan s | En büyük kazanç hatası |
|---|---|---|
| 0,40 | 0,80 | 0,03 dB |
| 0,60 | 0,56 | 0,05 dB |
| 0,80 | 0,45 | 0,06 dB |
| 0,95 | 0,39 | 0,07 dB |

**Kontrol.** Rapp s = 2 satırı saklanan sonuçları yineliyor: S 1,84, Ku 0,26 dB; fark en çok
0,000 dB. Bu, aynı kodun aynı biçimde çağrıldığını gösterir; bağımsız bir doğrulama değildir.
GaN polinomu 1 dB sıkışma noktasında 5,3 derece faz kayması veriyor; makale 5,2 derece yazıyor.
