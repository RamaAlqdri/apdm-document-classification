"""Stage v0.1b: 5-fold cross-validation x 3 seeds, same models and settings as Fase 2.

    python -m src.crossval --jam 8      # the same, but stop cleanly after about 8 hours
    python -m src.crossval --siapkan    # only the inputs: data, OCR, features, folds
    python -m src.crossval --cepat      # one fold, 2 epochs: does it run, how long will it take
    python -m src.crossval              # everything; the same command resumes after a crash
    python -m src.crossval --analisis   # tables only, from the seeds that are complete
    python -m src.crossval --periksa    # self-check on synthetic data

What changes against the three random splits: every document is tested exactly once per
seed, and a fold trains on about 2,500 documents instead of 720. The numbers therefore do
NOT replace the 800-document results and are not comparable with Audebert et al.

Only the three engines that read the same JPGs are run. Near-duplicate pages always land in
the same fold, and never on both sides of the train/val cut.

Pausing: press Ctrl+C at any time, or use --jam. The same command continues later, also after
a reboot. Ctrl+C loses at most the page or the single model in progress; --jam loses nothing. OCR is by far the slowest part (about 40 h on
the 4 GB laptop, 31 of them EasyOCR), so its text is kept as one small file,
reports/cv5/teks_ocr.csv.gz; with that file in place OCR is never run again.
Training itself needs only data/processed (manifest.csv, fase2/citra384.npy,
fase2/sequences_<engine>.npy) and reports/cv5/lipatan.json, so those can be copied to
another machine without the images, FastText or OCR.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from importlib.util import find_spec
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats import t as student_t
from sklearn.model_selection import StratifiedGroupKFold
from torch.utils.data import Dataset

from . import compare as C
from . import datasets as DS
from . import experiment as EX
from . import ocr as OCR
from . import splits as S
from .config import CONFIG
from .eda import near_duplicates, thumbnail_vector
from .models import CNN1D, ImageBranch

K = 5
ENGINES = C.ENGINES
MIN_CORR = 0.98         # same threshold as the EDA, which found 12 pairs


def out_dir() -> Path:
    return CONFIG["root"] / "reports" / f"cv{K}"


def check_time(need_s: float = 0) -> None:
    """Stop between two units of work when the next one would pass the --jam limit."""
    if time.time() + need_s > float(os.environ.get("APDM_BERHENTI", "inf")):
        raise SystemExit("\nBatas waktu sesi tercapai. Semua yang selesai sudah tersimpan; "
                         "jalankan perintah yang sama lagi untuk melanjutkan.")


def need_gpu() -> None:
    if not torch.cuda.is_available():
        raise SystemExit("PyTorch tidak melihat GPU NVIDIA. Pasang ulang dengan "
                         "pip install -r requirements.txt, lalu ulangi perintah yang sama.")


def progress() -> str:
    """One line on where the run stands, printed whenever it starts or is paused."""
    n, stored = CONFIG["n_samples_expected"], (out_dir() / "teks_ocr.csv.gz").exists()
    pages = {e: n if stored else len([p for p in (CONFIG["ocr_dir"] / e).glob("*.json")
                                      if not p.name.startswith("_")]) for e in ENGINES}
    trained = sum(EX.output_path(name_of(m, f), s).exists()
                  for m in models() for f in range(K) for s in CONFIG["seeds"])
    return ("Kemajuan: OCR " + ", ".join(f"{e} {p}/{n}" for e, p in pages.items())
            + f" | model {trained}/{len(models()) * K * len(CONFIG['seeds'])}")


# --------------------------------------------------------------------------- #
# image cache: the transform is deterministic, so decode every JPG once

def image_cache(paths: list[str], every: int = 500) -> Path:
    """Pages as uint8 (N, size, size), exactly what Grayscale + Resize produce."""
    from PIL import Image

    size = CONFIG["image_size"]
    path = CONFIG["fase2_data"] / f"citra{size}.npy"
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".part.npy")
    arr = np.lib.format.open_memmap(tmp, mode="w+", dtype=np.uint8, shape=(len(paths), size, size))
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            arr[i] = np.asarray(im.convert("L").resize((size, size), Image.BILINEAR))
        if every and (i + 1) % every == 0:
            print(f"  citra {i + 1}/{len(paths)}", flush=True)
    arr.flush()
    arr._mmap.close()           # Windows cannot rename a mapped file
    tmp.replace(path)
    return path


class CachedImages(DS._MemmapBacked, Dataset):
    """Same tensors as ImageDataset + build_transform, without decoding the JPG."""

    def __init__(self, path: Path, y: np.ndarray, indices):
        self._open(path)
        self.y, self.indices = y, list(indices)
        self.mean = torch.tensor(CONFIG["imagenet_mean"]).view(3, 1, 1)
        self.std = torch.tensor(CONFIG["imagenet_std"]).view(3, 1, 1)

    def __len__(self) -> int:
        return len(self.indices)

    def __getitem__(self, i: int):
        row = self.indices[i]
        x = torch.from_numpy(np.array(self.arr[row])).float().div(255).expand(3, -1, -1)
        return (x - self.mean) / self.std, int(self.y[row])


# --------------------------------------------------------------------------- #
# folds

def duplicate_groups(cache: Path) -> np.ndarray:
    """Group id per document; near-identical pages share one."""
    from PIL import Image

    arr = np.load(cache, mmap_mode="r")
    thumbs = np.stack([thumbnail_vector(np.asarray(Image.fromarray(np.array(a)).resize((64, 64))))
                       for a in arr])
    pairs = near_duplicates(thumbs, MIN_CORR)
    i, j = ([p[k] for p in pairs] for k in (0, 1))
    n = len(thumbs)
    _, groups = connected_components(coo_matrix((np.ones(len(pairs)), (i, j)), shape=(n, n)),
                                     directed=False)
    print(f"  {len(pairs)} pasangan hampir kembar, dijaga tetap satu lipatan (EDA: 12)")
    return groups


def make_folds(labels: list[str], groups: np.ndarray, seed: int) -> list[dict]:
    """K grouped, stratified folds; val is a tenth of each training part."""
    y, groups, x = np.asarray(labels), np.asarray(groups), np.zeros(len(labels))
    folds = []
    outer = StratifiedGroupKFold(K, shuffle=True, random_state=seed)
    inner = StratifiedGroupKFold(round(1 / CONFIG["val_fraction"]), shuffle=True, random_state=seed)
    for fit, test in outer.split(x, y, groups):
        tr, va = next(inner.split(x[fit], y[fit], groups[fit]))
        folds.append({k: sorted(int(v) for v in part) for k, part in
                      (("train", fit[tr]), ("val", fit[va]), ("test", test))})
    return folds


def load_folds(labels: list[str], cache: Path) -> dict[int, list[dict]]:
    """Folds per seed, frozen on first use: cached model outputs depend on them."""
    path = out_dir() / "lipatan.json"
    mark = S.manifest_fingerprint(labels)
    if not path.exists():
        groups = duplicate_groups(cache)
        folds = {str(s): make_folds(labels, groups, s) for s in CONFIG["seeds"]}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"fingerprint": mark, "seeds": folds}), encoding="utf-8")
    d = json.loads(path.read_text(encoding="utf-8"))
    if d["fingerprint"] != mark:
        raise ValueError(f"manifest.csv berbeda dari yang dipakai saat {path.name} dibuat")
    return {int(s): f for s, f in d["seeds"].items()}


# --------------------------------------------------------------------------- #
# training

def name_of(model: str, fold: int, tag: str = f"cv{K}") -> str:
    return f"{tag}-l{fold + 1}-{model}"


def models() -> list[str]:
    return [EX.IMAGE, *map(EX.text_name, ENGINES)]


def train_one(model: str, fold: int, seed: int, split: dict, y: np.ndarray, cache: Path,
              tag: str = f"cv{K}", epochs: int | None = None,
              image_model=ImageBranch, **kwargs) -> dict:
    if model == EX.IMAGE:
        kind, size = "image", CONFIG["image_size"]
        build, blank = image_model, torch.zeros(1, 3, size, size)
        ds = lambda idx: CachedImages(cache, y, idx)
    else:
        kind, build = "text", CNN1D
        blank = torch.zeros(1, CONFIG["embedding_dim"], CONFIG["max_words"])
        seq = CONFIG["fase2_data"] / f"sequences_{model.removeprefix('TEXT-')}.npy"
        ds = lambda idx: DS.SequenceDataset(seq, y, idx)
    name = name_of(model, fold, tag)
    meta = EX.train_unimodal(name, seed, split, build, ds, blank, n_total=len(y),
                             epochs=CONFIG["epochs"][kind] if epochs is None else epochs, **kwargs)
    # the cached outputs are all that is used later; 60 checkpoints would take gigabytes
    (CONFIG["fase2_models"] / f"{name}_seed{seed}.pt").unlink(missing_ok=True)
    return meta


def train_all(folds: dict, y: np.ndarray, cache: Path, **kwargs) -> None:
    """Every model, one complete seed after the other. Finished models are skipped."""
    jobs = [(m, f, s) for s in folds for f in range(K) for m in models()]
    spent: dict[bool, list[float]] = {True: [], False: []}       # by "is IMAGE"
    for n, (m, f, s) in enumerate(jobs, 1):
        if not EX.output_path(name_of(m, f), s).exists():
            check_time(max(spent[m == EX.IMAGE], default=0))
        meta = train_one(m, f, s, folds[s][f], y, cache, **kwargs)
        spent[m == EX.IMAGE].append(meta["durasi_detik"])
        left = sum(np.mean(spent[j[0] == EX.IMAGE] or [0]) for j in jobs[n:]) / 3600
        print(f"[{n}/{len(jobs)}] seed {s} lipatan {f + 1} {m}: "
              + ("sudah ada" if meta["dari_cache"] else f"{meta['durasi_detik'] / 60:.1f} menit")
              + (f" | sisa sekitar {left:.1f} jam" if n >= len(models()) else ""), flush=True)


# --------------------------------------------------------------------------- #
# analysis

def corrected_test(d: np.ndarray, ratio: float) -> dict:
    """Corrected resampled t-test (Nadeau & Bengio 2003) on per-fold differences.

    Folds share training documents, so the plain t-test is too optimistic; the variance is
    inflated by n_test / n_train.
    """
    d = np.asarray(d, dtype=float)
    n, m = len(d), float(d.mean())
    se = float(np.sqrt((1 / n + ratio) * d.var(ddof=1)))
    half = student_t.ppf(0.975, n - 1) * se
    p = float(2 * student_t.sf(abs(m) / se, n - 1)) if se > 0 else float(m == 0)
    return {"selisih": m, "lo": m - half, "hi": m + half, "p": p, "n_lipatan": n,
            "lipatan_positif": int((d > 0).sum())}


def compare_folds(grid: pd.DataFrame, ratio: float) -> pd.DataFrame:
    """Every comparison the lecturer asked for, Holm-corrected within its family."""
    families = {
        "fusi vs IMAGE": [(o, r, o, "IMAGE") for o in ENGINES for r in C.RULES],
        "fusi vs TEXT": [(o, r, o, "TEXT") for o in ENGINES for r in C.RULES],
        "LATE vs CONCAT": [(o, "LATE", o, "CONCAT") for o in ENGINES],
        **{f"antar-mesin {m}": [(a, m, b, m) for a, b in combinations(ENGINES, 2)]
           for m in ("TEXT", *C.RULES)},
    }
    rows = []
    for metric in ("oa", "macro_f1"):
        w = grid.pivot_table(index=["seed", "lipatan"], columns=["ocr", "model"], values=metric)
        for fam, cells in families.items():
            part = [{"metrik": metric, "keluarga": fam, "ocr_a": oa, "model_a": ma, "ocr_b": ob,
                     "model_b": mb, **corrected_test((w[oa, ma] - w[ob, mb]).to_numpy(), ratio)}
                    for oa, ma, ob, mb in cells]
            for r, q in zip(part, EX.holm([r["p"] for r in part])):
                r["p_holm"], r["signifikan"] = float(q), bool(q < CONFIG["alpha"])
            rows += part
    return pd.DataFrame(rows)


def analyse(folds: dict, y: np.ndarray, ids: np.ndarray, classes: list[str],
            n_boot: int = C.N_BOOT, **head) -> pd.DataFrame | None:
    """Fuse, score and test every seed whose folds are all trained."""
    done = [s for s in folds if all(EX.output_path(name_of(m, f), s).exists()
                                    for f in range(K) for m in models())]
    print(f"seed lengkap: {done or 'belum ada'}")
    if not done:
        return None
    rows, preds, metas = [], {}, []
    for s in done:
        for f, split in enumerate(folds[s]):
            img = EX.load_outputs(name_of(EX.IMAGE, f), s)
            for ocr in ENGINES:
                txt = EX.load_outputs(name_of(EX.text_name(ocr), f), s)
                r, p = EX.evaluate_cell(img, txt, y, split, s, **head)
                rows += [{"ocr": ocr, "seed": s, "lipatan": f + 1, **x} for x in r]
                preds.setdefault((ocr, s), []).append(p)
                metas += [img["meta"], txt["meta"]]
    setups = {(m["micro_batch"], m["amp"]) for m in metas}
    if len(setups) > 1:
        print(f"PERINGATAN: model dilatih dengan setelan berbeda (micro-batch, AMP): {setups}. "
              "Latih semuanya di satu perangkat.")

    out = out_dir()
    out.mkdir(parents=True, exist_ok=True)
    pooled = {k: {m: np.concatenate([p[m] for p in v]) for m in (*C.MODELS, "y_true")}
              for k, v in preds.items()}
    order = {s: np.concatenate([f["test"] for f in folds[s]]) for s in done}
    df = C.to_frame(pooled, {s: ids[order[s]] for s in done})
    df.insert(3, "lipatan", np.concatenate(
        [np.repeat(np.arange(K) + 1, [len(f["test"]) for f in folds[s]]) for _, s in pooled]))
    df.to_csv(out / "prediksi_uji.csv.gz", index=False)

    grid = pd.DataFrame(rows)
    grid.to_csv(out / "grid_per_lipatan.csv", index=False)
    EX.summarize(grid).rename(columns={"n_seed": "n_lipatan"}).to_csv(
        out / "grid_ringkasan.csv", index=False)
    tables = C.run(df, classes, out, n_boot)
    # here all seeds test the same documents, so a t interval over seeds would only show
    # the partition noise; uji_antar_lipatan.csv holds the valid interval instead
    tables["gain_interval"].drop(columns=["t_lo", "t_hi"]).to_csv(
        out / "gain_interval.csv", index=False)
    every = [f for s in done for f in folds[s]]
    ratio = float(np.mean([len(f["test"]) / len(f["train"]) for f in every]))
    tests = compare_folds(grid, ratio)
    tests.to_csv(out / "uji_antar_lipatan.csv", index=False)

    g = tests.query("metrik == 'oa' and keluarga == 'fusi vs IMAGE'")
    print(f"\nKenaikan OA fusi atas IMAGE, {len(every)} lipatan (poin persen):")
    print(g.assign(**{c: (100 * g[c]).round(2) for c in ("selisih", "lo", "hi")})
          [["ocr_a", "model_a", "selisih", "lo", "hi", "p_holm", "signifikan"]]
          .to_string(index=False))
    print(f"\nsemua tabel ada di {out}")
    return tests


# --------------------------------------------------------------------------- #

def ocr_texts(manifest: pd.DataFrame) -> pd.DataFrame:
    """Text per document (rows in manifest order) and engine, OCR'd only if not stored."""
    path = out_dir() / "teks_ocr.csv.gz"
    ids = manifest["id"].tolist()
    if not path.exists():
        root, pages = CONFIG["root"], CONFIG["ocr_dir"]
        if not (find_spec("easyocr") and find_spec("pytesseract")):
            from .setup_env import pin_file
            pins = pin_file(CONFIG["data_interim"] / "constraints_ocr.txt")
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pytesseract==0.3.13",
                            "easyocr==1.7.2", "-c", str(pins)], check=True)
        tess = OCR.find_tesseract()
        if not tess:
            raise SystemExit("Tesseract belum terpasang: lihat RUNBOOK.md, lalu ulangi perintah ini.")
        for e in ("tesseract", "paddleocr", "easyocr"):          # cheapest first
            check_time()
            if e == "easyocr":
                need_gpu()          # days on a CPU, and nobody would notice
            print(f"\nOCR {e}")
            OCR.run_engine_subprocess(
                e, CONFIG["data_processed"] / "manifest.csv", pages, root, tesseract_cmd=tess,
                gpu=True, python=str(OCR.ensure_paddle_venv(root)) if e == "paddleocr" else None)
        check_time()
        version = json.loads((pages / "tesseract" / "_meta.json").read_text())["tesseract_binary"]
        if not version.startswith("5."):
            raise SystemExit(f"Tesseract {version}, padahal penelitian ini memakai 5.x. Hapus "
                             f"{pages / 'tesseract'}, pasang versi 5, lalu ulangi.")
        texts = {}
        for e in ENGINES:
            texts[e], missing = OCR.condition_texts(e, ids, [], pages)
            if missing:
                raise SystemExit(f"{e}: {len(missing)} halaman gagal, lihat {pages / e / '_errors.txt'}. "
                                 "Jalankan perintah yang sama untuk mencobanya lagi.")
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"id": ids, **texts}).to_csv(path, index=False, escapechar="\\")
        meta = {e: json.loads((pages / e / "_meta.json").read_text()) for e in ENGINES}
        (out_dir() / "ocr_meta.json").write_text(json.dumps(meta, indent=1))
        print(f"\nteks OCR disimpan ke {path}. Salin berkas ini ke tempat aman (mis. GDrive).")
    df = pd.read_csv(path, dtype=str, keep_default_na=False, escapechar="\\")
    if df["id"].tolist() != ids:
        raise ValueError(f"urutan dokumen di {path.name} berbeda dari manifest.csv")
    return df


