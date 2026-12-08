"""Thí nghiệm 4: mặt Pareto (K, X̄) bằng NSGA-II (bài toán một vòng).

Kịch bản: M x phương pháp mã hóa (ESP32), cùng instance và seed như Thí nghiệm 1. Mỗi instance
chạy GA (objective="target", phép chia tối ưu X̄, cùng seed nên cho đúng lời giải của Thí nghiệm
1) rồi NSGA-II (nsgaii.run_nsga2) với hoán vị của GA đưa sẵn vào quần thể ban đầu: tự NSGA-II
không có vòng hạ K̄ nên thường dừng trên K_min. Lời giải ACO (Thí nghiệm 3) đọc từ runs.csv của
thí nghiệm đó; điểm GA đọc từ exp1 (trùng với GA chạy lại ở đây).

    python experiments/exp4_nsgaii.py --quick                 # chạy thử, results/exp4_nsgaii_quick/
    python experiments/exp4_nsgaii.py --ms 40 --insts 0 1 2   # chia job
    python experiments/exp4_nsgaii.py --summarize-only        # tổng hợp fronts.csv đã có

Kết quả: results/exp4_nsgaii/{fronts.csv, summary.csv, pareto_<phương pháp>.png}. Mỗi instance
chạy xong được ghi nối vào fronts.csv ngay (mọi điểm của mặt cùng lúc); chạy lại chỉ chạy các
instance chưa có. Xem notes/Summary.md, mục 3.2 và 4.4.

Hypervolume tính riêng từng instance với điểm tham chiếu (max K + 1, 1,1 x max X̄) trên mọi
điểm của instance đó (mặt NSGA-II, điểm GA, điểm ACO), nên so được ba bộ giải trên cùng instance.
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

from exp1_split import RESULTS, append_csv, write_csv
from uavaoi import params as P
from uavaoi.ga import run_ga
from uavaoi.instance import make_instance
from uavaoi.nsgaii import hypervolume_2d, run_nsga2
from uavaoi.split import min_routes

Row = dict[str, Any]  # một dòng CSV
Key = tuple[int, str, int]  # (M, method, inst_id)

DEVICE = "ESP32"
MS = (40, 80, 120)
COLORS = {"nsga": "#2a78d6", "ga": "#eda100", "aco": "#1baf7a"}


def run_instance(task: tuple[int, str, int, int, int]) -> list[Row]:
    """GA rồi NSGA-II (có hoán vị của GA) trên một instance; mỗi điểm của mặt một dòng."""
    M, method, inst_id, ngen, k_extra = task
    inst = make_instance(M, P.TAU[DEVICE][method], seed=1000 * M + inst_id)
    seed = 100_000 * M + 1000 * P.METHODS.index(method) + inst_id  # như exp1
    ga_ind, _, _, _ = run_ga(inst, "aoi", seed=seed, ngen=1000, objective="target")
    front, elapsed = run_nsga2(inst, seed=seed, ngen=ngen, k_extra=k_extra, seeds=[ga_ind])
    rows: list[Row] = []
    for idx, (K, aoi, ind) in enumerate(front):
        k_star = min_routes(inst, np.asarray(ind, dtype=np.int64) + 1)
        # điểm K lớn nhất chạm trần k_extra: mặt có thể bị cắt cụt ở phía K lớn
        capped = int(idx == len(front) - 1 and K == k_star + k_extra and K < M)
        rows.append(dict(M=M, method=method, inst_id=inst_id, ngen=ngen, k_extra=k_extra, K=K,
                         aoi=aoi, k_star=k_star, capped=capped, time=elapsed))
    return rows


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_fronts(path: Path, ngen: int, k_extra: int) -> list[Row]:
    """Các điểm mặt của lần chạy cùng ngen và k_extra (bỏ qua dòng của thiết lập khác)."""
    rows: list[Row] = []
    for r in read_csv(path):
        if int(r["ngen"]) != ngen or int(r["k_extra"]) != k_extra:
            continue
        rows.append(dict(M=int(r["M"]), method=r["method"], inst_id=int(r["inst_id"]),
                         ngen=ngen, k_extra=k_extra, K=int(r["K"]), aoi=float(r["aoi"]), k_star=int(r["k_star"]),
                         capped=int(r["capped"]), time=float(r["time"])))
    return rows


def read_points(path: Path, col: str, value: str) -> dict[Key, tuple[int, float]]:
    """(K, X̄) theo instance từ runs.csv của exp1 (col="config") hoặc exp3 (col="solver")."""
    out: dict[Key, tuple[int, float]] = {}
    for r in read_csv(path):
        if r[col] == value:
            out[(int(r["M"]), r["method"], int(r["inst_id"]))] = (int(r["K"]), float(r["aoi"]))
    return out


def summarize(rows: list[Row], ga: dict[Key, tuple[int, float]],
              aco: dict[Key, tuple[int, float]]) -> list[Row]:
    by: defaultdict[tuple[int, str], dict[int, list[Row]]] = defaultdict(dict)
    for r in rows:
        by[(r["M"], r["method"])].setdefault(r["inst_id"], []).append(r)
    nan = float("nan")
    out: list[Row] = []
    for (M, method), insts in sorted(by.items(), key=lambda kv: (P.METHODS.index(kv[0][1]), kv[0][0])):
        cols: defaultdict[str, list[float]] = defaultdict(list)
        n_capped = n_worse_ga = n_better_ga = 0
        for inst_id, pts in insts.items():
            front = sorted((p["K"], p["aoi"]) for p in pts)
            g, a = ga.get((M, method, inst_id)), aco.get((M, method, inst_id))
            allp = front + [p for p in (g, a) if p is not None]
            ref = (max(k for k, _ in allp) + 1.0, 1.1 * max(x for _, x in allp))
            cols["K_min_nsga"].append(front[0][0])
            cols["points"].append(len(front))
            cols["hv_nsga"].append(hypervolume_2d(front, ref))
            cols["time"].append(pts[0]["time"])
            if len(front) >= 2:  # thêm UAV đầu tiên tính từ K nhỏ nhất của mặt
                (k0, x0), (k1, x1) = front[0], front[1]
                cols["dX_s"].append((x0 - x1) / (k1 - k0))
                cols["dX_pct"].append((x0 - x1) / x0 * 100 / (k1 - k0))
            n_capped += any(p["capped"] for p in pts)
            for name, p in (("ga", g), ("aco", a)):
                if p is not None:
                    cols[f"K_{name}"].append(p[0])
                    cols[f"hv_{name}"].append(hypervolume_2d([p], ref))
            if g is not None:
                n_worse_ga += front[0][0] > g[0]
                n_better_ga += front[0][0] < g[0]
        s: Row = {"method": method, "M": M, "n": len(insts)}
        for c in ("K_min_nsga", "K_ga", "K_aco", "points", "dX_s", "dX_pct", "hv_nsga", "hv_ga",
                  "hv_aco", "time"):
            s[c] = float(np.mean(cols[c])) if cols[c] else nan
        s["nsga_K_more_than_ga"] = n_worse_ga
        s["nsga_K_fewer_than_ga"] = n_better_ga
        s["n_capped"] = n_capped
        out.append(s)
    return out


def plot(rows: list[Row], ga: dict[Key, tuple[int, float]], aco: dict[Key, tuple[int, float]],
         out: Path) -> None:
    for method in P.METHODS:
        Ms = sorted({r["M"] for r in rows if r["method"] == method})
        if not Ms:
            continue
        fig, axes = plt.subplots(1, len(Ms), figsize=(3.8 * len(Ms), 4.0), squeeze=False)
        for ax, M in zip(axes[0], Ms):
            insts = sorted({r["inst_id"] for r in rows if r["method"] == method and r["M"] == M})
            for inst_id in insts:
                pts = sorted((r["K"], r["aoi"]) for r in rows
                             if (r["M"], r["method"], r["inst_id"]) == (M, method, inst_id))
                ax.plot([k for k, _ in pts], [x for _, x in pts], color=COLORS["nsga"], lw=1.2,
                        alpha=0.55, marker="o", ms=3.5, label="NSGA-II" if inst_id == insts[0] else None)
                for name, src, marker in (("ga", ga, "D"), ("aco", aco, "s")):
                    p = src.get((M, method, inst_id))
                    if p is not None:
                        ax.plot([p[0]], [p[1]], ls="none", marker=marker, ms=6, mec="white",
                                mew=1.0, color=COLORS[name],
                                label=("GA" if name == "ga" else "ACO") if inst_id == insts[0] else None)
            ax.set_title(f"M = {M}", fontsize=10)
            ax.set_xlabel("Số UAV K")
            ax.grid(color="#e5e5e5", lw=0.8)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        axes[0, 0].set_ylabel(r"AoI trung bình $\overline{X}$ (s)")
        fig.suptitle(method, fontsize=11)  # pyright: ignore[reportUnknownMemberType]
        # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig
        fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center",  # pyright: ignore[reportUnknownMemberType]
                   ncol=3, frameon=False, fontsize=9)
        fig.tight_layout(rect=(0, 0.08, 1, 0.95))
        fig.savefig(out / f"pareto_{method}.png", dpi=150)  # pyright: ignore[reportUnknownMemberType]
        plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", type=int, default=5, help="inst_id 0..instances-1")
    ap.add_argument("--insts", type=int, nargs="+", help="chỉ chạy các inst_id này")
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--k-extra", type=int, default=6, help="K tối đa = K* + k_extra")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--ms", type=int, nargs="+", default=list(MS), help="chỉ chạy các M này")
    ap.add_argument("--methods", nargs="+", default=list(P.METHODS), choices=list(P.METHODS),
                    help="chỉ chạy các phương pháp mã hóa này")
    ap.add_argument("--ga-runs", type=Path, default=RESULTS / "exp1_target" / "runs.csv")
    ap.add_argument("--aco-runs", type=Path, default=RESULTS / "exp3_aco" / "runs.csv")
    ap.add_argument("--out", type=Path, help="thư mục kết quả (mặc định results/exp4_nsgaii)")
    ap.add_argument("--summarize-only", action="store_true")
    ap.add_argument("--quick", action="store_true", help="M = 40, 2 instance, ngen 30 (GA vẫn 1000)")
    args = ap.parse_args()
    if args.quick:
        args.instances, args.ngen, args.ms = 2, 30, [40]
    out: Path = args.out or RESULTS / ("exp4_nsgaii_quick" if args.quick else "exp4_nsgaii")
    out.mkdir(parents=True, exist_ok=True)
    fronts_csv = out / "fronts.csv"
    insts: list[int] = args.insts if args.insts is not None else list(range(args.instances))

    rows = read_fronts(fronts_csv, args.ngen, args.k_extra)
    if not args.summarize_only:
        done = {(r["M"], r["method"], r["inst_id"]) for r in rows}
        tasks = [(M, method, inst_id, args.ngen, args.k_extra)
                 for M in args.ms for method in args.methods for inst_id in insts
                 if (M, method, inst_id) not in done]
        total = len(args.ms) * len(args.methods) * len(insts)
        print(f"còn {len(tasks)}/{total} instance chưa chạy trong {fronts_csv}", flush=True)
        with ProcessPoolExecutor(args.workers) as ex:
            futures = [ex.submit(run_instance, t) for t in tasks]
            for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
                r = fut.result()
                append_csv(fronts_csv, r)
                rows += r
                print(f"{i}/{total}", flush=True)

    ga = read_points(args.ga_runs, "config", "aoi")
    aco = read_points(args.aco_runs, "solver", "aco")
    summary = summarize(rows, ga, aco)
    if summary:
        write_csv(out / "summary.csv", summary)
        plot(rows, ga, aco, out)
        for s in summary:
            if s["nsga_K_more_than_ga"]:
                print(f"cảnh báo: {s['method']} M={s['M']}: NSGA-II dùng nhiều UAV hơn GA ở "
                      f"{s['nsga_K_more_than_ga']}/{s['n']} instance")
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
