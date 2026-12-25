"""Dry run of the echo part E6 on simulated captures -> results/c3/echo/ECHO_DRYRUN.md.

No hardware is involved. The prediction and the judgement of ``scripts/c3_echo.py`` run on the simulated
chain of ``scripts/c3_bench_dryrun.py``, with and without a fault, to obtain the values to expect, the
unexplained share of a radio alone, and which faults the criteria of
``docs/c3/EXPERIMENT_PLAN.md``, Section 2, E6, find. Kept apart from the dry run of the other experiments,
so that neither has to be repeated for the other.

    uv run python scripts/c3_echo_dryrun.py                    # everything, about six minutes
    uv run python scripts/c3_echo_dryrun.py --only s2,pre0.2   # these cases; the others from the stored file
    uv run python scripts/c3_echo_dryrun.py --only ""          # the report again from the stored file
    uv run python scripts/c3_echo_dryrun.py --quick --out DIR  # short records, for the CI smoke run
"""

import argparse
import json
import time
from dataclasses import dataclass
from pathlib import Path

import c3_bench_dryrun as dry
import c3_echo as tool
import numpy as np

from satisac import bench, pa
from satisac.link import db, undb
from satisac.post import echo

SAT_DBFS = 20.0 * np.log10(dry.X_SAT)
TABLE_LEVELS_DBFS = np.arange(-17.0, -10.5, 1.0)  # digital levels of Step 1
DRIVES_DB = (-2.5, -0.5, 1.5, 3.5)  # drives relative to saturation of the table of the radio alone
SWEEP_DB = np.arange(-1.5, 1.51, 0.5)  # captured levels around the predicted one
# without a saturating amplifier the receiver gain is 5 dB lower: no overload at the highest level
RADIO_GAIN = 10.0 ** (-5.0 / 20.0)
TX_GAIN_DB = 0.0  # one transmit gain; that of a real radio is not modelled
ECHO_01 = (1.0,) + (0.0,) * 7 + (0.1,)  # 0.1 one symbol later


@dataclass(frozen=True)
class Linear:
    """No amplifier."""

    def complex_gain(self, r2, xp=np):
        return np.ones_like(np.asarray(r2, dtype=float))


# key: (Turkish text, imperfections on top of the typical radio, radios alone it is judged with)
CASES = {
    "s2": ("Rapp s = 2", dict(amp=pa.Rapp(2.0)), ("typical",)),
    "s1.2ph10": (
        "Rapp s = 1,2, 10° faz",
        dict(amp=pa.Rapp(1.2), am_pm_deg=10.0),
        ("typical",),
    ),
    "s2ph40": ("Rapp s = 2, 40° faz", dict(amp=pa.Rapp(2.0), am_pm_deg=40.0), ("typical",)),
    "radio34": (
        "Rapp s = 2, sızıntısı 34 dB olan radyo",
        dict(amp=pa.Rapp(2.0), tx_c3=dry.radio_c3(34.0)),
        ("radio34",),
    ),
    "leak30": (
        "Rapp s = 2, 30 dB altta sızma (0°)",
        dict(amp=pa.Rapp(2.0), leak=dry.leak(30.0, 0.0)),
        ("typical",),
    ),
    "pre0.2": (
        "yükselteçten önce bir sembol gecikmeli 0,2 yankı",
        dict(amp=pa.Rapp(2.0), pre_taps=dry.ECHO),
        ("echo0.2", "typical"),
    ),
    "post0.2": (
        "yükselteçten sonra bir sembol gecikmeli 0,2 yankı",
        dict(amp=pa.Rapp(2.0), post_taps=dry.ECHO),
        ("echo0.2", "typical"),
    ),
    "post0.1": (
        "yükselteçten sonra bir sembol gecikmeli 0,1 yankı",
        dict(amp=pa.Rapp(2.0), post_taps=ECHO_01),
        ("echo0.1", "typical"),
    ),
}
RADIOS = {
    "typical": ("tipik radyo", {}),
    "radio34": ("sızıntısı 34 dB olan radyo", dict(tx_c3=dry.radio_c3(34.0))),
    "echo0.2": ("tipik radyo, bağlantıda 0,2 yankı", dict(post_taps=dry.ECHO)),
    "echo0.1": ("tipik radyo, bağlantıda 0,1 yankı", dict(post_taps=ECHO_01)),
}
# names of the random streams, those of the trial that the first numbers of the plan came from
STREAMS = {"gaussian": "gauss", "ce": "ce", "clip-6": "clip-6"}


