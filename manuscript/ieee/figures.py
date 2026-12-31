"""Result figures of the IEEE manuscript, drawn from the stored Fase 2 tables only.

    venv/bin/python manuscript/ieee/figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import t

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "reports" / "fase2"
# one colour and marker per engine, the same in every figure
ENGINES = {"tesseract": ("Tesseract-JPG", "#f47230", "s"),
           "easyocr": ("EasyOCR", "#00b894", "^"),
           "paddleocr": ("PaddleOCR", "#257de0", "o")}
INK, MUTED = "#191919", "#666666"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times"],
                     "mathtext.fontset": "stix", "font.size": 8, "axes.edgecolor": "#b0b0b0",
                     "axes.labelcolor": INK, "text.color": INK, "xtick.color": MUTED,
                     "ytick.color": INK, "pdf.fonttype": 42})


def clean(ax, zero=True):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis="x", color="#e8e8e8", lw=0.6)
    ax.set_axisbelow(True)
    if zero:
        ax.axvline(0, color=INK, lw=0.8)


grid = pd.read_csv(DATA / "grid_per_seed.csv").pivot_table(
    index=["ocr", "seed"], columns="model", values="oa") * 100

# Fig. gain: every seed, the mean and its t interval
fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.75), sharex=True, sharey=True)
for ax, rule in zip(axes, ("LATE", "CONCAT")):
    for row, (key, (name, color, mark)) in enumerate(ENGINES.items()):
        g = (grid.loc[key, rule] - grid.loc[key, "IMAGE"]).to_numpy()
        half = t.ppf(0.975, len(g) - 1) * g.std(ddof=1) / len(g) ** 0.5
        ax.plot([g.mean() - half, g.mean() + half], [row, row], color=color, lw=1.6)
        ax.scatter(g, [row - 0.24] * len(g), s=9, facecolor="white", edgecolor=color,
                   lw=0.8, marker=mark, zorder=3)
        ax.scatter(g.mean(), row, s=30, color=color, marker=mark, zorder=4,
                   edgecolor="white", lw=0.6)
        ax.text(g.mean(), row + 0.2, f"{g.mean():.2f}", ha="center", va="bottom", fontsize=7)
        print(rule, name, f"{g.mean():.2f} [{g.mean() - half:.2f}, {g.mean() + half:.2f}]")
    clean(ax)
    ax.set_title(rule, fontsize=8)
    ax.set_ylim(-0.5, 2.65)
axes[0].set_yticks(range(3), [v[0] for v in ENGINES.values()])
fig.supxlabel("OA gain over IMAGE (pp)", fontsize=8, y=0.04)
fig.tight_layout(pad=0.4, w_pad=1.0)
fig.savefig(HERE / "fig-gain.pdf")

# Fig. class: TEXT F1 per class, sorted by the spread between engines
f1 = pd.read_csv(DATA / "f1_per_kelas_text.csv", index_col=0)[list(ENGINES)] * 100
f1 = f1.loc[(f1.max(axis=1) - f1.min(axis=1)).sort_values().index]
fig, ax = plt.subplots(figsize=(3.45, 2.7))
y = np.arange(len(f1))
ax.hlines(y, f1.min(axis=1), f1.max(axis=1), color="#c9c9c9", lw=1.2, zorder=1)
for key, (name, color, mark) in ENGINES.items():
    ax.scatter(f1[key], y, s=24, color=color, marker=mark, label=name, zorder=3,
               edgecolor="white", lw=0.5)
clean(ax, zero=False)
ax.set_yticks(y, f1.index)
ax.set_xlabel("TEXT F1 (%), mean of three seeds")
ax.legend(loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=3, frameon=False,
          handletextpad=0.1, columnspacing=1.0)
fig.tight_layout(pad=0.4)
fig.savefig(HERE / "fig-class.pdf")
print(f1.round(2).to_string())

# Fig. replacement: same missing text, two substitutes
d = pd.read_csv(DATA / "uji_lanjutan_selisih.csv").groupby("ocr").mean(numeric_only=True) * 100
fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.6), sharex=True, sharey=True)
for ax, rule in zip(axes, ("LATE", "CONCAT")):
    for row, (key, (name, color, mark)) in enumerate(ENGINES.items()):
        blank = d.loc[key, f"{rule}_tanpa_teks_kosong-IMAGE"]
        mean = d.loc[key, f"{rule}_tanpa_teks_rerata-IMAGE"]
        ax.plot([blank, mean], [row, row], color="#c9c9c9", lw=1.2, zorder=1)
        ax.scatter(blank, row, s=26, facecolor="white", edgecolor=color, marker=mark, zorder=3)
        ax.scatter(mean, row, s=26, color=color, marker=mark, zorder=3)
        print(rule, name, f"blank {blank:.2f} mean {mean:.2f}")
    clean(ax)
    ax.set_title(rule, fontsize=8)
    ax.set_ylim(-0.5, 2.5)
axes[0].set_yticks(range(3), [v[0] for v in ENGINES.values()])
handles = [plt.Line2D([], [], ls="", marker="o", mfc=c, mec=INK, ms=4, label=l)
           for c, l in (("white", "blank input"), (INK, "training mean"))]
axes[0].legend(handles=handles, loc="lower left", frameon=False, fontsize=7,
               handletextpad=0.1, borderpad=0)
fig.supxlabel("OA relative to IMAGE when text is replaced (pp)", fontsize=8, y=0.04)
fig.tight_layout(pad=0.4, w_pad=1.0)
fig.savefig(HERE / "fig-replace.pdf")
