# Yükselteç eğrisine duyarlılık: izinli çıkış gücü

`scripts/c3_pa_sensitivity.py` üretir; elle değiştirilmez. Kurallar bu tablo hesaplanmadan önce yazıldı (DEC-58). Ana sonuçlar
değişmedi: hiçbir tasarım yeniden koşulmadı ve Rapp s = 2 ana durum olarak kalıyor.

**Soru.** Yayın kuralları sabit zarflı sinyale Gauss benzeri sinyalden ne kadar çok ortalama çıkış gücü bırakıyor, ve bu
oran varsaydığımız Rapp eğrisine mi bağlı?

## Sonuç

| Kural | Rapp s = 2 (ana durum) | GaN eğrisi; doyum 34,5 dBm (ölçülen en büyük tepe) ya da 36,4 dBm (üretici belgesi) | En büyük değişim | Ölçülen aralığın üstündeki örnek, Gauss / sabit zarf | 0,5 dB ölçütü |
|---|---|---|---|---|---|
| S, 24 dB ve maske | 1,84 dB | 2,14 – 2,22 dB | 0,38 dB | %24–40 / %74–86 | aşılmadı; varsayılan devama bağlı |
| Ku, 16 dB ve maske | 0,26 dB | 0,40 – 0,45 dB | 0,20 dB | %85–90 / %96–97 | **sınanamadı**: sürüşü kural değil, 10 dB tavanı durduruyor |
| 30 dB, yalnız sızıntı | 2,70 dB | 3,11 – 3,11 dB | 0,40 dB | %0 / %0 | aşılmadı; eşiğe yakın, aşağıya bakın |

GaN sütunu altı durumu kapsar: iki doyum payı (2,0 ve 3,9 dB) ve üç geçiş noktası. *Doyum payı*, doyum
çıkışının ölçülmüş eğrinin bittiği yerdeki çıkıştan kaç dB yüksek olduğudur. *Geçiş noktası*, ölçülmüş eğriden varsayılan
eğriye geçtiğimiz giriş genliğidir. Hükmü yalnızca bu altı duruma göre vermek, kurallar yazıldıktan sonra yapılmış bir seçimdir.

**Nasıl okunmalı.**

