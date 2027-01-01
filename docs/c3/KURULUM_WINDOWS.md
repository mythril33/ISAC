# Laboratuvar bilgisayarının kurulumu (Windows, USRP B210)

1 Ocak 2027 · Karar: DEC-57 · İlgili plan: [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md), Adım 0 ve Adım 1

**Durum.** Bu adımlar UHD el kitabından ve paket bilgilerinden yazıldı. Windows'ta ve radyoyla **denenmedi**.
Sürüm uyumu Windows için çözdürülerek denetlendi. Komutlar PowerShell içindir.

**Sıra:** Bölüm 1 → 3 → 2 → 4 → 5 → 6. Bölüm 3, radyodan önce gelir, çünkü radyonun dosyalarını indiren komut projenin
ortamında çalışır. Bölüm 7 yalnızca kurucu sorun çıkarırsa gerekir.

## Sürümler neden önemli?

| Parça | Sürüm | Neden |
|---|---|---|
| Python | **3.13** | UHD'nin PyPI'daki Windows paketi Python 3.12'de numpy 2'den eskisini ister. Projemiz numpy 2 ister. İkisi yalnızca 3.13'te uyuşur; PyPI'da 3.14 için paket yok |
| UHD kurucusu | **4.11.0.0** | 4.10 ve öncesinin Python paketi hiçbir Python sürümünde numpy 2 ile kurulmuyor |
| `uhd` Python paketi | kurucuyla **aynı** | Paketin içinde UHD kitaplığı yok; kurucunun koyduğu `uhd.dll` dosyasını kullanır. El kitabına göre farklı sürümler desteklenmiyor |

## 1. UHD'yi kur

