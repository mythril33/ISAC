# C3 okuma rehberi: çalışma sıfırdan, sırayla

Bu rehber C3 çalışmasını hiç bilmeyen birine anlatır ve diğer dosyaların hangi sırayla, ne için okunacağını
söyler. Sayıların kendisi burada tekrarlanmaz; `results/c3/RESULTS.md` (üretilen tablolar) ve
`results/c3/RESULTS_NOTES.md` (yorum) dosyalarındadır.

Kim ne yaptı: tanımı, kodu, testleri ve belgeleri asistan yazdı; paralel ajanlar literatürü okudu ve tanımı
eleştirdi; aday karar verir, en yakın çalışmaları okur ve `QUESTIONS.md` içindeki maddeleri kontrol eder.
Buradaki hiçbir şeyi aday ya da danışman henüz kontrol etmedi. Her özgünlük ifadesi geçicidir (DEC-25).

## 1. Sorun

Alçak yörüngedeki bir uydu, yerdeki kullanıcılara çok elemanlı bir antenle (dizi) hizmet veriyor. Aynı
sinyalle bir yönü "aydınlatmak" da istiyoruz: o yöndeki bir hedeften dönen yankıyı yerdeki bir alıcı
algılama için kullanabilir. Buna haberleşme ve algılamanın birleşimi (ISAC) deniyor.

Yayımlanmış uydu ISAC tasarımlarının çoğu vericiyi ideal sayıyor: tek bir toplam güç bütçesi ve kusursuz
yükselteçler. Gerçek bir dizide durum farklı:

1. **Her elemanın kendi yükselteci var.** Güç sınırı toplamda değil, eleman başınadır.
2. **Yükselteç doyar.** Verimli çalışması için doyuma yakın sürülmesi gerekir; orada sinyali bozar.
3. **Bozulma komşu kanala taşar.** Yükseltecin ne kadar sert sürülebileceğini bant dışı yayın sınırı belirler.

Soru: bu üç kısıt varken, kullanıcı hızı ile algılama yönüne gönderilen güç arasındaki ödünleşim nasıl
değişir ve hangi verici tasarımı kullanılmalıdır?

## 2. Temel kavramlar

- **Dizi ve hüzme.** Elemanların sinyalleri uygun fazlarla beslenince güç bir yöne toplanır. `N` elemanlı
  dizide hepsi doyumdayken tek hüzmenin gücü `N² P_sat` ile orantılıdır; bütün sonuçlar buna göre dB olarak
  verilir (0 dB = bütün elemanlar doyumda, tek hüzme).
- **Aydınlatma (`G_s`).** Algılama yönüne giden güç. Bu çalışmada "algılama" yalnızca budur: alıcı, hedef
  tespiti ya da konum kestirimi modellenmedi.
- **SINDR.** Kullanıcıdaki sinyalin, girişim + bozulma + gürültüye oranı. Hız `log2(1 + SINDR)`.
- **Doyum ve geri çekme (back-off).** Yükselteci doyumun altında sürmek bozulmayı azaltır ama çıkış gücünü
  ve verimi düşürür. "Çıkış geri çekmesi 3 dB" = çıkış gücü doyum gücünün yarısı.
- **Sızıntı oranı (ACLR).** Kanal içindeki gücün komşu kanala taşan güce oranı. 3GPP, LEO uydular için en az
  24 dB ister (TS 38.108). Bu sınır, yükseltecin ne kadar sürülebileceğini belirler.
- **Zarf.** Sinyalin anlık genliği. Doğrusal ön kodlamanın ürettiği sinyalin zarfı çok oynar (Gauss benzeri);
  sabit zarflı sinyalin genliği hep aynıdır, yalnızca fazı değişir. Zarfı az oynayan sinyal aynı sızıntı
  sınırında daha sert sürülebilir.
- **DC güç.** Yükseltecin güneş panelinden çektiği güç. Kullandığımız model (B sınıfı): çekilen akım çıkış
  zarfının ortalamasıyla orantılıdır.

## 3. Karşılaştırılan tasarımlar

| Ad | Ne | Ne işe yarıyor |
|---|---|---|
| D0 | İdeal yükselteç, toplam güç sınırı | Eleman başına sınırın bedelini görmek için referans |
| D1 | İdeal yükselteç, eleman başına `P_sat` | Her şey için üst sınır |
| D1c | D1, yayın sınırının izin verdiği en büyük çıkış gücünde | Yayın sınırı altında üst sınır |
| D1g | D1, Gauss sinyalin izin verilen çıkış gücünde | Doğrusal ön kodlama için üst sınır |
| D2 | Bozulmayı bilmeyen tasarım, en iyi geri çekmeyle | Bugünkü pratik |
| D2c | D2 + kırpma ve süzme (tepe azaltma) | Bugünkü pratiğin iyileştirilmiş hâli |
| D3 | Yükselteç modeli optimizasyonun içinde | "Bozulmayı bilen" tasarım |
| D4 | Sabit zarflı bloklar | Doyuma yakın çalışan alternatif |