- Yalnızca **30 dB** satırı ölçülen aralığa dayanır (Gauss örneklerinin %0,002'si aralığı aşar). Ölçümün kendisi değil,
  ölçüme uydurulmuş belleksiz eğrinin sonucudur. Eşiğe de yakındır: on iki başka simge dizisinde GaN ile s = 2 arasındaki
  fark ortalama 0,39 dB, en az 0,25 ve en çok 0,51 dB. Bu yüzden "eğri fark etmez" değil, "fark yaklaşık 0,4 dB'dir ve
  hep aynı yöndedir" denmelidir. Bu satır kör bir sınama da değildir: kural yazıldığında pay 0 için 3,21 dB'lik bir deneme
  sonucu biliniyordu.
- **S** satırında sabit zarflı sinyalin çoğu ölçülen aralığın üstündedir. Oran, denenen bütün devamlarda ana duruma
  yakın kalıyor; ama bu, varsayılan devamlar için geçerlidir.
- **Ku** satırı bu eğriyi **sınamaz**. GaN eğrisi daha yumuşak olduğu için kurallara ulaşmadan bizim 10 dB'lik sürüş
  tavanımıza çarpıyor; s = 2 ise çarpmıyor. Tavan 25 dB'ye çıkarılınca oran 0,26–0,28 dB'ye iner, s = 2'de 0,25 dB'dir (daha kısa simge dizisiyle):
  tablodaki değişimi eğri değil tavan yaratıyor. Örneklerin neredeyse hepsi zaten ölçülen aralığın dışındadır.
- **Bütün satırlara bakılınca** 0,5 dB ölçütü S ve Ku'da hiç aşılmıyor, 30 dB'de 8 satırda aşılıyor: ideal kırpıcı (+0,54 dB, 1 satır); faz kayması atılmış GaN (+0,90 – +0,94 dB, 6 satır); TLPA, 7,225 GHz, 200 MHz, pay 0 (+0,50 dB, 1 satır).
- **Faz kayması önemlidir.** 30 dB'de atılırsa oran 3,11 dB'den 3,61 dB'ye çıkar; ana durumdan (2,70 dB) uzaklığı
  0,40 dB'den 0,90 dB'ye büyür. Yani ana duruma yakınlık, kazanç eğrisi ile faz kaymasının ters yöndeki etkilerinin
  toplamıdır; yalnızca kazancı ölçmek yetmez.
- **Oran az değişse de güç düzeyi çok değişir.** Gauss sinyalinin izinli çıkışı 30 dB'de doyumun 5,5 dB altından (s = 2)
  10,3–12,2 dB altına, S kuralında 3,1 dB altından 3,5–4,3 dB altına iner. s = 2 ile hesaplanan mutlak güçler ve
  verimler bu yükselteç için geçerli değildir.

**Söylemedikleri.** Bu tablo dizinin bütününe değil, tek bir yükseltece bakar; D3'ün D2'ye üstünlüğü ve eşit DC güçteki
sonuçlar hakkında bir şey söylemez (onun için DEC-59). Eğriler yer kullanımı için 7–15 GHz'te ölçülmüştür; uydu yükselteci
değildir ve bizim 2 ve 11 GHz'imizde ölçülmemiştir. Her modelden yalnızca bir örnek ölçülmüştür. Bellek hesaba katılmadı:
makalede bellekli model hatayı GaN'da 1,4 dB, ikinci yükselteçte 2,2–4,6 dB azaltıyor. İkinci yükseltecin belleksiz model hatası
(−28 ile −32 dB) 30 dB'lik sızıntı sınırıyla aynı büyüklüktedir; onun 30 dB sütunu bu yüzden zayıf kanıttır.

## Eğriler ve eksik kalan bölge

Kaynak: arXiv 2610.19889 (2026), Tablo III, belleksiz polinomlar. Yalnızca ölçülen en büyük giriş genliğine kadar
geçerlidir. İzinli sürüşte sinyalin bir bölümü bunun üstüne çıkar; orada yükseltecin ne yaptığını polinom söylemez.
Bu yüzden doyum payı ayrı bir parametredir. Pay 0 ise çıkış orada sabit tutulur. Pay artıysa ölçülmüş eğri aralığın 0,9'una
kadar kullanılır, oradan sonra bir Rapp eğrisine geçilir. Bu eğri geçiş noktasında aynı çıkışı ve aynı eğimi verir, sonra
seçilen düzeyde doyar. Faz geçişten sonra sabit tutulur.

**Neden 0,9?** Makale eğrinin 1 dB sıkışma noktasının 9,7 dB üstünde, −3,5 dB kazanç ve 16,1 derece fazla bittiğini yazıyor.
Katsayılar |x| = 1'de 10,7 dB, −4,0 dB ve 18,7 derece veriyor; makalenin değerleri |x| ≈ 0,89'a denk geliyor. Aradaki
bölgede polinom birden bükülür: dB başına kazanç kaybı 0,30'dan 0,95'e sıçrar. Bu büyük olasılıkla uydurmanın etkisidir,
yükseltecin değil; nedenini belirleyemedik. Pay 0 satırları bu bükülmeyi içerir ve daha az güvenilirdir.

**Tek sürüş düzeyi.** GaN katsayıları on bir sürüş düzeyinden yalnız birinindir (−20 dBm). Makaleye göre sürüş arttıkça küçük
işaret kazancı 1,4 dB düşer ve düzeyler tek bir eğri üstünde değildir. Biz bu tek eğriyi bütün sürüşlerde ve iki sinyal için de
kullanıyoruz; gerçek yükselteçte eğri sürüşle değişebilir. Bu etki burada yoktur.

GaN yükselteç için pay makaleden hesaplandı. Eğrinin sonu, 1 dB sıkışma noktasındaki çıkışın 7,7 dB üstündedir;
o nokta 24,5–25,0 dBm olduğuna göre eğri yaklaşık 32,5 dBm'de biter. Makalede ölçülen en büyük tepe
34,5 dBm (pay 2,0 dB), üretici belgesindeki doyum 36,4 dBm'dir (pay 3,9 dB). Pay 0 bu yükselteç
için gerçekçi değildir: ölçülmüş tepeleri bunun üstündedir. Eğrinin sonu makalenin kendi sayılarıyla hesaplanırsa paylar yaklaşık
0,5 dB daha büyük çıkar; 1–6 dB arasındaki satırlar bu belirsizliği kapsar.

*Yoklama.* Pay 3,9 dB ile kurulan eğri 34,5 dBm çıkışta, geçiş noktasına göre (0,8; 0,9; 0,95) 6,1; 5,5; 6,5 dB sıkışıyor.
Makale en yüksek sürüşte 5,2 dB yazıyor. İki değer farklı sürüş düzeylerine aittir; bu bir doğrulama değil, kaba bir yoklamadır.

## Bütün satırlar

Değer: sabit zarf eksi Gauss, izinli ortalama çıkış gücü, dB. Parantezde ölçülen aralığın üstünde kalan örneklerin payı: Gauss /
sabit zarf. Pay büyüdükçe değer ölçüme değil, seçilen devama dayanır.

| Yükselteç | Doyum payı | S, 24 dB ve maske | Ku, 16 dB ve maske | 30 dB, yalnız sızıntı |
|---|---|---|---|---|
| Rapp s = 1 | – | 1,95 | 0,38 | 2,63 |
| **Rapp s = 2 (ana durum)** | – | 1,84 | 0,26 | 2,70 |
| Rapp s = 3 | – | 1,87 | 0,25 | 2,84 |
| ideal kırpıcı | – | 2,02 | 0,24 | 3,24 |
| GaN, 8 GHz | 0,0 dB | 2,24 (%11 / %38) | 0,30 (%78 / %93) | 3,11 (<%1 / %0) |
| GaN, 8 GHz | 1,0 dB | 2,17 (%19 / %66) | 0,35 (%82 / %94) | 3,11 (<%1 / %0) |
| GaN, 8 GHz | 2,0 dB | 2,15 (%27 / %77) | 0,40 (%85 / %96) | 3,11 (<%1 / %0) |
| GaN, 8 GHz | 3,0 dB | 2,16 (%34 / %83) | 0,44 (%88 / %96) | 3,11 (<%1 / %0) |
| GaN, 8 GHz | 3,9 dB | 2,19 (%40 / %86) | 0,45 (%90 / %97) | 3,11 (<%1 / %0) |
| GaN, 8 GHz | 6,0 dB | 2,31 (%52 / %92) | 0,47 (%94 / %98) | 3,11 (<%1 / %0) |
| GaN, 8 GHz, faz kayması atılmış | 0,0 dB | 2,04 (%13 / %43) | 0,30 (%78 / %93) | 3,64 (<%1 / <%1) |
| GaN, 8 GHz, faz kayması atılmış | 1,0 dB | 2,01 (%22 / %66) | 0,35 (%82 / %94) | 3,61 (<%1 / <%1) |
| GaN, 8 GHz, faz kayması atılmış | 2,0 dB | 2,00 (%29 / %77) | 0,40 (%85 / %96) | 3,61 (<%1 / <%1) |
| GaN, 8 GHz, faz kayması atılmış | 3,0 dB | 2,02 (%37 / %83) | 0,44 (%88 / %96) | 3,61 (<%1 / %1) |
| GaN, 8 GHz, faz kayması atılmış | 3,9 dB | 2,06 (%42 / %86) | 0,45 (%90 / %97) | 3,61 (<%1 / %1) |
| GaN, 8 GHz, faz kayması atılmış | 6,0 dB | 2,21 (%54 / %92) | 0,47 (%94 / %98) | 3,61 (<%1 / %1) |
| TLPA, 7,225 GHz, 200 MHz | 0,0 dB | 1,97 (%21 / %58) | 0,24 (%83 / %94) | 3,21 (%4 / %18) |
| TLPA, 7,225 GHz, 200 MHz | 2,0 dB | 1,91 (%40 / %83) | 0,27 (%91 / %97) | 3,10 (%11 / %53) |
| TLPA, 7,225 GHz, 200 MHz | 4,0 dB | 1,88 (%57 / %91) | 0,35 (%94 / %98) | 3,06 (%19 / %73) |
| TLPA, 15 GHz, 100 MHz | 0,0 dB | 1,95 (%19 / %52) | 0,24 (%82 / %93) | 3,05 (%4 / %12) |
| TLPA, 15 GHz, 100 MHz | 2,0 dB | 1,85 (%35 / %80) | 0,28 (%91 / %97) | 2,72 (%8 / %28) |
| TLPA, 15 GHz, 100 MHz | 4,0 dB | 1,89 (%48 / %88) | 0,36 (%94 / %98) | 2,58 (%11 / %38) |
| TLPA, 15 GHz, 200 MHz | 0,0 dB | 1,95 (%16 / %46) | 0,24 (%81 / %93) | 2,98 (%2 / %6) |
| TLPA, 15 GHz, 200 MHz | 2,0 dB | 1,84 (%30 / %75) | 0,31 (%90 / %97) | 2,67 (%4 / %10) |
| TLPA, 15 GHz, 200 MHz | 4,0 dB | 1,90 (%38 / %83) | 0,37 (%94 / %98) | 2,55 (%5 / %11) |

TLPA, makaledeki ikinci yükselteçtir (Talent Microwave, geniş bantlı); faz kayması 1 derecenin altındadır. Doyum çıkışı makalede
yok; 0, 2 ve 4 dB yalnızca örnektir ve bu satırlardan hüküm çıkarılmaz.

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

**Geçiş noktası.** Polinomdan Rapp eğrisine geçilen yer (S kuralı, dB):

| Doyum payı | 0,8 | 0,9 | 0,95 |
|---|---|---|---|
| 2,0 dB | 2,14 | 2,15 | 2,15 |
| 3,9 dB | 2,22 | 2,19 | 2,21 |

**Simge dizisi.** On iki başka rastgele dizi, yalnız sızıntı kuralı, 16 384 simge. Fark: aynı diziyle s = 2'den uzaklık.

| Kural | Yükselteç | Oran, ortalama (en az – en çok) | Fark, ortalama (en az – en çok) |
|---|---|---|---|
| 24 dB | GaN, pay 0,0 dB | 2,21 (2,11 – 2,26) dB | +0,39 (+0,38 – +0,41) dB |
| 24 dB | GaN, pay 2,0 dB | 2,12 (2,01 – 2,19) dB | +0,31 (+0,28 – +0,33) dB |
| 24 dB | GaN, pay 3,9 dB | 2,16 (2,03 – 2,24) dB | +0,34 (+0,30 – +0,38) dB |
| 24 dB | Rapp s = 2 | 1,82 (1,73 – 1,87) dB | – |
| 30 dB | GaN, pay 0,0 dB | 3,06 (2,89 – 3,24) dB | +0,39 (+0,25 – +0,51) dB |
| 30 dB | GaN, pay 2,0 dB | 3,06 (2,89 – 3,24) dB | +0,39 (+0,25 – +0,51) dB |
| 30 dB | GaN, pay 3,9 dB | 3,06 (2,89 – 3,24) dB | +0,39 (+0,25 – +0,51) dB |
| 30 dB | Rapp s = 2 | 2,67 (2,55 – 2,73) dB | – |

**Tek bir s değeri var mı?** Rapp eğrisi GaN polinomunun yalnızca bir bölümüne uydurulunca:

| Kullanılan aralık (en büyük girişin payı) | Uydurulan s | En büyük kazanç hatası |
|---|---|---|
| 0,40 | 0,80 | 0,03 dB |
| 0,60 | 0,56 | 0,05 dB |
| 0,80 | 0,45 | 0,06 dB |
| 0,95 | 0,39 | 0,07 dB |

Hayır. Her aralıkta kazanç iyi tutuyor, ama bulunan s aralık büyüdükçe düşüyor. Bütün değerler 2'den çok küçüktür: eğri
varsaydığımızdan daha yumuşaktır. Uydurma faz kaymasını ve doyumu içermez.

**Kontrol.** Rapp s = 2 satırı saklanan sonuçları yineliyor: S 1,84, Ku 0,26 dB; fark en çok
0,000 dB. Bu, aynı kodun aynı biçimde çağrıldığını gösterir; bağımsız bir doğrulama değildir.
GaN polinomu 1 dB sıkışma noktasında 5,3 derece faz kayması veriyor; makale 5,2 derece yazıyor.
