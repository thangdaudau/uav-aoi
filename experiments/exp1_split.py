"""Thí nghiệm 1: so sánh các phép chia trong GA (bài toán một vòng).

Lưới: M x phương pháp mã hóa (ESP32) x topology. Mỗi ô chạy GA với phép chia tham lam,
cân bằng năng lượng và tối ưu X̄, cùng topology, cùng kích thước gói, cùng seed GA; chỉ
khác phép chia. Thêm cột "resplit": chia cân bằng lại hoán vị tốt nhất của GA + tham lam
(tách hiệu ứng phép chia khỏi hiệu ứng tìm kiếm).

    python experiments/exp1_split.py --quick      # chạy thử, ghi vào results/exp1_split_quick/
    python experiments/exp1_split.py              # đầy đủ, 30 topology

Kết quả: results/exp1_split/{runs.csv, convergence.csv, summary.csv, aoi_vs_M.png}.
Mỗi ô chạy xong được ghi nối vào runs.csv/convergence.csv ngay; chạy lại chỉ chạy các phép
chia chưa có trong runs.csv (cùng ngen), nên bị ngắt giữa chừng thì chỉ cần chạy lại lệnh cũ.
Xem notes/Summary.md, mục 4.1.
"""

import argparse
import csv
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import wilcoxon

from uavaoi import params as P
from uavaoi.evaluate import Result
from uavaoi.ga import decode, run_ga
from uavaoi.instance import make_instance

Row = dict[str, Any]  # một dòng CSV
Curve = tuple[int, str, int, str, list[float]]  # (M, method, topo, split, X̄ min theo thế hệ)

DEVICE = "ESP32"
MS = (40, 60, 80, 100, 120)
GA_SPLITS = ("greedy", "balanced", "aoi")
SPLITS = ("greedy", "balanced", "resplit", "aoi")
RESULTS = Path(__file__).resolve().parents[1] / "results"
INT_COLS = ("M", "topo", "K", "ngen")
FLOAT_COLS = ("aoi", "t_end", "e_min", "e_max", "time")
COLORS = {"greedy": "#2a78d6", "balanced": "#eb6834", "resplit": "#1baf7a", "aoi": "#eda100"}
LABELS = {"greedy": "GA + chia tham lam", "balanced": "GA + chia cân bằng",
          "resplit": "chia cân bằng lại lời giải tham lam", "aoi": "GA + chia tối ưu X̄"}


def run_cell(task: tuple[int, str, int, int, tuple[str, ...]]) -> tuple[list[Row], list[Curve]]:
    """Chạy GA cho các phép chia trong task; có "greedy" thì thêm dòng resplit."""
    M, method, topo, ngen, splits = task
    inst = make_instance(M, P.TAU[DEVICE][method], seed=1000 * M + topo)
    ga_seed = 100_000 * M + 1000 * P.METHODS.index(method) + topo  # tái lập, chung cho mọi phép chia
    rows: list[Row] = []
    conv: list[Curve] = []
    for split in splits:
        ind, res, curve, elapsed = run_ga(inst, split, seed=ga_seed, ngen=ngen, objective="aoi")  # Legacy, Summary §5
        rows.append(row(M, method, topo, split, ngen, res, elapsed))
        conv.append((M, method, topo, split, curve))
        if split == "greedy":
            rows.append(row(M, method, topo, "resplit", ngen, decode(inst, ind, "balanced"), 0.0))
    return rows, conv


def row(M: int, method: str, topo: int, split: str, ngen: int, res: Result,
        elapsed: float) -> Row:
    return dict(M=M, method=method, topo=topo, split=split, ngen=ngen, aoi=res.aoi, K=res.K,
                t_end=res.t_end, e_min=float(res.energies.min()),
                e_max=float(res.energies.max()), time=elapsed)


def write_csv(path: Path, rows: list[Row]) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def append_csv(path: Path, rows: list[Row]) -> None:
    new = not path.exists() or path.stat().st_size == 0
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        if new:
            w.writeheader()
        w.writerows(rows)


def read_runs(path: Path, ngen: int) -> list[Row]:
    """Các dòng của runs.csv ứng với ngen đã cho (bỏ qua dòng của lần chạy ngen khác)."""
    if not path.exists():
        return []
    rows: list[Row] = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            typed: Row = dict(r)
            for c in INT_COLS:
                typed[c] = int(r[c])
            for c in FLOAT_COLS:
                typed[c] = float(r[c])
            if typed["ngen"] == ngen:
                rows.append(typed)
    return rows


