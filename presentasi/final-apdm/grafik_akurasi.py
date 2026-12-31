"""Dot plot of mean overall accuracy per OCR condition, for the final slides."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
df = pd.read_csv(HERE.parents[1] / "reports/fase2/grid_per_seed.csv")
mean = df.groupby(["ocr", "model"]).oa.mean().unstack() * 100
OCR = [("paddleocr", "PaddleOCR"), ("easyocr", "EasyOCR"),
       ("tesseract", "Tesseract-JPG"), ("qs-ocr", "QS-OCR")]
INK, MUTED = "#14284b", "#666666"
SERIES = [("TEXT", "TEXT (teks saja)", "#f47230", 0),
          ("LATE", "LATE (fusion)", "#00b894", 0.17),
          ("CONCAT", "CONCAT (fusion)", "#257de0", -0.17)]


def comma(x):
    return f"{x:.2f}".replace(".", ",")


plt.rcParams["font.family"] = ["Arial", "sans-serif"]
fig, ax = plt.subplots(figsize=(14, 6), dpi=160)
image = mean["IMAGE"].iloc[0]
ax.axvline(image, color=INK, lw=2, ls=(0, (4, 3)), zorder=1)
ax.text(image, 3.62, f"IMAGE (citra saja) {comma(image)}", ha="center",
        va="bottom", color=INK, fontsize=16, fontweight="bold")
for row, (key, _) in enumerate(OCR):
    for model, label, color, dy in SERIES:
        x = mean.loc[key, model]
        ax.scatter(x, row + dy, s=190, color=color, edgecolor="white", lw=2,
                   zorder=3, label=label if row == 0 else None)
        ax.text(x + 0.35, row + dy, comma(x), va="center", color=INK, fontsize=15)
ax.set_yticks(range(4), [name for _, name in OCR], fontsize=18, color=INK)
ax.set_ylim(-0.5, 3.6)
ax.set_xlim(68, 90)
ax.set_xticks(range(70, 91, 5))
ax.set_xlabel("Akurasi (OA, %), rerata tiga seed", fontsize=15, color=MUTED)
ax.tick_params(axis="x", labelsize=14, colors=MUTED, length=0)
ax.tick_params(axis="y", length=0)
ax.grid(axis="y", color="#e6e6e6", lw=1)
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3,
          frameon=False, fontsize=16, labelcolor=INK)
fig.tight_layout()
fig.savefig(HERE / "gambar/grafik-akurasi.png", facecolor="white")