def compare_with_old_ocr(texts: pd.DataFrame) -> pd.DataFrame | None:
    """How far a rerun of the OCR reproduces the text behind the published numbers.

    Only per-page word counts of the first run survive, so that is what is compared.
    """
    old = CONFIG["root"] / "reports" / "fase2" / "ocr_proksi_per_dokumen.csv"
    if not old.exists():
        return None
    w = pd.read_csv(old, dtype={"id": str}).pivot(index="id", columns="ocr", values="n_kata")
    rows = []
    for e in ENGINES:
        new = texts[e].map(lambda t: len(OCR.words(t))).to_numpy()
        ref = w[e].reindex(texts["id"]).to_numpy()
        rows.append({"ocr": e, "halaman_jumlah_kata_sama_persen": 100 * (new == ref).mean(),
                     "selisih_kata_median": float(np.median(np.abs(new - ref))),
                     "kata_median_lama": np.median(ref), "kata_median_baru": np.median(new)})
    out = pd.DataFrame(rows).round(2)
    out.to_csv(out_dir() / "cek_ocr_ulang.csv", index=False)
    print("\nteks OCR ulang dibanding run lama:\n" + out.to_string(index=False))
    return out


def build_inputs() -> None:
    """Everything the training reads, from an empty data folder. Resumable."""
    from . import text_features as TF

    root = CONFIG["data_processed"]
    if not (root / "manifest.csv").exists():
        from . import setup_env as SE
        from .data import prepare_dataset

        SE.adopt_kaggle_json()
        if not SE.kaggle_ready():
            raise SystemExit("Token Kaggle belum ada. kaggle.com -> Settings -> API -> Create New "
                             "Token, biarkan kaggle.json di folder Downloads, lalu ulangi.")
        print("mengunduh citra (3,3 GB) dan menyusun manifest")
        prepare_dataset()
    manifest = pd.read_csv(root / "manifest.csv", dtype={"id": str})
    assert len(manifest) == CONFIG["n_samples_expected"], len(manifest)
    if not all((CONFIG["fase2_data"] / f"sequences_{e}.npy").exists() for e in ENGINES):
        texts = ocr_texts(manifest)
        compare_with_old_ocr(texts)
        check_time()
        print("\nfitur teks (FastText: unduhan 4,2 GB sekali, RAM sekitar 15 GB)")
        TF.build_condition_sequences({e: texts[e].tolist() for e in ENGINES},
                                     TF.spacy_tokenizer(), TF.fasttext_embedder,
                                     CONFIG["fase2_data"])


