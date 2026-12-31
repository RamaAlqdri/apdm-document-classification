"""Follow-up analysis asked for by the lecturer: is fusion really better than its
unimodal baselines, for which classes, and why does the gain not track text accuracy?

    python -m src.compare             # uses the cached model outputs, no encoder training
    python -m src.compare --periksa   # self-check on synthetic predictions

The first run needs the .npz cache in data/processed/fase2/outputs/ and stores the test
predictions in reports/fase2/prediksi_uji.csv.gz. That file is small, and once it exists
every table below can be rebuilt from it on any machine, without dataset or GPU.

QS-OCR text was read from other images (the original TIFs), so it is a reference row
only: the tests here cover the three engines that read the same JPGs (ENGINES).
"""

from __future__ import annotations

import argparse
import ast
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student_t
from sklearn.metrics import precision_recall_fscore_support

from .config import CONFIG
from .experiment import holm, mcnemar

MODELS = ["IMAGE", "TEXT", "LATE", "CONCAT", "ORACLE"]
RULES = ["LATE", "CONCAT"]
REFERENCE = "qs-ocr"
ENGINES = [c for c in CONFIG["ocr_conditions"] if c != REFERENCE]
N_BOOT = 10_000

# Lim et al. (2024), github.com/gordon-lim/tobacco3482-mistakes. Optional: put the file
# here to also score against their relabelling. The repo does not document the columns;
# "New Labels" is read as the set of acceptable labels, empty = no valid class.
CLEAN_LABELS = CONFIG["data_raw"] / "tobacco3482_multi_labels.csv"


# --------------------------------------------------------------------------- #
# predictions on disk

def to_frame(preds: dict, ids_by_seed: dict | None = None) -> pd.DataFrame:
    """{(ocr, seed): {model: pred, "y_true": y}} -> one row per ocr x seed x document."""
    parts = []
    for (ocr, seed), p in preds.items():
        part = pd.DataFrame({"ocr": ocr, "seed": seed, "y_true": p["y_true"],
                             **{m: p[m] for m in MODELS}})
        part.insert(2, "id", ids_by_seed[seed] if ids_by_seed else np.arange(len(part)))
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def from_cache() -> pd.DataFrame:
    """Rebuild every test prediction from the cached outputs (retrains only the small
    CONCAT heads, seconds on CPU) and check it against the published grid."""
    from . import datasets as DS
    from . import experiment as EX
    from . import splits as S

    manifest = pd.read_csv(CONFIG["data_processed"] / "manifest.csv", dtype={"id": str})
    labels, seeds = manifest["kelas"].tolist(), CONFIG["seeds"]
    splits = {s: S.load_split(s, labels) for s in seeds}
    grid, preds = EX.run_grid(DS.label_indices(labels), splits, CONFIG["ocr_conditions"], seeds)
    ids = manifest["id"].to_numpy()
    df = to_frame(preds, {s: ids[np.asarray(splits[s]["test"])] for s in seeds})

    old = CONFIG["fase2_reports"] / "grid_per_seed.csv"
    if old.exists():
        key = ["ocr", "seed", "model"]
        d = grid.merge(pd.read_csv(old), on=key, suffixes=("", "_lama"))
        gap = (d["oa"] - d["oa_lama"]).abs().max()
        print(f"selisih OA terbesar terhadap grid_per_seed.csv: {gap:.6f}")
        if gap > 1e-9:
            print("PERINGATAN: prediksi tidak identik dengan hasil yang sudah dilaporkan. "
                  "Laporkan ini sebelum angka barunya dipakai.")
    return df


# --------------------------------------------------------------------------- #
# the four analyses

def per_class(df: pd.DataFrame, classes: list[str]) -> pd.DataFrame:
    """Precision, recall and F1 for every model, class, OCR condition and seed."""
    rows = []
    for (ocr, seed), g in df.groupby(["ocr", "seed"], sort=False):
        for m in MODELS:
            p, r, f, n = precision_recall_fscore_support(
                g["y_true"], g[m], labels=range(len(classes)), zero_division=0)
            rows.append(pd.DataFrame({"ocr": ocr, "seed": seed, "model": m, "kelas": classes,
                                      "precision": p, "recall": r, "f1": f, "n_uji": n}))
    return pd.concat(rows, ignore_index=True)


def mean_over_seeds(table: pd.DataFrame, by: list[str], values: list[str]) -> pd.DataFrame:
    """Mean and population SD over seeds, as in every other Fase 2 table."""
    g = table.groupby(by, sort=False)[values]
    return g.mean().join(g.std(ddof=0), rsuffix="_sd").reset_index()


