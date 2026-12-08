"""Thí nghiệm 6: mô phỏng nhiều vòng (Summary.md, mục 2, 2.3.2, 4.6).

Mỗi (thiết bị, phương pháp mã hóa, instance, pin IoT): tọa độ nút cố định qua các vòng, kích
thước gói sinh lại mỗi vòng. Vòng lặp năng lượng IoT (simulation.simulate_energy) chạy cho mọi
vòng, ghi số nút còn sống vào alive.csv; bài toán một vòng chỉ giải ở các vòng --solve-rounds,
bằng GA (objective="target") rồi ACO cùng thời gian chạy như Thí nghiệm 3, phép chia tối ưu X̄.
Năng lượng IoT không phụ thuộc lộ trình nên bỏ qua các vòng không giải không làm sai tập nút sống.

    python experiments/exp6_multiround.py --quick                 # chạy thử
    python experiments/exp6_multiround.py --e-bat-iot 300         # kịch bản pin IoT nhỏ
    python experiments/exp6_multiround.py --devices RE-Mote --methods NoEnc   # chia job

Kết quả: results/exp6_multiround/{alive.csv, runs.csv, summary.csv, rounds_e<pin>.png}. Mỗi vòng
giải xong được ghi nối vào runs.csv ngay; chạy lại chỉ chạy các vòng chưa có, nên chạy tiếp được
khi bị ngắt.
"""

import argparse
import csv
import itertools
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
from uavaoi.aco import run_aco
from uavaoi.evaluate import Result, evaluate_routes
from uavaoi.ga import run_ga
from uavaoi.instance import Instance, make_instance
from uavaoi.model import FloatArray
from uavaoi.simulation import RoundState, round_instance, simulate_energy
from uavaoi.split import aoi_split, min_routes

Row = dict[str, Any]  # một dòng CSV
Scen = tuple[str, str, int, float]  # (thiết bị, phương pháp, inst_id, pin IoT)
Task = tuple[int, str, str, int, float, FloatArray, RoundState, int]

SPLIT = "aoi"
SOLVERS = ("ga", "aco")
COLORS = {"CP-ABE-BSW": "#eb6834", "KB-ABE-GPSW": "#2a78d6", "KB-ABE-YCT": "#1baf7a",
          "NoEnc": "#888888"}
SMALL = 3  # số nút còn sống tối đa để vét cạn mọi hoán vị thay cho GA/ACO


def solve_small(inst: Instance) -> Result:
    """Lời giải chính xác theo (K*, X̄) khi rất ít nút: vét cạn hoán vị, phép chia tối ưu X̄."""
    best: tuple[int, float, Result] | None = None
    for p in itertools.permutations(range(1, inst.n + 1)):
        perm = np.array(p, dtype=np.int64)
        res = evaluate_routes(inst, aoi_split(inst, perm))
        if best is None or (min_routes(inst, perm), res.aoi) < best[:2]:
            best = (min_routes(inst, perm), res.aoi, res)
    assert best is not None
    return best[2]


def run_round(task: Task) -> list[Row]:
    """GA rồi ACO cùng thời gian chạy trên bài toán một vòng của một vòng mô phỏng."""
    M, device, method, inst_id, e_iot, coords, state, ngen = task
    base: Row = dict(M=M, device=device, method=method, inst_id=inst_id, e_bat_iot=e_iot,
                     round=state.round, n_alive=len(state.alive))
    inst = round_instance(coords, state, P.TAU[device][method])
    if inst is None:  # mọi nút đã cạn năng lượng
        return [base | dict(solver=s, K=0, aoi=float("nan"), t_end=float("nan"), time=0.0)
                for s in SOLVERS]
    if inst.n <= SMALL:
        res = solve_small(inst)
        return [base | dict(solver=s, K=res.K, aoi=res.aoi, t_end=res.t_end, time=0.0)
                for s in SOLVERS]
    seed = (100_000 * M + 1000 * P.METHODS.index(method) + inst_id) * 1000 + state.round
    _, res_ga, _, t_ga = run_ga(inst, SPLIT, seed=seed, ngen=ngen, objective="target")
    _, res_aco, _, t_aco = run_aco(inst, SPLIT, seed=seed, time_limit=t_ga)
    return [base | dict(solver="ga", K=res_ga.K, aoi=res_ga.aoi, t_end=res_ga.t_end, time=t_ga),
            base | dict(solver="aco", K=res_aco.K, aoi=res_aco.aoi, t_end=res_aco.t_end,
                        time=t_aco)]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def scen_of(r: dict[str, str] | Row) -> Scen:
    return (str(r["device"]), str(r["method"]), int(r["inst_id"]), float(r["e_bat_iot"]))


