"""Thí nghiệm 2: GA (ba phép chia) so với nghiệm tối ưu của MIP ở M nhỏ.

Lưới: pin UAV x M x phương pháp mã hóa (ESP32) x topology. Pin 100 kJ là tham số của
bài báo, ở M nhỏ hầu như luôn cho K = 1 nên các phép chia trùng nhau; pin 40 kJ ép K >= 2.
Mỗi ô chạy GA với phép chia tham lam, cân bằng năng lượng và tối ưu X̄ (cùng topology,
cùng seed GA), rồi giải MIP với K bằng K của từng lời giải GA. Gap của GA tính so với MIP
ở cùng K, chỉ trên các lần MIP chứng minh được tối ưu.

    python experiments/exp2_mip.py --quick      # chạy thử, ghi vào results/exp2_mip_quick/
    python experiments/exp2_mip.py              # đầy đủ, 10 topology

Kết quả: results/exp2_mip/{runs.csv, summary.csv, gap_time.png}. Mỗi ô chạy xong được
ghi nối vào runs.csv ngay; chạy lại chỉ chạy các phép chia và các K chưa có (cùng ngen).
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
SPLITS = ("greedy", "balanced", "aoi")
RESULTS = Path(__file__).resolve().parents[1] / "results"
INT_COLS = ("e_bat_kj", "M", "topo", "ngen", "K_cap", "K", "optimal")
FLOAT_COLS = ("aoi", "lower_bound", "gap", "time")
COLORS = {"greedy": "#2a78d6", "balanced": "#eb6834", "aoi": "#eda100"}
LABELS = {"greedy": "GA + chia tham lam", "balanced": "GA + chia cân bằng",
          "aoi": "GA + chia tối ưu X̄"}

Task = tuple[int, int, str, int, int, float, tuple[str, ...], frozenset[int]]


def run_cell(task: Task) -> list[Row]:
    """Chạy GA cho các phép chia trong task, rồi MIP cho các K mới (chưa có trong solved)."""
    e_bat_kj, M, method, topo, ngen, time_limit, splits, solved = task
    inst = make_instance(M, P.TAU[DEVICE][method], seed=1000 * M + topo, e_bat=e_bat_kj * 1e3)
    ga_seed = 100_000 * M + 1000 * P.METHODS.index(method) + topo  # như thí nghiệm 1
    base: Row = dict(e_bat_kj=e_bat_kj, M=M, method=method, topo=topo, ngen=ngen)
    rows: list[Row] = []
    for split in splits:
        _, res, _, elapsed = run_ga(inst, split, seed=ga_seed, ngen=ngen, objective="aoi")  # Legacy, Summary §5
        rows.append(base | dict(solver=split, K_cap=res.K, aoi=res.aoi, K=res.K, optimal=0,
                                lower_bound=np.nan, gap=np.nan, time=elapsed))
    for K in sorted({r["K"] for r in rows} - solved):
        sol = solve_mip(inst, K, time_limit=time_limit)
        res = sol.result
        rows.append(base | dict(solver="mip", K_cap=K, aoi=res.aoi if res else np.nan,
                                K=res.K if res else 0, optimal=int(sol.optimal),
                                lower_bound=sol.lower_bound, gap=sol.gap, time=sol.time))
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
    # (pin, method, M) -> topo -> danh sách dòng
    by: defaultdict[tuple[int, str, int], dict[int, list[Row]]] = defaultdict(dict)
    for r in rows:
        by[(r["e_bat_kj"], r["method"], r["M"])].setdefault(r["topo"], []).append(r)
    out: list[Row] = []
    for (e_bat_kj, method, M), topos in sorted(
            by.items(), key=lambda kv: (-kv[0][0], METHODS.index(kv[0][1]), kv[0][2])):
        mips = [r for rs in topos.values() for r in rs if r["solver"] == "mip"]
        t = np.array([r["time"] for r in mips])
        ks = [r["K"] for rs in topos.values() for r in rs if r["solver"] in SPLITS]
        s: Row = dict(e_bat_kj=e_bat_kj, method=method, M=M, n=len(topos),
                      K_mean=round(float(np.mean(ks)), 2), mip_runs=len(mips),
                      mip_optimal=sum(r["optimal"] for r in mips),
                      mip_time_mean=round(float(t.mean()), 2), mip_time_max=round(float(t.max()), 2))
        for split in SPLITS:
            gaps: list[float] = []
            for rs in topos.values():
                ga = next(r for r in rs if r["solver"] == split)
                mip = next(r for r in rs if r["solver"] == "mip" and r["K_cap"] == ga["K"])
                if mip["optimal"]:
                    gaps.append((ga["aoi"] - mip["aoi"]) / mip["aoi"] * 100)
            g = np.array(gaps)
            s[f"gap_mean_{split}"] = round(float(g.mean()), 2) if len(g) else np.nan
            s[f"gap_max_{split}"] = round(float(g.max()), 2) if len(g) else np.nan
            # số topology GA đạt tối ưu, trong dung sai mip_rel_gap = 1e-4 (0,01%) của MIP
            s[f"hit_{split}"] = int(np.sum(g < 0.01))
        out.append(s)
    return out


def plot(summary: list[Row], path: Path) -> None:
    panels = [(b, m) for b in E_BATS_KJ for m in METHODS
              if any(s["e_bat_kj"] == b and s["method"] == m for s in summary)]
    fig, axes = plt.subplots(2, len(panels), figsize=(3.2 * len(panels), 6.2), squeeze=False,
                             sharey="row")
    for col, (e_bat_kj, method) in enumerate(panels):
        ss = [s for s in summary if s["e_bat_kj"] == e_bat_kj and s["method"] == method]
        Ms = [s["M"] for s in ss]
        ax = axes[0, col]
        for split, marker in zip(SPLITS, "os^"):
            ax.plot(Ms, [s[f"gap_mean_{split}"] for s in ss], color=COLORS[split], lw=2,
                    marker=marker, ms=6, mec="white", mew=1.5, label=LABELS[split])
        ax.set_title(f"{method}, pin {e_bat_kj} kJ", fontsize=10)
        ax = axes[1, col]
        ax.plot(Ms, [s["mip_time_mean"] for s in ss], color="#555555", lw=2, marker="D", ms=6,
                mec="white", mew=1.5)
        ax.set_yscale("log")
        ax.set_xlabel("Số thiết bị IoT M")
        for ax in axes[:, col]:
            ax.set_xticks(Ms)
            ax.grid(axis="y", color="#e5e5e5", lw=0.8)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
    axes[0, 0].set_ylabel(r"Gap $\overline{X}$ của GA so với MIP (%)")
    axes[1, 0].set_ylabel("Thời gian giải MIP (s)")
    # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center",  # pyright: ignore[reportUnknownMemberType]
               ncol=3, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=150)  # pyright: ignore[reportUnknownMemberType]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topologies", type=int, default=10)
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--time-limit", type=float, default=600.0, help="giây cho mỗi lần giải MIP")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--quick", action="store_true", help="2 topology, ngen 20, MIP 30 s")
    args = ap.parse_args()
    if args.quick:
        args.topologies, args.ngen, args.time_limit = 2, 20, 30.0
    out = RESULTS / ("exp2_mip_quick" if args.quick else "exp2_mip")
    out.mkdir(parents=True, exist_ok=True)
    runs_csv = out / "runs.csv"

    rows = [r for r in read_runs(runs_csv, args.ngen) if r["topo"] < args.topologies]
    cells: defaultdict[tuple[int, int, str, int], list[Row]] = defaultdict(list)
    for r in rows:
        cells[(r["e_bat_kj"], r["M"], r["method"], r["topo"])].append(r)
    tasks: list[Task] = []
    for b in E_BATS_KJ:
        for M in MS:
            for method in METHODS:
                for topo in range(args.topologies):
                    have = cells[(b, M, method, topo)]
                    todo = tuple(s for s in SPLITS if all(r["solver"] != s for r in have))
                    solved = frozenset(r["K_cap"] for r in have if r["solver"] == "mip")
                    if todo:
                        tasks.append((b, M, method, topo, args.ngen, args.time_limit, todo, solved))
    total = len(E_BATS_KJ) * len(MS) * len(METHODS) * args.topologies
    print(f"còn {len(tasks)}/{total} ô chưa đủ phép chia trong {runs_csv}", flush=True)
    with ProcessPoolExecutor(args.workers) as ex:
        futures = [ex.submit(run_cell, t) for t in tasks]
        for i, fut in enumerate(as_completed(futures), total - len(tasks) + 1):
            r = fut.result()
            append_csv(runs_csv, r)
            rows += r
            print(f"{i}/{total}", flush=True)

    summary = summarize(rows)
    write_csv(out / "summary.csv", summary)
    plot(summary, out / "gap_time.png")
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
