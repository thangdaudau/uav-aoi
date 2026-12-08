"""Thí nghiệm 3: so sánh bộ tìm kiếm GA và ACO cùng thời gian chạy (bài toán một vòng).

Kịch bản như Thí nghiệm 1: M x phương pháp mã hóa (ESP32), cùng instance và seed. Mọi bộ giải
dùng phép chia tối ưu X̄. Mỗi instance chạy GA (objective="target", 1000 thế hệ) trước, rồi ACO
(MMAS, tối đa 1000 lần lặp) với giới hạn thời gian bằng thời gian chạy của GA trên instance đó,
trong cùng tiến trình.

    python experiments/exp3_aco.py --quick                 # chạy thử, ghi vào results/exp3_aco_quick/
    python experiments/exp3_aco.py --insts 0 1 2           # chỉ chạy các instance này (chia job)
    python experiments/exp3_aco.py --summarize-only        # tổng hợp runs.csv đã có
    python experiments/exp3_aco.py --device RE-Mote        # Thí nghiệm 5 (results/exp5_remote/)
    python experiments/exp3_aco.py --solomon c101 r101     # vị trí nút Solomon (results/exp3_solomon/)

Kết quả: results/exp3_aco/{runs.csv, convergence.csv, summary.csv, aoi_K_vs_M.png}.
Mỗi instance chạy xong được ghi nối vào runs.csv/convergence.csv ngay; chạy lại chỉ chạy các
instance chưa có trong runs.csv. Xem notes/Summary.md, mục 4.3 (và 4.5: cùng thí nghiệm với
thiết bị RE-Mote, --device RE-Mote).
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

from exp1_split import MS, RESULTS, append_csv, write_csv
from uavaoi import params as P
from uavaoi.aco import run_aco
from uavaoi.evaluate import Result
from uavaoi.ga import run_ga
from uavaoi.instance import load_solomon, make_instance

Row = dict[str, Any]  # một dòng CSV
Curve = tuple[int, str, int, str, list[float]]  # (M, method, inst_id, solver, X̄ theo lần lặp)

SOLOMON_DIR = Path(__file__).resolve().parent / "solomon-100" / "In"
SOLOMON_NAMES = sorted(f.stem for f in SOLOMON_DIR.glob("*.txt"))  # inst_id = vị trí trong danh sách
SPLIT = "aoi"
SOLVERS = ("ga", "aco")
INT_COLS = ("M", "inst_id", "K", "iters")
FLOAT_COLS = ("aoi", "t_end", "e_min", "e_max", "time")
COLORS = {"ga": "#eda100", "aco": "#2a78d6"}
LABELS = {"ga": "GA", "aco": "ACO"}


def run_instance(task: tuple[int, str, int, int, str, bool]) -> tuple[list[Row], list[Curve]]:
    """GA rồi ACO với cùng thời gian chạy trên một instance.

    solomon: vị trí nút lấy từ file Solomon SOLOMON_NAMES[inst_id] (M khách đầu tiên).
    """
    M, method, inst_id, ngen, device, solomon = task
    tau = P.TAU[device][method]
    inst = (load_solomon(SOLOMON_DIR / f"{SOLOMON_NAMES[inst_id]}.txt", M, tau,
                         seed=1000 * M + inst_id) if solomon
            else make_instance(M, tau, seed=1000 * M + inst_id))
    seed = 100_000 * M + 1000 * P.METHODS.index(method) + inst_id  # như exp1
    _, res_ga, curve_ga, t_ga = run_ga(inst, SPLIT, seed=seed, ngen=ngen, objective="target")
    _, res_aco, curve_aco, t_aco = run_aco(inst, SPLIT, seed=seed, time_limit=t_ga)
    rows = [row(M, method, inst_id, "ga", len(curve_ga) - 1, res_ga, t_ga),
            row(M, method, inst_id, "aco", len(curve_aco) - 1, res_aco, t_aco)]
    if solomon:
        for r in rows:
            r["solomon"] = SOLOMON_NAMES[inst_id]
    return rows, [(M, method, inst_id, "ga", curve_ga), (M, method, inst_id, "aco", curve_aco)]


def row(M: int, method: str, inst_id: int, solver: str, iters: int, res: Result,
        elapsed: float) -> Row:
    return dict(M=M, method=method, inst_id=inst_id, solver=solver, iters=iters, aoi=res.aoi,
                K=res.K, t_end=res.t_end, e_min=float(res.energies.min()),
                e_max=float(res.energies.max()), time=elapsed)


def read_runs(path: Path) -> list[Row]:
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
            rows.append(typed)
    return rows


def summarize(rows: list[Row]) -> list[Row]:
    # (M, method) -> inst_id -> solver -> row
    by: defaultdict[tuple[int, str], dict[int, dict[str, Row]]] = defaultdict(dict)
    for r in rows:
        by[(r["M"], r["method"])].setdefault(r["inst_id"], {})[r["solver"]] = r
    out: list[Row] = []
    for (M, method), insts in sorted(by.items(), key=lambda kv: (P.METHODS.index(kv[0][1]), kv[0][0])):
        ts = [t for t in insts.values() if len(t) == len(SOLVERS)]
        s: Row = {"method": method, "M": M, "n": len(ts)}
        for solver in SOLVERS:
            for key in ("aoi", "K", "time", "iters"):
                s[f"{key}_{solver}"] = float(np.mean([t[solver][key] for t in ts]))
        s["K_fewer_aco"] = sum(t["aco"]["K"] < t["ga"]["K"] for t in ts)
        s["K_more_aco"] = sum(t["aco"]["K"] > t["ga"]["K"] for t in ts)
        same = [t for t in ts if t["aco"]["K"] == t["ga"]["K"]]
        xg = np.array([t["ga"]["aoi"] for t in same])
        xa = np.array([t["aco"]["aoi"] for t in same])
        s["sameK"] = len(same)
        # X̄ của ACO thấp hơn GA bao nhiêu % X̄ của GA, trên các instance cùng K
        s["gain_pct_aco"] = float(np.mean((xg - xa) / xg * 100)) if same else np.nan
        s["wins_aco"] = int(np.sum(xa < xg - 1e-9))
        s["p_aoi"] = (float(wilcoxon(xg, xa).pvalue) if np.any(np.abs(xg - xa) > 1e-9)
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
            for solver, marker in zip(SOLVERS, "os"):
                ax.plot(Ms, [s[f"{key}_{solver}"] for s in ss], color=COLORS[solver], lw=2,
                        marker=marker, ms=6, mec="white", mew=1.5, label=LABELS[solver])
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
    ap.add_argument("--instances", type=int, default=15, help="inst_id 0..instances-1, như exp1")
    ap.add_argument("--insts", type=int, nargs="+", help="chỉ chạy các inst_id này")
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--ms", type=int, nargs="+", default=list(MS), help="chỉ chạy các M này")
    ap.add_argument("--methods", nargs="+", default=list(P.METHODS), choices=list(P.METHODS),
                    help="chỉ chạy các phương pháp mã hóa này")
    ap.add_argument("--device", default="ESP32", choices=list(P.TAU),
                    help="thiết bị IoT (RE-Mote: Thí nghiệm 5)")
    ap.add_argument("--solomon", nargs="+", choices=SOLOMON_NAMES,
                    help="vị trí nút từ các file Solomon này (M mặc định 100), thay cho --insts")
    ap.add_argument("--out", type=Path,
                    help="thư mục kết quả (mặc định results/exp3_aco, RE-Mote: results/exp5_remote)")
    ap.add_argument("--summarize-only", action="store_true")
    ap.add_argument("--quick", action="store_true", help="M = 40, 2 instance, ngen 20")
    args = ap.parse_args()
    if args.quick:
        args.instances, args.ngen, args.ms = 2, 20, [40]
    if args.solomon:
        args.insts = [SOLOMON_NAMES.index(s) for s in args.solomon]
        if args.ms == list(MS):
            args.ms = [100]
    name = "exp3_aco" if args.device == "ESP32" else "exp5_remote"
    if args.solomon:
        name = "exp3_solomon" if args.device == "ESP32" else "exp5_solomon"
    out: Path = args.out or RESULTS / (f"{name}_quick" if args.quick else name)
    out.mkdir(parents=True, exist_ok=True)
    runs_csv, conv_csv = out / "runs.csv", out / "convergence.csv"
    insts: list[int] = args.insts if args.insts is not None else list(range(args.instances))

    rows = read_runs(runs_csv)
    if not args.summarize_only:
        done = {(r["M"], r["method"], r["inst_id"]) for r in rows if r["solver"] == "aco"}
        tasks = [(M, method, inst_id, args.ngen, args.device, bool(args.solomon))
                 for M in args.ms for method in args.methods for inst_id in insts
                 if (M, method, inst_id) not in done]
        total = len(args.ms) * len(args.methods) * len(insts)
        print(f"còn {len(tasks)}/{total} instance chưa chạy trong {runs_csv}", flush=True)
        with ProcessPoolExecutor(args.workers) as ex:
            futures = [ex.submit(run_instance, t) for t in tasks]
            for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
                r, c = fut.result()
                # ghi convergence trước, runs sau: runs.csv là nguồn xác định instance nào đã xong
                append_csv(conv_csv, [dict(M=M, method=me, inst_id=t, solver=sv, it=k, aoi=v)
                                      for M, me, t, sv, xs in c for k, v in enumerate(xs)])
                append_csv(runs_csv, r)
                rows += r
                print(f"{i}/{total}", flush=True)

    summary = summarize(rows)
    if summary:
        write_csv(out / "summary.csv", summary)
        plot(summary, out / "aoi_K_vs_M.png")
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
