# C3: devam notu (23 Aralık 2026, 23:00 UTC)

Çalışma yarıda kesilirse buradan sürdürülür. Kararların tam metni `docs/thesis-audit/DECISION_LOG.md`
içinde (DEC-36 … DEC-40).

## Durum

- **Kod:** Beşinci düzeltme turunun üç commit'i dalda (D4 araması, rapor ve tespit raporu, metinler).
  Çekirdek değişikliğinin (D4 araması) iki bağımsız doğrulaması ve uçtan uca kontrol bu not yazılırken
  sürüyordu; sonuçları henüz işlenmedi.
- **Deneyler:** Yeniden koşu `scripts/c3_rerun.sh` ile başlatıldı. Çıktı `results/c3/data_rerun/`
  altında; ilerleme `results/c3/data_rerun/rerun.log` dosyasında. Biten her nokta
  `data_rerun/points/` altında saklanır ve on dakikada bir depoya gönderilir.
- **Eski sonuçlar:** `results/c3/data/`, `results/c3/*.md`, makale taslağı ve slaytlar eski senaryoya
  aittir ve geçicidir.

## Koşuyu sürdürmek

Depo kökünden, ortam kurulduktan sonra (`uv sync`):

```bash
nohup setsid scripts/c3_rerun.sh > /dev/null 2>&1 &
```

Betik biten noktaları atlar. `src/satisac` altında (`post/` dışında) bir değişiklik olursa önbellek
geçersizleşir ve noktalar baştan hesaplanır; yalnız D4 değiştiyse `scripts/c3_experiments.py redo
--designs D4 --trust-others` kullanılır.

## Kalan adımlar, sırasıyla

1. Beşinci turun doğrulayıcı sonuçlarını oku; her bulguyu koda karşı kontrol et. Saklanan sonucu
   değiştiren bir bulgu varsa düzelt, karar kaydına yaz (sıradaki numara DEC-41) ve etkilenen
   tasarımları yeniden koştur.
2. Yeniden koşu bitince: `data_rerun` içeriğini `results/c3/data` yerine koy (`points/` ve günlük
   hariç), sonra sırayla `c3_report.py`, `c3_detection.py`, `c3_notes.py`, `c3_paper.py`,
   `c3_slide_figures.py`.
3. 16QAM duyarlılığı (`--evm-rule`, ayrı bir çıktı klasörüne) ve ölçüm provasının tam koşusu.
4. Belgeleri yeni senaryoya göre güncelle: `FORMULATION.md`, `PARAMETERS.md`, `VALIDATION.md`,
   `LITERATURE.md`, `QUESTIONS.md`, `EXPERIMENT_PLAN.md`, `RESULTS_NOTES.md`, slaytlar.
5. Takvimi yeniden tahmin et (24–29 hafta artık düşük) ve adaya bildir.
6. Ölçümsüz yayın katkısı adaylarını (K8) yeni sayılarla adayın önüne koy.

## Adayın kararını bekleyenler

- Yeniden koşunun kısaltılması (toplam süre 24 CPU saatini aşarsa).
- Dalın `main`'e birleştirilmesi (her seferinde ayrıca sorulur).
- Laboratuvar donanımı ve deney planının 13. bölümü; tam metin okunacak çalışmalar.