def _paired(df: pd.DataFrame, family: list[tuple]) -> pd.DataFrame:
    """McNemar on every (ocr_a, model_a, ocr_b, model_b), Holm-corrected within a seed."""
    rows = []
    for seed, g in df.groupby("seed", sort=False):
        cell = {ocr: x.reset_index(drop=True) for ocr, x in g.groupby("ocr", sort=False)}
        fam = []
        for oa, ma, ob, mb in family:
            a, b = cell[oa], cell[ob]
            assert a["id"].equals(b["id"]), "set uji berbeda antar-kondisi"
            y = a["y_true"].to_numpy()
            pa, pb = a[ma].to_numpy(), b[mb].to_numpy()
            fam.append({"seed": seed, "ocr_a": oa, "model_a": ma, "ocr_b": ob, "model_b": mb,
                        "selisih_oa": float((pa == y).mean() - (pb == y).mean()),
                        **mcnemar(y, pa, pb)})
        for r, q in zip(fam, holm([r["p"] for r in fam])):
            r["p_holm"], r["signifikan"] = float(q), bool(q < CONFIG["alpha"])
        rows += fam
    return pd.DataFrame(rows)


def fusion_vs_baseline(df: pd.DataFrame, baseline: str) -> pd.DataFrame:
    """Both fusion rules on every engine against one baseline: six tests per seed."""
    return _paired(df, [(o, r, o, baseline) for o in ENGINES for r in RULES])


def between_engines(df: pd.DataFrame, model: str) -> pd.DataFrame:
    """The three engines that read the same images, against each other."""
    return _paired(df, [(a, model, b, model) for a, b in combinations(ENGINES, 2)])


