"""Thí nghiệm 7: độ nhạy của GA theo tham số thuật toán và tham số mô hình (Summary.md, 4.7).

Một kịch bản cố định (ESP32, KB-ABE-YCT, M = 80), cùng instance và seed GA như Thí nghiệm 1. Cấu
hình gốc là GA của 3.1a (objective="target", phép chia tối ưu X̄, pop 60, 1000 thế hệ, p_c 0,8,
p_m 0,2, OX, đảo đoạn, pin UAV 100 kJ, gói ngẫu nhiên {16, 32, 64}); mỗi cấu hình khác chỉ đổi
một yếu tố (CONFIGS).

    python experiments/exp7_sensitivity.py --quick              # chạy thử
    python experiments/exp7_sensitivity.py --configs base pop30  # chia job

Kết quả: results/exp7_sensitivity/{runs.csv, convergence.csv, summary.csv, convergence.png,
model_params.png}. Mỗi (cấu hình, instance) chạy xong được ghi nối vào runs.csv ngay; chạy lại chỉ
chạy phần còn thiếu (cùng --ngen).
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

from exp1_split import RESULTS, append_csv, write_csv
from uavaoi import params as P
from uavaoi.ga import run_ga
from uavaoi.instance import make_instance

Row = dict[str, Any]  # một dòng CSV

DEVICE, METHOD, M_DEFAULT = "ESP32", "KB-ABE-YCT", 80
# tên cấu hình -> (yếu tố, giá trị hiển thị, đối số khác gốc). "ngen_mult" nhân số thế hệ gốc;
# "e_bat" tính bằng kJ; "packet" là tập kích thước gói.
CONFIGS: dict[str, tuple[str, str, dict[str, Any]]] = {
    "base": ("gốc", "gốc", {}),
    "pop30": ("pop", "30", {"pop": 30}),
    "pop120": ("pop", "120", {"pop": 120}),
    "ngen2000": ("ngen", "2x", {"ngen_mult": 2}),
    "cxpb0.6": ("cxpb", "0,6", {"cxpb": 0.6}),
    "cxpb0.9": ("cxpb", "0,9", {"cxpb": 0.9}),
    "cxpb1.0": ("cxpb", "1,0", {"cxpb": 1.0}),
    "mutpb0.05": ("mutpb", "0,05", {"mutpb": 0.05}),
    "mutpb0.1": ("mutpb", "0,1", {"mutpb": 0.1}),
    "mutpb0.4": ("mutpb", "0,4", {"mutpb": 0.4}),
    "pmx": ("crossover", "PMX", {"crossover": "pmx"}),
    "shuffle": ("mutation", "mutShuffleIndexes", {"mutation": "shuffle"}),
    "ebat60": ("e_bat", "60", {"e_bat": 60}),
    "ebat80": ("e_bat", "80", {"e_bat": 80}),
    "ebat120": ("e_bat", "120", {"e_bat": 120}),
    "ebat150": ("e_bat", "150", {"e_bat": 150}),
    "pkt16": ("packet", "16", {"packet": (16,)}),
    "pkt32": ("packet", "32", {"packet": (32,)}),
    "pkt64": ("packet", "64", {"packet": (64,)}),
}
GA_FACTORS = ("pop", "ngen", "cxpb", "mutpb", "crossover", "mutation")
BASE_VALUE = {"pop": "60", "ngen": "1x", "cxpb": "0,8", "mutpb": "0,2", "crossover": "OX",
              "mutation": "đảo đoạn", "e_bat": "100", "packet": "ngẫu nhiên"}


def run_one(task: tuple[str, int, int, int]) -> tuple[Row, list[Row]]:
    """GA với một cấu hình trên một instance; trả về (dòng runs, các dòng convergence)."""
    config, M, inst_id, ngen = task
    factor, value, kw = CONFIGS[config]
    inst = make_instance(M, P.TAU[DEVICE][METHOD], seed=1000 * M + inst_id,
                         e_bat=kw.get("e_bat", P.E_BAT_UAV / 1e3) * 1e3,
                         packet_sizes=kw.get("packet", P.PACKET_SIZES))
    seed = 100_000 * M + 1000 * P.METHODS.index(METHOD) + inst_id  # như exp1
    ga_kw = {k: v for k, v in kw.items() if k in ("pop", "cxpb", "mutpb", "crossover", "mutation")}
    _, res, curve, elapsed = run_ga(inst, "aoi", seed=seed, ngen=ngen * kw.get("ngen_mult", 1),
                                    objective="target", **ga_kw)
    row = dict(config=config, factor=factor, value=value, M=M, inst_id=inst_id, ngen=ngen,
               K=res.K, aoi=res.aoi, time=elapsed)
    conv = [dict(config=config, inst_id=inst_id, ngen=ngen, gen=g, aoi=x)
            for g, x in enumerate(curve)]
    return row, conv


def read_csv(path: Path, ngen: int) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return [r for r in csv.DictReader(f) if int(r["ngen"]) == ngen]


def summarize(runs: list[dict[str, str]]) -> list[Row]:
    by: defaultdict[str, dict[int, dict[str, str]]] = defaultdict(dict)
    for r in runs:
        by[r["config"]][int(r["inst_id"])] = r
    base = by.get("base", {})
    out: list[Row] = []
    for config in CONFIGS:
        if config not in by:
            continue
        rs = by[config]
        factor, value, _ = CONFIGS[config]
        K = np.array([int(r["K"]) for r in rs.values()])
        X = np.array([float(r["aoi"]) for r in rs.values()])
        s: Row = dict(config=config, factor=factor, value=value, n=len(rs), K=float(K.mean()),
                      aoi=float(X.mean()), aoi_std=float(X.std(ddof=1)) if len(X) > 1 else 0.0,
                      time=float(np.mean([float(r["time"]) for r in rs.values()])))
        pairs = [(float(base[i]["aoi"]), float(r["aoi"]), int(base[i]["K"]), int(r["K"]))
                 for i, r in rs.items() if i in base]
        same = [(xb, x) for xb, x, kb, k in pairs if kb == k]
        xb = np.array([p[0] for p in same])
        xc = np.array([p[1] for p in same])
        s["K_diff"] = float(np.mean([k - kb for _, _, kb, k in pairs])) if pairs else np.nan
        s["sameK"] = len(same)
        # X̄ của cấu hình cao hơn gốc bao nhiêu % X̄ gốc, trên các instance cùng K
        s["dX_pct"] = float(np.mean((xc - xb) / xb * 100)) if same else np.nan
        s["p_aoi"] = (float(wilcoxon(xb, xc).pvalue) if config != "base" and len(same) > 1
                      and np.any(np.abs(xb - xc) > 1e-9) else np.nan)
        out.append(s)
    return out


def plot_convergence(conv: list[dict[str, str]], out: Path) -> None:
    curves: defaultdict[str, defaultdict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    for c in conv:
        curves[c["config"]][int(c["gen"])].append(float(c["aoi"]))
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), squeeze=False)
    for ax, factor in zip(axes.flat, GA_FACTORS):
        names = ["base"] + [n for n, (f, _, _) in CONFIGS.items() if f == factor]
        for name in names:
            if name not in curves:
                continue
            gens = sorted(curves[name])
            label = (f"{factor} = {BASE_VALUE[factor]} (gốc)" if name == "base"
                     else f"{factor} = {CONFIGS[name][1]}")
            ax.plot(gens, [float(np.mean(curves[name][g])) for g in gens], lw=1.6,
                    color="#222222" if name == "base" else None, label=label)
        ax.set_title(factor, fontsize=10)
        ax.set_xlabel("Thế hệ")
        ax.grid(color="#e5e5e5", lw=0.8)
        ax.legend(fontsize=7, frameon=False)  # pyright: ignore[reportUnknownMemberType]
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel(r"$\overline{X}$ tốt nhất, trung bình (s)")
    fig.tight_layout()
    fig.savefig(out / "convergence.png", dpi=150)  # pyright: ignore[reportUnknownMemberType]
    plt.close(fig)


def plot_model(summary: list[Row], out: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(8, 6), squeeze=False)
    base = next((s for s in summary if s["config"] == "base"), None)
    for col, factor in enumerate(("e_bat", "packet")):
        ss = [s for s in summary if s["factor"] == factor] + ([base] if base else [])
        labels = [BASE_VALUE[factor] if s["config"] == "base" else s["value"] for s in ss]
        order = (np.argsort([float(v) for v in labels]) if factor == "e_bat"
                 else np.argsort([float(v) if v.isdigit() else 1e9 for v in labels]))
        for row, key in enumerate(("K", "aoi")):
            ax = axes[row, col]
            ax.plot([labels[i] for i in order], [ss[i][key] for i in order], marker="o",
                    color="#2a78d6", lw=2)
            ax.grid(axis="y", color="#e5e5e5", lw=0.8)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        axes[1, col].set_xlabel("Pin UAV (kJ)" if factor == "e_bat" else "Kích thước gói (byte)")
    axes[0, 0].set_ylabel("Số UAV K trung bình")
    axes[1, 0].set_ylabel(r"$\overline{X}$ trung bình (s)")
    fig.tight_layout()
    fig.savefig(out / "model_params.png", dpi=150)  # pyright: ignore[reportUnknownMemberType]
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--M", type=int, default=M_DEFAULT)
    ap.add_argument("--instances", type=int, default=10, help="inst_id 0..instances-1")
    ap.add_argument("--insts", type=int, nargs="+", help="chỉ chạy các inst_id này")
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS))
    ap.add_argument("--ngen", type=int, default=1000, help="số thế hệ gốc")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--out", type=Path, help="thư mục kết quả (mặc định results/exp7_sensitivity)")
    ap.add_argument("--summarize-only", action="store_true")
    ap.add_argument("--quick", action="store_true", help="M 30, 2 instance, ngen 30")
    args = ap.parse_args()
    if args.quick:
        args.M, args.instances, args.ngen = 30, 2, 30
    out: Path = args.out or RESULTS / ("exp7_sensitivity_quick" if args.quick
                                       else "exp7_sensitivity")
    out.mkdir(parents=True, exist_ok=True)
    runs_csv, conv_csv = out / "runs.csv", out / "convergence.csv"
    insts: list[int] = args.insts if args.insts is not None else list(range(args.instances))

    if not args.summarize_only:
        done = {(r["config"], int(r["inst_id"])) for r in read_csv(runs_csv, args.ngen)}
        tasks = [(c, args.M, i, args.ngen) for c in args.configs for i in insts
                 if (c, i) not in done]
        total = len(args.configs) * len(insts)
        print(f"còn {len(tasks)}/{total} lượt chưa chạy trong {runs_csv}", flush=True)
        with ProcessPoolExecutor(args.workers) as ex:
            futures = [ex.submit(run_one, t) for t in tasks]
            for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
                row, conv = fut.result()
                # ghi convergence trước, runs sau: runs.csv xác định lượt nào đã xong
                append_csv(conv_csv, conv)
                append_csv(runs_csv, [row])
                print(f"{i}/{total}", flush=True)

    summary = summarize(read_csv(runs_csv, args.ngen))
    if summary:
        write_csv(out / "summary.csv", summary)
        plot_convergence(read_csv(conv_csv, args.ngen), out)
        plot_model(summary, out)
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
