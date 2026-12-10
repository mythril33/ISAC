# Alıntı denetimi

Bu dosya `scripts/check_lit_quotes.py` tarafından üretilir; elle düzenlenmez.

Okuma kayıtlarındaki (`docs/literatur/okuma_kayitlari.json`) her iddianın alıntısı, kaynağın
kendisinden çıkarılmış metinde aranır. Kaynak metinleri telif nedeniyle depoda değildir.
Bu denetim yalnızca alıntının metinde geçtiğini gösterir; iddianın alıntıyı doğru yorumladığını
göstermez. Yorumun denetimi ayrı yapılır (`on_okuma_2026-12.md`).

Eşleşme düzeyleri:

- **birebir:** Unicode, tırnak, tire ve boşluk farkları giderildikten sonra aynen bulundu.
- **sıkıştırma:** boşluklar, tireler ve alt/üst simge işaretleri (`_ ^ { }`) atılınca aynen
  bulundu. Satır sonu bölmeleri ve matematik yazımı farkları buraya düşer.
- **kesintili:** sıkıştırılmış metinde parçalar halinde, sırayla bulundu; arada en çok iki
  ekleme var ve her parça en az 20 karakter. Bu genellikle PDF'ten metin çıkarılırken
  cümlenin ortasına bir tablo ya da şekil yazısının girmesidir. Araya giren metin aşağıda
  gösterilir.
- **yakın:** karakterlerin en az %90'ı sırayla eşleşti (metin çıkarma gürültüsü).
  Alıntı ile kaynaktaki metin aşağıda yan yana verilir.
- **yok:** bulunamadı.

Üç noktayla bölünmüş bir alıntının her parçası ayrı aranır ve hepsi bulunmalıdır; düzey en zayıf
parçanınkidir. Aynen bulunan parçalar aynı metin dosyasında olmalıdır. Parçaların sırası
denetlenmez. Hiçbir parçası 12 karakteri bulmayan alıntı "yok" sayılır.

**Toplam:** 168 alıntı; 95 birebir, 62 sıkıştırma, 4 kesintili, 7 yakın, 0 yok.

## Kaynak başına

| Kaynak | Metin dosyası | Alıntı | birebir | sıkıştırma | kesintili | yakın | yok |
|---|---|---|---|---|---|---|---|
| emenonye2025_geoloc | 2 | 8 | 4 | 4 | 0 | 0 | 0 |
| emenonye_fundamentals | 3 | 8 | 7 | 1 | 0 | 0 | 0 |
| emenonye_leo_bs | 2 | 8 | 6 | 1 | 0 | 1 | 0 |
| ma2025_orbital_errors | 4 | 8 | 2 | 5 | 1 | 0 | 0 |
| orbital_plane_conditioning | 2 | 8 | 1 | 7 | 0 | 0 | 0 |
| diff_leo_async_clocks | 1 | 8 | 1 | 7 | 0 | 0 | 0 |
| khairallah_kassas_tracking | 4 | 8 | 6 | 1 | 0 | 1 | 0 |
| kassas_eph_error_modeling | 1 | 8 | 8 | 0 | 0 | 0 | 0 |
| hayek_saroufim_kassas | 1 | 8 | 5 | 3 | 0 | 0 | 0 |
| zhu2024_ta_leo | 2 | 8 | 4 | 3 | 0 | 1 | 0 |
| loc_based_ta_2105 | 2 | 8 | 4 | 3 | 1 | 0 | 0 |
| residual_timing_2604 | 2 | 8 | 4 | 2 | 0 | 2 | 0 |
| vsat_rach_2609 | 2 | 8 | 1 | 7 | 0 | 0 | 0 |
| jrc147995_single_sat | 2 | 8 | 2 | 6 | 0 | 0 | 0 |
| ojcoms2026_pss_gnssfree | 1 | 8 | 3 | 3 | 1 | 1 | 0 |
| 3gpp_rel20_gnss_resilient | 15 | 8 | 8 | 0 | 0 | 0 | 0 |
| 3gpp_ntn_requirements | 34 | 8 | 5 | 3 | 0 | 0 | 0 |
| ssb_crb_ntn | 10 | 8 | 5 | 2 | 0 | 1 | 0 |
| you2024_ical | 2 | 8 | 8 | 0 | 0 | 0 | 0 |
| mit_jcls | 7 | 8 | 3 | 4 | 1 | 0 | 0 |
| 3gpp_tr22837_isac | 6 | 8 | 8 | 0 | 0 | 0 | 0 |

## Bulunamayan alıntılar

Yok.

## Kesintili eşleşmeler: araya giren metin

Araya giren metin sıkıştırılmış biçimdedir (boşluksuz); birden çok ekleme ‖ ile ayrılır.