def bootstrap_gain(y: np.ndarray, new: np.ndarray, base: np.ndarray, k: int,
                   n_boot: int = N_BOOT, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Bootstrap draws of the OA and macro-F1 difference, resampling documents in pairs.

    Resampling n documents is a multinomial draw over the distinct (y, new, base)
    combinations, which is exact and avoids n_boot passes over the documents.
    """
    cells, count = np.unique(np.stack([y, new, base]), axis=1, return_counts=True)
    n = count.sum()
    draws = np.random.default_rng(seed).multinomial(n, count / n, size=n_boot)
    cy, eye = cells[0], np.eye(k)

    def macro_f1(pred):
        tp = draws @ (eye[cy] * eye[pred])
        size = draws @ eye[cy] + draws @ eye[pred]
        return np.divide(2 * tp, size, out=np.zeros_like(tp, dtype=float), where=size > 0).mean(1)

    d_oa = draws @ ((cells[1] == cy).astype(float) - (cells[2] == cy)) / n
    return d_oa, macro_f1(cells[1]) - macro_f1(cells[2])


def gain_intervals(df: pd.DataFrame, k: int, n_boot: int = N_BOOT) -> pd.DataFrame:
    """Mean gain over the seeds with two 95% intervals that answer different questions.

    boot: documents resampled, trained models fixed -> uncertainty from the test sample.
    t:    spread of the per-seed gains -> also covers split and training randomness, but
          with 3 seeds it has 2 degrees of freedom, and it ignores that test sets overlap.
    """
    rows = []
    for ocr, g in df.groupby("ocr", sort=False):
        for rule in RULES:
            for base in ("IMAGE", "TEXT"):
                point, boot = [], []
                for s, x in g.groupby("seed", sort=False):
                    y, a, b = (x[c].to_numpy() for c in ("y_true", rule, base))
                    point.append((a == y).mean() - (b == y).mean())
                    boot.append(bootstrap_gain(y, a, b, k, n_boot, seed=int(s)))
                oa, f1 = (np.mean([b[i] for b in boot], axis=0) for i in (0, 1))
                m, n = float(np.mean(point)), len(point)
                half = (student_t.ppf(0.975, n - 1) * np.std(point, ddof=1) / n ** 0.5
                        if n > 1 else np.nan)
                lo, hi = np.percentile(oa, [2.5, 97.5])
                flo, fhi = np.percentile(f1, [2.5, 97.5])
                rows.append({"ocr": ocr, "fusi": rule, "baseline": base, "n_seed": n,
                             "gain_oa": m, "boot_lo": lo, "boot_hi": hi,
                             "t_lo": m - half, "t_hi": m + half,
                             "f1_boot_lo": flo, "f1_boot_hi": fhi})
    return pd.DataFrame(rows)


def overlap(df: pd.DataFrame, classes: list[str]) -> pd.DataFrame:
    """Who is right, text or image, and what each fusion rule does with it.

    The gain over IMAGE is exactly what the rule adds where IMAGE was wrong minus what
    it breaks where IMAGE was right, so these shares explain the gain; TEXT accuracy
    alone does not. Shares are of the test documents in the row; "(semua)" = all classes.
    """
    rows = []
    for (ocr, seed), g in df.groupby(["ocr", "seed"], sort=False):
        for name in ["(semua)", *classes]:
            x = g if name == "(semua)" else g[g["y_true"] == classes.index(name)]
            y = x["y_true"].to_numpy()
            ok = {m: x[m].to_numpy() == y for m in ("IMAGE", "TEXT", *RULES)}
            i, t = ok["IMAGE"], ok["TEXT"]
            row = {"ocr": ocr, "seed": seed, "kelas": name, "n_uji": len(x),
                   "keduanya_benar": (i & t).mean(), "hanya_citra": (i & ~t).mean(),
                   "hanya_teks": (~i & t).mean(), "keduanya_salah": (~i & ~t).mean()}
            for r in RULES:
                f = ok[r]
                row |= {f"{r}_dapat_teks_benar": (~i & t & f).mean(),
                        f"{r}_dapat_keduanya_salah": (~i & ~t & f).mean(),
                        f"{r}_rusak_teks_salah": (i & ~t & ~f).mean(),
                        f"{r}_rusak_keduanya_benar": (i & t & ~f).mean(),
                        f"{r}_gain": f.mean() - i.mean()}
            rows.append(row)
    return pd.DataFrame(rows)


def clean_label_scores(df: pd.DataFrame, classes: list[str], path: Path) -> pd.DataFrame:
    """OA when a prediction counts as right if it is any label the relabelling accepts."""
    lab = pd.read_csv(path)
    index = {c.lower(): i for i, c in enumerate(classes)}
    accepted = {}
    for name, new in zip(lab["Filename"], lab["New Labels"]):
        names = [str(v).strip().lower() for v in ast.literal_eval(new)]
        unknown = set(names) - set(index)
        assert not unknown, f"label tidak dikenal di {path.name}: {unknown}"
        accepted[Path(name).stem] = {index[v] for v in names}
    sets = df["id"].astype(str).map(accepted)
    print(f"label bersih: {df.loc[sets.isna(), 'id'].nunique()} dokumen tanpa anotasi, "
          f"{df.loc[sets.map(lambda s: s == set()), 'id'].nunique()} tanpa kelas sah (dilewati)")
    keep = sets.map(lambda s: isinstance(s, set) and len(s) > 0)
    d, sets = df[keep], sets[keep]
    out = d[["ocr", "seed"]].copy()
    for m in MODELS[:-1]:
        out[m] = [p in s for p, s in zip(d[m], sets)]
        out[f"{m}_label_asli"] = d[m] == d["y_true"]
    return out.groupby(["ocr", "seed"], sort=False).mean().reset_index()


# --------------------------------------------------------------------------- #

def run(df: pd.DataFrame, classes: list[str], out: Path, n_boot: int = N_BOOT) -> dict:
    """Every table, written to `out`. Returns them by file name."""
    pc, ov = per_class(df, classes), overlap(df, classes)
    share = [c for c in ov if c not in ("ocr", "seed", "kelas", "n_uji")]
    tables = {
        "per_kelas_per_seed": pc,
        "per_kelas_rerata": mean_over_seeds(pc, ["ocr", "model", "kelas"],
                                            ["precision", "recall", "f1"]),
        "uji_fusi_vs_image": fusion_vs_baseline(df, "IMAGE"),
        "uji_fusi_vs_text": fusion_vs_baseline(df, "TEXT"),
        "uji_antar_mesin": pd.concat(
            [between_engines(df, m).assign(model=m) for m in ("TEXT", *RULES)]),
        "gain_interval": gain_intervals(df, len(classes), n_boot),
        "tumpang_tindih_per_seed": ov,
        "tumpang_tindih_rerata": mean_over_seeds(ov, ["ocr", "kelas"], share),
    }
    if CLEAN_LABELS.exists():
        tables["label_bersih"] = clean_label_scores(df, classes, CLEAN_LABELS)
    for name, tab in tables.items():
        tab.to_csv(out / f"{name}.csv", index=False)
    return tables


def _self_check() -> None:
    import tempfile

    rng = np.random.default_rng(0)
    classes, n = ["a", "b", "c"], 600
    preds = {}
    for seed in (1, 2, 3):
        y = rng.integers(0, 3, n)
        img = np.where(rng.random(n) < 0.8, y, (y + 1) % 3)
        for ocr in CONFIG["ocr_conditions"]:
            txt = np.where(rng.random(n) < 0.7, y, (y + 2) % 3)
            both = (img == y) | (txt == y)
            late = np.where(both & (rng.random(n) < 0.95), y, img)
            preds[(ocr, seed)] = {"y_true": y, "IMAGE": img, "TEXT": txt, "LATE": late,
                                  "CONCAT": img.copy(), "ORACLE": np.where(both, y, img)}
    df = to_frame(preds)

    with tempfile.TemporaryDirectory() as tmp:
        tab = run(df, classes, Path(tmp), n_boot=2000)
        # the stored predictions must give back exactly the same analysis
        df.to_csv(Path(tmp) / "p.csv.gz", index=False)
        again = pd.read_csv(Path(tmp) / "p.csv.gz")
        assert overlap(again, classes).equals(tab["tumpang_tindih_per_seed"])
        lab = Path(tmp) / "lab.csv"
        first = df[(df.ocr == ENGINES[0]) & (df.seed == 1)]
        pd.DataFrame({"Filename": [f"{i}.jpg" for i in first["id"]],
                      "New Labels": ["[]" if i == 0 else str([classes[v]])
                                     for i, v in zip(first["id"], first["y_true"])]}
                     ).to_csv(lab, index=False)
        c = clean_label_scores(first.assign(id=first["id"].astype(str)), classes, lab).iloc[0]
        assert c["IMAGE"] == c["IMAGE_label_asli"]      # same labels -> same accuracy

    ov = tab["tumpang_tindih_per_seed"]
    four = ov[["keduanya_benar", "hanya_citra", "hanya_teks", "keduanya_salah"]].sum(axis=1)
    assert np.allclose(four, 1)
    for r in RULES:             # the decomposition has to add up to the gain itself
        parts = (ov[f"{r}_dapat_teks_benar"] + ov[f"{r}_dapat_keduanya_salah"]
                 - ov[f"{r}_rusak_teks_salah"] - ov[f"{r}_rusak_keduanya_benar"])
        assert np.allclose(parts, ov[f"{r}_gain"])

    v = tab["uji_fusi_vs_image"]
    assert v.groupby("seed").size().eq(len(ENGINES) * 2).all() and REFERENCE not in set(v.ocr_a)
    assert v[v.model_a == "LATE"]["signifikan"].all()        # a real gain is found
    assert not v[v.model_a == "CONCAT"]["signifikan"].any()  # a copy of IMAGE is not

    gi = tab["gain_interval"].query("baseline == 'IMAGE'").set_index(["ocr", "fusi"])
    assert (gi.xs("LATE", level="fusi")["boot_lo"] > 0).all()
    assert np.allclose(gi.xs("CONCAT", level="fusi")[["gain_oa", "boot_lo", "boot_hi"]], 0)

    # multinomial bootstrap against the closed-form SE of a paired difference
    p = preds[(ENGINES[0], 1)]
    d = (p["LATE"] == p["y_true"]).astype(float) - (p["IMAGE"] == p["y_true"])
    oa, f1 = bootstrap_gain(p["y_true"], p["LATE"], p["IMAGE"], 3, 20_000)
    assert abs(oa.mean() - d.mean()) < 1e-3
    assert abs(oa.std() - d.std() / n ** 0.5) < 5e-4
    from sklearn.metrics import f1_score
    ref = (f1_score(p["y_true"], p["LATE"], average="macro")
           - f1_score(p["y_true"], p["IMAGE"], average="macro"))
    assert abs(f1.mean() - ref) < 3e-3, (f1.mean(), ref)
    print("compare self-check ok")


def analyse() -> dict:
    """The whole analysis on the project's own files; also called from the notebook."""
    out = CONFIG["fase2_reports"]
    out.mkdir(parents=True, exist_ok=True)
    stored = out / "prediksi_uji.csv.gz"
    if stored.exists():
        print(f"memakai {stored.name}")
        df = pd.read_csv(stored, dtype={"id": str})
    else:
        df = from_cache()
        df.to_csv(stored, index=False)
    tables = run(df, CONFIG["classes"], out)
    print("\nFusi terhadap IMAGE (poin persen):")
    g = tables["gain_interval"].query("baseline == 'IMAGE'").set_index(["ocr", "fusi"])
    print((100 * g[["gain_oa", "boot_lo", "boot_hi", "t_lo", "t_hi"]]).round(2).to_string())
    print("\nseed signifikan (McNemar + Holm):")
    print(tables["uji_fusi_vs_image"].groupby(["ocr_a", "model_a"], sort=False)["signifikan"]
          .agg(["sum", "size"]).to_string())
    print(f"\n{len(tables)} tabel dan {stored.name} ditulis ke {out}")
    return tables


def main() -> None:
    ap = argparse.ArgumentParser(description="Analisis lanjutan v0.1a (tanpa training encoder)")
    ap.add_argument("--periksa", action="store_true", help="hanya self-check")
    _self_check() if ap.parse_args().periksa else analyse()


if __name__ == "__main__":
    main()