def settings_of(quick: bool) -> dict:
    return tool.SETTINGS | {
        "pilot_dbfs": dry.PILOT_DBFS,
        "n_symbols": 1024 if quick else 4096,
        "n_records": 3 if quick else 8,
        "n_repeat": 0,
    }


# ----------------------------------------------------------------------------- radio alone
def radio_section(settings: dict, periods: int) -> dict:
    """Unexplained share of the simulated radios without amplifier, constant-envelope signal."""
    wave = tool.signal(settings, "ce", tool.signal_seed(settings, "ce", 0))

    def share(chain, level, name, i):
        fr = bench.sweep_frame(wave, float(level), settings["pilot_dbfs"])
        capture = chain.run(fr.buffer, dry.stream(name, i), periods)
        return tool.radio_alone_db(capture, fr, wave, 1.0)

    out = {}
    for key, (_, kw) in RADIOS.items():
        base = dry.typical(amp=Linear(), **kw)
        base |= {k: base[k] * RADIO_GAIN for k in ("path", "rx_noise", "dc_offset")}
        chain = bench.Chain(**base)
        out[key] = {
            "table": {
                "tx_gain_db": TX_GAIN_DB,
                "rows": [
                    {
                        "tx_gain_db": TX_GAIN_DB,
                        "level_dbfs": float(level),
                        "unexplained_db": share(chain, level, "E6-alone-" + key, i),
                    }
                    for i, level in enumerate(TABLE_LEVELS_DBFS)
                ],
            },
            "by_drive": [
                share(chain, SAT_DBFS + d, "E6-alone-drive-" + key, i)
                for i, d in enumerate(DRIVES_DB)
            ],
        }
    return out


# ----------------------------------------------------------------------------- one case
def captures_of(case: str, prediction: dict, periods: int) -> dict:
    """The simulated captures of Step 4 next to the 24 dB limit, as they would be stored."""
    settings = prediction["settings"]
    chain = bench.Chain(**dry.typical(**CASES[case][1]))
    out = {}
    for family, rows in prediction["signals"].items():
        for i, row in enumerate(rows):
            wave = tool.signal(settings, family, row["seed"])
            rng = dry.stream(f"E6-{case}-{STREAMS[family]}", i)
            taken = []
            for level in row["level_dbfs"] + SWEEP_DB:
                fr = bench.sweep_frame(wave, float(level), settings["pilot_dbfs"])
                taken.append(
                    {
                        "capture": chain.run(fr.buffer, rng, periods),
                        "noise": chain.run(fr.buffer, rng, periods, transmit=False),
                        "buffer": fr.buffer,
                        "seed": row["seed"],
                        "level_dbfs": float(level),
                        "full_scale": 1.0,
                    }
                )
            out[family, i] = taken
    return out


def run_case(case: str, radios: dict, settings: dict, periods: int, draws: int) -> dict:
    chain = bench.Chain(**dry.typical(**CASES[case][1]))
    probe = dry.probe_wave("gaussian", 2 * settings["n_symbols"], dry.stream("E6-probe"))
    curve = dry.characterise(chain, probe, "E6-char-" + case, 4)
    keys = CASES[case][2]
    prediction = tool.make_prediction(curve, radios[keys[0]]["table"], settings)
    result = tool.judge(prediction, captures_of(case, prediction, periods), draws)
    level, verdicts = prediction["radio_alone"]["level_dbfs"], {}
    for key in keys:  # the same captures; only what Step 1 has seen of the fault differs
        share = tool.radio_share(radios[key]["table"], level)
        verdicts[key] = echo.echo_verdict(
            prediction["cells"], result["cells"], share, result["verdict"]["trial"]
        )
    return {
        "model": prediction["model"],
        "levels": prediction["levels"],
        "signals": prediction["signals"],
        "predicted": prediction["cells"],
        "measured": result["cells"],
        "sweeps": result["sweeps"],
        "verdicts": verdicts,
        "leads": result["leads"],
    }


