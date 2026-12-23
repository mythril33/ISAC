# Seminer sunumu ve anlatım videosu

Tez semineri için hazırlanan slaytların ve videonun kaynakları. Slaytlar İngilizce, her slaytın
altında konuşmacı notu İngilizce ve Türkçe. Videonun İngilizce ve Türkçe birer sürümü var; altyazı
görüntüye basılı ve ayrıca `.srt` olarak duruyor. Seslendirme **yarım** (aşağıda).

Kim ne yaptı: metinleri, grafikleri, kodu ve aşağıdaki yeniden koşuyu asistan yaptı. Aday ve danışman
henüz kontrol etmedi; literatür aday tarafından henüz okunmadı.

## Sayıların durumu

Hepsi **ön sonuç**: yalnız ana senaryo (8 × 8, 4 kullanıcı, tek yerleşim, tek rastgele tohum, 24 dB,
varsayılan Rapp p = 2), güncel kodla yeniden koşuldu. Diğer senaryolar koşulmadı ve `results/c3/`
değiştirilmedi. Ölçüm yapılmadı, parça alınmadı.

Bu koşuda görülenler:

- DC güç sınırı yokken bozulmayı bilen tasarım (D3), bilmeyenle (D2) 0,03 dB içinde.
- DC güç sınırı yokken çok sert kırpma (D2c) ve sabit zarf (D4), D2'nin yaklaşık 2–2,7 dB üstünde ve
  birbirine yakın.
- DC güç sınırı varken (tamamı doymuş durumdaki çekişin %45 ve %60'ı) D4, D2'nin 0,3–2,6 dB gerisinde.
- Yükselteçler sinyale göre yeniden boyutlandırılırsa (gürültü sınırlı tahmin) D4 yaklaşık 1 bit/s/Hz'e
  kadar 0,4–0,8 dB önde; bu tahminde üstünlük 1,6 civarında bitiyor, daha yüksek hızlarda sonuç belirsiz.

**Çalışma kodunda açık bir konu:** `src/satisac/study.py`, DC sınırı altında D4'ün genliğini sembol
hızında sınıra eşitliyor. Darbe şekillendirmeden sonra sinyal sınırın %4–5 altında güç çekiyor, yani
karşılaştırma D4 aleyhine eşit olmuyor. Kod değiştirilmedi; slaytlardaki DC sayıları
`data/d4_equal_dc.py` ile eşit güçte yeniden çözülen değerlerdir.

## Klasörler

| Yol | İçerik |
|---|---|
| `deck/project/` | Slaytlar: `deck.json` (sıra), `deck.css`, `slides/*.html` (not, slaytın sonundaki `aside` içinde) |
| `video/` | Videoyu üreten kod: veri (`data.py`, `tradeoff.py`), sahneler (`scenes.js`, `captions.js`), çekim (`render.js`) |
| `video/narration/` | ElevenLabs ile üretilen ses dosyaları ve satırların başlama anları (`clips.json`) |
| `data/` | Ana senaryonun yeniden koşusu ve eşit DC güçte D4 hesabı |

## Videoyu yeniden üretmek

Depo kökünden:

```bash
.venv/bin/python docs/c3/seminar/video/data.py docs/c3/seminar/video/data.json
```

```bash
.venv/bin/python docs/c3/seminar/video/tradeoff.py docs/c3/seminar/data docs/c3/seminar/video/tradeoff.json
```

```bash
cd docs/c3/seminar/video && node render.js --lang tr
```

`render.js` için Node, Playwright, Chromium ve `ffmpeg` gerekir. Başlık yazı tipi Space Grotesk (SIL OFL)
depoya eklenmedi; `video/fonts/sg1.ttf` (500) ve `sg2.ttf` (700) yoksa tarayıcının yedek yazı tipi
kullanılır. Çıktı `video/out/` altına yazılır; MP4 dosyaları depoya eklenmez.

## Seslendirme

ElevenLabs `eleven_v4`; İngilizce ses "Daniel - Steady Broadcaster", Türkçe ses "Serdar - Academic &
Charismatic". 13 sahne × 2 dil = 26 klipten 11'i üretildi. Ücretsiz katman, hesapta olağandışı etkinlik
gerekçesiyle devre dışı kaldığı için kalan 15'i (yaklaşık 4.500 karakter) üretilmedi.

- Eksik İngilizce: `isac`, `amplifier`, `signals`, `tradeoff`, `plan`.
- Eksik Türkçe: `title`, `satellite`, `array`, `amplifier`, `signals`, `result`, `tradeoff`, `bench`,
  `plan`, `summary`.

Kalan klipler `video/narration/<dil>_<sahne>.mp3` olarak eklenip başlama anları `clips.json`'a yazılınca
sesli video şöyle çekilir (`--only leakage` tek sahne çeker):

```bash
cd docs/c3/seminar/video && node render.js --lang tr --narr narration
```
