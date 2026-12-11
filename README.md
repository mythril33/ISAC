# ISAC — yüksek lisans tezi çalışma deposu

ISAC (Integrated Sensing and Communication) alanındaki yüksek lisans tezi için denetim belgeleri, tez önerisi ve çalışma planı.

**Durum (10 Aralık 2026):** Master prompt'un Faz 1–5'i tamamlandı (denetim, araştırma geçmişi, yön değerlendirmesi, öneri, kapsam). Tez yönü koşullu olarak onaylandı (DEC-01; T0 = 9 Aralık 2026). Kesinleşmesi danışman görüşmesine (#2) ve literatür kapısına (#10) bağlı. Danışman görüşmesi için özet ve kayıt formu hazır ([`docs/danisman/`](docs/danisman/); DEC-12); görüşme bekleniyor. Kod tabanı sıfırdan, testlerle kuruluyor (DEC-02): N0 çekirdeği `leoloc` hazır ve denetimin deterministik sayılarını yeniden üretiyor (49/49 satır, [`results/n0_reproduction.md`](results/n0_reproduction.md)). Kestirici, Monte Carlo altyapısı ve baseline raporu hazır ([`results/m2_baseline.md`](results/m2_baseline.md), 46/46 satır; kurallar DEC-14 ve DEC-22). Rapor bir tutarlılık sınamasıdır; gürültü değerleri kaynaklı olmadığı için başarım sonucu değildir. Açık kararlar [Issues](../../issues) altında, `M0 — Kararlar ve girdiler` kilometre taşında.

## Tez yönü (koşullu olarak onaylandı, DEC-01)

LEO NTN aşağı bağlantısının gecikme ve Doppler ölçümlerinden, yapılandırılmış yörünge ve saat belirsizliği altında terminal konumlama: tanımlanabilirlik, hibrit Cramér-Rao sınırı ve GNSS'siz uplink senkronizasyon doğruluğu.

Yedek yön: LEO aşağı bağlantı aydınlatıcılarıyla, senkronizasyon ve yörünge belirsizliği altında bistatik hedef konumlama.

## İçerik

| Yol | İçerik |
|---|---|
| [`PLAN.md`](PLAN.md) | Kilometre taşları, kapılar, kabul ölçütleri, tahmini tarihler ve issue eşlemesi (v0.4.2) |
| [`docs/thesis-audit/`](docs/thesis-audit/) | 12 denetim ve öneri belgesi (İngilizce) |
| [`docs/thesis-audit/audit_evidence/`](docs/thesis-audit/audit_evidence/) | Denetimde kullanılan salt-okunur test betikleri ve çalıştırma kayıtları |
| [`docs/MASTER_PROMPT.md`](docs/MASTER_PROMPT.md) | Belgelerin atıf yaptığı görev tanımı |
| [`src/leoloc/`](src/leoloc/) | Kod çekirdeği: WGS84 ve ENU çerçeveleri, Walker yörüngeleri, gecikme ve Doppler ölçüm modeli, Fisher bilgisi ve sınırlar, Gauss-Newton kestirici, Monte Carlo tutarlılık istatistikleri, baseline satırları, deney başına rastgele akış |
| [`tests/`](tests/) | Fizik ve tutarlılık testleri; denetim sayılarına karşı hızlı regresyon testleri |
| [`docs/danisman/`](docs/danisman/) | Danışman görüşmesi: özet ([`DANISMAN_OZETI.md`](docs/danisman/DANISMAN_OZETI.md)), kayıt formu, özetteki sayıların kontrol betiği ve çıktısı, H4 mekanizmasının tek seferlik denemesi ve çıktısı |
| [`docs/literatur/`](docs/literatur/) | Literatür ön okuması (taslak), doğrulanmış künyeler (`kaynaklar.bib`), okuma kayıtları ve alıntı denetimi |
| [`scripts/repro_audit_n0.py`](scripts/repro_audit_n0.py) | Denetim sayılarını yeniden üretir, eski kodun kabullerini geri çıkarır ve [`results/n0_reproduction.md`](results/n0_reproduction.md) dosyasını yazar |
| [`scripts/baseline_m2.py`](scripts/baseline_m2.py) | Baseline raporunu üretir: denetimin Monte Carlo tabloları, F-15 incelemesi (fazlalık başka tohumlarda yinelenmiyor), tutarlı saatle yeni baseline, saat uyumsuzluğu, kör kestirici; [`results/m2_baseline.md`](results/m2_baseline.md) dosyasını yazar (kurallar: DEC-14, DEC-22) |
| [`docs/model/OLCUM_MODELI.md`](docs/model/OLCUM_MODELI.md) | Ölçüm modeli: işaretler, birimler, durum ve ölçüm sırası, saat modeli, maske kuralı |

## Okuma sırası

1. [`EXECUTIVE_SUMMARY.md`](docs/thesis-audit/EXECUTIVE_SUMMARY.md)
2. [`THESIS_TOPIC_SELECTION.md`](docs/thesis-audit/THESIS_TOPIC_SELECTION.md)
3. [`THESIS_PROPOSAL.md`](docs/thesis-audit/THESIS_PROPOSAL.md)
4. [`DECISION_LOG.md`](docs/thesis-audit/DECISION_LOG.md), Bölüm 3 (bekleyen kararlar) ve Bölüm 4 (denetim sonrası kararlar, DEC-01 … DEC-23)
5. Kanıt için [`PROJECT_AUDIT.md`](docs/thesis-audit/PROJECT_AUDIT.md) ve [`MATHEMATICAL_MODEL_REVIEW.md`](docs/thesis-audit/MATHEMATICAL_MODEL_REVIEW.md)

Diğer belgeler: `RESEARCH_HISTORY`, `CURRENT_ARCHITECTURE`, `LITERATURE_REVIEW`, `RESEARCH_GAP_ANALYSIS`, `RISK_REGISTER`, `OPEN_ISSUES`.

## Bilinmesi gereken sınırlar

- **Eski proje kodu bu depoda yok.** Denetlenen ders betikleri, simülasyon ve plan belgeleri buraya eklenmedi; DEC-02 ile eklenmeyecekler. Yeni kod `src/leoloc/` altında sıfırdan kuruluyor. Şu an N0 çekirdeği, Gauss-Newton kestirici, Monte Carlo tutarlılık araçları ve baseline raporu var ([`results/m2_baseline.md`](results/m2_baseline.md): 46 satırın 46'sı geçiyor; denetimin Monte Carlo tabloları kendi akışlarında harfi harfine yeniden üretiliyor). Rapordaki gürültü değerleri (1 Hz, 3 m) kaynaklı değildir; tablolar kestiriciyi kendi sınırına karşı sınar, başarım sonucu değildir. Gürültünün sinyal parametrelerinden türetilmesi için formül katmanı var (`noise.py`) ve ölçümler çift başına gürültü değeri taşıyabiliyor (#14a); kaynaklı parametre değerleri (#14b) ve yörünge hatası modeli (N2 ve sonrası) henüz yok. Model kuralları: [`docs/model/OLCUM_MODELI.md`](docs/model/OLCUM_MODELI.md). `audit_evidence/` altındaki betikler, yanlarında `claude_leo_isac_pnt_edge_sim.py` adıyla duran özgün simülasyon dosyası olmadan çalışmaz; kayıtlarındaki sayılar yeni kodun kabul hedefidir.
- **Literatür ön okuması asistanındır.** 26 kaynak (dokuzu 3GPP belgesi) tam metinden okundu. Okuyucuların alıntılarının hepsi kaynak metinde bulundu; kararları taşıyan 11 kayıt ayrıca bağımsız bir çürütme okumasından geçti. Okuyucuların 88 iddiasından 82'si doğrulandı; çürütülen 6 iddianın beşi ifade düzeyinde abartı, biri küçük bir olgu hatasıydı. Belgelerdeki 39 cümlemizden 13'ü abartılı bulundu; birinin bir kısmı yanlıştı. Hepsi düzeltildi. Sonuçlar [`docs/literatur/on_okuma_2026-12.md`](docs/literatur/on_okuma_2026-12.md) dosyasında. Bu okuma adayın okumasının yerine geçmez: özgünlük hükmü ve K2 kararı adayındır. O zamana kadar belgelerdeki boşluklar hipotezdir, kanıtlanmış özgünlük iddiası değildir.
- **İş bölümü (DEC-08).** Çalışmayı aday ile yapay zekâ asistanı birlikte yürütüyor. Denetimi, kod çekirdeğini, literatür ön okumasını ve danışman belgelerinin taslağını asistan yaptı; yön önerisi de denetimden çıktı. Aday yönü koşullu onayladı ve kararları verdi. Tam metin okuması, temel türetimler ve sonuçların yorumu adayın işidir.
- **H4 açık bir sorudur (DEC-13).** Tek anlık basit bir denemede (18 uydu, yalnızca gecikme ölçümü, gürültüsüz, 100 m yörünge hatası) sonuç ikiye ayrıldı. Bütün uydular aynı vektörle kaymışsa hesaplanan gecikmenin hatası sıfır çıktı. Hatalar uydudan uyduya bağımsız ve her uyduda rastgele yatay yöndeyse, servis uydusu en yakın uydu iken 65 m çıktı; konum hatası 86 m, konumunu bilen terminalde 27 m (bu son değer iki kabule bağlıdır; DEC-19). Deneme bir tez sonucu değildir: [`h4_mekanizma_ciktisi.txt`](docs/danisman/h4_mekanizma_ciktisi.txt).
- **27 Ekim tarihli `leopnt` deposu, 23 Ekim tarihli harness ve 11 Ekim tarihli inceleme raporu denetlenmedi.** Denetim sırasında erişilebilir değillerdi. DEC-02 ile kullanılmamalarına karar verildi; denetlenmemiş kalacaklar.
- Henüz yazılmayan belgeler: `TECHNICAL_ROADMAP.md`, `VERIFICATION_AND_VALIDATION_PLAN.md`, `PRELIMINARY_SEMINAR_OUTLINE.md`. Kapsam onayına ve takvim bilgisine bağlılar.

## Sıradaki adımlar

1. Danışman görüşmesi (#2): özet ve kayıt formu `docs/danisman/` altında hazır (DEC-07, DEC-12). Görüşmeden sonra form doldurulur ve yanıtlar karar kaydına işlenir.
2. Literatür ön okuması ve K2 hazırlığı (#7–#10).
3. Kod tarafında literatür kapısından (K2) önce yapılabilecek işler bitti (DEC-04): kestirici, Monte Carlo, NEES bulgusunun incelemesi (fazlalık başka tohumlarda yinelenmiyor), tutarlı saat modeliyle baseline (#16 ve #13'ün kod kısmı) ve gürültü formül katmanı ile çift başına gürültü (#14a). Issue'lar açık; kapatma kararı kontrol noktasında. Sonraki kod adımları K2'ye bağlı: kaynaklı gürültü değerleri (#14b) ve yörünge hatası modeli (#15).

## Kodu çalıştırma

Gereken: [uv](https://docs.astral.sh/uv/) ve Python 3.12 ya da üstü. Depo kökünden:

```bash
uv sync
```

```bash
uv run pytest
```

```bash
uv run python scripts/repro_audit_n0.py
```

```bash
uv run python scripts/baseline_m2.py
```

Üçüncü komut yaklaşık 30 saniye sürer ve `results/n0_reproduction.md` dosyasını yeniden yazar. Dördüncüsü dört çekirdekte yaklaşık 1,5–2,5 dakika sürer ve `results/m2_baseline.md` dosyasını yeniden yazar; bir satır kalırsa hata koduyla çıkar. Her push'ta CI aynı adımları çalıştırır.

## Dil

Denetim belgeleri İngilizce, plan ve issue'lar Türkçedir. Belge içi kimlikler (PD-n, OI-n, F-n, R-n, G-n) her iki yerde aynıdır.