def summarize(runs: list[dict[str, str]], alive: list[dict[str, str]]) -> list[Row]:
    """Trung bình trên các instance theo (thiết bị, phương pháp, pin IoT, vòng, bộ giải)."""
    by: defaultdict[tuple[str, str, float, int, str], list[dict[str, str]]] = defaultdict(list)
    for r in runs:
        by[(r["device"], r["method"], float(r["e_bat_iot"]), int(r["round"]), r["solver"])].append(r)
    dead: defaultdict[tuple[str, str, float, int], list[int]] = defaultdict(list)
    for a in alive:
        dead[(a["device"], a["method"], float(a["e_bat_iot"]), int(a["round"]))].append(
            int(a["M"]) - int(a["alive"]))
    out: list[Row] = []
    for (device, method, e_iot, rnd, solver), rs in sorted(by.items()):
        aoi = np.array([float(r["aoi"]) for r in rs])
        out.append(dict(device=device, method=method, e_bat_iot=e_iot, round=rnd, solver=solver,
                        n=len(rs), n_alive=float(np.mean([int(r["n_alive"]) for r in rs])),
                        dead=float(np.mean(dead[(device, method, e_iot, rnd)] or [np.nan])),
                        K=float(np.mean([int(r["K"]) for r in rs])),
                        aoi=float(np.nanmean(aoi)) if np.any(np.isfinite(aoi)) else np.nan,
                        time=float(np.mean([float(r["time"]) for r in rs]))))
    return out