# ----------------------------------------------------------------------------- report
EXPECTED = {  # verdicts E6a, E6b, E6c, chain check that the plan derives for each case and radio
    ("s2", "typical"): "pppp",
    ("s1.2ph10", "typical"): "pppp",
    ("s2ph40", "typical"): "pppp",
    ("radio34", "radio34"): "pppp",
    ("leak30", "typical"): "pppp",
    ("pre0.2", "echo0.2"): "fnup",
    ("pre0.2", "typical"): "fffp",
    ("post0.2", "echo0.2"): "fnup",
    ("post0.2", "typical"): "fffp",
    ("post0.1", "echo0.1"): "pnup",
    ("post0.1", "typical"): "pffp",
}
LETTER = {echo.PASSED: "p", echo.FAILED: "f", echo.NO_VERDICT: "n", echo.UNDETERMINED: "u"}
PARTS = ("E6a", "E6b", "E6c", "chain")


def loss_at(row: dict, share_db: float) -> float:
    """Loss of Gamma at the strongest direct path from an unexplained share of the constant
    envelope, with the spectral overlap measured with the model reference."""
    cell = row["measured"]["ce"]["model"]
    overlap = np.mean(undb(-np.add(cell["critical_db"], cell["unexplained_db"])))
    power = undb(np.mean([s["p_out_db"] for s in row["signals"]["ce"]]))
    left = undb(share_db)
    return float(db((1.0 + row["levels"]["a_d"][-1] * power * left * overlap) / (1.0 - left)))


def model_lead(measured: dict) -> float:
    """Smallest lead of the model reference over the ideal one, strongest direct path."""
    means = [
        np.mean(np.subtract(refs["model"]["gamma_db"], refs["ideal"]["gamma_db"]), axis=0)[-1]
        for refs in measured.values()
    ]
    return float(min(means))