| Kaynak | İddia | Bulunan yer | Araya giren metin |
|---|---|---|---|
| ma2025_orbital_errors | C8 | reader/paper_v2.txt s.10 | tableiisimulationparametersparametervaluecenterfrequency12.7ghzsubcarrierbandwidth120khzspeedoflight3×108m/sc… |
| loc_based_ta_2105 | C5 | reader/paper.txt s.11 | bleiilocationofthegroundterminalsgroundterminallocationelevationanglesubsatellitepoint(6◦n,0◦e)90◦pos1(20◦n,0… |
| ojcoms2026_pss_gnssfree | C8 | reader/gage_OJCOMS2026.txt s.12 | figure13.comparisonoftheadevandrmsecrlb(verticalaxis)asafunctionofsnr(horizontalaxis). |
| mit_jcls | C7 | reader/nsf_10608702.txt s.4 | milcom2024track4integratednetworkarchitectureandsystemsofsystemsmilcom2024track4integratednetworkarchitecture… |

## Yakın eşleşmeler: alıntı ve kaynaktaki metin

| Kaynak | İddia | Skor | Alıntı | Kaynaktaki en yakın metin |
|---|---|---|---|---|
| emenonye_leo_bs | C8 | 0.98 | Fy(y/η;τbu,k,τbu,k) =−Fy(y/η;τbu,k,δbU) = SNR bu,k ωbU,k, where ωbU,k = [α2 1b,k + 2fobU,kα1b,kα2b,k +f2 obU,k] | fy(y/η;τbu,k,τbu,k) =-fy(y/η;τbu,k,δbu) = snr bu,k ωbu,k, where ωbu,k = " α2 1b,k + 2fobu,kα1b,kα2b,k +f2 obu,k |
| khairallah_kassas_tracking | C7 | 0.99 | these SVs with high maximum elevation angles approach the singular unobservable case in which the receiver is in the orbital plane (i.e., maximum elevation ang… | these svs with high maximum elevation angles approach the singular unobservable case in which the receiver is in the orbital plane (i.e., maximum elevation ang… |
| zhu2024_ta_leo | C4 | 0.94 | Therefore, f_e^u is proportional to ∆f_lo^u. Hence, we only need to analyze the relationship between positioning error (∆x, ∆y, ∆z) and ∆f_lo^u. | therefore, fu e is proportional to δfu lo. hence, we only need to analyze the relationship between positioning error (δx, δy, δz) and δfu lo. |
| residual_timing_2604 | C3 | 0.96 | Along-track ephemeris bias (equiv. range) −150 m to +150 m; Ephemeris drift (random walk) 0.2 m/√s | along-track ephemeris bias (equiv. range) - 150 m to + 150 m ephemeris drift (random walk) 0.2 m/$\s |
| residual_timing_2604 | C6 | 0.98 | Residual TA after open-loop (µs) 1.15 3.20 4.85; Residual TA after closed-loop (µs) 0.12 0.45 0.75; Residual CFO after open-loop (Hz) 350 810 1350; Residual CF… | residual ta after open-loop (μs) 1.15 3.20 4.85 residual ta after closed-loop (μs) 0.12 0.45 0.75 residual cfo after open-loop (hz) 350 810 1350 residual cfo a… |
| ojcoms2026_pss_gnssfree | C4 | 0.95 | where s[n] is the known time-domain PSS sequence, Δf is the frequency offset to be estimated, Ts is the sampling period, and w[n] is complex AWGN with variance… | where s[n] is the known time-domain pss sequence, /delta1f is the frequency offset to be estimated, ts is the sampling period, and w[n] is complex awgn with va… |
| ssb_crb_ntn | C2 | 0.99 | As a satellite at approximately 326 km altitude descends from zenith to the 40° elevation mask, the free-space slant-range loss lowers the received SNR by up t… | as a satellite at approximately 326 km altitude descends from zenith to the 40^(°) elevation mask, the free-space slant-range loss lowers the received snr by u… |

## Tüm alıntılar

Skor, alıntının en zayıf parçasının eşleşme oranıdır. Bulunan yer, metin dosyası ve PDF sayfa
dizinidir; basılı sayfa numarasıyla aynı olmayabilir. Alıntı birden çok dosyada (ör. bir
standardın iki sürümünde) geçiyorsa her dosyadaki ilk yer yazılır. Kaydın verdiği konum
karşılaştırma için yanına konmuştur.

| Kaynak | İddia | Düzey | Skor | Bulunan yer | Kayıttaki konum |
|---|---|---|---|---|---|
| emenonye2025_geoloc | C1 | sıkıştırma | 1.00 | reader/paper.txt s.16; verifier/paper.txt s.16 | p. 16, Summary |
| emenonye2025_geoloc | C2 | sıkıştırma | 1.00 | reader/paper.txt s.14; verifier/paper.txt s.14 | p. 14, section 'Available Information for 9D Localization' |
| emenonye2025_geoloc | C3 | sıkıştırma | 1.00 | reader/paper.txt s.11; verifier/paper.txt s.11 | p. 11, section 'Available Information for 3D Positioning and Comparis… |
| emenonye2025_geoloc | C4 | birebir | 1.00 | reader/paper.txt s.11; verifier/paper.txt s.11 | p. 11, section 'Available Information for 3D Positioning and Comparis… |
| emenonye2025_geoloc | C5 | sıkıştırma | 1.00 | reader/paper.txt s.8; verifier/paper.txt s.8 | p. 8, section 'Available Information in the Received Signal' (paramet… |
| emenonye2025_geoloc | C6 | birebir | 1.00 | reader/paper.txt s.3; verifier/paper.txt s.3 | p. 3, section 'State-of-the-art LEO satellite constellations for loca… |
| emenonye2025_geoloc | C7 | birebir | 1.00 | reader/paper.txt s.11; verifier/paper.txt s.11 | p. 11, section 'Available Information for 3D Positioning and Comparis… |
| emenonye2025_geoloc | C8 | birebir | 1.00 | reader/paper.txt s.13; verifier/paper.txt s.13 | p. 12, end of 3D positioning configurations (repeated on pp. 13–14) |
| emenonye_fundamentals | C1 | birebir | 1.00 | reader/paper_v2.txt s.3; verifier/paper_v2.txt s.3 | p. 3, Sec. I-A.1. The '1' is footnote 1, p. 3: 'The satellites’ posit… |
| emenonye_fundamentals | C2 | birebir | 1.00 | reader/paper_v2.txt s.8; verifier/paper_v2.txt s.8 | p. 8, Remark 1 (Sec. II-A). delta_b and epsilon_b enter f_ob,k = fc(1… |
| emenonye_fundamentals | C3 | birebir | 1.00 | reader/paper_v2.txt s.16; verifier/paper_v2.txt s.16 | p. 16, Sec. IV (zeta_b = [beta_b, delta_b, epsilon_b]; EFIM per Defin… |
| emenonye_fundamentals | C4 | birebir | 1.00 | reader/paper_v2.txt s.28; verifier/paper_v2.txt s.28 | p. 28, Sec. V-A.4; Table V, p. 36. |
| emenonye_fundamentals | C5 | birebir | 1.00 | reader/paper_v2.txt s.31; verifier/paper_v2.txt s.31 | p. 31, Sec. V-A (cases 10-11, NK = 4); Table V, p. 36; contribution (… |
| emenonye_fundamentals | C6 | birebir | 1.00 | reader/paper_v2.txt s.1; verifier/paper_v2.txt s.1; verifier/paper_v1… | p. 1, Abstract (same sentence in Sec. VI Conclusion, p. 45; Table XI,… |
| emenonye_fundamentals | C7 | birebir | 1.00 | reader/paper_v2.txt s.42; verifier/paper_v1.txt s.7; verifier/paper_v… | p. 42, Sec. V-G.1; simulation set-up on p. 26. |
| emenonye_fundamentals | C8 | sıkıştırma | 1.00 | reader/paper_v2.txt s.26; verifier/paper_v1.txt s.7; verifier/paper_v… | p. 26, Sec. V (alpha1 and alpha2 values on the same page; definitions… |
| emenonye_leo_bs | C1 | birebir | 1.00 | reader/paper.txt s.1; verifier/paper_v4.txt s.1 | p. 1, Abstract (repeated in Sec. I-B, p. 5) |
| emenonye_leo_bs | C2 | birebir | 1.00 | reader/paper.txt s.26; verifier/paper_v4.txt s.26 | p. 26, Sec. V |
| emenonye_leo_bs | C3 | birebir | 1.00 | reader/paper.txt s.26; verifier/paper_v4.txt s.26 | p. 26, Sec. V |
| emenonye_leo_bs | C4 | sıkıştırma | 1.00 | reader/paper.txt s.7; verifier/paper_v4.txt s.7 | p. 7, Sec. II-A |
| emenonye_leo_bs | C5 | birebir | 1.00 | reader/paper.txt s.8; verifier/paper_v4.txt s.8 | p. 8, Remark 2 (Sec. II-A) |
| emenonye_leo_bs | C6 | birebir | 1.00 | reader/paper.txt s.18; verifier/paper_v4.txt s.18 | p. 18, Sec. IV (derivatives: App. A, p. 32) |
| emenonye_leo_bs | C7 | birebir | 1.00 | reader/paper.txt s.1; verifier/paper_v4.txt s.1 | p. 1, Abstract (also Sec. VI, p. 31; Sec. V-C/V-D, pp. 27-28) |
| emenonye_leo_bs | C8 | yakın | 0.98 | reader/paper.txt s.14 | p. 14, Sec. III-C (math as extracted by pypdf; brackets reconstructed) |
| ma2025_orbital_errors | C1 | sıkıştırma | 1.00 | reader/paper_v2.txt s.4; verifier/ma2025_v2.txt s.4 | Sec. III-A, p. 4 |
| ma2025_orbital_errors | C2 | sıkıştırma | 1.00 | reader/paper_v2.txt s.5; verifier/ma2025_v2.txt s.5 | Sec. IV-A, p. 5 |
| ma2025_orbital_errors | C3 | birebir | 1.00 | reader/paper_v2.txt s.7; verifier/ma2025_v2.txt s.7 | Sec. IV-C, p. 7 (Fig. 4) |
| ma2025_orbital_errors | C4 | birebir | 1.00 | reader/paper_v2.txt s.8; verifier/ma2025_v2.txt s.8 | Sec. IV-C, p. 8 (Fig. 5) |
| ma2025_orbital_errors | C5 | sıkıştırma | 1.00 | reader/paper_v2.txt s.7; verifier/ma2025_v2.txt s.7 | Sec. IV-C, p. 7 |
| ma2025_orbital_errors | C6 | sıkıştırma | 1.00 | reader/paper_v2.txt s.12; verifier/ma2025_v2.txt s.12 | Appendix B, p. 12 (also Sec. V, p. 8) |
| ma2025_orbital_errors | C7 | sıkıştırma | 1.00 | reader/paper_v2.txt s.11; verifier/ma2025_v2.txt s.11 | Sec. VII-B, p. 11 (Fig. 7) |
| ma2025_orbital_errors | C8 | kesintili | 1.00 | reader/paper_v2.txt s.10 | Sec. VII, p. 10 |
| orbital_plane_conditioning | C1 | sıkıştırma | 1.00 | reader/paper_v1.txt s.1; reader/paper_v2.txt s.1 | p.1, Abstract (motivation in p.1, Sec. I) |
| orbital_plane_conditioning | C2 | sıkıştırma | 1.00 | reader/paper_v1.txt s.1; reader/paper_v2.txt s.2 | p.2, Sec. I-A, eqs. (1)-(2); Table I caption |
| orbital_plane_conditioning | C3 | sıkıştırma | 1.00 | reader/paper_v2.txt s.2 | p.2, Sec. II, Lemma 1 (eq. 3) and the paragraph after its proof |
| orbital_plane_conditioning | C4 | sıkıştırma | 1.00 | reader/paper_v2.txt s.2 | p.2, Sec. I-A, Table I |
| orbital_plane_conditioning | C5 | sıkıştırma | 1.00 | reader/paper_v1.txt s.1; reader/paper_v2.txt s.1 | p.1, Abstract; formal results p.3, Sec. III-A, Theorem 1 and Corollar… |
| orbital_plane_conditioning | C6 | birebir | 1.00 | reader/paper_v2.txt s.3 | p.3, Sec. II (eq. 6) and Sec. III-B, Proposition 1, eqs. (17)-(18) |
| orbital_plane_conditioning | C7 | sıkıştırma | 1.00 | reader/paper_v2.txt s.5 | p.5, Sec. V (Single-shell constellations); supporting numbers p.4-5, … |
| orbital_plane_conditioning | C8 | sıkıştırma | 1.00 | reader/paper_v2.txt s.5 | p.5, Sec. V (Limitations); R² from p.4, Sec. IV |
| diff_leo_async_clocks | C1 | sıkıştırma | 1.00 | reader/paper.txt s.2 | p.2, Sec. II-A (Scenario) |
| diff_leo_async_clocks | C2 | sıkıştırma | 1.00 | reader/paper.txt s.2 | p.2, Sec. II-A (Scenario) |
| diff_leo_async_clocks | C3 | sıkıştırma | 1.00 | reader/paper.txt s.4 | p.4, Sec. III-A |
| diff_leo_async_clocks | C4 | birebir | 1.00 | reader/paper.txt s.1 | p.1, Sec. I (Introduction) |
| diff_leo_async_clocks | C5 | sıkıştırma | 1.00 | reader/paper.txt s.7 | p.7, Sec. IV-A |
| diff_leo_async_clocks | C6 | sıkıştırma | 1.00 | reader/paper.txt s.4 | p.4, Sec. III-B |
| diff_leo_async_clocks | C7 | sıkıştırma | 1.00 | reader/paper.txt s.8 | p.8, Sec. IV-C1 (Effect of BS Assistance on the Theoretical Bounds) |
| diff_leo_async_clocks | C8 | sıkıştırma | 1.00 | reader/paper.txt s.1 | p.1, Abstract (details in Sec. VI-C and VI-D, pp.10–12) |
| khairallah_kassas_tracking | C1 | birebir | 1.00 | reader/paper.txt s.2; verifier/paper.txt s.2; verifier/paper_clean.tx… | preprint p. 2, Sec. I |
| khairallah_kassas_tracking | C2 | birebir | 1.00 | reader/paper.txt s.8; verifier/paper.txt s.8; verifier/paper_clean.tx… | preprint p. 8, Sec. III-E |
| khairallah_kassas_tracking | C3 | birebir | 1.00 | reader/paper.txt s.10; verifier/paper.txt s.10; verifier/paper_clean.… | preprint p. 10, Sec. IV-A (Figs. 9-11) |
| khairallah_kassas_tracking | C4 | birebir | 1.00 | reader/paper.txt s.10; verifier/paper.txt s.10; verifier/paper_clean.… | preprint p. 10, Sec. IV-A; see also p. 15, Sec. V-D |
| khairallah_kassas_tracking | C5 | birebir | 1.00 | reader/paper.txt s.10; verifier/paper.txt s.10; verifier/paper_clean.… | preprint p. 10, Sec. IV-B, Eq. (19) |
| khairallah_kassas_tracking | C6 | birebir | 1.00 | reader/paper.txt s.11; verifier/paper.txt s.11; verifier/paper_clean.… | preprint p. 11, Sec. IV-B (Figs. 12-13) |
| khairallah_kassas_tracking | C7 | yakın | 0.99 | reader/paper.txt s.11 | preprint p. 11, Sec. IV-B (citing ref. [67]) |
| khairallah_kassas_tracking | C8 | sıkıştırma | 1.00 | reader/paper.txt s.6; verifier/paper.txt s.6; verifier/paper_clean.tx… | preprint p. 6, Sec. III-C3, Eq. (10) |
| kassas_eph_error_modeling | C1 | birebir | 1.00 | reader/paper.txt s.2 | p.2, Sec. I (Introduction) |
| kassas_eph_error_modeling | C2 | birebir | 1.00 | reader/paper.txt s.2 | p.2, Sec. I (Introduction) |
| kassas_eph_error_modeling | C3 | birebir | 1.00 | reader/paper.txt s.5 | p.5, Sec. II.3 (with Fig. 2); framework step 4 on p.6, Sec. II.5 |
| kassas_eph_error_modeling | C4 | birebir | 1.00 | reader/paper.txt s.6 | p.6, Sec. III; Table 1, p.7 |
| kassas_eph_error_modeling | C5 | birebir | 1.00 | reader/paper.txt s.6 | p.6, Sec. III |
| kassas_eph_error_modeling | C6 | birebir | 1.00 | reader/paper.txt s.6 | p.6, Sec. III (Figs. 3–4); Table 1, p.7 |
| kassas_eph_error_modeling | C7 | birebir | 1.00 | reader/paper.txt s.6 | p.6, Sec. III; Table 1, p.7 |
| kassas_eph_error_modeling | C8 | birebir | 1.00 | reader/paper.txt s.8 | p.8, Sec. IV; Fig. 6, p.9 |
| hayek_saroufim_kassas | C1 | birebir | 1.00 | reader/paper.txt s.2 | p. 2, Sec. I |
| hayek_saroufim_kassas | C2 | sıkıştırma | 1.00 | reader/paper.txt s.4 | p. 4, Sec. II.2, after Eqs. (5)-(6) |
| hayek_saroufim_kassas | C3 | birebir | 1.00 | reader/paper.txt s.5 | pp. 5-6, Sec. II.3, Eqs. (11)-(19) |
| hayek_saroufim_kassas | C4 | birebir | 1.00 | reader/paper.txt s.7 | pp. 6-7, Sec. II.3, Figs. 3-4 |
| hayek_saroufim_kassas | C5 | birebir | 1.00 | reader/paper.txt s.7 | p. 7, Sec. II.3, Fig. 5 |
| hayek_saroufim_kassas | C6 | sıkıştırma | 1.00 | reader/paper.txt s.8 | p. 8, Sec. III.2 |
| hayek_saroufim_kassas | C7 | sıkıştırma | 1.00 | reader/paper.txt s.8 | p. 8, Sec. III.2 (divergence remark in Sec. III.3) |
| hayek_saroufim_kassas | C8 | birebir | 1.00 | reader/paper.txt s.8 | p. 8, Sec. III.2 |
| zhu2024_ta_leo | C1 | birebir | 1.00 | reader/paper.txt s.6; verifier/paper.txt s.6 | p. 6, Sec. III-A |
| zhu2024_ta_leo | C2 | birebir | 1.00 | reader/paper.txt s.6; verifier/paper.txt s.6 | p. 6, Sec. III-A; cf. p. 3, Sec. II-A and Table II, p. 13 |
| zhu2024_ta_leo | C3 | birebir | 1.00 | reader/paper.txt s.4; verifier/paper.txt s.4 | p. 4, Sec. II-A |
| zhu2024_ta_leo | C4 | yakın | 0.94 | reader/paper.txt s.8 | p. 8, Sec. III-C, after eq. 35 (sub/superscripts transcribed from the… |
| zhu2024_ta_leo | C5 | birebir | 1.00 | reader/paper.txt s.13; verifier/paper.txt s.13 | p. 13, Sec. V-B (Fig. 8a) |
| zhu2024_ta_leo | C6 | sıkıştırma | 1.00 | reader/paper.txt s.13; verifier/paper.txt s.13; reader/paper.txt s.14… | pp. 13-14, Sec. V-B (Fig. 8b, 8c) |
| zhu2024_ta_leo | C7 | sıkıştırma | 1.00 | reader/paper.txt s.13; verifier/paper.txt s.13 | p. 13, Sec. V-A and Table II (superscript transcribed) |
| zhu2024_ta_leo | C8 | sıkıştırma | 1.00 | reader/paper.txt s.1; verifier/paper.txt s.1 | p. 1, Abstract; derivation in Sec. IV-A, eqs. 41-51, pp. 8-10 |
| loc_based_ta_2105 | C1 | birebir | 1.00 | reader/paper.txt s.2; verifier/paper.txt s.2 | p. 2, Sec. I (scenario definitions on p. 4, Sec. II-B) |
| loc_based_ta_2105 | C2 | birebir | 1.00 | reader/paper.txt s.5; verifier/paper.txt s.5; reader/paper.txt s.8; v… | p. 5, Sec. III-A; p. 8, Sec. IV-B (circular orbit and plane constrain… |
| loc_based_ta_2105 | C3 | sıkıştırma | 1.00 | reader/paper.txt s.3; verifier/paper.txt s.3 | p. 3, Sec. II-B (differencing: Eqs. (2a)-(2b)) |
| loc_based_ta_2105 | C4 | sıkıştırma | 1.00 | reader/paper.txt s.12; verifier/paper.txt s.12 | p. 12, Sec. VI-A (CRLB: p. 7, Sec. III-D, Eq. (34); Figs. 10-11 on p.… |
| loc_based_ta_2105 | C5 | kesintili | 1.00 | reader/paper.txt s.11 | p. 11, Sec. VI-A (Figs. 8-9, p. 12) |
| loc_based_ta_2105 | C6 | birebir | 1.00 | reader/paper.txt s.11; verifier/paper.txt s.11 | p. 11, Sec. VI-A (CP 0.67 ms: p. 10, Sec. VI) |
| loc_based_ta_2105 | C7 | birebir | 1.00 | reader/paper.txt s.10; verifier/paper.txt s.10 | p. 10, Sec. V (results: p. 13, Sec. VI-B, Figs. 14-15) |
| loc_based_ta_2105 | C8 | sıkıştırma | 1.00 | reader/paper.txt s.10; verifier/paper.txt s.10 | p. 10, Sec. VI (integer-valued timing offset: p. 3, Sec. II-B) |
| residual_timing_2604 | C1 | birebir | 1.00 | reader/paper.txt s.5; reader/paper_html.txt | Sec. III-C (Timing error model), p. 5 |
| residual_timing_2604 | C2 | sıkıştırma | 1.00 | reader/paper.txt s.11 | Appendix B-A (Uncertainty model), Eq. (11), p. 11 |
| residual_timing_2604 | C3 | yakın | 0.96 | reader/paper_html.txt | Appendix B-A, Table 5 (two rows), p. 11 |
| residual_timing_2604 | C4 | sıkıştırma | 1.00 | reader/paper.txt s.5 | Sec. III-C (NR feasibility relative to CP/SCS), p. 5 |
| residual_timing_2604 | C5 | birebir | 1.00 | reader/paper.txt s.5; reader/paper_html.txt | Sec. III-C (Timing error model), p. 5 |
| residual_timing_2604 | C6 | yakın | 0.98 | reader/paper.txt s.11 | Appendix B-B, Table 6 (four rows), p. 11 |
| residual_timing_2604 | C7 | birebir | 1.00 | reader/paper.txt s.8; reader/paper_html.txt | Sec. V-E (Residual TA/CFO and NR Feasibility), p. 8 |
| residual_timing_2604 | C8 | birebir | 1.00 | reader/paper.txt s.12; reader/paper_html.txt | Appendix C-B, p. 12 (see also Sec. V-A, p. 6) |
| vsat_rach_2609 | C1 | sıkıştırma | 1.00 | reader/paper.txt s.16 | Sec. 4.1, p. 16 |
| vsat_rach_2609 | C2 | sıkıştırma | 1.00 | reader/paper.txt s.12 | Sec. 3.2-B, p. 12 |
| vsat_rach_2609 | C3 | sıkıştırma | 1.00 | reader/paper.txt s.12 | Sec. 3.2-B, p. 12 |
| vsat_rach_2609 | C4 | sıkıştırma | 1.00 | reader/paper.txt s.22 | Sec. 5.1, p. 22 (Table 4) |
| vsat_rach_2609 | C5 | sıkıştırma | 1.00 | reader/paper.txt s.26 | Sec. 5.3, p. 26 |
| vsat_rach_2609 | C6 | sıkıştırma | 1.00 | reader/paper.txt s.26 | Sec. 5.3, p. 26 |
| vsat_rach_2609 | C7 | sıkıştırma | 1.00 | reader/paper.txt s.27 | Sec. 5.3, p. 27 |
| vsat_rach_2609 | C8 | birebir | 1.00 | reader/paper.txt s.31 | Appendix B, p. 31 |
| jrc147995_single_sat | C1 | sıkıştırma | 1.00 | reader/arxiv.txt s.1; reader/record.txt | Abstract, p. 1 (arXiv v1) |
| jrc147995_single_sat | C2 | sıkıştırma | 1.00 | reader/arxiv.txt s.12 | Sec. 3.2 B, p. 12; state definitions Sec. 4.1, p. 16 |
| jrc147995_single_sat | C3 | sıkıştırma | 1.00 | reader/arxiv.txt s.12 | Sec. 3.2 B, p. 12 |
| jrc147995_single_sat | C4 | sıkıştırma | 1.00 | reader/arxiv.txt s.16 | Sec. 4.1, p. 16 |
| jrc147995_single_sat | C5 | sıkıştırma | 1.00 | reader/arxiv.txt s.22 | Sec. 5.1, p. 22; Table 4, pp. 22-23 |
| jrc147995_single_sat | C6 | sıkıştırma | 1.00 | reader/arxiv.txt s.26 | Sec. 5.3, p. 26; Fig. 14 legend, p. 26 |
| jrc147995_single_sat | C7 | birebir | 1.00 | reader/arxiv.txt s.27 | Sec. 5.3, pp. 26-27 |
| jrc147995_single_sat | C8 | birebir | 1.00 | reader/arxiv.txt s.31 | Appendix B, p. 31 (also Sec. 3.1, pp. 8-11) |
| ojcoms2026_pss_gnssfree | C1 | sıkıştırma | 1.00 | reader/gage_OJCOMS2026.txt s.2 | p. 462 (PDF p. 2), Sec. I |
| ojcoms2026_pss_gnssfree | C2 | birebir | 1.00 | reader/gage_OJCOMS2026.txt s.2 | p. 462 (PDF p. 2), Sec. I; thresholds p. 469, Sec. V-C; ref. [17] p. … |
| ojcoms2026_pss_gnssfree | C3 | birebir | 1.00 | reader/gage_OJCOMS2026.txt s.7 | p. 467 (PDF p. 7), Sec. V-A, eq. (4), Table 3; Table 5 p. 469 |
| ojcoms2026_pss_gnssfree | C4 | yakın | 0.95 | reader/gage_OJCOMS2026.txt s.16 | p. 476 (PDF p. 16), App. B, eq. (18); eqs. (6)-(7) p. 468 |
| ojcoms2026_pss_gnssfree | C5 | sıkıştırma | 1.00 | reader/gage_OJCOMS2026.txt s.8 | p. 468 (PDF p. 8), Sec. V-B.2, eqs. (8)-(10); Table 9 p. 472 |
| ojcoms2026_pss_gnssfree | C6 | sıkıştırma | 1.00 | reader/gage_OJCOMS2026.txt s.12 | p. 472 (PDF p. 12), Sec. VI-A.3; Tables 7 and 9 |
| ojcoms2026_pss_gnssfree | C7 | birebir | 1.00 | reader/gage_OJCOMS2026.txt s.15 | p. 475 (PDF p. 15), Sec. VIII; Table 10 p. 473; Table 8 p. 472; Fig. … |
| ojcoms2026_pss_gnssfree | C8 | kesintili | 1.00 | reader/gage_OJCOMS2026.txt s.12 | p. 472 (PDF p. 12), Sec. VI-A.3 |
| 3gpp_rel20_gnss_resilient | C1 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/tr/tr38742.txt | TR 38.742 V20.0.0, clause 8 (Conclusion and recommendations) |
| 3gpp_rel20_gnss_resilient | C2 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/tr/tr38742.txt | TR 38.742 V20.0.0, clause 7.1.9.3 |
| 3gpp_rel20_gnss_resilient | C3 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/tr/tr38742.txt | TR 38.742 V20.0.0, clause 7.1.9.3 |
| 3gpp_rel20_gnss_resilient | C4 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/tr/tr38742.txt | TR 38.742 V20.0.0, clause 7.1.11.3 |
| 3gpp_rel20_gnss_resilient | C5 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/contrib/R1-2602939/R1-2602939.txt;… | TR 38.742 V20.0.0, clause 6.1.5 (Tables 6.1.5-7 to 6.1.5-9) |
| 3gpp_rel20_gnss_resilient | C6 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/tr/tr38742.txt | TR 38.742 V20.0.0, clause 7.4 (RRM, RF and demodulation impacts) |
| 3gpp_rel20_gnss_resilient | C7 | birebir | 1.00 | reader/k00/38742-k00.txt; verifier/tr/tr38742.txt | TR 38.742 V20.0.0, clause 7.2.2.5; WI agreement in RP-262891 §2.1.1.2 |
| 3gpp_rel20_gnss_resilient | C8 | birebir | 1.00 | reader/wid_rp261568/RP-261568.txt; reader/wid_rp261631/RP-261631.txt;… | RP-261568 (New WID, TSG RAN#112, June 2026), clause 4.1 |
| 3gpp_ntn_requirements | C1 | birebir | 1.00 | reader/38133-j60_sel.txt s.567; verifier/38133_p560-577.txt s.567; ve… | TS 38.133 V19.6.0 7.1C.2, PDF p.567 (printed p.514); Table 7.1C.2-1 P… |
| 3gpp_ntn_requirements | C2 | sıkıştırma | 1.00 | reader/38211-j50_sel.txt s.12; verifier/38211-j50.txt s.12 | TS 38.211 V19.5.0 4.3.1, p.12 (symbol in plain text); reference point… |
| 3gpp_ntn_requirements | C3 | sıkıştırma | 1.00 | reader/38133-hn0_sel.txt s.4853; reader/38133-j60_sel.txt s.5541; ver… | TS 38.133 V19.6.0 A.14.3.1.1.2 step 2e, PDF p.5541 (printed p.5534); … |
| 3gpp_ntn_requirements | C4 | birebir | 1.00 | reader/38101-5-hg0.txt s.25; verifier/38101-5-hg0.txt s.25 | TS 38.101-5 V19.6.0 6.4.1, p.62 (clause starts p.61); VSAT 9.4.1 p.11… |
| 3gpp_ntn_requirements | C5 | birebir | 1.00 | reader/38300-j40_sel.txt s.237; verifier/38300-j40.txt s.237 | TS 38.300 V19.4.0 16.14.2.2, p.237 ('In this release, the UE supporti… |
| 3gpp_ntn_requirements | C6 | sıkıştırma | 1.00 | reader/38300-j40_sel.txt s.238; verifier/38300-j40.txt s.238 | TS 38.300 V19.4.0 16.14.2.2, p.238 |
| 3gpp_ntn_requirements | C7 | birebir | 1.00 | reader/38300-j40_sel.txt s.243; verifier/38300-j40.txt s.243 | TS 38.300 V19.4.0 16.14.10, p.243; TS 38.133 V19.6.0 9.9C.4 (PDF p.14… |
| 3gpp_ntn_requirements | C8 | birebir | 1.00 | reader/38133-j60_sel.txt s.1687; verifier/38133_p1686-1688.txt s.1687 | TS 38.133 V19.6.0 10.1.25C.2, Tables 10.1.25C.2-1/-2, PDF p.1687 (pri… |
| ssb_crb_ntn | C1 | birebir | 1.00 | reader/paper_html.txt; verifier/paper_html.txt | PDF p. 2, Sec. I (contributions) |
| ssb_crb_ntn | C2 | yakın | 0.99 | reader/paper_html.txt | PDF p. 4, Sec. II-C |
| ssb_crb_ntn | C3 | birebir | 1.00 | reader/paper_html.txt; verifier/paper_html.txt | PDF p. 6, Sec. IV-B |
| ssb_crb_ntn | C4 | sıkıştırma | 1.00 | reader/paper.txt s.4; verifier/paper.txt s.4; verifier/paper_flat.txt… | PDF p. 4, Sec. III-A (measurement models eqs. (1)-(2): PDF p. 3, Sec.… |
| ssb_crb_ntn | C5 | birebir | 1.00 | reader/paper_html.txt; verifier/paper_html.txt | PDF p. 4, Sec. III-B |
| ssb_crb_ntn | C6 | birebir | 1.00 | reader/paper.txt s.5; reader/paper_html.txt; verifier/paper.txt s.5; … | PDF p. 5, Sec. III-C |
| ssb_crb_ntn | C7 | birebir | 1.00 | reader/paper_html.txt; verifier/paper_html.txt | PDF p. 6, Sec. IV-C |
| ssb_crb_ntn | C8 | sıkıştırma | 1.00 | reader/paper.txt s.6; verifier/paper.txt s.6; verifier/paper_flat.txt… | PDF p. 6, Sec. IV-B |
| you2024_ical | C1 | birebir | 1.00 | reader/paper_html.txt | Sec. I (Introduction), arXiv v1 p. 1 |
| you2024_ical | C2 | birebir | 1.00 | reader/paper_html.txt | Sec. I, arXiv v1 p. 2 |
| you2024_ical | C3 | birebir | 1.00 | reader/paper_html.txt | Fig. 1 caption, Sec. II, arXiv v1 p. 3 |
| you2024_ical | C4 | birebir | 1.00 | reader/paper.txt s.3; reader/paper_html.txt | Sec. II (ICAL transmission protocol), arXiv v1 p. 3 |
| you2024_ical | C5 | birebir | 1.00 | reader/paper_html.txt | Footnote 4, Sec. II-A, arXiv v1 p. 4 |
| you2024_ical | C6 | birebir | 1.00 | reader/paper_html.txt | Footnote 6, Sec. II-A, arXiv v1 p. 4; eq. (43), Appendix A, p. 11 |
| you2024_ical | C7 | birebir | 1.00 | reader/paper_html.txt | Sec. I (contributions), arXiv v1 p. 2; eqs. (12)-(14), Sec. III-B, p.… |
| you2024_ical | C8 | birebir | 1.00 | reader/paper_html.txt | Sec. VI (Conclusion), arXiv v1 p. 11 |
| mit_jcls | C1 | sıkıştırma | 1.00 | reader/nsf_10608702.txt s.2; reader/rings/rings_milcom.txt s.2; reade… | p. 2 (proc. p. 319), Sec. I |
| mit_jcls | C2 | birebir | 1.00 | reader/nsf_10608702.txt s.1; reader/rings/rings_milcom.txt s.1; reade… | p. 1 (proc. p. 318), Sec. I |
| mit_jcls | C3 | sıkıştırma | 1.00 | reader/nsf_10608702.txt s.2; reader/rings/rings_milcom.txt s.2; reade… | p. 2 (proc. p. 319), Sec. II-B, eqs. (1)-(3) |
| mit_jcls | C4 | sıkıştırma | 1.00 | reader/nsf_10608702.txt s.2; reader/rings/rings_milcom.txt s.2; reade… | p. 2 (proc. p. 319), Sec. II-B |
| mit_jcls | C5 | sıkıştırma | 1.00 | reader/nsf_10608702.txt s.4; reader/rings/rings_milcom.txt s.4; reade… | p. 4 (proc. p. 321), Sec. IV-B.1 (LM regularisation in Sec. IV-B.2, e… |
| mit_jcls | C6 | birebir | 1.00 | reader/nsf_10608702.txt s.2; reader/rings/rings_milcom.txt s.2; reade… | p. 2 (proc. p. 319), Sec. I; setup in Sec. IV-C, pp. 4-5; Fig. 2, p. 5 |
| mit_jcls | C7 | kesintili | 1.00 | reader/nsf_10608702.txt s.4 | pp. 4-5 (proc. pp. 321-322), Sec. IV-C, eq. (27) |
| mit_jcls | C8 | birebir | 1.00 | reader/thesis/abstract.txt | Thesis abstract, DSpace@MIT hdl 1721.1/163013 (dc.description.abstrac… |
| 3gpp_tr22837_isac | C1 | birebir | 1.00 | reader/j40/22837-j40.txt; reader_r2/txt/22837-j40.txt; reader_r2/txt/… | TR 22.837 V19.4.0, §1 Scope (p. 10 per the document's table of conten… |
| 3gpp_tr22837_isac | C2 | birebir | 1.00 | reader/j40/22837-j40.txt; reader_r2/txt/22837-j40.txt; reader_r2/txt/… | V19.4.0 §3.1 Terms (p. 13); the definitions were updated by CR 0009 i… |
| 3gpp_tr22837_isac | C3 | birebir | 1.00 | reader/j40/22837-j40.txt; reader_r2/txt/22837-j40.txt | V19.4.0 §3.1 Terms (p. 13) |
| 3gpp_tr22837_isac | C4 | birebir | 1.00 | reader/j40/22837-j40.txt; reader_r2/txt/22837-j40.txt; reader_r2/txt/… | V19.4.0 §5.4.5 (p. 23) |
| 3gpp_tr22837_isac | C5 | birebir | 1.00 | reader/j40/22837-j40.txt; reader_r2/txt/22837-j40.txt; reader_r2/txt/… | V19.4.0 §5.32.5 (p. 86) |
| 3gpp_tr22837_isac | C6 | birebir | 1.00 | reader/j40/22837-j40.txt; reader/ts22137_l00/22137-l00.txt; reader_r2… | V19.4.0 §3.1 Terms (p. 13); see also PR 5.19.6-1 in §5.19.6 (p. 59) |
| 3gpp_tr22837_isac | C7 | birebir | 1.00 | reader/j40/22837-j40.txt; reader_r2/txt/22837-j40.txt; reader_r2/txt/… | V19.4.0 §5.28.1 (p. 76); absence confirmed by full-text search of the… |
| 3gpp_tr22837_isac | C8 | birebir | 1.00 | reader_r2/txt/html_stripped.txt; reader_r2/txt/kpi72.txt | V19.4.0 §7.2, consolidated KPI table (Table 7.2-1), NOTE 5 (section s… |
