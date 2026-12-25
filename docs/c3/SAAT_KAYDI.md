# C3: dört haftalık saat kaydı

**Ne için.** C3, bu depodaki uydu vericisi çalışmasıdır (`README.md`). Takvim tahmini haftada 10 saat çalışma
varsayıyor. Bu değer hiç ölçülmedi. Aday dört hafta boyunca gerçekten çalıştığı saati yazar; plan ölçülen değere göre
yeniden ölçeklenir (karar kaydı DEC-51). Bu dosya yalnızca şablondur.

**Doldurulmuş kayıt bu depoya konmak zorunda değildir.** Depo herkese açıktır ve kayıt kişiseldir. Şablonu kendi
bilgisayarınıza kopyalayıp orada doldurun. Karar kaydına yalnızca sonucun (haftalık ortalama ve yeni süre) yazılması
yeter.

## 1. Şablon

Her çalışmadan sonra bir satır yazın. Saati çeyrek saate yuvarlayın. Yalnızca C3 için çalışılan süreyi yazın.

İşin türü şunlardan biridir:

- **okuma:** makale, standart, kuram;
- **inceleme:** sonuçları, kodu ve belgeleri kontrol etmek;
- **deney:** ölçüm, düzenek, parça seçimi ve siparişi;
- **yazım:** tez, makale, sunum;
- **toplantı:** danışman ve enstitü görüşmeleri.

| Hafta | Tarih | Saat | İşin türü | Ne çıktı |
|---|---|---|---|---|
| 1 | | | | |
| 1 | | | | |
| 2 | | | | |
| 2 | | | | |
| 3 | | | | |
| 3 | | | | |
| 4 | | | | |
| 4 | | | | |

Hafta sonunda toplamı yazın:

| Hafta | Okuma | İnceleme | Deney | Yazım | Toplantı | Toplam saat | Not (hastalık, sınav, iş gezisi) |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| 4 | | | | | | | |

**Boş geçen haftalar.** Çalışma fırsatı olup da çalışılmayan hafta 0 saat olarak sayılır. Hastalık ya da sınav gibi bir
engelle bütünüyle kaybolan hafta sayılmaz ve kayıt bir hafta uzatılır. Neden: tahmin, haftaların yaklaşık %13'ünün
kaybolacağını zaten içeriyor (`TAKVIM_VE_YAYIN.md`, A.2). Aynı kayıp iki kez düşülmemeli.

## 2. Plan bu kayıttan nasıl ölçeklenir

**1. adım: haftalık ortalama.**

> ortalama = dört haftanın toplam saati / 4

**2. adım: yeni süre.** Daraltılmış kapsam için, planın başlangıcından (T0, 9 Aralık 2026) teslime kadar:

> süre [hafta] = 10 + 630 / ortalama

Teslimden önceki makaleyle birlikte:

> süre [hafta] = 10 + (630 + 87 … 110) / ortalama

Sayıların kaynağı `TAKVIM_VE_YAYIN.md`:

- A.2'de daraltılmış kapsamın olası süresi haftada 10 saatle 73, 15 saatle 52 hafta. 10 ve 630, bu iki değerden
  çıkarıldı. 20 saat için formül 41,5 hafta veriyor; tabloda 42 yazıyor.
- 10 hafta, saat artınca kısalmayan bölümdür (parça, danışman ve benzeri beklemeler). Yalnızca "73 × 10 / ortalama"
  hesabı bu bölümü de ölçeklerdi.
- 87–110 saat, makalenin iki tahminidir (A.7).

Formül olası değer içindir, bir aralık vermez. Haftada 10 saatle A.7'deki düz toplamı verir: 81,7–84,0 hafta.

| Ortalama [saat/hafta] | Daraltılmış kapsam [hafta] | Makaleyle birlikte [hafta] |
|---|---|---|
| 6 | 115 | 130–133 |
| 8 | 89 | 100–103 |
| 10 | 73 | 82–84 |
| 12 | 63 | 70–72 |
| 15 | 52 | 58–59 |

**Örnek (uydurma sayılarla).** Dört haftada 6, 9, 8 ve 9 saat çalışılmış olsun.

- Toplam 32 saat, ortalama 32 / 4 = 8 saat.
- Daraltılmış kapsam: 10 + 630 / 8 = 88,75, yani yaklaşık 89 hafta (73 yerine).
- Makaleyle: 10 + 717 / 8 = 99,6 ile 10 + 740 / 8 = 102,5 arası, yani yaklaşık 100–103 hafta (82–84 yerine).
- T0'dan 89 hafta 23 Ağustos 2028'dir.

**3. adım: belirsizliği görmek.** Dört hafta az veridir. Hesabı en düşük ve en yüksek haftayla da yineleyin. Örnekte 6
saatle 115, 9 saatle 80 hafta çıkar. Aralık bu kadar genişse kaydı dört hafta daha sürdürmek yararlıdır.

**4. adım: karar.** Yeni süreyi danışmanın istediği teslim tarihiyle karşılaştırın. Sığmıyorsa neyin çıkarılacağı
danışmanla seçilir (kesinti sırası: `TAKVIM_VE_YAYIN.md`, A.5) ve karar kaydına yazılır.

**İşin türü neye yarar?** Tahminde işin çoğu okuma ve yazımdır: çekirdek tezin 562 olası saatinin 382'si (%68). Kayıtta
bu iki türün payı çok küçükse, asıl uzun işler ertelenmiş demektir; ortalama saat bunu göstermez.