def report(data: dict) -> tuple[str, list[str]]:
    n = tool.number
    cases, radios, failures = data["cases"], data["radios"], []
    settings = data["settings"]

    def size(part):
        return n(abs(part["mean_db"]))

    lines = [
        "# E6'nın kuru provası: yazılımda eklenen yankı",
        "",
        "`scripts/c3_echo_dryrun.py` ile üretildi. **Donanım yok; hiçbir satır ölçüm değildir.**",
        "Yükselteç, radyo ve yankı benzetimdir; “ölçülen” sözcüğü burada benzetilmiş kayıttan okunan",
        "demektir. Tanımlar ve eşikler: `docs/c3/EXPERIMENT_PLAN.md`, Bölüm 2, E6. Hesap:",
        "`scripts/c3_echo.py` ve `src/satisac/post/echo.py`.",
        "",
        f"Aile başına {settings['n_records']} sinyal, sinyal başına {settings['n_symbols']} sembol, kayıt başına "
        f"{data['periods']} çerçeve, tek tohum kümesi (seed {settings['seed']}). Tipik radyo: "
        "`results/c3/bench_dryrun.md` ile aynı varsayımlar.",
        "",
    ]
    if data["quick"]:
        lines += ["**Kısa deneme kaydı; sayıları kullanılmaz.**", ""]
    base = cases.get("s2")
    if base:
        lines += [
            "## 1. Beklenen değerler (Rapp s = 2, tipik radyo)",
            "",
            "Γ [dB]: eğriden öngörülen / benzetilmiş kayıttan ölçülen ± kayıtlar üzerinden standart hata. Sızıntı",
            "oranı 24 dB; sütunlar doğrudan yolun sembol başına düzeyidir. Tire: referans çıkışın tamamını",
            "açıklıyor.",
            "",
            tool.cells_table(base["predicted"], base["measured"]),
            "",
            "Aynı kayıtlarda aileler arasındaki farklar (ölçülen, ortalama ± standart hata) [dB]:",
            "",
            tool.table(
                ["Aileler", "Referans", *(tool.direct_text(d) for d in echo.DIRECT_DB)],
                leads_rows(base["leads"]),
            ),
            "",
        ]
        trial = next(iter(base["verdicts"].values()))["trial"]
        if trial:
            family, name, direct, level = trial["where"]
            lines += [
                f"**Yazılım denetimi (sayısal yankı).** Kayıt başına {trial['draws']} gürültü çekimi, yankı düzeyi 7, "
                "10, 13, 16 ve 19 dB. Γ ≥ 7 dB olan "
                f"{trial['cells']} hücrede formülden en büyük fark {n(trial['difference_db'], sign=True)} dB "
                f"({tool.FAMILY_TEXT[family]}, {tool.REFERENCE_TEXT[name]}, {tool.direct_text(direct)}, yankı "
                f"{level:.0f} dB; eşik 0,2 dB). Bu, tek bir kayıt kümesinin sonucudur. Radyonun taşıyıcı sızıntısı farkı",
                "kümeden kümeye değiştirir; denetim yazılım doğruyken de kalabilir (plan, Bölüm 2, E6).",
                "",
            ]
    if radios:
        lines += [
            "## 2. Radyonun tek başına payı",
            "",
            "Yükselteç yok; sabit zarflı bir sinyal, 3–5. çerçeveler. Açıklanamayan pay [dB]. Sürüş, doyuma göre",
            "dB (doyum tam ölçeğin 15,9 dB altında). Yükselteç olmayınca çıkış doymaz; alıcı en üst seviyelerde",
            "taşmasın diye alıcı kazancı 5 dB düşüktür. Verici kazancının altı değeri benzetilmedi.",
            "",
            tool.table(
                ["Radyo", *(f"{n(d, 1, True)} dB" for d in DRIVES_DB)],
                [[RADIOS[k][0], *(n(v, 1) for v in r["by_drive"])] for k, r in radios.items()],
            ),
            "",
            "Adım 1'in sayısal seviyelerinde (tam ölçeğe göre):",
            "",
            tool.table(
                ["Radyo", *(f"{n(v, 0)} dB" for v in TABLE_LEVELS_DBFS)],
                [
                    [RADIOS[k][0], *(n(q["unexplained_db"], 1) for q in r["table"]["rows"])]
                    for k, r in radios.items()
                ],
            ),
            "",
        ]
        if base:
            rows = []
            for key, case in (("typical", "s2"), ("radio34", "radio34")):
                if case not in cases:
                    continue
                share = cases[case]["verdicts"][key]["radio_alone_db"]
                need = share + echo.E6_RADIO_MARGIN_DB
                rows.append(
                    [RADIOS[key][0], n(share, 1), n(need, 1), n(loss_at(cases[case], need), 1)]
                )
            precondition = next(iter(base["verdicts"].values()))["E6b"]["radio_needed_db"]
            lines += [
                "E6c kalırsa yükselteç hakkında yazabilmek için (sabit zarf, 22 dB):",
                "",
                tool.table(
                    [
                        "Radyo",
                        "Öngörülen seviyede payı [dB]",
                        "M'nin payı en az [dB]",
                        "Karşılığı olan kayıp [dB]",
                    ],
                    rows,
                ),
                "",
                f"E6b'nin ön koşulu Rapp s = 2 için en çok {n(precondition, 1)} dB pay ister; bu pay 22 dB'lik doğrudan "
                f"yolda tek başına {n(loss_at(base, precondition))} dB kaybettirir.",
                "",
            ]
    rows, verdict_rows = [], []
    for case, row in cases.items():
        for key, v in row["verdicts"].items():
            text = CASES[case][0]
            if len(row["verdicts"]) > 1:
                text += "; Adım 1'de görülüyor" if key != "typical" else "; Adım 1'de görülmüyor"
            got = "".join(LETTER[v[p]["verdict"]] for p in PARTS)
            if got != EXPECTED[case, key]:
                failures.append(
                    f"{case} ({key}): verdicts {got}, the plan says {EXPECTED[case, key]}"
                )
            if key == next(iter(row["verdicts"])):
                rows.append(
                    [
                        CASES[case][0],
                        f"{size(v['E6a']['gamma'])} / {size(v['E6a']['eta'])}",
                        size(v["E6b"]["gamma"]),
                        size(v["E6c"]["gamma"]),
                        n(v["chain"]["loss"]["mean_db"]),
                        n(model_lead(row["measured"])),
                    ]
                )
            verdict_rows.append(
                [
                    text,
                    n(v["radio_alone_db"], 1),
                    n(v["E6b"]["radio_needed_db"], 1),
                    n(v["E6c"]["radio_needed_db"], 1),
                    *(tool.VERDICT_TEXT[v[p]["verdict"]] for p in PARTS),
                ]
            )
    trials = [r["verdicts"][k]["trial"] for r in cases.values() for k in list(r["verdicts"])[:1]]
    failures += ["numerical echo against the formula" for t in trials if t and not t["passed"]]
    lines += [
        "## 3. Kural hatayı yakalıyor mu?",
        "",
        "En büyük farklar [dB] (öngörü − ölçüm, kayıt ortalamalarının mutlak değerce en büyüğü). Eşikler: E6a",
        "0,3 / 0,1; E6b 0,5; E6c 0,5; zincir denetimi 0,2.",
        "",
        tool.table(
            [
                "Benzetilen zincir",
                "E6a: Γ / η",
                "E6b",
                "E6c",
                "Zincir denetimi",
                "22 dB'de M − İ, en küçük (ölçülen)",
            ],
            rows,
        ),
        "",
        "Planın kuralıyla verilen hükümler. “Adım 1'de görülüyor”: yankı radyoda ya da kablolarda, yükselteçsiz",
        "kayıtta da var. “Görülmüyor”: yükseltecin kendi belleği ya da yalnızca yükselteçle takılan bir parça.",
        "",
        tool.table(
            [
                "Benzetilen zincir",
                "Radyo tek başına [dB]",
                "E6b için en çok [dB]",
                "E6c kalırsa en çok [dB]",
                "E6a",
                "E6b",
                "E6c",
                "Zincir",
            ],
            verdict_rows,
        ),
        "",
        "## 4. Denetim",
        "",
        "Bütün hükümler planın her durum için yazdığıyla aynı."
        if not failures
        else "**Planla uyuşmayanlar:** " + "; ".join(failures),
        "",
        *(
            ["**Eksik durumlar:** " + ", ".join(k for k in CASES if k not in cases), ""]
            if len(cases) < len(CASES)
            else []
        ),
    ]
    return "\n".join(lines), failures


