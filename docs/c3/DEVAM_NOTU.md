# C3: devam notu

Çalışma yarıda kesilirse buradan sürdürülür. Kararların tam metni `docs/thesis-audit/DECISION_LOG.md`
içinde (DEC-36 … DEC-41).

## Durum (24 Aralık 2026, 02:05 UTC)

- **Kod:** Beşinci turun bütün commit'leri dalda. Bağımsız sayısal kontrol D4 aramasında iki kusur
  buldu; ikisi de ilk koşunun kayıtlarından doğrulandı ve DEC-41 olarak kayda geçti:
  1. D4, denenen genliklerden en büyüğünün tasarımını saklıyordu; en çok aydınlatanı değil.
     Düzeltildi (çekirdek kod, testiyle). İkinci bir bağımsız kontrol henüz yapılmadı.
  2. Cepheler düşük hedeflerde gereğinden aşağıda kalıyor: daha yüksek hedef için yapılmış bir
     tasarım düşük hedefi de karşılar ve daha çok aydınlatabilir. **Henüz uygulanmadı**; sonuçlar
     okunurken, saklanan kayıtlardan yapılacak (aşağıda 2. adım).
- **Deneyler:** 23 Aralık'ta başlayan ilk koşu durduruldu ve kayıtları silindi (eski genlik
  kuralıyla üretilmişti). Koşu 24 Aralık 01:59 UTC'de düzeltilmiş kodla baştan başladı, 02:10'da
  makine uyutulunca durdu ve 02:42'de kaldığı yerden sürdürüldü:
  `scripts/c3_rerun.sh`, çıktı `results/c3/data_rerun/`, ilerleme `rerun.log`. Tahmini süre
  yaklaşık 17 CPU saati (3 işçiyle 6–7,5 saat). Biten her nokta on dakikada bir depoya gönderilir.
- **Eski sonuçlar:** `results/c3/data/`, `results/c3/*.md`, makale taslağı ve slaytlar eski senaryoya
  aittir ve geçicidir.

## Koşuyu sürdürmek

Bulut oturumunun makinesi oturum boşta kalınca uyutuluyor ve arka plandaki süreçler ölüyor (24 Aralık
02:10 UTC'de böyle oldu; dosyalar kalıyor). Bu yüzden koşu `nohup` ile değil, oturumun izlediği bir
arka plan işi olarak başlatılır; böyle bir iş en çok 2 saat sürer, bitince yeniden başlatılır:

```bash
scripts/c3_rerun.sh
```

Betik biten noktaları atlar; yarıda kalan noktalar (en çok üç) baştan hesaplanır. Günlüğün son satırı
"all stages done" ise koşu bitmiştir. `src/satisac` altında (`post/` dışında) bir değişiklik olursa
önbellek geçersizleşir ve noktalar baştan hesaplanır; yalnız D4 değiştiyse
`scripts/c3_experiments.py redo --designs D4 --trust-others` kullanılır.

## Kalan adımlar, sırasıyla

1. Koşu bitince kayıtları denetle: D4 cephesi hedefle birlikte yükseliyor mu, hangi noktalarda
   `amplitude_factor` 1'den küçük, hangi noktalar yakınsamadı.
2. **Yapıldı (24 Aralık, DEC-42):** DEC-41 madde 2 okuma katmanında uygulandı. D2, D3 ve D4 cepheleri
   her hedefte, o hedef ve daha yüksek hedefler için saklanmış uygun tasarımlar içinde en çok
   aydınlatanı alıyor; farklar, şekiller, makale ve notlar bunu kullanıyor, durum tabloları her
   tasarımı hesaplandığı gibi gösteriyor. Biten iki ana cephede D4 için S bandında 2, Ku bandında 4
   hedef değişti (en çok 0,99 dB). Kalan: tespit raporunun karşılaştırma esası (aşağıda), ve bu
   değişikliğin bağımsız kontrolü (5. adımla birlikte).
3. `data_rerun` içeriğini `results/c3/data` yerine koy (`points/` ve günlük hariç), sonra sırayla
   `c3_report.py`, `c3_detection.py`, `c3_notes.py`, `c3_paper.py`, `c3_slide_figures.py`.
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
- Tespit raporu hangi esasla karşılaştırsın (DEC-42, açık madde 1): bugünkü gibi "eşit kullanıcı
  SINDR'ı" mı, yoksa cephelerdeki gibi "en az bu SINDR" mı? İkincisi en düşük seviyelerde D4 için
  daha yüksek hedefe yapılmış tasarımı sıralamaya sokar; iki tasarımı ayırt etme kuralının da
  yeniden yazılmasını gerektirir. Tespit sonuçları bir metinde kullanılmadan önce karar gerekir.