Üst sınırlar (D1, D1c, D1g) birer ispata dayanır (Önerme 1): çıkış gücü eleman başına `P` ile sınırlı olan
hiçbir şema, ideal yükselteçli ve aynı sınırlı tasarımı geçemez. Bu sayede "bozulmayı bilen bir tasarım en
çok ne kadar kazanabilir?" sorusu, hiçbir bozulma-farkında tasarım yazmadan yanıtlanabiliyor: D2 ile D1g
arasındaki fark, kazancın tavanıdır.

## 4. Sonuçları nasıl okumalı

Her tasarım için bir "cephe" çizilir: yatay eksen en kötü kullanıcının hızı, düşey eksen aydınlatma.
Cephesi daha yukarıda ve sağda olan tasarım daha iyidir. Sonuçlar iki düzeyde verilir:

- **Sembol hızında:** tasarımların yapıldığı model. Bütün bozulma bant içinde sayılır.
- **Darbe biçimlendirmeden sonra:** sinyal gerçek bir dalga biçimine çevrilir, yükselteçten geçirilir ve
  ölçülür. Asıl karşılaştırma budur, çünkü sızıntı oranı ve sabit zarfın bozulması ancak burada görünür.

Bulguların özeti ve yorumu `results/c3/RESULTS_NOTES.md` dosyasındadır. Önce onu, sonra `RESULTS.md`
içindeki şekilleri okuyun.

## 5. Okuma sırası

| Adım | Dosya | Ne için | Süre |
|---|---|---|---|
| 1 | Bu rehber | Genel resim | 15 dk |
| 2 | `results/c3/RESULTS_NOTES.md` | Ne bulundu, ne kadar güvenilir | 20 dk |
| 3 | `QUESTIONS.md` | Sizden beklenen kararlar ve kontrol listesi | 30 dk |
| 4 | `FORMULATION.md` | Tam tanım: model, tasarımlar, sınır, deneyler, sınırlılıklar | 1–2 saat |
| 5 | `results/c3/RESULTS.md` | Bütün tablolar ve şekiller | 1 saat |
| 6 | `LITERATURE.md`, Bölüm 3 ve 5 | En yakın çalışmalar ve okuma listesi | 30 dk |
| 7 | `PARAMETERS.md` | Her sayının kaynağı ve durumu | 30 dk |
| 8 | `VALIDATION.md` | Neyin hangi testle doğrulandığı, neyin doğrulanmadığı | 20 dk |
| 9 | `paper/paper.pdf`, `paper/slides` | Makale taslağı ve sunum | 1 saat |

`REVIEW_RESPONSE.md` ve `review/` klasörü, tanımın üç eleştirmen tarafından nasıl sınandığını gösterir;
danışman "bunu kim kontrol etti?" diye sorarsa oraya bakın.

## 6. Kodu çalıştırmak

```bash
uv sync
```

```bash
uv run pytest tests/test_satisac_*.py
```

```bash
uv run python scripts/c3_experiments.py all --quick
```

```bash
uv run python scripts/c3_report.py --data results/c3/data/quick --out /tmp/c3_quick_report
```

İlk komut ortamı kurar, ikincisi testleri (yaklaşık bir dakika), üçüncüsü küçük bir deneme koşusunu
(yaklaşık dört dakika), dördüncüsü onun raporunu üretir. Tam koşu dört çekirdekte yaklaşık bir buçuk saat
sürer (`all`, `--quick` olmadan).

Kodu okumaya `src/satisac/study.py` içindeki `point` işlevinden başlayın: bir çalışma noktasında bütün
tasarımları sırayla çağırır. Yükselteç istatistikleri `pa.py`, tasarımlar `designs/`, dalga biçimi düzeyindeki
ölçüm `waveform.py` içindedir.

## 7. Bu çalışmanın yapmadıkları

- Algılama alıcısı yok: tespit, mesafe, Doppler, parazit yankı modellenmedi.
- Ölçüm yok: grubun SDR donanımı (USRP B210, ADALM-Pluto) bu çalışmada kullanılmadı.
- Yükselteç parametreleri bir uydu yükseltecinden alınmadı; DC güç yasası ders kitabı modelidir.
- Dalga biçimi tek taşıyıcılıdır; 3GPP aşağı bağlantısı CP-OFDM kullanır.
- En yakın çalışmaların hiçbirini aday henüz tam metin okumadı.

Tam liste `FORMULATION.md` Bölüm 8 ve `VALIDATION.md` Bölüm 4'te.