def prepare() -> tuple[pd.DataFrame, np.ndarray, Path, dict]:
    """Check every input before anything long starts."""
    root = CONFIG["data_processed"]
    need = [root / "manifest.csv"] + [CONFIG["fase2_data"] / f"sequences_{e}.npy" for e in ENGINES]
    missing = [str(p) for p in need if not p.exists()]
    if missing:
        raise SystemExit("Berkas ini belum ada:\n  " + "\n  ".join(missing)
                         + "\nJalankan dulu: python -m src.crossval --siapkan")
    manifest = pd.read_csv(root / "manifest.csv", dtype={"id": str})
    y = DS.label_indices(manifest["kelas"].tolist())
    for p in need[1:]:
        n = len(np.load(p, mmap_mode="r"))
        assert n == len(y), f"{p.name}: {n} baris, manifest {len(y)}"
    print("menyiapkan citra dan lipatan (beberapa menit pada kali pertama)")
    cache = image_cache(manifest["path_citra"].tolist())
    return manifest, y, cache, load_folds(manifest["kelas"].tolist(), cache)


def quick_trial(folds: dict, y: np.ndarray, cache: Path, **kwargs) -> None:
    """Two epochs on one fold: proves the chain works and prices the full run."""
    seed, epochs = next(iter(folds)), 2
    split, cost = folds[seed][0], {}
    for m in models()[:2]:
        meta = train_one(m, 0, seed, split, y, cache, tag="cvuji", epochs=epochs, overwrite=True,
                         **kwargs)
        cost[m] = meta["durasi_detik"] / epochs
    a, b = (EX.load_outputs(name_of(m, 0, "cvuji"), seed) for m in models()[:2])
    EX.evaluate_cell(a, b, y, split, seed, head_epochs=2)
    old = pd.read_csv(CONFIG["fase2_reports"] / "unimodal_per_seed.csv")
    is_img = old["nama"] == EX.IMAGE
    ep = old.loc[is_img, "epochs_run"].mean(), old.loc[~is_img, "epochs_run"].mean()
    n = K * len(folds)
    sec = [c * e for c, e in zip(cost.values(), ep)]
    print(f"\nUji cepat berhasil di {meta['device']}. Angka akurasinya tidak berarti (2 epoch).")
    print(f"Perkiraan run penuh: {n * (sec[0] + len(ENGINES) * sec[1]) / 3600:.1f} jam untuk "
          f"{n * len(models())} model, bila jumlah epoch sama dengan run lama.")


