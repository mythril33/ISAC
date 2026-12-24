# C3: devam notu

Çalışma yarıda kesilirse buradan sürdürülür. Kararların tam metni `docs/thesis-audit/DECISION_LOG.md`
içinde (DEC-36 … DEC-43).

## Durum (24 Aralık 2026, 09:00 UTC)

- **Deneyler bitti.** Yeniden koşu (tohum 20261222, DEC-41 madde 1 sonrası kod) 24 Aralık
  08:48 UTC'de "all stages done" ile tamamlandı: 14 cephe, sınır taraması, örüntü, dayanıklılık,
  eleman başına güç ve kırpma tabanı. Sonuçlar `results/c3/data/` içinde; günlük
  `results/c3/data/rerun.log`. Tutarlılık denetimlerinin hepsinde ihlal sayısı 0.
- **Raporlar yeni verilerle üretildi:** `results/c3/RESULTS.md`, `results/c3/detection/DETECTION.md`,
  `results/c3/RESULTS_NOTES.md`, `docs/c3/paper/paper.md`, şekiller ve slayt şekilleri.
- **Kod:** DEC-41 (D4 en çok aydınlatan tasarımı saklar; cepheler hedefle yükselmez), DEC-42
  (cephelerin okunması) ve DEC-43 (tespit raporu eşit kullanıcı SINDR'ında) dalda. DEC-41 ve DEC-42
  için ikinci bir bağımsız kontrol **henüz yapılmadı**.
- **Hâlâ eski senaryoyu anlatanlar:** aşağıda 7. adımdaki belgeler, slayt destesi ve
  `results/c3/data/bench_dryrun.json` ile `results/c3/bench_dryrun.md` (ölçüm provası eski verilerle).

## Deneyleri yeniden koşmak gerekirse

Bulut oturumunun makinesi oturum boşta kalınca uyutulur ve arka plandaki süreçler ölür (dosyalar
kalır). Bu yüzden koşu `nohup` ile değil, oturumun izlediği bir arka plan işi olarak başlatılır;
böyle bir iş en çok 2 saat sürer, bitince yeniden başlatılır (bu koşu dört dilimde bitti):

```bash
scripts/c3_rerun.sh
```

Betik ayrı bir klasöre (`results/c3/data_rerun/`) yazar, biten her noktayı on dakikada bir depoya
gönderir ve biten noktaları atlar; toplam yaklaşık 17 CPU saati. Günlüğün son satırı
"all stages done" ise koşu bitmiştir; bir aşamanın "exit 0" ile bitmesi tek başına kanıt değildir.
Biten koşunun dosyaları sonra `results/c3/data` yerine konur (`points/` orada depoda tutulmaz; bu
koşunun nokta önbelleği yalnız bu makinede, `results/c3/data/points/` altında duruyor).
`src/satisac` altında (`post/` dışında) bir değişiklik olursa önbellek geçersizleşir; yalnız D4
değiştiyse `scripts/c3_experiments.py redo --designs D4 --trust-others` kullanılır.

## Kalan adımlar, sırasıyla

1. **Yapıldı (24 Aralık):** kayıtlar denetlendi. Okuma kuralıyla hiçbir D4 cephesi hedefle birlikte
   yükselmiyor. D4, 14 cephenin 9'unda en az bir hedefte daha yüksek hedefe yapılmış tasarımı alıyor
   (en çok 0,99 dB). D4'ün yakınsamamış altı noktası var (beşi cephenin en yüksek hedefinde, biri
   K = 7 durumunun en düşük hedefinde); raporda işaretli. **Kalan:** Ku bandında D4'ün maskeye hep
   aynı yönde kısa kalan okumaları (DEC-42, açık madde 2) incelenmedi.
2. **Yapıldı (24 Aralık, DEC-42):** DEC-41 madde 2 okuma katmanında uygulandı. D2, D3 ve D4 cepheleri
   her hedefte, o hedef ve daha yüksek hedefler için saklanmış uygun tasarımlar içinde en çok
   aydınlatanı alıyor; farklar, şekiller, makale ve notlar bunu kullanıyor, durum tabloları her
   tasarımı hesaplandığı gibi gösteriyor. Biten iki ana cephede D4 için S bandında 2, Ku bandında 4
   hedef değişti (en çok 0,99 dB). Tespit raporu eşit kullanıcı SINDR'ında karşılaştırmayı
   sürdürüyor (DEC-43, adayın kararı); cephenin başka bir tasarım aldığı hedeflerde bunu bir not
   söylüyor. Kalan: bu değişikliğin bağımsız kontrolü (5. adımla birlikte).
3. **Yapıldı (24 Aralık):** sonuçlar `results/c3/data` yerine kondu; rapor, tespit raporu, notlar,
   makale ve slayt şekilleri yeniden üretildi.
4. Beşinci turun kalan metin bulguları (sonuç değiştirmez): RESULTS'taki %3 penceresi cümlesi;
   sınır taramasındaki kısa okumanın dört belgede de sayılması; "yayın sınırlı durumlar" ifadesinin
   S bandı 24 dB durumlarıyla sınırlanması; README'deki koşu süreleri ve test dosyaları;
   DETECTION_MODEL.md sürüm notu (DEC-40); genlik notundaki "hedefe 0,1 dB yaklaşan" ifadesi;
   `c3_report.py`'nin sızıntı anahtarı eksik kayıtta hata vermesi; eksik mutasyon testleri
   (ayrıntı: beşinci tur doğrulayıcı kayıtları).
5. DEC-41 madde 1 için bağımsız kontrol; D4'ün tohumlar arası yayılımı (düşük Ku hedeflerinde iki
   üç tohum) ölçülüp cephenin yanında verilmeli.
6. 16QAM duyarlılığı (`--evm-rule`, ayrı bir çıktı klasörüne) ve ölçüm provasının tam koşusu.
7. Belgeleri yeni senaryoya göre güncelle: `FORMULATION.md`, `PARAMETERS.md`, `VALIDATION.md`,
   `LITERATURE.md`, `QUESTIONS.md`, `EXPERIMENT_PLAN.md`, `RESULTS_NOTES.md`, slaytlar.
8. Takvimi yeniden tahmin et (24–29 hafta artık düşük) ve adaya bildir.
9. Ölçümsüz yayın katkısı adaylarını (K8) yeni sayılarla adayın önüne koy.

## Adayın kararını bekleyenler

- Dalın `main`'e birleştirilmesi (her seferinde ayrıca sorulur).
- Laboratuvar donanımı ve deney planının 13. bölümü; tam metin okunacak çalışmalar.
