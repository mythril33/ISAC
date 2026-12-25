# Çalışmanın etkileşimli anlatımı

`calisma_anlatimi.html`, çalışmayı baştan sona anlatan tek dosyalık bir sayfadır: denetim, konumlama
yönü (C1), uydu ISAC (C3), deney planı, açık işler ve karar günlüğü. Dosyayı tarayıcıda açmak
yeterlidir; internet gerekmez.

## Yeniden üretmek

```bash
uv run python scripts/build_anlatim.py        # sayfayı üretir (yaklaşık 1 dakika)
uv run python scripts/check_anlatim_models.py # tarayıcı hesaplarını satisac paketine karşı denetler (Node gerekir)
```

## Kaynak dosyalar

| Dosya | İçerik |
|---|---|
| `src/page.html` | metin, şemalar, denetim öğeleri |
| `src/style.css` | görünüm (açık ve koyu tema) |
| `src/app.js` | grafikler ve etkileşim |
| `src/models.js` | tarayıcıda çalışan hesaplar |
| `src/decisions.json` | karar günlüğünün Türkçe özeti |

## Güncel tutmak

- Grafiklerin verisi `results/` altındaki dosyalardan ve `satisac` paketinden okunur.
- Metindeki sayıların bir kısmı elle yazılmıştır. Deneyler yeniden koşunca ya da yeni bir karar
  alınınca sayfa metni de gözden geçirilmelidir.
- `DECISION_LOG.md` dosyasına yeni bir kayıt eklenip `src/decisions.json` güncellenmezse üretici hata
  verir.
- Sayfadaki `results/c3` sayıları 22 Aralık 2026 kod incelemesinden öncesine aittir ve geçicidir
  (DEC-30). Hiçbir laboratuvar ölçümü yapılmamıştır.