def _self_check() -> None:
    import tempfile

    from PIL import Image

    from .models import build_transform

    class TinyImage(torch.nn.Module):        # MobileNetV2 has its own self-check
        def __init__(self):
            super().__init__()
            self.trunk = torch.nn.Conv2d(3, 4, 5, stride=4)
            self.classifier = torch.nn.Linear(4, 10)

        def features(self, x):
            return self.trunk(x).relu().mean((2, 3))

        def forward(self, x):
            return self.classifier(self.features(x))

    torch.set_num_threads(1)                 # tiny batches: threads only cost time
    rng, n = np.random.default_rng(0), 240
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        CONFIG.update(root=tmp, fase2_data=tmp / "d", fase2_models=tmp / "m",
                      fase2_reports=tmp / "r", data_raw=tmp, image_size=32, embedding_dim=6,
                      max_words=24, seeds=[1, 2], num_workers=0, micro_batch_size=None,
                      cnn1d={"n_layers": 2, "kernel_size": 3, "channels": 8, "pool_stride": 2})
        labels = [CONFIG["classes"][i % 10] for i in range(n)]
        y = DS.label_indices(labels)

        # odd-sized pages; pages 0, 7, 9 are the same page (different classes on purpose)
        paths = []
        for i in range(n):
            px = rng.integers(0, 256, (90 + i % 7, 61), dtype=np.uint8)
            if i in (7, 9):
                px = first
            first = px if i == 0 else first
            paths.append(str(tmp / f"{i}.png"))
            Image.fromarray(px).save(paths[-1])
        cache = image_cache(paths, every=0)

        # the cache must feed the network exactly what the JPG route feeds it
        slow, fast = DS.ImageDataset(paths, y, range(n), build_transform()), CachedImages(cache, y, range(n))
        assert all(torch.equal(slow[i][0], fast[i][0]) and slow[i][1] == fast[i][1]
                   for i in range(0, n, 11)), "cache citra berbeda dari transform asli"
        fast.close()

        folds = load_folds(labels, cache)
        assert load_folds(labels, cache) == folds            # frozen
        for s, fs in folds.items():
            assert sorted(sum((f["test"] for f in fs), [])) == list(range(n))   # tested once
            for f in fs:
                assert sorted(f["train"] + f["val"] + f["test"]) == list(range(n))
                part = {i: k for k in ("train", "val", "test") for i in f[k]}
                assert part[0] == part[7] == part[9], "halaman kembar terpisah"
                share = np.bincount(y[f["test"]], minlength=10) / len(f["test"])
                assert abs(share - 0.1).max() < 0.05, share
        assert folds[1] != folds[2]

        for j, e in enumerate(ENGINES):      # text that carries the label, better per engine
            seq = rng.normal(0, 1, (n, 24, 6)).astype(np.float16)
            seq[:, :, 0] += (y * (j + 1))[:, None]
            np.save(CONFIG["fase2_data"] / f"sequences_{e}.npy", seq)
        cpu = {"device": torch.device("cpu"), "verbose": False, "epochs": 1,
               "image_model": TinyImage}
        ids = np.array([f"d{i}" for i in range(n)])
        assert analyse(folds, y, ids, CONFIG["classes"]) is None     # nothing trained yet
        train_all({1: folds[1]}, y, cache, **cpu)
        stamp = {p: p.stat().st_mtime_ns for p in (tmp / "d" / "outputs").iterdir()}
        train_all(folds, y, cache, **cpu)                    # resumes, does not retrain
        assert all(p.stat().st_mtime_ns == t for p, t in stamp.items())
        assert not list((tmp / "m").glob("*.pt"))

        tests = analyse(folds, y, ids, CONFIG["classes"], n_boot=200, head_epochs=2)
        assert tests.groupby("metrik").size().eq(6 + 6 + 3 + 9).all() and (tests.n_lipatan == 10).all()
        d = pd.read_csv(out_dir() / "prediksi_uji.csv.gz")
        assert d.groupby(["ocr", "seed"])["id"].nunique().eq(n).all() and len(d) == 3 * 2 * n
        truth = dict(zip(ids, y))
        assert (d["y_true"] == d["id"].map(truth)).all()     # ids still match their labels
        g = pd.read_csv(out_dir() / "grid_per_lipatan.csv")
        one = d[(d.ocr == ENGINES[0]) & (d.seed == 2) & (d.lipatan == 3)]
        ref = g.query("ocr == @ENGINES[0] and seed == 2 and lipatan == 3 and model == 'LATE'")
        assert np.isclose((one["LATE"] == one["y_true"]).mean(), ref["oa"].iloc[0])

    # corrected test: ratio 0 is the ordinary paired t-test, a positive ratio is wider
    from scipy.stats import ttest_1samp
    x = rng.normal(0.02, 0.02, 15)
    plain, corr = corrected_test(x, 0.0), corrected_test(x, 0.25)
    assert np.isclose(plain["p"], ttest_1samp(x, 0).pvalue) and corr["p"] > plain["p"]
    assert corr["lo"] < plain["lo"] and corr["hi"] > plain["hi"]
    print("crossval self-check ok")


