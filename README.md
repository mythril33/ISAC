# ISAC — yüksek lisans tezi çalışma deposu

ISAC (Integrated Sensing and Communication) alanındaki yüksek lisans tezi için denetim belgeleri, tez önerisi ve çalışma planı.

**Durum (8 Aralık 2026):** Master prompt'un Faz 1–5'i tamamlandı (denetim, araştırma geçmişi, yön değerlendirmesi, öneri, kapsam). Faz 6 ve sonrası için onay bekleniyor. Açık kararlar [Issues](../../issues) altında, `M0 — Kararlar ve girdiler` kilometre taşında.

## Önerilen tez yönü (onay bekliyor)

LEO NTN aşağı bağlantısının gecikme ve Doppler ölçümlerinden, yapılandırılmış yörünge ve saat belirsizliği altında terminal konumlama: tanımlanabilirlik, hibrit Cramér-Rao sınırı ve GNSS'siz uplink senkronizasyon doğruluğu.

Yedek yön: LEO aşağı bağlantı aydınlatıcılarıyla, senkronizasyon ve yörünge belirsizliği altında bistatik hedef konumlama.

## İçerik

| Yol | İçerik |
|---|---|
| [`PLAN.md`](PLAN.md) | Kilometre taşları, kapılar, kabul ölçütleri ve issue eşlemesi (v0.1, koşullu) |
| [`docs/thesis-audit/`](docs/thesis-audit/) | 12 denetim ve öneri belgesi (İngilizce) |
| [`docs/thesis-audit/audit_evidence/`](docs/thesis-audit/audit_evidence/) | Denetimde kullanılan salt-okunur test betikleri ve çalıştırma kayıtları |
| [`docs/MASTER_PROMPT.md`](docs/MASTER_PROMPT.md) | Belgelerin atıf yaptığı görev tanımı |

## Okuma sırası

1. [`EXECUTIVE_SUMMARY.md`](docs/thesis-audit/EXECUTIVE_SUMMARY.md)
2. [`THESIS_TOPIC_SELECTION.md`](docs/thesis-audit/THESIS_TOPIC_SELECTION.md)
3. [`THESIS_PROPOSAL.md`](docs/thesis-audit/THESIS_PROPOSAL.md)
4. [`DECISION_LOG.md`](docs/thesis-audit/DECISION_LOG.md), Bölüm 3 (bekleyen kararlar)
5. Kanıt için [`PROJECT_AUDIT.md`](docs/thesis-audit/PROJECT_AUDIT.md) ve [`MATHEMATICAL_MODEL_REVIEW.md`](docs/thesis-audit/MATHEMATICAL_MODEL_REVIEW.md)

Diğer belgeler: `RESEARCH_HISTORY`, `CURRENT_ARCHITECTURE`, `LITERATURE_REVIEW`, `RESEARCH_GAP_ANALYSIS`, `RISK_REGISTER`, `OPEN_ISSUES`.

## Bilinmesi gereken sınırlar

- **Bu depoda proje kaynak kodu yok.** Denetlenen ders betikleri, simülasyon ve plan belgeleri buraya eklenmedi. `audit_evidence/` altındaki betikler, yanlarında `claude_leo_isac_pnt_edge_sim.py` adıyla duran özgün simülasyon dosyası olmadan çalışmaz.
- **Literatür taraması tohum düzeyindedir.** Hiçbir makale tam metin okunmadı. Belgelerdeki boşluklar hipotezdir, kanıtlanmış özgünlük iddiası değildir.
- **27 Ekim tarihli `leopnt` deposu, 23 Ekim tarihli harness ve 11 Ekim tarihli inceleme raporu denetlenmedi.** Denetim sırasında erişilebilir değillerdi.
- Henüz yazılmayan belgeler: `TECHNICAL_ROADMAP.md`, `VERIFICATION_AND_VALIDATION_PLAN.md`, `PRELIMINARY_SEMINAR_OUTLINE.md`. Kapsam onayına ve takvim bilgisine bağlılar.

## Dil

Denetim belgeleri İngilizce, plan ve issue'lar Türkçedir. Belge içi kimlikler (PD-n, OI-n, F-n, R-n, G-n) her iki yerde aynıdır.
