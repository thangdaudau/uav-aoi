"""Hình X̄ theo M cho slide: chỉ hai phép chia, tên lược đồ dùng KP-ABE.

    python report/fig_aoi.py      # đọc results/exp1_split/summary.csv, ghi report/figures/aoi_vs_M.png
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "results" / "exp1_split" / "summary.csv"
OUT = ROOT / "report" / "figures" / "aoi_vs_M.png"
METHODS = {"CP-ABE-BSW": "CP-ABE-BSW", "KB-ABE-GPSW": "KP-ABE-GPSW",
           "KB-ABE-YCT": "KP-ABE-YCT", "NoEnc": "NoEnc"}
SERIES = (("greedy", "Chia tham lam", "#2a78d6", "o"),
          ("balanced", "Chia cân bằng", "#eb6834", "s"))


def main() -> None:
    with open(SUMMARY, newline="") as f:
        rows = list(csv.DictReader(f))
    plt.rcParams.update({"font.size": 12})
    fig, axes = plt.subplots(1, len(METHODS), figsize=(13, 3.8), sharey=True)
    for ax, (key, title) in zip(axes, METHODS.items()):
        rs = sorted((r for r in rows if r["method"] == key), key=lambda r: int(r["M"]))
        Ms = [int(r["M"]) for r in rs]
        for split, label, color, marker in SERIES:
            ax.errorbar(Ms, [float(r[f"aoi_{split}"]) for r in rs],
                        yerr=[float(r[f"aoi_std_{split}"]) for r in rs], color=color, lw=2,
                        marker=marker, ms=7, mec="white", mew=1.5, capsize=3, elinewidth=1,
                        label=label)
        ax.set_title(title, fontsize=13)
        ax.set_xlabel("Số thiết bị IoT M")
        ax.set_xticks(Ms)
        ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel(r"AoI trung bình $\overline{X}$ (s)")
    # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2,  # pyright: ignore[reportUnknownMemberType]
               frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)  # pyright: ignore[reportUnknownMemberType]
    print(f"Đã ghi {OUT}")


if __name__ == "__main__":
    main()