def execute(a: argparse.Namespace) -> None:
    if not a.analisis:
        build_inputs()
    manifest, y, cache, folds = prepare()
    f = folds[CONFIG["seeds"][0]][0]
    print(f"siap: {len(y)} dokumen, {K} lipatan x {len(folds)} seed, lipatan pertama "
          f"{len(f['train'])} latih / {len(f['val'])} validasi / {len(f['test'])} uji")
    if a.siapkan:
        return print("Persiapan selesai. Berikutnya: python -m src.crossval --cepat")
    if a.cepat:
        return quick_trial(folds, y, cache)
    if not a.analisis:
        need_gpu()
        train_all(folds, y, cache)
    analyse(folds, y, manifest["id"].to_numpy(), CONFIG["classes"])


def main() -> None:
    ap = argparse.ArgumentParser(description="Validasi silang 5 lipatan x 3 seed")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--siapkan", action="store_true", help="unduhan, OCR, fitur teks, lipatan")
    g.add_argument("--cepat", action="store_true", help="1 lipatan, 2 epoch, plus perkiraan durasi")
    g.add_argument("--analisis", action="store_true", help="tabel saja, tanpa training")
    g.add_argument("--periksa", action="store_true", help="self-check saja")
    ap.add_argument("--jam", type=float, help="berhenti rapi setelah sekian jam")
    a = ap.parse_args()
    if a.periksa:
        return _self_check()
    if a.jam:
        os.environ["APDM_BERHENTI"] = str(time.time() + a.jam * 3600)
    if CONFIG["quick"] or CONFIG["overwrite"]:
        raise SystemExit("Kosongkan variabel APDM_CEPAT dan APDM_TIMPA dulu.")
    print(progress())
    try:
        execute(a)
    except KeyboardInterrupt:
        raise SystemExit("\nDijeda. " + progress() + "\nJalankan perintah yang sama untuk "
                         "melanjutkan.") from None
    except SystemExit as e:
        if e.code:
            print(progress())
        raise


if __name__ == "__main__":
    main()
