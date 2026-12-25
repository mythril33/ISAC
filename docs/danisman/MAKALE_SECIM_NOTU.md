# Makale konusu ve yeri: danışman için seçim notu

25 Aralık 2026. Ayrıntı: [`docs/c3/TAKVIM_VE_YAYIN.md`](../c3/TAKVIM_VE_YAYIN.md), Bölüm B; karar kaydı DEC-51 ve DEC-56.

**Sorulan karar.** Tezin tesliminden önce, yalnızca benzetime dayanan bir makale denensin mi? Denenecekse aşağıdaki tek
aday geliştirilsin mi ve nereye gönderilsin?

## Aday

Uydu vericisinin her anten elemanında doyan bir yükselteç var. İki tasarım karşılaştırılıyor: yükseltecin bozulmasını
hesaba katan ve katmayan. İkisi de kullanıcılara aynı sinyal kalitesini veriyor; ölçülen, algılama yönüne giden güç.

*Savunulabilecek cümle:* 8 × 8 elemanlı bir LEO dizisinde, 11 GHz'te, yükselteçler verilmişken ve DC gücüne sınır yokken,
bozulmayı hesaba katan tasarım algılama yönünü, denenen en güçlü rakibinden ortanca 1,1–1,5 dB daha çok aydınlatır.

| Önceden sabitlenen koşul | Sonuç |
|---|---|
| Kazanç daha güçlü rakiplere karşı ve beş kullanıcı yerleşiminde en az 0,5 dB kalıyor mu? | **Evet:** ortanca 1,50 / 1,32 / 1,14 dB |
| Sabit zarflı tasarım gerçekten dizi kazancı kaybediyor mu? (ikinci aday için) | **Hayır:** işaret yerleşimle değişiyor; ikinci aday elendi |
| Kazanç eşit DC güçte kalıyor mu? | **Hayır:** ortanca 0,05 / 0,00 / 0,00 dB |

## Lehte ve aleyhte

- **Lehte:** sonuç hazır; rakip güçlendirildi; QPSK simgelerle de aynı büyüklükte (1,64 / 1,29 / 1,04 dB).
- **Aleyhte:** kazanç, %23–46 daha çok DC gücü çekilerek geliyor. Hakem ilk bunu sorar; makale bunu kendisi söylemeli.
- **Aleyhte:** ilke yeni değil. Yenilik en çok "uydu durumunda sayısal örnek çalışma" düzeyinde. En yakın iki kaynağın
  tam metni henüz okunmadı: Lund Üniversitesi yüksek lisans tezi (Gunasekaran ve Sakalani, 2026) ve Tsinos vd. (2020).
- **Bedeli:** 87–110 saat; haftada 10 saatle 9–11 hafta. Çekirdek tez bu kadar gecikir.

## Yer seçenekleri

Tarihler ve kurallar arama sonuçlarının özetlerinden alındı; resmî sayfalar açılmadı. Göndermeden önce doğrulanmalı.

| Yer | Son tarih | Biçim | Not |
|---|---|---|---|
| IEEE Wireless Communications Letters | Yok | En çok 5 sayfa | Takvime en az baskı; dar bir iddiaya uygun uzunluk |
| IEEE PIMRC 2027, Lizbon | 12 Mart 2027 | 6 sayfa | 9–11 haftalık iş ancak yetişir |
| SPAWC 2027 ya da GLOBECOM 2027 | Duyurulmadı / doğrulanmadı | Konferans | Yedek |
| SIU 2027 | 1 Şubat 2027 | 4 sayfa (2026 kuralı) | Yetişmesi zor |

## Öneri

1. Önce aday en yakın iki kaynağı tam metin okusun (yaklaşık bir hafta). Bu cümle orada varsa makale denenmesin, sonuç
   tezin bir bölümü olarak kalsın.
2. Yoksa hedef IEEE Wireless Communications Letters olsun: son tarihi yok, ölçüm takvimini sıkıştırmaz.
3. Hiçbir yere, aday alıntılanan çalışmaları okumadan ve yayının yazar kuralları (araç beyanı dahil) uygulanmadan
   gönderilmesin.

## Görüşmede yanıtlanacak

- [ ] Makale denensin mi, yoksa bu sonuç yalnızca tezde mi kalsın?
- [ ] Yer: ______________________
- [ ] Teslim tarihi 9–11 haftalık ek süreyi kaldırıyor mu?
