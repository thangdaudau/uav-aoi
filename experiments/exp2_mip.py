"""Thí nghiệm 2: GA với mục tiêu phân cấp so với MIP phân cấp ở M nhỏ.

Kịch bản: pin UAV x M x phương pháp mã hóa (ESP32), mỗi kịch bản nhiều instance. Pin 100 kJ
(Summary.md, mục 2.7) ở M nhỏ hầu như luôn cho K = 1; pin 40 kJ ép K >= 2. Mỗi instance chạy
GA (objective="target") với ba phép chia, đối chứng GA ngây thơ (objective="lex", phép chia
tối ưu X̄), và MIP phân cấp: giải K = 1, 2, ... đến K đầu tiên
có lời giải (K_min), các K nhỏ hơn phải được chứng minh không khả thi.

    python experiments/exp2_mip.py --quick      # chạy thử, ghi vào results/exp2_target_quick/
    python experiments/exp2_mip.py              # đầy đủ, 10 instance mỗi kịch bản

Kết quả: results/exp2_target/{runs.csv, summary.csv, kmin_gap_time.png}. Mỗi instance chạy
xong được ghi nối vào runs.csv ngay; chạy lại chỉ chạy các cấu hình còn thiếu (cùng ngen).
Kết quả GA chỉ X̄ so với MIP ở cùng K tái lập bằng bản ở commit 7621a2a.
Xem notes/Summary.md, mục 4.2.
"""

import argparse
import csv
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from uavaoi import params as P
from uavaoi.ga import run_ga
from uavaoi.instance import make_instance
from uavaoi.mip import solve_mip

Row = dict[str, Any]  # một dòng CSV

DEVICE = "ESP32"
E_BATS_KJ = (100, 40)
MS = (5, 6, 7, 8)
METHODS = ("CP-ABE-BSW", "NoEnc")
CONFIGS = {"greedy": ("greedy", "target"), "balanced": ("balanced", "target"),
           "aoi": ("aoi", "target"), "lex": ("aoi", "lex")}  # tên -> (split, objective)
RESULTS = Path(__file__).resolve().parents[1] / "results"
INT_COLS = ("e_bat_kj", "M", "inst_id", "ngen", "K", "optimal", "infeasible")
FLOAT_COLS = ("aoi", "lower_bound", "gap", "time")
COLORS = {"greedy": "#2a78d6", "balanced": "#eb6834", "aoi": "#eda100", "lex": "#888888"}
LABELS = {"greedy": "GA + chia tham lam", "balanced": "GA + chia cân bằng",
          "aoi": "GA + chia tối ưu X̄", "lex": "GA ngây thơ + chia tối ưu X̄"}

Task = tuple[int, int, str, int, int, float, tuple[str, ...], bool]


def run_instance(task: Task) -> list[Row]:
    """Chạy GA cho các cấu hình trong task, rồi MIP phân cấp nếu instance chưa có."""
    e_bat_kj, M, method, inst_id, ngen, time_limit, configs, need_mip = task
    inst = make_instance(M, P.TAU[DEVICE][method], seed=1000 * M + inst_id, e_bat=e_bat_kj * 1e3)
    ga_seed = 100_000 * M + 1000 * P.METHODS.index(method) + inst_id  # như thí nghiệm 1
    base: Row = dict(e_bat_kj=e_bat_kj, M=M, method=method, inst_id=inst_id, ngen=ngen)
    rows: list[Row] = []
    for config in configs:
        split, objective = CONFIGS[config]
        _, res, _, elapsed = run_ga(inst, split, seed=ga_seed, ngen=ngen, objective=objective)
        rows.append(base | dict(solver=config, K=res.K, aoi=res.aoi, optimal=0, infeasible=0,
                                lower_bound=np.nan, gap=np.nan, time=elapsed))
    for K in range(1, M + 1) if need_mip else ():
        sol = solve_mip(inst, K, time_limit=time_limit)
        rows.append(base | dict(solver="mip", K=K, aoi=sol.result.aoi if sol.result else np.nan,
                                optimal=int(sol.optimal), infeasible=int(sol.infeasible),
                                lower_bound=sol.lower_bound, gap=sol.gap, time=sol.time))
        if sol.result is not None:
            break
    return rows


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
    """Các dòng của runs.csv ứng với ngen đã cho."""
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
    # (pin, method, M) -> inst_id -> danh sách dòng
    by: defaultdict[tuple[int, str, int], dict[int, list[Row]]] = defaultdict(dict)
    for r in rows:
        by[(r["e_bat_kj"], r["method"], r["M"])].setdefault(r["inst_id"], []).append(r)
    out: list[Row] = []
    for (e_bat_kj, method, M), insts in sorted(
            by.items(), key=lambda kv: (-kv[0][0], METHODS.index(kv[0][1]), kv[0][2])):
        # K_min chắc chắn: K cuối có lời giải tối ưu, mọi K nhỏ hơn chứng minh không khả thi
        ref: dict[int, Row] = {}
        times: list[float] = []
        for inst_id, rs in insts.items():
            mips = sorted((r for r in rs if r["solver"] == "mip"), key=lambda r: r["K"])
            times.append(sum(r["time"] for r in mips))
            if (mips and mips[-1]["optimal"] and not np.isnan(mips[-1]["aoi"])
                    and all(r["infeasible"] for r in mips[:-1])):
                ref[inst_id] = mips[-1]
        s: Row = dict(e_bat_kj=e_bat_kj, method=method, M=M, n=len(insts), n_ref=len(ref),
                      K_min_mean=round(float(np.mean([r["K"] for r in ref.values()])), 2),
                      mip_time_mean=round(float(np.mean(times)), 2),
                      mip_time_max=round(float(np.max(times)), 2))
        for config in CONFIGS:
            ga = {t: next(r for r in insts[t] if r["solver"] == config) for t in ref}
            at_min = [t for t in ref if ga[t]["K"] == ref[t]["K"]]
            g = np.array([(ga[t]["aoi"] - ref[t]["aoi"]) / ref[t]["aoi"] * 100 for t in at_min])
            s[f"kmin_{config}"] = len(at_min)  # số instance GA đạt K_min
            s[f"gap_mean_{config}"] = round(float(g.mean()), 2) if len(g) else np.nan
            s[f"gap_max_{config}"] = round(float(g.max()), 2) if len(g) else np.nan
            # đạt tối ưu, trong dung sai mip_rel_gap = 1e-4 (0,01%) của MIP
            s[f"hit_{config}"] = int(np.sum(g < 0.01))
        out.append(s)
    return out


