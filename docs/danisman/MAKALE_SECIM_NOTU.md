# Makale konusu ve yeri: danışman için seçim notu

25 Aralık 2026; yumuşak eğriler ve kaynakların okuma düzeyi 1 Ocak 2027'de güncellendi. Ayrıntı: [`docs/c3/TAKVIM_VE_YAYIN.md`](../c3/TAKVIM_VE_YAYIN.md), Bölüm B; karar kaydı DEC-51 ve DEC-56.

**Sorulan karar.** Tezin tesliminden önce, yalnızca benzetime dayanan bir makale denensin mi? Denenecekse aşağıdaki tek
konu geliştirilsin mi ve nereye gönderilsin?

## Kalan tek konu

Uydu vericisinin her anten elemanında doyan bir yükselteç var. İki tasarım karşılaştırılıyor: yükseltecin bozulmasını
hesaba katan ve katmayan. İkisi de kullanıcılarda aynı sinyal kalitesi hedefini tutuyor; ölçülen, algılama yönüne giden güç.

*Savunulabilecek cümle:* 8 × 8 elemanlı bir LEO dizisinde, 11 GHz'te, dört kullanıcıyla, Gauss simgelerle ve %17,5 EVM
(hata vektörü) sınırıyla, yükselteçler verilmişken ve DC gücüne sınır yokken, bozulmayı hesaba katan tasarım algılama
yönünü denenen en güçlü rakibinden daha çok aydınlatır: 2,4 / 4,4 / 5,9 dB sinyal kalitesi (SINDR) hedeflerinde, beş
kullanıcı yerleşiminin ortancası olarak 1,50 / 1,32 / 1,14 dB.

| Koşul | Sonuç |
|---|---|
| Kazanç daha güçlü rakiplere karşı ve beş kullanıcı yerleşiminde en az 0,5 dB kalıyor mu? | **Evet:** ortanca 1,50 / 1,32 / 1,14 dB |
| Sabit zarflı tasarım gerçekten dizi kazancı kaybediyor mu? (ikinci konu için) | **Hayır:** işaret yerleşimle değişiyor; ikinci konu elendi |
| Kazanç eşit DC güçte kalıyor mu? | **Hayır:** ortanca 0,05 / 0,00 / 0,00 dB (tutmadığı kapıdan önce biliniyordu) |

## Lehte ve aleyhte

- **Lehte:** sonuç hazır; rakip güçlendirildi; QPSK simgelerle, tasarımlar yenilenmeden, ortanca aynı
  büyüklükte (1,64 / 1,29 / 1,04 dB; tek tek 0,56–1,78 dB). Bu yalnızca bir göstergedir.
- **Lehte:** Daha yumuşak iki yükselteç eğrisinde de, yine DC gücüne sınır yokken, ortanca kazanç her hedefte 0,5 dB'nin
  üstünde: 2,27 / 2,04 / 1,79 dB (Rapp s = 1) ve 2,09 / 1,87 / 1,62 dB (ölçülmüş bir GaN yükselteçten uydurulan eğri;
  girişin çoğu ölçülen aralığın üstünde kaldığı için ölçülmüş bir yükselteci sınamaz; DEC-59).
- **Aleyhte:** kazanç, %23–46 daha çok DC gücü çekilerek geliyor. Hakem ilk bunu sorar; makale bunu kendisi söylemeli.
  D2'nin 0,60 sınırı altında gerçekten çektiği DC yükünde ana eğriyle kazanç kalmıyor: ortanca 0,02 / 0,00 / 0,00 dB, tek
  tek 0,00–0,11 dB. Yumuşak eğrilerde 0,22 / 0,12 / 0,04 dB (Rapp s = 1; tek tek −0,01–0,94 dB) ve 0,71 / 0,38 / 0,06 dB
  (GaN; 0,00–0,84 dB) kalıyor; GaN eğrisi ölçülen aralığın üstünde varsayımdır, bu yüzden olumlu bir bulgu sayılmaz.
  Ayrıca 0,24 dB'nin üstündeki değerler yalnızca D2'nin SINDR hedefini 1 dB'den çok aştığı 12 noktada (30 noktanın)
  çıkıyor: orada hedef eşit, sinyal kalitesi eşit değil.
- **Aleyhte:** ilke yeni değil. Yenilik en çok "uydu durumunda sayısal örnek çalışma" düzeyinde. Belirleyici iki
  kaynağı öğrenci henüz okumadı: Lund Üniversitesi öğrenci tezi (Gunasekaran ve Sakalani, 2026) ve Tsinos vd. (2020).
  Hazırlık taramasında Tsinos vd.'nin yazar sürümünün bütün metni okundu, şekildeki eğriler görülmedi (kısmen; kayıt:
  `docs/c3/literature/records/tsinos2020.md`); Lund tezinin metni de okundu, şekilleri ve bir tablosu görülmedi
  (kayıt: `docs/c3/literature/records/lund2026.md`): makalenin ana cümlesi orada yok, altındaki genel düşünce var. İkisini
  de öğrenci gönderimden önce okumalı. Alıntılanacak öbür çalışmaları da öğrenci henüz okumadı.
- **Bedeli:** 87–110 saat; haftada 10 saatle 9–11 hafta. Çekirdek tez bu kadar gecikir.

## Yer seçenekleri

Tarihler ve kurallar arama sonuçlarının özetlerinden alındı; resmî sayfalar açılmadı. Göndermeden önce doğrulanmalı.

| Yer | Son tarih | Biçim | Not |
|---|---|---|---|
| IEEE Wireless Communications Letters | Yok | En çok 5 sayfa | Takvime en az baskı; dar bir iddiaya uygun uzunluk |
| IEEE PIMRC 2027, Lizbon | 12 Mart 2027 | 6 sayfa | 25 Aralık'tan 11 hafta sonra; önce okuma ve karar geldiği için yetişmesi zor |
| SPAWC 2027 ya da GLOBECOM 2027 | Duyurulmadı / doğrulanmadı | Konferans | Yedek |
| SIU 2027 | 1 Şubat 2027 | 4 sayfa (2026 kuralı) | Yetişmesi zor |

## Öneri

1. Önce öğrenci bu iki kaynağı tam metninden okusun. Bu cümle orada varsa makale denenmesin, sonuç
   tezin bir bölümü olarak kalsın.
2. Yoksa hedef IEEE Wireless Communications Letters olsun: son tarihi yok, ölçüm takvimini sıkıştırmaz.
3. Hiçbir yere, öğrenci alıntılanan çalışmaları okumadan ve yayının yazar kuralları (araç beyanı dahil) uygulanmadan
   gönderilmesin.

## Görüşmede yanıtlanacak

- [ ] Makale denensin mi, yoksa bu sonuç yalnızca tezde mi kalsın?
- [ ] Yer: ______________________
- [ ] Teslim tarihi 9–11 haftalık ek süreyi kaldırıyor mu?
