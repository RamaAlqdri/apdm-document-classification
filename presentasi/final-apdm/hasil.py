"""Every numeric table (tabel/*.tex) and result figure (gambar/grafik-*.pdf) shared by
the final report and the slides, built from the stored result files only.

    venv/bin/python presentasi/final-apdm/hasil.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import t

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parents[1] / "reports"
DATA = REPORTS / "fase2"
ENGINES = {"tesseract": ("Tesseract-JPG", "#f47230", "s"), "easyocr": ("EasyOCR", "#00b894", "^"),
           "paddleocr": ("PaddleOCR", "#257de0", "o")}
NAMES = {k: v[0] for k, v in ENGINES.items()} | {"qs-ocr": "QS-OCR (acuan)"}
PAIRS = [("tesseract", "easyocr"), ("easyocr", "paddleocr"), ("tesseract", "paddleocr")]
SEEDS = (42, 43, 44)


def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "$-$")


def table(name, cols, head, rows, ref_last=True):
    """rows: lists of cells; a plain string is a group title. ref_last rules off the last row."""
    body = [r"\multicolumn{%d}{@{}l}{\textit{%s}}" % (len(head), r) if isinstance(r, str)
            else " & ".join(r) for r in rows]
    if ref_last:
        body[-1] = r"\midrule" + "\n" + body[-1]
    heads = " & ".join(r"\textbf{%s}" % h if h else "" for h in head)
    (HERE / "tabel" / f"{name}.tex").write_text(
        r"\begin{tabularx}{\linewidth}{@{}%s@{}}" % cols + "\n\\toprule\n" + heads + r"\\\midrule" + "\n"
        + "\\\\\n".join(body) + "\\\\\n\\bottomrule\\end{tabularx}\n")


def holm(p):
    order, out, top = sorted(range(len(p)), key=p.__getitem__), [0.0] * len(p), 0.0
    for i, k in enumerate(order):
        top = max(top, min(1.0, (len(p) - i) * p[k]))
        out[k] = top
    return out


assert holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]

raw = pd.read_csv(DATA / "grid_per_seed.csv")
grid = raw.pivot_table(index=["ocr", "seed"], columns="model", values="oa") * 100
mean = grid.groupby("ocr").mean()


def pm(metric, ocr, model):
    v = raw.query("ocr == @ocr and model == @model")[metric] * 100
    return f"{num(v.mean())} $\\pm$ {num(v.std(ddof=0))}"


models = ["TEXT", "LATE", "CONCAT", "ORACLE"]
table("text", "Yrr", ["Kondisi OCR", r"OA (\%)", r"Macro-F1 (\%)"],
      [[n, pm("oa", k, "TEXT"), pm("macro_f1", k, "TEXT")] for k, n in NAMES.items()])
for name, metric in (("oa", "oa"), ("f1", "macro_f1")):
    table(name, "Yrrrr", ["Kondisi OCR", *models],
          [[n, *(pm(metric, k, m) for m in models)] for k, n in NAMES.items()])
table("gain", "Yrrrr", ["Kondisi OCR", "OA TEXT", "Kenaikan LATE", "Kenaikan CONCAT", "Potensi"],
      [[n, num(mean.TEXT[k]), *(num(mean[m][k] - mean.IMAGE[k]) for m in models[1:])]
       for k, n in NAMES.items()])
table("seed", "Yrrrrrr", ["Kondisi OCR", "Seed", "TEXT", "IMAGE", "LATE", "CONCAT", "ORACLE"],
      [[n if s == 42 else "", str(s), *(num(grid.loc[(k, s), m]) for m in ["TEXT", "IMAGE", *models[1:]])]
       for k, n in NAMES.items() for s in SEEDS], ref_last=False)


def interval(key, rule):
    g = (grid.loc[key, rule] - grid.loc[key, "IMAGE"]).to_numpy()
    return g, g.mean(), t.ppf(0.975, len(g) - 1) * g.std(ddof=1) / len(g) ** 0.5


rows = []
for k, n in list(NAMES.items())[:3]:
    cells = [n]
    for r in ("LATE", "CONCAT"):
        _, m, h = interval(k, r)
        cells += [num(m), f"[{num(m - h)}; {num(m + h)}]"]
    rows.append(cells)
table("selang", "Yrrrr", ["Mesin OCR", "LATE", r"Selang 95\%", "CONCAT", r"Selang 95\%"], rows, False)

h1 = pd.read_csv(DATA / "uji_h1_mcnemar_antar_ocr.csv")
rows = []
for m in ("TEXT", "LATE", "CONCAT"):
    rows.append(m)
    adj = {}
    for s in SEEDS:
        q = h1.query("seed == @s and model == @m")
        p = [q[(q.a.isin(ab)) & (q.b.isin(ab))].p.item() for ab in PAIRS]
        for ab, v in zip(PAIRS, holm(p)):
            adj[ab, s] = v
    for a, b in PAIRS:
        d = grid.loc[b, m] - grid.loc[a, m]
        assert (d > 0).all()  # the table note says every difference is positive
        rows.append([f"{NAMES[b]} dan {NAMES[a]}", num(d.mean()),
                     *("$<$0,001" if adj[(a, b), s] < 0.001 else num(adj[(a, b), s], 3)
                       + ("" if adj[(a, b), s] < 0.05 else "*") for s in SEEDS)])
table("mesin", "Yrrrr", ["Pasangan", "Selisih", "Seed 42", "Seed 43", "Seed 44"], rows, False)
table("mesin-text", "Yrrrr", ["Pasangan", "Selisih", "Seed 42", "Seed 43", "Seed 44"], rows[1:4], False)

h3 = pd.read_csv(DATA / "uji_h3_mcnemar_late_vs_concat.csv")
win = {k: [] for k in ENGINES}
for s in SEEDS:
    q = h3[h3.seed == s].set_index("ocr").loc[list(ENGINES)]
    for k, p in zip(ENGINES, holm(q.p.tolist())):
        best = "LATE" if q.oa_a[k] > q.oa_b[k] else "CONCAT"
        win[k].append(best if p < 0.05 else "Tidak signifikan")
table("mcnemar", "Yrrr", ["Mesin OCR", "Seed 42", "Seed 43", "Seed 44"],
      [[NAMES[k], *v] for k, v in win.items()], False)

f1 = pd.read_csv(DATA / "f1_per_kelas_text.csv", index_col=0) * 100
spread = f1[list(ENGINES)].max(axis=1) - f1[list(ENGINES)].min(axis=1)
table("kelas", "Yrrrrr", ["Kelas", "Tesseract-JPG", "EasyOCR", "PaddleOCR", "Rentang", "QS-OCR (acuan)"],
      [[c, *(num(f1.loc[c, k]) for k in ENGINES), num(spread[c]), num(f1.loc[c, "qs-ocr"])]
       for c in f1.index], False)

d = pd.read_csv(DATA / "uji_lanjutan_selisih.csv").groupby("ocr").mean(numeric_only=True) * 100
for name, gone, base in (("pengganti-teks", "teks", "IMAGE"), ("pengganti-citra", "citra", "TEXT")):
    table(name, "Yrrrr", ["Kondisi OCR", "CONCAT kosong", "CONCAT rerata", "LATE kosong", "LATE rerata"],
          [[n, *(num(d.loc[k, f"{r}_tanpa_{gone}_{s}-{base}"]) for r in ("CONCAT", "LATE")
                 for s in ("kosong", "rerata"))] for k, n in NAMES.items()])

# end-to-end replication (Fase 1) next to Table 3 of Audebert et al.
rep = pd.read_csv(REPORTS / "tabel_utama.csv", index_col=0) * 100
paper = {"Advertisement": (60, 94, 93), "Email": (96, 96, 98), "Form": (76, 85, 88),
         "Letter": (71, 83, 86), "Memo": (79, 90, 90), "News": (67, 89, 90), "Note": (62, 83, 85),
         "Report": (43, 61, 71), "Resume": (97, 80, 96), "Scientific": (57, 62, 68)}
table("replikasi", "Yrrrrrr", ["Kelas (F1)", "TEXT", "IMAGE", "Fusi", "TEXT (acuan)", "IMAGE (acuan)", "Fusi (acuan)"],
      [[c, *(num(rep.loc[c, m], 1) for m in ("TEXT", "IMAGE", "FUSION")), *map(str, v)]
       for c, v in paper.items()]
      + [["OA", *(num(rep.loc["-- OA --", m], 1) for m in ("TEXT", "IMAGE", "FUSION")), "73,8", "84,5", "87,8"]])

note = pd.read_csv(DATA / "uji_lanjutan_porsi_note.csv").groupby("ocr").mean() * 100
table("note", "Yrrrr", ["Kondisi OCR", "Teks lengkap", "Teks kosong", "Head dilatih ulang", "Rerata latih"],
      [[n, *(num(note.loc[k, c]) for c in ("CONCAT", "CONCAT_tanpa_teks", "CONCAT_nonkosong_tanpa_teks",
                                           "CONCAT_tanpa_teks_rerata"))] for k, n in NAMES.items()])

INK, MUTED = "#24334C", "#566176"
plt.rcParams.update({"font.family": ["Arial", "sans-serif"], "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK, "pdf.fonttype": 42})


def clean(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#b0b0b0")
    ax.tick_params(length=0)
    ax.grid(axis="x", color="#dfe4ea", lw=0.7)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.tight_layout(pad=0.4, w_pad=1.5)
    fig.savefig(HERE / "gambar" / f"grafik-{name}.pdf", transparent=True)
    fig.savefig(HERE / "gambar" / f"grafik-{name}.png", dpi=200, facecolor="white")


fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.3), sharex=True, sharey=True)
for ax, rule in zip(axes, ("LATE", "CONCAT")):
    for row, (k, (_, color, mark)) in enumerate(ENGINES.items()):
        g, m, h = interval(k, rule)
        ax.plot([m - h, m + h], [row, row], color=color, lw=2)
        ax.scatter(g, [row - 0.26] * 3, s=20, facecolor="white", edgecolor=color, marker=mark, zorder=3)
        ax.scatter(m, row, s=48, color=color, marker=mark, zorder=4)
        ax.text(m, row + 0.17, num(m), ha="center", va="bottom", fontsize=9)
    clean(ax)
    ax.axvline(0, color=INK, lw=1)
    ax.set_title(rule, fontsize=10.5, fontweight="bold")
    ax.set_ylim(-0.6, 2.6)
axes[0].set_yticks(range(3), [v[0] for v in ENGINES.values()])
fig.supxlabel("Kenaikan OA atas IMAGE (poin persentase)", fontsize=10, y=0.03)
save(fig, "kenaikan")

order = spread.sort_values().index
fig, ax = plt.subplots(figsize=(6.4, 3.1))
ax.hlines(range(10), f1.loc[order, list(ENGINES)].min(axis=1), f1.loc[order, list(ENGINES)].max(axis=1),
          color="#c3cad3", lw=1.5, zorder=1)
for k, (name, color, mark) in ENGINES.items():
    ax.scatter(f1.loc[order, k], range(10), s=44, color=color, marker=mark, label=name, zorder=3,
               edgecolor="white", lw=0.6)
clean(ax)
ax.set_yticks(range(10), order)
ax.set_xlabel("F1 cabang teks (%), rerata tiga seed")
ax.legend(loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=3, frameon=False, handletextpad=0.2)
save(fig, "kelas")