def plot(summary: list[Row], path: Path) -> None:
    panels = [(b, m) for b in E_BATS_KJ for m in METHODS
              if any(s["e_bat_kj"] == b and s["method"] == m for s in summary)]
    fig, axes = plt.subplots(3, len(panels), figsize=(3.2 * len(panels), 8.6), squeeze=False,
                             sharey="row")
    for col, (e_bat_kj, method) in enumerate(panels):
        ss = [s for s in summary if s["e_bat_kj"] == e_bat_kj and s["method"] == method]
        Ms = [s["M"] for s in ss]
        for ax, key in zip(axes[:2, col], ("kmin", "gap_mean")):
            for config, marker in zip(CONFIGS, "os^D"):
                ys = [100 * s[f"kmin_{config}"] / s["n_ref"] if key == "kmin"
                      else s[f"gap_mean_{config}"] for s in ss]
                ax.plot(Ms, ys, color=COLORS[config], lw=2, marker=marker, ms=6, mec="white",
                        mew=1.5, label=LABELS[config])
        axes[0, col].set_title(f"{method}, pin {e_bat_kj} kJ", fontsize=10)
        ax = axes[2, col]
        ax.plot(Ms, [s["mip_time_mean"] for s in ss], color="#555555", lw=2, marker="D", ms=6,
                mec="white", mew=1.5)
        ax.set_yscale("log")
        ax.set_xlabel("Số thiết bị IoT M")
        for ax in axes[:, col]:
            ax.set_xticks(Ms)
            ax.grid(axis="y", color="#e5e5e5", lw=0.8)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
    axes[0, 0].set_ylabel(r"Instance GA đạt $K_{\min}$ (%)")
    axes[1, 0].set_ylabel(r"Gap $\overline{X}$ ở $K_{\min}$ (%)")
    axes[2, 0].set_ylabel("Thời gian MIP phân cấp (s)")
    # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center",  # pyright: ignore[reportUnknownMemberType]
               ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=150)  # pyright: ignore[reportUnknownMemberType]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", type=int, default=10)
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--time-limit", type=float, default=600.0, help="giây cho mỗi lần giải MIP")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--e-bats", type=int, nargs="+", default=list(E_BATS_KJ),
                    help="chỉ chạy các mức pin này (kJ)")
    ap.add_argument("--quick", action="store_true", help="2 instance, ngen 20, MIP 30 s")
    args = ap.parse_args()
    if args.quick:
        args.instances, args.ngen, args.time_limit = 2, 20, 30.0
    out = RESULTS / ("exp2_target_quick" if args.quick else "exp2_target")
    out.mkdir(parents=True, exist_ok=True)
    runs_csv = out / "runs.csv"

    rows = [r for r in read_runs(runs_csv, args.ngen)
            if r["inst_id"] < args.instances and r["e_bat_kj"] in args.e_bats]
    by_inst: defaultdict[tuple[int, int, str, int], list[Row]] = defaultdict(list)
    for r in rows:
        by_inst[(r["e_bat_kj"], r["M"], r["method"], r["inst_id"])].append(r)
    tasks: list[Task] = []
    for b in args.e_bats:
        for M in MS:
            for method in METHODS:
                for inst_id in range(args.instances):
                    have = by_inst[(b, M, method, inst_id)]
                    todo = tuple(c for c in CONFIGS if all(r["solver"] != c for r in have))
                    need_mip = all(r["solver"] != "mip" for r in have)
                    if todo or need_mip:
                        tasks.append((b, M, method, inst_id, args.ngen, args.time_limit, todo,
                                      need_mip))
    total = len(args.e_bats) * len(MS) * len(METHODS) * args.instances
    print(f"còn {len(tasks)}/{total} instance chưa đủ cấu hình trong {runs_csv}", flush=True)
    with ProcessPoolExecutor(args.workers) as ex:
        futures = [ex.submit(run_instance, t) for t in tasks]
        for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
            r = fut.result()
            append_csv(runs_csv, r)
            rows += r
            print(f"{i}/{total}", flush=True)

    summary = summarize(rows)
    write_csv(out / "summary.csv", summary)
    plot(summary, out / "kmin_gap_time.png")
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
