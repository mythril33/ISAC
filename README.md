# ISAC — yüksek lisans tezi çalışma deposu

ISAC (Integrated Sensing and Communication) alanındaki yüksek lisans tezi için denetim belgeleri, tez önerisi ve çalışma planı.

**Durum (25 Aralık 2026):** Çalışılan yön C3'tür (DEC-25): LEO uydularında RF ve faydalı yük kısıtları altında ISAC verici tasarımı; ayrıntı hemen aşağıdaki bölümde. C1'e, C3'ün ilk yükselteç süpürmesine kadar ara verildi (DEC-51).

**C1'in durumu (25 Aralık 2026; ara verildi, DEC-51):** Master prompt'un Faz 1–5'i tamamlandı (denetim, araştırma geçmişi, yön değerlendirmesi, öneri, kapsam). C1, 9 Aralık 2026'da koşullu olarak onaylanmıştı (DEC-01). Danışman görüşmesi 19 Aralık 2026'da yapıldı (DEC-24): danışman ilk tercih olarak C3'ü gösterdi; C1'i önemli buldu ama literatürünün ne kadar doymuş olduğundan emin değil ve boşluğun iyi araştırılmasını istedi; deneysel çalışmanın ağırlık kazandığını belirtti. 22 Aralık'ta C3 çalışılan yön oldu (DEC-25). C1 birincil yön değil. DEC-32'de paralel sürmesi seçilmişti; DEC-51 bunu değiştirdi: C3'ün ilk yükselteç süpürmesine kadar kodda, okuma listesinde ve literatür kapısında (#10) çalışılmıyor. Kod, raporlar ve sekiz kalemlik okuma listesi depoda kalıyor ([`docs/c3/QUESTIONS.md`](docs/c3/QUESTIONS.md), A10). Kod tabanı sıfırdan, testlerle kuruldu (DEC-02): N0 çekirdeği `leoloc` denetimin deterministik sayılarını yeniden üretiyor (49/49 satır, [`results/n0_reproduction.md`](results/n0_reproduction.md)). Kestirici, Monte Carlo altyapısı ve baseline raporu hazır ([`results/m2_baseline.md`](results/m2_baseline.md), 46/46 satır; kurallar DEC-14 ve DEC-22). Rapor bir tutarlılık sınamasıdır; gürültü değerleri kaynaklı olmadığı için başarım sonucu değildir. C1'in açık kararları [Issues](../../issues) altında, `M0 — Kararlar ve girdiler` kilometre taşında.

## Çalışılan yön: C3 (22 Aralık 2026'dan beri, DEC-25)

Danışman görüşmesinden (DEC-24) sonra aday, danışmanın ilk tercihi olan C3 adayının tam çalışmasını istedi: **LEO uydularında RF ve faydalı yük kısıtları altında ISAC verici tasarımı.** Soru: dizinin her elemanında doyan bir yükselteç ve yayın kuralları varken, kullanıcı hızı ile algılama yönüne gönderilen güç arasındaki ödünleşim nasıl değişir ve hangi tasarım kullanılmalıdır?

- Senaryo: ana durum S bandı (2 GHz, 20 MHz, sızıntı oranı en az 24 dB), ikinci durum Ku bandı (11 GHz, 100 MHz, en az 16 dB). İkisinde de bant dışı yayın maskesi ve en çok %17,5 hata vektörü büyüklüğü kuralı var (DEC-32 … DEC-37).
- Tez biçimi (DEC-32): birleşik tez. Deneysel çekirdek (üç sinyal ailesi, tek bir gerçek yükselteç, aynı ölçülmüş sızıntı oranı), benzetim bölümü ve isteğe bağlı bir gereksinim tablosu. Kapsam daraltıldı (DEC-51): bir küçük yükselteç, iki ana deney, kısa bir yankı bölümü, yaklaşık 25 kaynak; danışmanla kesinleşecek.
- Takvim (DEC-51): aday dört hafta boyunca çalıştığı saati yazacak, plan ölçülen değere göre ölçeklenecek ([`docs/c3/SAAT_KAYDI.md`](docs/c3/SAAT_KAYDI.md)). Bugünkü tahmin, haftada 10 saatle ve aşağıdaki makale dahil, yaklaşık 82–84 hafta; bu bir düz toplamdır ([`docs/c3/TAKVIM_VE_YAYIN.md`](docs/c3/TAKVIM_VE_YAYIN.md), A.7).
- Yayın (DEC-51): yalnızca benzetime dayanan bir makale, tezin tesliminden önce denenecek. Ondan önce, koşulları önceden sabitlenmiş bir kapı var. Sonuç (DEC-56): üç koşuldan biri tuttu. Yükselteci hesaba katan tasarım, Ku bandının üç orta hedefinde ve beş kullanıcı yerleşiminde, Gauss simgelerle, yükselteçler verilmişken ve DC sınırı yokken, denenen daha güçlü rakiplere karşı da önde (ortanca +1,50 / +1,32 / +1,14 dB). Eşit DC güçte (yükselteçlerin kaynaktan çektiği güç) bu üstünlük en çok 0,08 dB'ye iniyor. Sabit zarflı tasarımın dizi kazancı kaybettiği ise doğrulanmadı: farkın işareti yerleşimle değişiyor. Makalenin konusu ve gönderileceği yer danışmanla seçilecek ([`docs/danisman/MAKALE_SECIM_NOTU.md`](docs/danisman/MAKALE_SECIM_NOTU.md)).
- Durum: deneyler bu senaryoyla baştan koşturuldu ve 24 Aralık 2026'da bitti (14 cephe, iki bant; [`results/c3/data/`](results/c3/data/)). Bağımsız kontrol yapıldı (DEC-45): saklanan kayıtlarda hata bulunmadı, cephelerin düşük hız ucundaki okuma değişti (DEC-44). Bulgular raporlara, belgelere, üretilen makale metnine ve sonuç yorumuna işlendi (DEC-46, DEC-47); 16QAM duyarlılığı sonuç raporunda ve makalede birer bölüm. Slaytlar 25 Aralık'ta DEC-53 ve DEC-56'ya göre yenilendi. `paper.pdf` 25 Aralık'ta DEC-56'nın metinleriyle yeniden derlendi. Yeniden üretilen metinlerin son tutarlılık okuması bitti ve bulguları işlendi (DEC-50). Aday ve danışman çalışmayı henüz kontrol etmedi. Literatür kapısı C3 için geçilmedi; her özgünlük ifadesi geçicidir ([`docs/c3/OZGUNLUK.md`](docs/c3/OZGUNLUK.md)).
- Simge alfabesi (DEC-48, DEC-53): bütün tasarımlar ve tespit sonuçları Gauss dağılımlı kullanıcı simgeleriyledir, %17,5 sınırı ise QPSK'nindir. QPSK ile yapılan kontrol ([`results/c3/alphabet/ALPHABET.md`](results/c3/alphabet/ALPHABET.md); iki ana durum; S bandında 11, Ku bandında 10 hedef), yalnızca kullanıcı verisini bilen ve referans anteni olmayan yer alıcısında D3 (yükselteci bilen doğrusal tasarım) ile D4'ün (sabit zarf) tespit sırasının alfabeye bağlı olduğunu gösterdi. QPSK için, denenen D3 seçeneklerinden SINDR hedefini ve EVM kuralını tutanların en iyisi alındı; önde: en az 0,5 dB. Ana S durumunda, uyduya doğru 0 dBi'de D3 Gauss simgelerle 11 hedefin hepsinde önde, QPSK ile hiçbirinde değil; 10 dBi'de QPSK ile yalnızca 1,71 dB ve üstündeki altı hedefte önde. Ku bandında D3 Gauss simgelerle yalnızca en düşük hedefte önde, QPSK ile hiçbirinde. Üç hedef (S 7,01; Ku 10,94 ve 11,44 dB) karşılaştırılamadı, çünkü saklanan cephede orada D3 yok. Karar (DEC-51): Gauss simgeler ana durum olarak kalıyor, QPSK iki ana duruma ekleniyor. Öbür cepheler için QPSK sonucu yok ([`docs/c3/QUESTIONS.md`](docs/c3/QUESTIONS.md), A12).
- Başlangıç: [`docs/c3/OKUMA_REHBERI.md`](docs/c3/OKUMA_REHBERI.md) (Türkçe rehber), ardından [`results/c3/RESULTS_NOTES.md`](results/c3/RESULTS_NOTES.md) (bulgular), [`results/c3/RESULTS.md`](results/c3/RESULTS.md) (tablolar), [`results/c3/detection/DETECTION.md`](results/c3/detection/DETECTION.md) (yer alıcısıyla tespit) ve [`docs/c3/QUESTIONS.md`](docs/c3/QUESTIONS.md) (K1–K10 soruları ve yanıtları, açık sorular, kontrol listesi).
- Kod: `src/satisac/`, testler `tests/test_satisac_*.py` ve `tests/test_c3_*.py`, deneyler `scripts/c3_experiments.py`, baştan koşu `scripts/c3_rerun.sh`, raporlar `scripts/c3_report.py`, `scripts/c3_detection.py` ve `scripts/c3_notes.py`. Makale taslağı ve derleme betiği `docs/c3/paper/` altında. Bütün betikler ve süreler: [`docs/c3/README.md`](docs/c3/README.md).
- Kararlar: DEC-25 … DEC-56. Başlıcaları: DEC-26 ve DEC-27 (model, baseline araması, kırpmalı baseline, Gauss ailesi için üst sınır), DEC-32 ve DEC-33 (birleşik tez; K1–K10 yanıtları), DEC-34 … DEC-37 (yayın kuralları, Ku durumu, tespit modeli), DEC-38 … DEC-41 (tasarımların ayarlanması ve D4 araması), DEC-42 … DEC-44 (cephelerin ve tespit raporunun okunması), DEC-45 ve DEC-46 (bağımsız kontrolün sonucu ve uygulanması, D4'ün tohum yayılımı, 16QAM duyarlılığı), DEC-47 (üretilen metinlerin düzeltilmesi, takvim ve yayın belgesi), DEC-48 (simge alfabesi), DEC-49 (alfabe sonucunun metinlere işlenmesi, DEC-45 ve DEC-48'e düzeltmeler, kasıtlı hata denemesinin tamamlanması), DEC-50 (son tutarlılık okumasından gelen düzeltmeler), DEC-51 (kapsam, saat kaydı, C1'e ara, teslimden önce makale ve kapısı, QPSK), DEC-52 (deney planına yankı bölümü, sipariş özeti, tez iskeleti), DEC-53 (QPSK sonucu, iki ana durumun bütün hedeflerinde), DEC-54 ve DEC-55 (yankı bölümünün kodu; metinlerin QPSK sonucuna göre düzeltilmesi), DEC-56 (yayın kapısının sonucu).
- Deneysel ayak (DEC-28): planlandı, ölçülmedi. Eldeki radyolarla kablolu, tek zincirli ölçüm; plan [`docs/c3/EXPERIMENT_PLAN.md`](docs/c3/EXPERIMENT_PLAN.md), donanımsız kuru prova [`results/c3/bench_dryrun.md`](results/c3/bench_dryrun.md) (24 Aralık, bugünkü senaryo), parça listesi önerisi [`docs/c3/PARTS_LIST.md`](docs/c3/PARTS_LIST.md) (DEC-29; değerler arama özetlerinden).

Aşağıdaki bölümler C1 yönünü (terminal konumlama) anlatır. C1 terk edilmedi: kodu, testleri ve raporları olduğu gibi duruyor (DEC-25). C3'ün ilk yükselteç süpürmesine kadar ara verildi (DEC-51).

## Önceki yön: C1 (koşullu olarak onaylanmıştı, DEC-01)

LEO NTN aşağı bağlantısının gecikme ve Doppler ölçümlerinden, yapılandırılmış yörünge ve saat belirsizliği altında terminal konumlama: tanımlanabilirlik, hibrit Cramér-Rao sınırı ve GNSS'siz uplink senkronizasyon doğruluğu.

Yedek yön: LEO aşağı bağlantı aydınlatıcılarıyla, senkronizasyon ve yörünge belirsizliği altında bistatik hedef konumlama.

## İçerik

| Yol | İçerik |
|---|---|
| [`PLAN.md`](PLAN.md) | Kilometre taşları, kapılar, kabul ölçütleri, tahmini tarihler ve issue eşlemesi (v0.6; kilometre taşları C1 içindir ve C1'e ara verildi) |
| [`docs/thesis-audit/`](docs/thesis-audit/) | 12 denetim ve öneri belgesi (İngilizce) |
| [`docs/thesis-audit/audit_evidence/`](docs/thesis-audit/audit_evidence/) | Denetimde kullanılan salt-okunur test betikleri ve çalıştırma kayıtları |
| [`docs/MASTER_PROMPT.md`](docs/MASTER_PROMPT.md) | Belgelerin atıf yaptığı görev tanımı |
| [`docs/c3/`](docs/c3/), [`src/satisac/`](src/satisac/), [`results/c3/`](results/c3/) | C3 çalışması: tanım, tespit modeli, parametreler, literatür özeti, doğrulama, sorular, takvim ve yayın adayları, saat kaydı şablonu, makale taslağı; kod; üretilen sonuç ve tespit raporları, şekiller |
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
4. [`DECISION_LOG.md`](docs/thesis-audit/DECISION_LOG.md), Bölüm 3 (bekleyen kararlar) ve Bölüm 4 (denetim sonrası kararlar, DEC-01 … DEC-53)
5. Kanıt için [`PROJECT_AUDIT.md`](docs/thesis-audit/PROJECT_AUDIT.md) ve [`MATHEMATICAL_MODEL_REVIEW.md`](docs/thesis-audit/MATHEMATICAL_MODEL_REVIEW.md)

Diğer belgeler: `RESEARCH_HISTORY`, `CURRENT_ARCHITECTURE`, `LITERATURE_REVIEW`, `RESEARCH_GAP_ANALYSIS`, `RISK_REGISTER`, `OPEN_ISSUES`.

## Bilinmesi gereken sınırlar

- **Eski proje kodu bu depoda yok.** Denetlenen ders betikleri, simülasyon ve plan belgeleri buraya eklenmedi; DEC-02 ile eklenmeyecekler. Yeni kod `src/leoloc/` altında sıfırdan kuruluyor. Şu an N0 çekirdeği, Gauss-Newton kestirici, Monte Carlo tutarlılık araçları ve baseline raporu var ([`results/m2_baseline.md`](results/m2_baseline.md): 46 satırın 46'sı geçiyor; denetimin Monte Carlo tabloları kendi akışlarında harfi harfine yeniden üretiliyor). Rapordaki gürültü değerleri (1 Hz, 3 m) kaynaklı değildir; tablolar kestiriciyi kendi sınırına karşı sınar, başarım sonucu değildir. Gürültünün sinyal parametrelerinden türetilmesi için formül katmanı var (`noise.py`) ve ölçümler çift başına gürültü değeri taşıyabiliyor (#14a); kaynaklı parametre değerleri (#14b) ve yörünge hatası modeli (N2 ve sonrası) henüz yok. Model kuralları: [`docs/model/OLCUM_MODELI.md`](docs/model/OLCUM_MODELI.md). `audit_evidence/` altındaki betikler, yanlarında `claude_leo_isac_pnt_edge_sim.py` adıyla duran özgün simülasyon dosyası olmadan çalışmaz; kayıtlarındaki sayılar yeni kodun kabul hedefidir.
- **Literatür ön okuması adayın okuması değildir (C1).** 26 kaynak (dokuzu 3GPP belgesi) tam metinden okundu. Okuyucuların alıntılarının hepsi kaynak metinde bulundu; kararları taşıyan 11 kayıt ayrıca bağımsız bir çürütme okumasından geçti. Okuyucuların 88 iddiasından 82'si doğrulandı; çürütülen 6 iddianın beşi ifade düzeyinde abartı, biri küçük bir olgu hatasıydı. Belgelerdeki 39 cümleden 13'ü abartılı bulundu; birinin bir kısmı yanlıştı. Hepsi düzeltildi. Sonuçlar [`docs/literatur/on_okuma_2026-12.md`](docs/literatur/on_okuma_2026-12.md) dosyasında. Ön okuma adayın okumasının yerine geçmez: özgünlük hükmü ve K2 kararı adayındır. O zamana kadar belgelerdeki boşluklar hipotezdir, kanıtlanmış özgünlük iddiası değildir.
- **Adayın yapacakları.** Tam metin okuması, temel türetimler ve sonuçların yorumu adayın işidir (DEC-08); C3'ün en yakın çalışmalarının hiçbirini aday henüz tam metin okumadı. Yön kararını danışmanla birlikte aday verir.
- **H4 açık bir sorudur (DEC-13).** Tek anlık basit bir denemede (18 uydu, yalnızca gecikme ölçümü, gürültüsüz, 100 m yörünge hatası) sonuç ikiye ayrıldı. Bütün uydular aynı vektörle kaymışsa hesaplanan gecikmenin hatası sıfır çıktı. Hatalar uydudan uyduya bağımsız ve her uyduda rastgele yatay yöndeyse, servis uydusu en yakın uydu iken 65 m çıktı; konum hatası 86 m, konumunu bilen terminalde 27 m (bu son değer iki kabule bağlıdır; DEC-19). Deneme bir tez sonucu değildir: [`h4_mekanizma_ciktisi.txt`](docs/danisman/h4_mekanizma_ciktisi.txt).
- **27 Ekim tarihli `leopnt` deposu, 23 Ekim tarihli harness ve 11 Ekim tarihli inceleme raporu denetlenmedi.** Denetim sırasında erişilebilir değillerdi. DEC-02 ile kullanılmamalarına karar verildi; denetlenmemiş kalacaklar.
- Henüz yazılmayan belgeler: `TECHNICAL_ROADMAP.md`, `VERIFICATION_AND_VALIDATION_PLAN.md`, `PRELIMINARY_SEMINAR_OUTLINE.md`. Kapsam onayına ve takvim bilgisine bağlılar.

## Sıradaki adımlar

C3 için: dört haftalık saat kaydı, danışmanla kesinleşecek seçimler (kapsam, makalenin adayı ve yeri, deneyin iki kapısının tarihleri, laboratuvar donanımı) ve `docs/c3/QUESTIONS.md` içindeki kontrol listesi. Sıralı liste [`docs/c3/DEVAM_NOTU.md`](docs/c3/DEVAM_NOTU.md) dosyasında.

C1'e ara verildi (DEC-51). Yeniden başlarsa buradan sürer:

1. Danışman görüşmesi (#2) yapıldı (19 Aralık 2026) ve bildirilen geri bildirim DEC-24'e işlendi. `docs/danisman/` altındaki kayıt formu doldurulmadı.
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

C3 için:

```bash
uv run python scripts/c3_experiments.py all --quick
```

```bash
uv run python scripts/c3_report.py --data results/c3/data/quick --out /tmp/c3_quick_report
```

İkinci komut bütün testleri çalıştırır (yaklaşık 20 dakika). C3 komutları küçük bir deneme koşusu yapar ve onun raporunu üretir. Saklanan sonuçlardan raporların yeniden üretilmesi ve yaklaşık 17 CPU saatlik tam koşu [`docs/c3/README.md`](docs/c3/README.md) içinde anlatılıyor.

İlk listedeki üçüncü komut yaklaşık 30 saniye sürer ve `results/n0_reproduction.md` dosyasını yeniden yazar. Dördüncüsü dört çekirdekte yaklaşık 1,5–2,5 dakika sürer ve `results/m2_baseline.md` dosyasını yeniden yazar; bir satır kalırsa hata koduyla çıkar. Her push'ta CI testleri, bu iki raporu ve C3 deneme koşularını çalıştırır.

## Dil

Denetim belgeleri ve C3 teknik belgeleri (makale İngilizce yazılacağı için) İngilizce; plan, issue'lar, C3 okuma rehberi, soru listesi, takvim ve yayın belgesi, saat kaydı, özgünlük değerlendirmesi, sonuç yorumu, ölçüm planı ve parça listesi Türkçedir. Belge içi kimlikler (PD-n, OI-n, F-n, R-n, G-n) her iki yerde aynıdır.
