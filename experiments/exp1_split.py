"""Thí nghiệm 1: so sánh các phép chia trong GA với mục tiêu phân cấp (bài toán một vòng).

Lưới: M x phương pháp mã hóa (ESP32) x topology. Mỗi ô chạy GA với K mục tiêu
(objective="target") cho phép chia tham lam, cân bằng năng lượng và tối ưu X̄, cộng cấu
hình của bài báo gốc (chia tham lam, chỉ X̄) và đối chứng fitness (K*, X̄) không có K mục
tiêu (chia tối ưu X̄); cùng topology, cùng seed GA.

    python experiments/exp1_split.py --quick      # chạy thử, ghi vào results/exp1_target_quick/
    python experiments/exp1_split.py              # đầy đủ, 30 topology

Kết quả: results/exp1_target/{runs.csv, convergence.csv, summary.csv, aoi_K_vs_M.png}.
Mỗi ô chạy xong được ghi nối vào runs.csv/convergence.csv ngay; chạy lại chỉ chạy các cấu
hình chưa có trong runs.csv (cùng ngen), nên bị ngắt giữa chừng thì chỉ cần chạy lại lệnh cũ.
Kết quả với fitness chỉ có X̄ (Summary.md mục 5) tái lập bằng bản ở commit 7621a2a.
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
from uavaoi.ga import run_ga
from uavaoi.instance import make_instance

Row = dict[str, Any]  # một dòng CSV
Curve = tuple[int, str, int, str, list[float]]  # (M, method, topo, config, X̄ theo thế hệ)

DEVICE = "ESP32"
MS = (40, 60, 80, 100, 120)
CONFIGS = {"paper": ("greedy", "aoi"), "greedy": ("greedy", "target"),
           "balanced": ("balanced", "target"), "aoi": ("aoi", "target"),
           "lex": ("aoi", "lex")}  # tên -> (split, objective)
PAIRS = (("greedy", "balanced"), ("greedy", "aoi"), ("balanced", "aoi"))  # so X̄ khi cùng K
RESULTS = Path(__file__).resolve().parents[1] / "results"
INT_COLS = ("M", "topo", "K", "ngen")
FLOAT_COLS = ("aoi", "t_end", "e_min", "e_max", "time")
COLORS = {"paper": "#888888", "greedy": "#2a78d6", "balanced": "#eb6834", "aoi": "#eda100",
          "lex": "#1baf7a"}
LABELS = {"paper": "như bài báo (tham lam, chỉ X̄)", "greedy": "K mục tiêu + chia tham lam",
          "balanced": "K mục tiêu + chia cân bằng", "aoi": "K mục tiêu + chia tối ưu X̄",
          "lex": "fitness (K*, X̄) + chia tối ưu X̄"}


def run_cell(task: tuple[int, str, int, int, tuple[str, ...]]) -> tuple[list[Row], list[Curve]]:
    """Chạy GA cho các cấu hình trong task."""
    M, method, topo, ngen, configs = task
    inst = make_instance(M, P.TAU[DEVICE][method], seed=1000 * M + topo)
    ga_seed = 100_000 * M + 1000 * P.METHODS.index(method) + topo  # tái lập, chung cho mọi cấu hình
    rows: list[Row] = []
    conv: list[Curve] = []
    for config in configs:
        split, objective = CONFIGS[config]
        _, res, curve, elapsed = run_ga(inst, split, seed=ga_seed, ngen=ngen, objective=objective)
        rows.append(row(M, method, topo, config, ngen, res, elapsed))
        conv.append((M, method, topo, config, curve))
    return rows, conv


def row(M: int, method: str, topo: int, config: str, ngen: int, res: Result,
        elapsed: float) -> Row:
    return dict(M=M, method=method, topo=topo, config=config, ngen=ngen, aoi=res.aoi, K=res.K,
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
    # (M, method) -> topo -> config -> row
    by: defaultdict[tuple[int, str], dict[int, dict[str, Row]]] = defaultdict(dict)
    for r in rows:
        by[(r["M"], r["method"])].setdefault(r["topo"], {})[r["config"]] = r
    out: list[Row] = []
    for (M, method), topos in sorted(by.items(), key=lambda kv: (P.METHODS.index(kv[0][1]), kv[0][0])):
        ts = [t for t in topos.values() if len(t) == len(CONFIGS)]
        s: Row = {"method": method, "M": M, "n": len(ts)}
        for config in CONFIGS:
            for key in ("aoi", "K", "t_end", "e_min", "e_max"):
                v = np.array([t[config][key] for t in ts], float)
                s[f"{key}_{config}"] = round(float(v.mean()), 2)
            s[f"aoi_std_{config}"] = round(float(np.std([t[config]["aoi"] for t in ts], ddof=1)), 2)
        # K: cấu hình của bài báo so với K mục tiêu + chia tối ưu X̄
        s["K_fewer_aoi_vs_paper"] = sum(t["aoi"]["K"] < t["paper"]["K"] for t in ts)
        s["K_more_aoi_vs_paper"] = sum(t["aoi"]["K"] > t["paper"]["K"] for t in ts)
        # K: có và không có K mục tiêu, cùng phép chia tối ưu X̄
        s["K_fewer_aoi_vs_lex"] = sum(t["aoi"]["K"] < t["lex"]["K"] for t in ts)
        s["K_more_aoi_vs_lex"] = sum(t["aoi"]["K"] > t["lex"]["K"] for t in ts)
        for a, b in PAIRS:
            same = [t for t in ts if t[a]["K"] == t[b]["K"]]
            xa = np.array([t[a]["aoi"] for t in same])
            xb = np.array([t[b]["aoi"] for t in same])
            s[f"sameK_{a}_{b}"] = len(same)
            s[f"gain_pct_{a}_{b}"] = round(float(np.mean((xa - xb) / xa * 100)), 2) if same else np.nan
            s[f"wins_{a}_{b}"] = int(np.sum(xb < xa - 1e-9))
            # kiểm định hạng có dấu Wilcoxon theo cặp (hai phía); cần có cặp khác nhau
            s[f"p_{a}_{b}"] = (float(wilcoxon(xa, xb).pvalue) if np.any(np.abs(xa - xb) > 1e-9)
                               else float("nan"))
        out.append(s)
    return out


def plot(summary: list[Row], path: Path) -> None:
    methods = [m for m in P.METHODS if any(s["method"] == m for s in summary)]
    fig, axes = plt.subplots(2, len(methods), figsize=(3.6 * len(methods), 6.4), squeeze=False)
    for col, method in enumerate(methods):
        ss = [s for s in summary if s["method"] == method]
        Ms = [s["M"] for s in ss]
        for ax, key in zip(axes[:, col], ("aoi", "K")):
            for config, marker in zip(CONFIGS, "osD^v"):
                ax.plot(Ms, [s[f"{key}_{config}"] for s in ss], color=COLORS[config], lw=2,
                        marker=marker, ms=6, mec="white", mew=1.5, label=LABELS[config])
            ax.set_xticks(Ms)
            ax.grid(axis="y", color="#e5e5e5", lw=0.8)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        axes[0, col].set_title(method, fontsize=10)
        axes[1, col].set_xlabel("Số thiết bị IoT M")
    axes[0, 0].set_ylabel(r"AoI trung bình $\overline{X}$ (s)")
    axes[1, 0].set_ylabel("Số UAV K trung bình")
    # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center",  # pyright: ignore[reportUnknownMemberType]
               ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path, dpi=150)  # pyright: ignore[reportUnknownMemberType]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topologies", type=int, default=30)
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--ms", type=int, nargs="+", default=list(MS), help="chỉ chạy các M này")
    ap.add_argument("--methods", nargs="+", default=list(P.METHODS), choices=list(P.METHODS),
                    help="chỉ chạy các phương pháp mã hóa này")
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS),
                    help="chỉ chạy các cấu hình này; tổng hợp khi đủ mọi cấu hình")
    ap.add_argument("--quick", action="store_true", help="2 topology, ngen 20")
    args = ap.parse_args()
    if args.quick:
        args.topologies, args.ngen = 2, 20
    out = RESULTS / ("exp1_target_quick" if args.quick else "exp1_target")
    out.mkdir(parents=True, exist_ok=True)
    runs_csv, conv_csv = out / "runs.csv", out / "convergence.csv"

    # chỉ lấy topology < --topologies, để giảm số topology giữa chừng không làm lẫn kết quả
    rows = [r for r in read_runs(runs_csv, args.ngen)
            if r["topo"] < args.topologies and r["M"] in args.ms and r["method"] in args.methods]
    done = {(r["M"], r["method"], r["topo"], r["config"]) for r in rows}
    tasks = [(M, method, topo, args.ngen, todo)
             for M in args.ms for method in args.methods for topo in range(args.topologies)
             if (todo := tuple(c for c in args.configs if (M, method, topo, c) not in done))]
    total = len(args.ms) * len(args.methods) * args.topologies
    print(f"còn {len(tasks)}/{total} ô chưa đủ cấu hình trong {runs_csv}", flush=True)
    with ProcessPoolExecutor(args.workers) as ex:
        futures = [ex.submit(run_cell, t) for t in tasks]
        for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
            r, c = fut.result()
            # ghi convergence trước, runs sau: runs.csv là nguồn xác định ô nào đã xong
            append_csv(conv_csv, [dict(M=M, method=me, topo=t, config=cf, gen=g, aoi=v)
                                  for M, me, t, cf, xs in c for g, v in enumerate(xs)])
            append_csv(runs_csv, r)
            rows += r
            print(f"{i}/{total}", flush=True)

    if set(args.configs) == set(CONFIGS):  # có thể chỉ một phần M, phương pháp
        summary = summarize(rows)
        write_csv(out / "summary.csv", summary)
        plot(summary, out / "aoi_K_vs_M.png")
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