def summarize(rows: list[Row]) -> list[Row]:
    # (M, method) -> topo -> split -> row
    by: defaultdict[tuple[int, str], dict[int, dict[str, Row]]] = defaultdict(dict)
    for r in rows:
        by[(r["M"], r["method"])].setdefault(r["topo"], {})[r["split"]] = r
    out: list[Row] = []
    for (M, method), topos in sorted(by.items(), key=lambda kv: (P.METHODS.index(kv[0][1]), kv[0][0])):
        s: Row = {"method": method, "M": M, "n": len(topos)}
        for split in SPLITS:
            for key in ("aoi", "K", "t_end", "e_min", "e_max"):
                v = np.array([t[split][key] for t in topos.values()], float)
                s[f"{key}_{split}"] = round(float(v.mean()), 2)
                if key == "aoi":
                    s[f"aoi_std_{split}"] = round(float(v.std(ddof=1)), 2) if len(v) > 1 else 0.0
        for other in ("balanced", "resplit", "aoi"):
            g = np.array([t["greedy"]["aoi"] for t in topos.values()])
            o = np.array([t[other]["aoi"] for t in topos.values()])
            s[f"gain_pct_{other}"] = round(float(np.mean((g - o) / g * 100)), 2)
            s[f"wins_{other}"] = int(np.sum(o < g - 1e-9))
            # kiểm định hạng có dấu Wilcoxon theo cặp (hai phía): H0 là hai cấu hình như nhau
            s[f"p_{other}"] = float(wilcoxon(g, o).pvalue) if len(g) > 1 else float("nan")
        out.append(s)
    return out


def plot(summary: list[Row], path: Path) -> None:
    methods = [m for m in P.METHODS if any(s["method"] == m for s in summary)]
    fig, axes = plt.subplots(1, len(methods), figsize=(3.6 * len(methods), 3.4), sharey=False)
    for ax, method in zip(np.atleast_1d(axes), methods):
        ss = [s for s in summary if s["method"] == method]
        Ms = [s["M"] for s in ss]
        for split, marker in zip(SPLITS, "osD^"):
            ax.plot(Ms, [s[f"aoi_{split}"] for s in ss], color=COLORS[split], lw=2,
                    marker=marker, ms=6, mec="white", mew=1.5, label=LABELS[split])
        ax.set_title(method, fontsize=10)
        ax.set_xlabel("Số thiết bị IoT M")
        ax.set_xticks(Ms)
        ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    np.atleast_1d(axes)[0].set_ylabel(r"AoI trung bình $\overline{X}$ (s)")
    # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig
    fig.legend(*np.atleast_1d(axes)[0].get_legend_handles_labels(), loc="upper center",  # pyright: ignore[reportUnknownMemberType]
               ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=150)  # pyright: ignore[reportUnknownMemberType]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topologies", type=int, default=30)
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--quick", action="store_true", help="2 topology, ngen 20")
    args = ap.parse_args()
    if args.quick:
        args.topologies, args.ngen = 2, 20
    out = RESULTS / ("exp1_split_quick" if args.quick else "exp1_split")
    out.mkdir(parents=True, exist_ok=True)
    runs_csv, conv_csv = out / "runs.csv", out / "convergence.csv"

    # chỉ lấy topology < --topologies, để giảm số topology giữa chừng không làm lẫn kết quả
    rows = [r for r in read_runs(runs_csv, args.ngen) if r["topo"] < args.topologies]
    done = {(r["M"], r["method"], r["topo"], r["split"]) for r in rows}
    tasks = [(M, method, topo, args.ngen, todo)
             for M in MS for method in P.METHODS for topo in range(args.topologies)
             if (todo := tuple(s for s in GA_SPLITS if (M, method, topo, s) not in done))]
    total = len(MS) * len(P.METHODS) * args.topologies
    print(f"còn {len(tasks)}/{total} ô chưa đủ phép chia trong {runs_csv}", flush=True)
    with ProcessPoolExecutor(args.workers) as ex:
        futures = [ex.submit(run_cell, t) for t in tasks]
        for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
            r, c = fut.result()
            # ghi convergence trước, runs sau: runs.csv là nguồn xác định ô nào đã xong
            append_csv(conv_csv, [dict(M=M, method=me, topo=t, split=sp, gen=g, min=v)
                                  for M, me, t, sp, mins in c for g, v in enumerate(mins)])
            append_csv(runs_csv, r)
            rows += r
            print(f"{i}/{total}", flush=True)

    summary = summarize(rows)
    write_csv(out / "summary.csv", summary)
    plot(summary, out / "aoi_vs_M.png")
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
