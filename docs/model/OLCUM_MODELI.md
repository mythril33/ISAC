# Ölçüm modeli ve kurallar (N0/N1 çekirdeği)

Bu sayfa `src/leoloc` kodunun kullandığı işaret kurallarını, birimleri ve sıraları bir kez tanımlar. Kod ile bu sayfa çelişirse kod ve testleri geçerlidir; sayfa düzeltilir. Kapsam, yönden bağımsız çekirdektir (DEC-04): statik terminal, aşağı bağlantı sözde-mesafe ve mesafe değişim hızı ölçümleri.

## Büyüklükler ve birimler

| Büyüklük | Simge | Birim | Not |
|---|---|---|---|
| Terminal konumu | p_u | m, ECEF | Statik; ECEF'te hızı sıfır |
| Uydu konumu ve hızı | p_s, v_s | m, m/s, ECEF (Dünya'ya bağlı eksen takımı) | Hız, dönen eksen takımındaki hızdır (−ω × r taşıma terimi dahil) |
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
- **Eski model (`LEGACY`):** sabit b ve ondan bağımsız d. d ≠ 0 iken fiziksel olarak tutarsızdır; denetim sayılarını yeniden üretmek ve `results/m2_baseline.md` D tablosundaki sabit-sapma kestiricisini kurmak için durur. Bu modelle kestirim yapıp tutarlı veriye uygulamanın sonucu, o senaryo ve kaynaklı olmayan gürültü değerleri için, D tablosunda gösterilir.

`t0`, sapma durumunun ait olduğu andır. `predict`, `jacobian`, `true_state` ve `measurement_block` işlevlerinde zorunlu argümandır; varsayılanı yoktur. `Clock` nesnesinin kendi `t0_s` alanının varsayılanı 0'dır; `true_state` sapmayı verilen `t0` anına taşır. Gerçek b0, saatin `t0` anındaki sapmasıdır. Konum kestirimi `t0` seçimine bağlı değildir (testle gösterilir).

## Durum ve ölçüm sırası

- Durum vektörü: yalnızca Doppler ile x = [p_u (3), d]; sözde-mesafe de kullanılırsa x = [p_u (3), d, b0].
- Ölçüm vektörü: önce bütün mesafe değişim hızları, sonra bütün sözde-mesafeler. İkisi de aynı (an, uydu) çifti sırasındadır: an büyüyerek, her anda uydu indisi büyüyerek.
- Gürültü çekiliş sırası da budur: önce mesafe değişim hızı gürültüsü, sonra sözde-mesafe gürültüsü.

## Yörünge ve yörünge hatası

- Dairesel Walker-Delta yörüngeleri; iki cisim hareketi. Uydu indisi düzlem-öncelikli sayılır.
- **İnanılan yörünge:** kestiricinin kullandığı (yayınlanan) yörünge. `Observations` içindeki uydu konum ve hızları her zaman inanılan değerlerdir.
- **Gerçek yörünge:** ölçümleri üreten yörünge. Şimdilik tek hata türü vardır: her uydunun yörünge boyunca sabit bir mesafe kadar kayması (enlem argümanına mesafe / a eklenir; artı işaret hareket yönündedir). Ölçümler kaydırılmış yörüngeden, doğrusallaştırma olmadan üretilir.
- N2 ve sonrasındaki yörünge hatası modelleri (radyal, yörüngeye dik, zamanla büyüyen) bu çekirdekte yoktur; literatür kapısından (K2) sonra eklenir.

## Ölçüm gürültüsü

- Gürültü beyaz ve Gauss'tur; mesafe değişim hızında σ_ρ̇ [m/s], sözde-mesafede σ_ρ [m]. Doppler cinsinden verilen değer σ_ρ̇ = (c / f_c) · σ_f ile çevrilir.
- `Observations` içindeki `sigma_rr` ve `sigma_pr` ya tek bir sayıdır (bütün çiftlerde aynı) ya da çift başına bir değerdir; sonlu ve pozitif olmalıdır. `add_noise` gürültüyü bu değerlerle çeker, `fisher.weights` ölçümleri bu değerlerle ağırlıklandırır: kestirici gürültü düzeyini bilir. Bu ancak değerler gürültü çekilmeden önce konursa doğrudur. Sıra: `simulate` (gürültüsüz), çift başına değerleri koyma, `select`, en son `add_noise`. Kod, gürültülü veride değerlerin sonradan değiştirilmesini ya da ikinci bir `add_noise` çağrısını engellemez.
- `Observations.elevation`, her çiftin maskenin uygulandığı geometrideki yükseliş açısıdır [derece]. `simulate` hesaplar; başka alanlar değiştirilirse yeniden hesaplanmaz.
- `Observations.select`, bir çift alt kümesini seçer; gürültü modelinin eşiğinin altında kalan çiftler böyle çıkarılır.
- Gürültünün sinyal parametrelerinden hesabı `src/leoloc/noise.py` içindedir (#14a): gecikme ve Doppler için tek gözlemli Cramér-Rao sınırları, düz spektrum ve düz zarf için RMS genişlikleri, E/N0 = C/N0 · T · (referans sinyalin enerji payı), eğik mesafeyle ters kare yasası ve eşik işareti. Tanımlar ve varsayımlar o dosyanın başında yazılıdır: E/N0 bir orandır (dB değil), N0 tek yanlıdır; E yalnızca bilinen (referans) sinyalin enerjisidir; RMS genişlikleri referans sinyalin kendi enerji dağılımının standart sapmalarıdır; gecikme-Doppler çapraz terimi sıfırdır (zaman ile anlık frekans sinyal enerjisi altında ilişkisizse; simetrik spektrum ve simetrik zarf yetmez, doğrusal chirp karşı örnektir); referans sinyal tek bir bilinmeyen fazla, bütün süre boyunca uyumlu işlenir; Doppler gözlem boyunca sabittir ya da dengelenmiştir; dar bant modeli geçerlidir (bant genişliği × süre × |mesafe değişim hızı| / c, 1'den çok küçük); sınırlar yalnızca eşiğin üstünde geçerlidir; taşıyıcı fazı kullanılmaz. Değerler tek yönlüdür (aşağı bağlantı).
- Bu katmanda senaryo değeri yoktur: her parametre zorunlu argümandır. Kaynaklı parametre değerleri, link bütçesi ve sonuç eğrileri K2 okumasından sonraya kalır (DEC-17, #14b).

## Yükseliş açısı maskesi

Bir (an, uydu) çifti, yükseliş açısı maskeden **kesin büyükse** ölçülür. Maske varsayılan olarak **inanılan** uydu konumuna uygulanır (DEC-16); ölçüm kümesi yörünge hatasına bağlı olmaz. Gerçek uydu konumuna uygulama seçenek olarak durur (`MaskOn.TRUE`). İki durumda da terminalin gerçek konumu ve o konumdaki elipsoit normali kullanılır. Gerçek bir alıcı kendi konumunu da bilmez; bu etki modelde yoktur.

## Kestirici ve sınırlar

- Kestirici: beyazlatılmış artıklar r = W^½ (h(x) − z) üzerinde Gauss-Newton; adım, sütunları ölçeklenmiş Jacobian'ın QR ayrışımıyla çözülür. Yakınsama ölçütü birimsizdir: adımın, kestirimin kendi standart sapmaları cinsinden uzunluğu (varsayılan eşik 1e-6). Adım kayan noktalı sayı çözünürlüğünün altına inerse de yineleme durur.
- Fisher bilgisi: J = Hᵀ W H; konum sınırı, J⁻¹'in konum bloğunun izinin kareköküdür.
- Yörünge hatasını yok sayan kestiricinin birinci derece hata kovaryansı: P = J⁻¹ + A Σ Aᵀ, A = J⁻¹ Hᵀ W D. D, ölçümlerin uydu kaymalarına göre türevidir.
- Yükseklik yardımı (yer merkezli yarıçap için sözde ölçüm) yeni baseline'da yoktur (DEC-15); yalnızca denetim sayılarının yeniden üretiminde kullanılır.

## Modelde olmayanlar

Bu çekirdek şunları içermez:

- ışık-zamanı (yol süresi) düzeltmesi ve Sagnac terimi: uydu konumu ve hızı yayın anında değil, alım anında alınır;
- J2 ve diğer yörünge bozucuları (yörüngeler dairesel iki cisim hareketidir);
- kutup hareketi ve Dünya dönüş hızındaki değişimler (Dünya z ekseni çevresinde sabit hızla döner);
- göreli (relativistik) saat ve frekans terimleri;
- iyonosfer ve troposfer gecikmeleri;
- uydu saati hataları;
- çok yollu yayılım;
- terminal hareketi;
- tek bir ölçümün integrasyon süresi içinde Doppler'in değişmesinin etkisi (ölçüm, o andaki anlık değerdir);
- ölçümler arası ilişkili gürültü;
- kaynaklı gürültü değerleri: baseline tablolarında σ bütün ölçümlerde aynıdır (1 Hz ve 3 m, önceki simülasyonun sabitleri). Kod çift başına σ taşıyabilir ve onu sinyal parametrelerinden hesaplayabilir (yukarıda "Ölçüm gürültüsü"), ama hangi değerlerin kullanılacağı henüz belirlenmedi (DEC-17);
- anten örüntüsü, atmosferik zayıflama ve uydunun güç denetimi (C/N0 yasası yalnızca serbest uzay yayılımıdır ve çağıranın verdiği mesafeyi kullanır);
- gecikme ve Doppler kestiricisinin kendisi: gürültü Cramér-Rao sınırı düzeyinde çekilirse etkin bir kestirici ve eşiğin altında aykırı değer olmadığı varsayılmış olur;
- aynı çiftin gecikme ve Doppler hataları arasındaki ilişki (ağırlıklar köşegendir);
- gözlem süresi içinde mesafe kayması (range walk).
