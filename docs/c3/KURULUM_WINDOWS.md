# Laboratuvar bilgisayarının kurulumu (Windows, USRP B210)

31 Aralık 2026 · Karar: DEC-57 · İlgili plan: [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md), Adım 0 ve Adım 1

**Durum.** Bu adımlar UHD el kitabından ve paket bilgilerinden yazıldı. Windows'ta ve radyoyla **denenmedi**.
Sürüm uyumu Windows için çözdürülerek denetlendi. Komutlar PowerShell içindir.

## Sürümler neden önemli?

| Parça | Sürüm | Neden |
|---|---|---|
| Python | **3.13** | UHD'nin Windows paketi Python 3.12'de numpy 2'den eskisini ister. Projemiz numpy 2 ister. İkisi yalnızca 3.13'te uyuşur; 3.14 için paket yok |
| UHD kurucusu | **4.11.0.0** | 4.10 ve öncesinin Python paketi hiçbir Python sürümünde numpy 2 ile kurulmuyor |
| `uhd` Python paketi | kurucuyla **aynı** | Paketin içinde UHD kitaplığı yok; kurucunun koyduğu `uhd.dll` dosyasını kullanır. El kitabına göre farklı sürümler desteklenmiyor |

## 1. UHD'yi kur

1. <https://files.ettus.com/binaries/uhd/> adresinden 4.11.0.0 sürümünün Windows kurucusunu indirin (dosya adında
   `Win64` ve Visual Studio yılı yazar).
   **Doğrulanmadı:** klasör listesinin görülebilen (belki eski) kopyasında en yeni sürüm 4.10.0.0'dı; 4.11.0.0'ın Python
   paketi ise 10 Eylül 2026'da yayımlanmış. Listede 4.11 kurucusu yoksa burada durun, 4.10 kurmayın: kurulum yolu
   değişmeli.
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

İlk komut `4.11.0.0` yazmalı. İkincisi `type: b200` satırını göstermeli. Çıktıda cihazın seri numarası da görünür;
onu depoya ya da günlüğe yazmayın.

Radyo görünmüyorsa Aygıt Yöneticisi'nde tanınmayan bir USB aygıtı arayın. Sağ tıklayıp sürücüyü güncelleyin ve
`C:\Program Files\UHD\share\uhd\usbdriver` klasörünü gösterin.

FPGA dosyası bulunamadı hatası gelirse:

```powershell
python "C:\Program Files\UHD\lib\uhd\utils\uhd_images_downloader.py"
```

## 3. Projeyi kur

`git` ve `uv` kurulu olmalı. Kayıt betiği `claude/happy-mccarthy-fnxmdy` dalındadır.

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

```powershell
& "C:\Program Files\UHD\bin\benchmark_rate.exe" --args "type=b200" --rx_rate 20e6 --rx_subdev "A:B" --duration 30
```

Program kurucuyla gelmediyse bu adımı atlayın. Sonuçta "dropped samples" ve "overruns" sıfır olmalı. Değilse başka bir
USB 3.0 kapısı deneyin, dizüstü bilgisayarı prize takın, güç planını yüksek başarıma alın ve ağır programları kapatın.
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

## Kaynaklar

- UHD el kitabı, Binary Installation: <https://files.ettus.com/manual/page_install_binary.html>
- UHD el kitabı, Python API: <https://files.ettus.com/manual/page_python.html>
- UHD el kitabı, Firmware and FPGA Images: <https://files.ettus.com/manual/page_images.html>
- `uhd` paketi (4.11.0.0, GPL-3.0-or-later): <https://pypi.org/project/uhd/>