1. <https://files.ettus.com/binaries/uhd/> adresinden 4.11.0.0 sürümünün Windows kurucusunu indirin (dosya adında
   `Win64` ve Visual Studio yılı yazar).
   4.11.0.0 klasörü indirme sayfasında var (1 Ocak 2027'de tarayıcıdan bakıldı). Başka sürüm kurmayın. Kurucu sorun
   çıkarırsa [Bölüm 7'deki](#7-411-kurucusu-yoksa) yolu izleyin.
2. Kurucuyu çalıştırın. Varsayılan yer `C:\Program Files\UHD`. 4.9'dan beri USB sürücüsünü de kendisi kurar.
3. Adında yazan Visual Studio yılının "MSVC Redistributable" paketini Microsoft'tan kurun.
4. Yeni bir PowerShell penceresi açın.

## 2. Radyoyu gör

Radyoyu mavi (USB 3.0) kapıya, kendi kablosuyla ve doğrudan takın; USB çoklayıcı kullanmayın. **RF kapılarına henüz
hiçbir şey bağlamayın;** kapalı uç varsa 50 Ω ile kapatın.

```powershell
& "C:\Program Files\UHD\bin\uhd_config_info.exe" --version
& "C:\Program Files\UHD\bin\uhd_find_devices.exe"
```

İlk komut `UHD 4.11.0.0` ile başlayan bir satır yazmalı. İkincisi `type: b200` satırını göstermeli. Çıktıda cihazın
seri numarası da görünür;
onu depoya ya da günlüğe yazmayın.

Radyo görünmüyorsa Aygıt Yöneticisi'nde tanınmayan bir USB aygıtı arayın. Sağ tıklayıp sürücüyü güncelleyin ve
`C:\Program Files\UHD\share\uhd\usbdriver` klasörünü gösterin.

**Dosya bulunamadı hatası gelirse** (metinde `usrp_b200_fw.hex`, `usrp_b210_fpga.bin` ya da `images` geçer): radyonun
dosyaları eksiktir. Kurucunun bunları getirip getirmediği doğrulanmadı. PowerShell'i **yönetici olarak** açın, proje
klasöründe (Bölüm 3) çalıştırın ve radyoyu yeniden arayın:

```powershell
uv run --with requests python "C:\Program Files\UHD\lib\uhd\utils\uhd_images_downloader.py"
```

## 3. Projeyi kur

`git` ve `uv` kurulu olmalı. Yoksa şunlarla kurun ve PowerShell'i yeniden açın:

```powershell
winget install --id Git.Git -e
```

```powershell
winget install --id astral-sh.uv -e
```

Kayıt betiği `claude/happy-mccarthy-fnxmdy` dalındadır.

```powershell
git clone https://github.com/mythril33/ISAC.git
```

```powershell
cd ISAC
```

```powershell
git switch claude/happy-mccarthy-fnxmdy
```

```powershell
uv sync --python 3.13
```

```powershell
uv pip install uhd==4.11.0.0
```

`uhd` projenin kilit dosyasında yoktur. Sonradan `uv sync` çalıştırırsanız paketi siler; `uv sync --inexact` silmez.

## 4. Denetle (RF yok)

```powershell
uv run python -c "import uhd; print(uhd.get_version_string())"
```

`4.11.0.0` ile başlamalı ve sürüm uyarısı vermemeli.

```powershell
uv run pytest tests/test_c3_bench_capture.py
```

```powershell
uv run python scripts/c3_bench_capture.py template --out bench_data/setup.json
```

`bench_data` klasörü depoya girmez.

## 5. USB hızını denetle (yalnızca alıcı)

**Bu denemeyi yükselteç bağlıyken yapmayın.** Program yalnızca alıcıyı dener, ama radyo açılırken verici tarafını da
ayarlar ve kısa tonlar üretebilir. Verici kapısı yükselteçten sökülü ve 50 Ω ile kapalı olmalı (`EXPERIMENT_PLAN.md`
Bölüm 5, kural 11 ve 12).

```powershell
& "C:\Program Files\UHD\lib\uhd\examples\benchmark_rate.exe" --args "type=b200" --rx_rate 20e6 --rx_subdev "A:B" --duration 30
```

Sonuçta "dropped samples" ve "overruns" sıfır olmalı. Değilse önce Bölüm 7, Adım F'deki ayarı (`recv_frame_size`)
yapın (o komutlar PowerShell'de değil, Komut İstemi'nde yazılır): Windows'ta öntanımlı ayarla 20 MS/s'de örnek kaybı bildirilmiştir. Yetmezse başka bir USB 3.0 kapısı deneyin, dizüstü bilgisayarı prize takın, güç planını yüksek başarıma alın ve ağır programları kapatın.
Vericinin hızı burada denetlenmez: o, yalnızca Adım 1'in düzeni kurulduktan sonra denenir.

## 6. Radyoya ilk komut

Bundan sonrası `EXPERIMENT_PLAN.md` Bölüm 5 ve Adım 1'dir: **yükselteç yok**, verici ile alıcı arasında en az 40 dB,
kazanç en düşükten. Önce `check`, sonra `run`:

```powershell
uv run python scripts/c3_bench_capture.py plan leakage --tx-gains 0 --rx-gain 30 --levels -16 --out bench_data/ilk_plan.json
```

```powershell
uv run python scripts/c3_bench_capture.py check --setup bench_data/setup.json --plan bench_data/ilk_plan.json
```

```powershell
uv run python scripts/c3_bench_capture.py run --setup bench_data/setup.json --plan bench_data/ilk_plan.json --out bench_data/ilk
```

`check`, `setup.json` içindeki `attenuation_db` doldurulmadan geçmez. En düşük kazançta sinyal gürültüde kalabilir;
betik o zaman kaydı reddeder ve yazmaz. Bu ilk denemede asıl aranan, radyonun açılması ve örnek kaybı olmamasıdır. Hata
metnini olduğu gibi saklayın; betik radyoyla ilk kez karşılaşacak.

## 7. 4.11 kurucusu yoksa

**Durum: bu yol Windows'ta ve radyoyla denenmedi.** Adımlar paketin içi açılarak, UHD kaynak kodundan ve aşağıdaki
sayfalardan yazıldı. Paket uyumu Windows için çözdürüldü. Aynı sürümün Linux paketinde betiğin kullandığı UHD adları
bulundu ve kayıt betiğinin 43 testi geçti; radyo bağlı değildi. "Beklenen" yalnızca bir kaynağın gösterdiği çıktıdır.

**Fikir.** conda-forge, UHD 4.11.0.0'ı Windows için ayrıca paketliyor. Bu paket `uhd.dll` dosyasını, Python arayüzünü
ve komut satırı araçlarını birlikte getirir; Ettus kurucusu gerekmez. Yalnızca **USB sürücüsü** ve **radyoya yüklenen
dosyalar** (imajlar) ayrıca alınır. Bu ortam yalnızca kayıt içindir. Tasarım ve analiz `uv` ortamında kalır, çünkü
`jax` conda-forge'da Windows için yok; kayıt betiğine `jax` ve `cvxpy` gerekmez.

### A. Önce eski kurulumu denetle

Bilgisayarda başka bir UHD kurucusu varsa önce kaldırın. Kurucu, `UHD_PKG_PATH` adlı bir ayar bırakır; Python arayüzü
önce oraya bakar ve yanlış `uhd.dll` dosyasını yükler.

### B. Ortamı kur

1. Miniforge'u indirip kurun (64 bit Windows, önerilen seçeneklerle).
   Kurulum klasörünün yolunda boşluk ve Türkçe harf olmasın. Windows kullanıcı adınızda varsa klasörü
   `C:\miniforge3` yapın. "Create start menu shortcuts" seçeneği işaretli kalsın:
   <https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Windows-x86_64.exe>
2. Başlat menüsünden **Miniforge Prompt**'u açın. A–G adımlarının bütün komutları PowerShell'de değil, bu pencerede
   yazılır.
3. Denetleyin:

   ```bat
   echo %UHD_PKG_PATH%
   ```

   Ayar yoksa pencere yazıyı olduğu gibi geri verir: `%UHD_PKG_PATH%`. Bir klasör adı görünürse Adım A'ya dönün.
4. Ortamı kurun ve açın (yaklaşık 230 MB indirir):

   ```bat
   conda create -n uhd -c conda-forge --override-channels python=3.13 uhd=4.11.0.0 "numpy>=2.0" "scipy>=1.14" pytest
   ```

   ```bat
   conda activate uhd
   ```

   Pencereyi her yeni açışınızda `conda activate uhd` komutunu yineleyin.
5. Sürümü denetleyin:

   ```bat
   uhd_config_info --version
   ```

   Beklenen: `UHD 4.11.0.0-release`.

   ```bat
   python -c "import uhd; print(uhd.get_version_string())"
   ```

   Beklenen: `4.11.0.0-release`, `WARNING` satırı olmadan.

### C. Radyo dosyalarını ve sürücüyü indir

`uhd_find_devices`, radyoya önce bir dosya (`usrp_b200_fw.hex`) yükler. Bu yüzden dosyalar radyodan **önce** gelir.

```bat
uhd_images_downloader -t "b2xx_(b210_fpga|common_fw)_default|usb_common_windrv_default"
```

Tek bir `-t` kullanın; birden çok `-t` yazılırsa hepsine birden uyan dosya aranır ve hiçbir şey bulunmaz. Komut üç
paket indirir: B210'un FPGA dosyası, USB yongasının yazılımı ve Windows sürücüsü. Hepsi şu klasöre açılır:

```bat
dir "%CONDA_PREFIX%\Library\share\uhd\images"
```

Klasörde en az `usrp_b210_fpga.bin`, `usrp_b200_fw.hex`, `erllc_uhd_b200.inf` ve `erllc_uhd.cat` olmalı.

**İndirme olmazsa** (`files.ettus.com` Eylül 2026'da kısa süre indirmeleri engelledi), aynı dosyalar GitHub'da:

1. <https://github.com/EttusResearch/uhd/releases/tag/v4.11.0.0> sayfasından `uhd-images_4.11.0.0.zip` dosyasını
   (yaklaşık 284 MB) ve yanındaki `.sha256` dosyasını indirin.
2. Zip'in bulunduğu klasörde aşağıdaki komutu çalıştırın. Sonuç, `.sha256` dosyasının zip satırıyla aynı olmalı:

   ```bat
   certutil -hashfile uhd-images_4.11.0.0.zip SHA256
   ```

3. Zip'i açın. İçinde `uhd-images_4.11.0.0` adlı bir klasör vardır. Klasörün kendisini değil, **içindeki dosyaları**
   yukarıdaki `images` klasörüne kopyalayın; `images` yoksa oluşturun. Şu komut dosyayı göstermeli:

   ```bat
   dir "%CONDA_PREFIX%\Library\share\uhd\images\usrp_b200_fw.hex"
   ```

### D. USB sürücüsünü kur (bir kez, yönetici izniyle)

RF kapılarına hiçbir şey bağlamayın; kapalı uç varsa 50 Ω ile kapatın.

1. Radyoyu USB 3.0 kapısına doğrudan takın ve **Aygıt Yöneticisi**'ni açın. Tanınmayan bir USB aygıtı görünür; NI'nin
   notunda adı "WestBridge", yeri "Diğer aygıtlar"dır.
2. Doğru aygıt olduğunu denetleyin: sağ tık → Özellikler → Ayrıntılar → Donanım Kimlikleri. Ettus B210 için
   `USB\VID_2500&PID_0020` yazmalı. Başka bir kimlik yazıyorsa **durun**, sürücü kurmayın. `VID_3923` ile
   başlıyorsa aygıt NI markalı bir radyodur ve başka bir sürücü ister.
3. Sağ tık → Sürücüyü güncelleştir → Sürücüler için bilgisayarıma göz at. Adım C'deki `images` klasörünü seçin ve
   sihirbazı bitirin.
4. Kabloyu çıkarıp yeniden takın. Beklenen: aygıt, Aygıt Yöneticisi'nde "USRPs" başlığı altında görünür.

Bu, UHD'nin 4.11 dağıtımındaki imzalı sürücüdür. Windows onu kabul etmezse ikinci yol **Zadig**'dir
(<https://zadig.akeo.ie/>): aygıtı USB kimliğinden (2500 0020) tanıyın, hedef sürücü olarak **WinUSB**'yi seçin ve
kurun. Düğmede `Install Driver` yazmalı; `Replace Driver` yazıyorsa aygıtın zaten bir sürücüsü vardır, kimliği
yeniden okuyun. Yanlış aygıtı seçerseniz fareniz ya da klavyeniz çalışmaz olabilir; kimliği okumadan düğmeye basmayın.

### E. Radyoyu gör

```bat
uhd_find_devices
```

Beklenen: `-- UHD Device 0` ve altında `type: b200`. Çıktıda seri numarası da vardır; onu depoya yazmayın.

Radyo bulunamazsa program `No UHD Devices Found` yazar. Önce çıktının üst satırlarına bakın:

- `Could not find path for image` ya da `Could not find the image` yazıyorsa dosya eksiktir: Adım C'ye dönün.
- Böyle bir satır yoksa komutu bir kez daha çalıştırın; radyo, yazılımı yüklenince USB'ye yeniden bağlanır. Yine
  bulunamazsa sürücüye, yani Adım D'ye dönün.

### F. Windows'ta USB hızı için bir ayar

Windows'ta B210 alıcısı, öntanımlı ayarla 20 MS/s'de örnek kaybedebilir (kaynaklar: UHD kaydı #960 ve 2020 tarihli
bir kullanıcı iletisi). Büyük USB paketi bunu hafifletir. Kayıt betiği radyoyu sabit bir adla açtığı için ayar bir
dosyaya yazılır:

```bat
(echo [type=b200]& echo recv_frame_size=16360) > "%LOCALAPPDATA%\uhd.conf"
```

```bat
type "%LOCALAPPDATA%\uhd.conf"
```

İki satır görünmeli: `[type=b200]` ve `recv_frame_size=16360`. Ayar bu bilgisayardaki bütün B2xx radyolara uygulanır.
Ölçüm günlüğüne yazın.

**Sonraki denemeyi yükselteç bağlıyken yapmayın.** Program yalnızca alıcıyı dener, ama radyo açılırken verici tarafını
da ayarlar ve kısa tonlar üretebilir. Verici kapısı yükselteçten sökülü ve 50 Ω ile kapalı olmalı
(`EXPERIMENT_PLAN.md` Bölüm 5, kural 11 ve 12).

```bat
"%CONDA_PREFIX%\Library\lib\uhd\examples\benchmark_rate.exe" --args "type=b200" --rx_rate 20e6 --rx_subdev "A:B" --duration 30
```

`Benchmark rate summary` altında `Num dropped samples` ve `Num overruns detected` sıfır olmalı.
Sıfır değilse ayar dosyasına üçüncü satır olarak `num_recv_frames=256` ekleyip yeniden deneyin; #960'taki denemelerde
ikisi birlikteydi. Bu ayarla bir hata görürseniz satırı silin.

**40 MS/s için uyarı:** #960'ta 30 MS/s bu iki ayarla kayıpsız, 45 MS/s ise kayıplı çalıştı. Kaydı açan kişi sınırı
yaklaşık 35 MS/s hesaplıyor. Yani 40 MS/s Windows'ta büyük olasılıkla tutmaz. Bu, tek bir kullanıcının B210 uyumlu bir
kartla yaptığı ölçümdür; bizim radyomuzda denenmedi. Planın yedeği 30 MS/s'dir (`EXPERIMENT_PLAN.md`, Bölüm 3).

Bu deneme yalnızca alıcıyı ölçer. Kayıt sırasında radyo aynı anda yayın da yapar ve bu yük Windows'ta denenmedi. Asıl
denetim Adım 1'in düzeni kurulunca yapılır: kayıt betiği örnek kaybını görürse kaydı reddeder.

### G. Projeyi bu ortamla kullan

Proje, Bölüm 3'teki gibi indirilmiş olmalı (`git clone` ve `git switch`; `uhd` paketi `uv` ortamına kurulmaz).
`uv run` **kullanmayın**; o, UHD'nin bulunmadığı öteki ortamı açar.

```bat
cd ISAC
```

```bat
set PYTHONPATH=src
```

```bat
python -m pytest tests/test_c3_bench_capture.py
```

```bat
python scripts/c3_bench_capture.py template --out bench_data/setup.json
```

Linux'ta bu testlerin sonucu `43 passed` idi. `PYTHONPATH` satırını her yeni pencerede yineleyin. Bölüm 6'nın komutları
da böyle çalışır: baştaki `uv run` silinir, gerisi aynı kalır. Kayıtların analizi `uv` ortamında yapılır.

### Bu yol da olmazsa

| Sıra | Yol | Emek | Asıl sakınca |
|---|---|---|---|
| 2 | Ettus'un 4.10.0.0 kurucusu; yalnızca kayıt için ayrı Python 3.12 ortamı, `uhd==4.10.0.0`, `numpy<2` | Az–orta | Proje ortamına kurulamaz. Kurucunun `.exe` dosyası görülmedi, yalnızca klasörü görüldü |
| 3 | Harici SSD'ye kurulu Ubuntu 24.04 ve Ettus'un 4.11 paketi | Orta | İkinci işletim sistemi. 40 MS/s gerekiyorsa **ilk seçenek** budur. "Canlı" USB kullanmayın; el kitabına göre desteklenmiyor |
| 4 | WSL2 ve `usbipd-win` | Orta–yüksek | Radyo, dosya yüklenince USB'den düşüp yeniden bağlanıyor; örnek akışının hızı doğrulanmadı |
| — | 4.11 Python paketi ile 4.10 kurucusu | — | **Yapmayın.** El kitabı: farklı sürümler sınanmıyor ve desteklenmiyor |

İkinci yolun ortamı (PowerShell, proje klasöründe, 4.10.0.0 kurucusundan sonra):

```powershell
uv venv --python 3.12 ../venv-uhd
```

```powershell
uv pip install --python ../venv-uhd "uhd==4.10.0.0" "numpy<2" "scipy>=1.14" pytest
```

```powershell
$env:PYTHONPATH = "src"
```

```powershell
..\venv-uhd\Scripts\python.exe scripts/c3_bench_capture.py template --out bench_data/setup.json
```

### Bu bölümün kaynakları

- conda-forge `uhd` paketi (`win-64`, 4.11.0.0, derleme `np2py313h9d3ff91_5`, 30 Ekim 2026):
  <https://conda.anaconda.org/conda-forge/win-64/uhd-4.11.0.0-np2py313h9d3ff91_5.conda>
- Miniforge: <https://github.com/conda-forge/miniforge>
- UHD 4.11.0.0 dağıtımı ve imaj zip'i: <https://github.com/EttusResearch/uhd/releases/tag/v4.11.0.0>
- USB sürücüsü (Windows): <https://files.ettus.com/manual/page_transport.html>
- "WestBridge" notu: <https://knowledge.ni.com/KnowledgeArticleDetails?id=kA0VU0000009EOj0AM&l=en-US>
- conda ile USRP ve Zadig: <https://github.com/radioconda/radioconda-installer>
- Ayar dosyası `uhd.conf`:
  <https://github.com/EttusResearch/uhd/blob/v4.11.0.0/host/docs/driver_usage/configfiles.dox>
- Windows'ta alıcı hızı: <https://github.com/EttusResearch/uhd/issues/960> ve
  <https://www.mail-archive.com/usrp-users@lists.ettus.com/msg11233.html>
- Ubuntu paketi: <https://launchpad.net/~ettusresearch/+archive/ubuntu/uhd>
- WSL2 ve USB: <https://learn.microsoft.com/en-us/windows/wsl/connect-usb>

## Kaynaklar

- UHD el kitabı, Binary Installation: <https://files.ettus.com/manual/page_install_binary.html>
- UHD el kitabı, Python API: <https://files.ettus.com/manual/page_python.html>
- UHD el kitabı, Firmware and FPGA Images: <https://files.ettus.com/manual/page_images.html>
- `uhd` paketi (4.11.0.0, GPL-3.0-or-later): <https://pypi.org/project/uhd/>