def plot(summary: list[Row], alive: list[dict[str, str]], out: Path) -> None:
    for e_iot in sorted({s["e_bat_iot"] for s in summary}):
        devices = [d for d in P.TAU if any(s["device"] == d and s["e_bat_iot"] == e_iot
                                           for s in summary)]
        fig, axes = plt.subplots(3, len(devices), figsize=(4.4 * len(devices), 8.4), squeeze=False)
        for col, device in enumerate(devices):
            for method in P.METHODS:
                ss = [s for s in summary if (s["device"], s["method"], s["e_bat_iot"])
                      == (device, method, e_iot)]
                for solver, ls in zip(SOLVERS, ("-", "--")):
                    pts = [s for s in ss if s["solver"] == solver]
                    for ax, key in zip(axes[:2, col], ("aoi", "K")):
                        ax.plot([s["round"] for s in pts], [s[key] for s in pts], ls=ls,
                                marker="o", ms=4, color=COLORS[method],
                                label=f"{method} ({solver.upper()})")
                rounds: defaultdict[int, list[int]] = defaultdict(list)
                for a in alive:
                    if (a["device"], a["method"], float(a["e_bat_iot"])) == (device, method, e_iot):
                        rounds[int(a["round"])].append(int(a["alive"]))
                xs = sorted(rounds)
                axes[2, col].plot(xs, [float(np.mean(rounds[x])) for x in xs], color=COLORS[method],
                                  lw=1.8, label=method)
            axes[0, col].set_title(device, fontsize=10)
            axes[2, col].set_xlabel("Vòng")
            for ax in axes[:, col]:
                ax.grid(color="#e5e5e5", lw=0.8)
                for side in ("top", "right"):
                    ax.spines[side].set_visible(False)
        axes[0, 0].set_ylabel(r"AoI trung bình $\overline{X}$ (s)")
        axes[1, 0].set_ylabel("Số UAV K")
        axes[2, 0].set_ylabel("Số nút còn sống")
        # stub của matplotlib chưa annotate *args/**kwargs của legend/savefig/suptitle
        fig.suptitle(f"Pin IoT {e_iot:g} J", fontsize=11)  # pyright: ignore[reportUnknownMemberType]
        fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center",  # pyright: ignore[reportUnknownMemberType]
                   ncol=4, frameon=False, fontsize=8)
        fig.tight_layout(rect=(0, 0.07, 1, 0.97))
        fig.savefig(out / f"rounds_e{e_iot:g}.png", dpi=150)  # pyright: ignore[reportUnknownMemberType]
        plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--M", type=int, default=100)
    ap.add_argument("--rounds", type=int, default=100)
    ap.add_argument("--solve-rounds", type=int, nargs="+", default=[1, 20, 40, 60, 80, 100])
    ap.add_argument("--instances", type=int, default=3, help="inst_id 0..instances-1")
    ap.add_argument("--insts", type=int, nargs="+", help="chỉ chạy các inst_id này")
    ap.add_argument("--devices", nargs="+", default=list(P.TAU), choices=list(P.TAU))
    ap.add_argument("--methods", nargs="+", default=list(P.METHODS), choices=list(P.METHODS))
    ap.add_argument("--e-bat-iot", type=float, default=P.E_BAT_IOT, help="pin IoT ban đầu (J)")
    ap.add_argument("--ngen", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--out", type=Path, help="thư mục kết quả (mặc định results/exp6_multiround)")
    ap.add_argument("--summarize-only", action="store_true")
    ap.add_argument("--quick", action="store_true", help="M 30, 10 vòng, giải vòng 1 và 10, ngen 20")
    args = ap.parse_args()
    if args.quick:
        args.M, args.rounds, args.solve_rounds, args.ngen, args.instances = 30, 10, [1, 10], 20, 1
    out: Path = args.out or RESULTS / ("exp6_multiround_quick" if args.quick else "exp6_multiround")
    out.mkdir(parents=True, exist_ok=True)
    alive_csv, runs_csv = out / "alive.csv", out / "runs.csv"
    insts: list[int] = args.insts if args.insts is not None else list(range(args.instances))
    M: int = args.M

    if not args.summarize_only:
        alive_done = {scen_of(a) for a in read_csv(alive_csv)}
        runs_done = {(*scen_of(r), int(r["round"])) for r in read_csv(runs_csv)
                     if r["solver"] == SOLVERS[-1]}
        tasks: list[Task] = []
        for device in args.devices:
            for method in args.methods:
                tau = P.TAU[device][method]
                for inst_id in insts:
                    scen: Scen = (device, method, inst_id, float(args.e_bat_iot))
                    seed = 1000 * M + inst_id
                    coords = make_instance(M, tau, seed=seed).coords
                    states = simulate_energy(M, tau, P.P_PROC[device], args.rounds, seed=seed,
                                             e_bat_iot=args.e_bat_iot)
                    if scen not in alive_done:
                        append_csv(alive_csv, [dict(M=M, device=device, method=method,
                                                    inst_id=inst_id, e_bat_iot=args.e_bat_iot,
                                                    round=s.round, alive=len(s.alive),
                                                    e_left_min=float(s.energy_left.min()))
                                               for s in states])
                    for r in args.solve_rounds:
                        if 1 <= r <= args.rounds and (*scen, r) not in runs_done:
                            tasks.append((M, device, method, inst_id, float(args.e_bat_iot),
                                          coords, states[r - 1], args.ngen))
        print(f"còn {len(tasks)} vòng chưa giải trong {runs_csv}", flush=True)
        with ProcessPoolExecutor(args.workers) as ex:
            futures = [ex.submit(run_round, t) for t in tasks]
            for i, fut in enumerate(as_completed(futures), 1):
                append_csv(runs_csv, fut.result())
                print(f"{i}/{len(tasks)}", flush=True)

    alive = read_csv(alive_csv)
    summary = summarize(read_csv(runs_csv), alive)
    if summary:
        write_csv(out / "summary.csv", summary)
        plot(summary, alive, out)
    print(f"Đã ghi kết quả vào {out}")


if __name__ == "__main__":
    main()
