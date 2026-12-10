# Ölçüm modeli ve kurallar (N0/N1 çekirdeği)

Bu sayfa `src/leoloc` kodunun kullandığı işaret kurallarını, birimleri ve sıraları bir kez tanımlar. Kod ile bu sayfa çelişirse kod ve testleri geçerlidir; sayfa düzeltilir. Kapsam, yönden bağımsız çekirdektir (DEC-04): statik terminal, aşağı bağlantı sözde-mesafe ve mesafe değişim hızı ölçümleri.

## Büyüklükler ve birimler

| Büyüklük | Simge | Birim | Not |
|---|---|---|---|
| Terminal konumu | p_u | m, ECEF | Statik; ECEF'te hızı sıfır |
| Uydu konumu ve hızı | p_s, v_s | m, m/s, ECEF | Hız, dönen eksen takımındaki hızdır (taşıma terimi içinde) |
| Saat sapması | b | m | c ile çarpılmış zaman hatası |
| Saat kayması | d | m/s | c ile çarpılmış kesirli frekans hatası; 0,5 m/s ≈ 1,7e-9 |
| Sözde-mesafe | ρ | m | |
| Mesafe değişim hızı | ρ̇ | m/s | Doppler: f_D = −(f_c / c) · ρ̇ |
| Zaman | t | s | Dünya dönüş açısı t = 0'da sıfırdır |

## Ölçüm denklemleri

Görüş hattı birim vektörü terminalden uyduya doğrudur: e = (p_s − p_u) / ‖p_s − p_u‖.

- Mesafe değişim hızı: ρ̇ = v_s · e + d + gürültü
- Sözde-mesafe: ρ = ‖p_s − p_u‖ + b(t) + gürültü

İşaretler: saat sapması ve kayması ölçüme **artı** girer. Uzaklaşan uydu için ρ̇ > 0, yani Doppler kayması negatiftir.

Gürültü beyaz ve Gauss'tur; ölçümler arasında bağımsızdır. Standart sapmalar: σ_ρ̇ = (c / f_c) · σ_f ve σ_ρ. Önceki simülasyonun değerleri σ_f = 1 Hz ve σ_ρ = 3 m'dir; bunlar kaynaklı değildir (DEC-17).

## Saat modeli

- **Tutarlı model (varsayılan):** b(t) = b0 + d · (t − t0). Sapma, kaymanın integralidir.
- **Eski model (`LEGACY`):** sabit b ve ondan bağımsız d. d ≠ 0 iken fiziksel olarak tutarsızdır; yalnızca denetim sayılarını yeniden üretmek için durur. Bu modelle kestirim yapıp tutarlı veriye uygulamanın bedeli `results/m2_baseline.md` D tablosundadır.

`t0`, sapma durumunun ait olduğu andır. `predict`, `jacobian`, `true_state` ve `measurement_block` işlevlerinde zorunlu argümandır; varsayılanı yoktur. Gerçek b0, saatin `t0` anındaki sapmasıdır. Konum kestirimi `t0` seçimine bağlı değildir (testle gösterilir).

## Durum ve ölçüm sırası

- Durum vektörü: yalnızca Doppler ile x = [p_u (3), d]; sözde-mesafe de kullanılırsa x = [p_u (3), d, b0].
- Ölçüm vektörü: önce bütün mesafe değişim hızları, sonra bütün sözde-mesafeler. İkisi de aynı (an, uydu) çifti sırasındadır: an büyüyerek, her anda uydu indisi büyüyerek.
- Gürültü çekiliş sırası da budur: önce mesafe değişim hızı gürültüsü, sonra sözde-mesafe gürültüsü.

## Yörünge ve yörünge hatası

- Dairesel Walker-Delta yörüngeleri; iki cisim hareketi. Uydu indisi düzlem-öncelikli sayılır.
- **İnanılan yörünge:** kestiricinin kullandığı (yayınlanan) yörünge. `Observations` içindeki uydu konum ve hızları her zaman inanılan değerlerdir.
- **Gerçek yörünge:** ölçümleri üreten yörünge. Şimdilik tek hata türü vardır: her uydunun yörünge boyunca sabit bir mesafe kadar kayması (enlem argümanına mesafe / a eklenir). Ölçümler kaydırılmış yörüngeden, doğrusallaştırma olmadan üretilir.
- N2 ve sonrasındaki yörünge hatası modelleri (radyal, yörüngeye dik, zamanla büyüyen) bu çekirdekte yoktur; literatür kapısından (K2) sonra eklenir.

## Yükseklik maskesi

Bir (an, uydu) çifti, yükseliş açısı maskeden **kesin büyükse** ölçülür. Maske varsayılan olarak **inanılan** geometriye uygulanır (DEC-16): alıcı yükseliş açısını elindeki efemeristen hesaplar ve ölçüm kümesi yörünge hatasına bağlı olmaz. Gerçek geometriye uygulama seçenek olarak durur (`MaskOn.TRUE`). Yerel düşey, elipsoit normalidir.

## Kestirici ve sınırlar

- Kestirici: beyazlatılmış artıklar r = W^½ (h(x) − z) üzerinde Gauss-Newton; adım, sütunları ölçeklenmiş Jacobian'ın QR ayrışımıyla çözülür. Yakınsama ölçütü birimsizdir: adımın, kestirimin kendi standart sapmaları cinsinden uzunluğu.
- Fisher bilgisi: J = Hᵀ W H; konum sınırı, J⁻¹'in konum bloğunun izinin kareköküdür.
- Yörünge hatasını yok sayan kestiricinin birinci derece hata kovaryansı: P = J⁻¹ + A Σ Aᵀ, A = J⁻¹ Hᵀ W D. D, ölçümlerin uydu kaymalarına göre türevidir.
- Yükseklik yardımı (yer merkezli yarıçap için sözde ölçüm) yeni baseline'da yoktur (DEC-15); yalnızca denetim sayılarının yeniden üretiminde kullanılır.

## Modelde olmayanlar

Bu çekirdek şunları içermez: sinyalin yol süresi (uydu konumu alım anında alınır), iyonosfer ve troposfer gecikmeleri, uydu saati hataları, çok yollu yayılım, terminal hareketi, Doppler'in pencere içindeki değişiminin ölçüm gürültüsüne etkisi, ölçümler arası ilişkili gürültü. Ölçüm gürültüsünün sinyal parametrelerinden türetilmesi #14 kapsamındadır.