def leads_rows(leads: list[dict]) -> list[list[str]]:
    rows = {}
    for r in leads:
        if r["reference"] == "data" and r["one"] != "clip-6":
            continue
        text = f"{tool.number(r['mean_db'], sign=True)} ± {tool.number(r['se_db'])}"
        rows.setdefault((r["one"], r["two"], r["reference"]), []).append(text)
    return [
        [
            f"{tool.FAMILY_TEXT[one]} − {tool.FAMILY_TEXT[two]}",
            tool.REFERENCE_TEXT[name],
            *values,
        ]
        for (one, two, name), values in rows.items()
    ]


def rounded(value, digits: int = 4):
    """Floats of the stored file with ``digits`` decimals (dB values and levels)."""
    if isinstance(value, dict):
        return {k: v if k == "a_e" else rounded(v, digits) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [rounded(v, digits) for v in value]
    return round(value, digits) if isinstance(value, float) else value


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("results/c3/echo"))
    parser.add_argument("--only", help="cases, separated by commas; the others are kept")
    args = parser.parse_args(argv)
    settings, periods = settings_of(args.quick), 5
    store = args.out / "echo_dryrun.json"
    data = {"quick": args.quick, "settings": settings, "periods": periods, "cases": {}}
    todo = [k for k in CASES if args.only is None and (not args.quick or k in ("s2", "post0.2"))]
    if args.only is not None:
        todo = [k for k in args.only.split(",") if k]
        if set(todo) - CASES.keys():
            parser.error(f"cases are {', '.join(CASES)}")
        if store.exists():
            stored = json.loads(store.read_text(encoding="utf-8"))
            if stored["settings"] != settings:
                parser.error("the stored file has other settings; run every case")
            data = stored
    if todo:
        data["radios"] = radio_section(settings, periods)
    for case in todo:
        start = time.perf_counter()
        # The limit of the numerical echo is set for full records. In short ones the carrier leak of
        # the radio shifts it by more than that, however many draws there are; the tests cover them.
        draws = tool.TRIAL_DRAWS if case == "s2" and not args.quick else 0
        row = run_case(case, data["radios"], settings, periods, draws)
        data["cases"][case] = rounded(row)
        data["cases"] = {k: data["cases"][k] for k in CASES if k in data["cases"]}
        args.out.mkdir(parents=True, exist_ok=True)
        text = json.dumps(data, indent=None, separators=(",", ":"), allow_nan=False)
        store.write_text(text + "\n", encoding="utf-8")
        print(f"{case}: {time.perf_counter() - start:.0f} s", flush=True)
    text, failures = report(data)
    (args.out / "ECHO_DRYRUN.md").write_text(text, encoding="utf-8")
    print(f"wrote {args.out / 'ECHO_DRYRUN.md'}")
    for f in failures:
        print("  FAILED", f)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
