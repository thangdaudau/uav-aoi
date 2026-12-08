"""Giải thuật di truyền (DEAP) cho bài toán một vòng.

Cá thể là hoán vị các nút; giải mã bằng một phép chia trong split.py. Xem
notes/Summary.md, mục 3.1a.

Cá thể là hoán vị của 0..n-1 (tools.cxOrdered của DEAP dùng giá trị gen làm chỉ số);
nút IoT tương ứng là gen + 1 vì nút 0 là trạm.

Mục tiêu (DEAP so sánh fitness nhiều giá trị theo thứ tự từ điển):
- "target" (gọi là "GA"): mức K̄ giảm dần; fitness (V_K̄, K*, X̄), V_K̄ là phần vượt pin khi
  ép vào K̄ UAV. Tìm K nhỏ nhất rồi X̄ nhỏ nhất với K đó.
- "lex" (đối chứng, gọi là "GA ngây thơ"): fitness (K*, X̄), không có mức K̄.
- "aoi" (đối chứng, gọi là "GA chỉ X̄"): chỉ X̄, K là số đoạn phép chia cắt ra.
"""

import random
import time
from collections.abc import Sequence
from typing import Any

import numpy as np
from deap import algorithms, base, creator, tools  # kiểu lấy từ stub ở typings/deap/

from uavaoi.evaluate import Result, evaluate_routes
from uavaoi.instance import Instance
from uavaoi.split import SPLITS, min_excess, min_routes

# creator.create và Toolbox.register sinh lớp/hàm lúc chạy nên các tên đó (creator.Individual,
# tb.population, ...) có kiểu Any; phần còn lại của DEAP có kiểu đầy đủ từ stub.
creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
creator.create("Individual", list, fitness=creator.FitnessMin)
creator.create("FitnessLex", base.Fitness, weights=(-1.0, -1.0))
creator.create("IndividualLex", list, fitness=creator.FitnessLex)
creator.create("FitnessTarget", base.Fitness, weights=(-1.0, -1.0, -1.0))
creator.create("IndividualTarget", list, fitness=creator.FitnessTarget)
OBJECTIVES = ("target", "lex", "aoi")
CROSSOVERS = ("ox", "pmx")  # Order crossover, Partially mapped crossover
MUTATIONS = ("inversion", "shuffle")  # đảo đoạn, tráo vị trí (mutShuffleIndexes, indpb 0,05)
_IND_CLS: dict[str, Any] = {"target": creator.IndividualTarget, "lex": creator.IndividualLex,
                            "aoi": creator.Individual}


def decode(inst: Instance, ind: Sequence[int], split: str) -> Result:
    """Cá thể -> phép chia -> các lộ trình -> Result (X̄, K, t_end, năng lượng)."""
    perm = np.asarray(ind, dtype=np.int64) + 1
    return evaluate_routes(inst, SPLITS[split](inst, perm))


def run_ga(inst: Instance, split: str, seed: int, pop: int = 60, ngen: int = 1000,
           cxpb: float = 0.8, mutpb: float = 0.2, tournsize: int = 3,
           objective: str = "target", g_stall: int = 100, crossover: str = "ox",
           mutation: str = "inversion",
           verbose: bool = False) -> tuple[list[int], Result, list[float], float]:
    """Chạy GA.

    crossover, mutation: toán tử (CROSSOVERS, MUTATIONS); mặc định OX và đảo đoạn như 3.1a, các
    lựa chọn khác dùng cho Thí nghiệm 7 (độ nhạy).

    Trả về (cá thể tốt nhất, Result của nó, X̄ theo từng thế hệ, thời gian chạy). Với
    "aoi"/"lex", X̄ của cá thể tốt nhất trong quần thể; với "target", X̄ của lời giải tốt
    nhất đã gặp ở mức K nhỏ nhất đạt được.
    """
    if crossover not in CROSSOVERS or mutation not in MUTATIONS:
        raise ValueError(f"toán tử không hợp lệ: {crossover}, {mutation}")
    random.seed(seed)
    n = inst.n
    tb = base.Toolbox()
    tb.register("indices", random.sample, range(n), n)
    tb.register("individual", tools.initIterate, _IND_CLS[objective], tb.indices)
    tb.register("population", tools.initRepeat, list, tb.individual)
    if crossover == "ox":
        tb.register("mate", tools.cxOrdered)
    else:
        tb.register("mate", tools.cxPartialyMatched)
    if mutation == "inversion":
        tb.register("mutate", tools.mutInversion)
    else:
        tb.register("mutate", tools.mutShuffleIndexes, indpb=0.05)
    tb.register("select", tools.selTournament, tournsize=tournsize)

    t0 = time.perf_counter()
    if objective == "target":
        best, curve = _evolve_target(inst, split, tb, pop, ngen, cxpb, mutpb, g_stall, verbose)
    else:
        best, curve = _evolve_simple(inst, split, tb, pop, ngen, cxpb, mutpb, objective, verbose)
    elapsed = time.perf_counter() - t0
    return best, decode(inst, best, split), curve, elapsed


def _evolve_simple(inst: Instance, split: str, tb: base.Toolbox, pop: int, ngen: int,
                   cxpb: float, mutpb: float, objective: str,
                   verbose: bool) -> tuple[list[int], list[float]]:
    """"aoi"/"lex": eaSimple với fitness cố định."""

    def evaluate(ind: Sequence[int]) -> tuple[float, ...]:
        res = decode(inst, ind, split)
        return (float(res.K), res.aoi) if objective == "lex" else (res.aoi,)

    def fitness_values(ind: Any) -> tuple[float, ...]:
        return tuple(float(v) for v in ind.fitness.values)

    def mean_x(vs: list[tuple[float, ...]]) -> float:
        return float(np.mean([v[-1] for v in vs]))

    def std_x(vs: list[tuple[float, ...]]) -> float:
        return float(np.std([v[-1] for v in vs]))

    tb.register("evaluate", evaluate)
    stats = tools.Statistics(fitness_values)
    stats.register("best", min)  # tuple nhỏ nhất theo thứ tự từ điển = cá thể tốt nhất
    stats.register("avg", mean_x)  # X̄ trung bình của quần thể
    stats.register("std", std_x)
    hof = tools.HallOfFame(1)
    _, logbook = algorithms.eaSimple(tb.population(n=pop), tb, cxpb=cxpb, mutpb=mutpb,
                                     ngen=ngen, stats=stats, halloffame=hof, verbose=verbose)
    return [int(g) for g in hof[0]], [float(v[-1]) for v in logbook.select("best")]


def _evolve_target(inst: Instance, split: str, tb: base.Toolbox, pop: int, ngen: int,
                   cxpb: float, mutpb: float, g_stall: int,
                   verbose: bool) -> tuple[list[int], list[float]]:
    """"target": vòng thế hệ như eaSimple, mức K̄ giảm dần (Summary.md, 3.1a)."""
    k = 0  # mức K̄
    best_key = (np.inf, np.inf)  # (K*, X̄) tốt nhất đã gặp
    best: list[int] = []

    def evaluate(ind: Sequence[int]) -> tuple[float, float, float]:
        nonlocal best_key, best
        perm = np.asarray(ind, dtype=np.int64) + 1
        k_star = min_routes(inst, perm)
        if k_star > k:
            return (min_excess(inst, perm, k), float(k_star), 0.0)
        aoi = evaluate_routes(inst, SPLITS[split](inst, perm)).aoi
        if (k_star, aoi) < best_key:
            best_key, best = (k_star, aoi), [int(g) for g in ind]
        return (0.0, float(k_star), aoi)

    def assign(inds: list[Any]) -> None:
        for ind in inds:
            if not ind.fitness.valid:
                ind.fitness.values = evaluate(ind)

    def reach(inds: list[Any]) -> bool:
        return any(ind.fitness.values[0] == 0.0 for ind in inds)

    def retarget(new_k: int, inds: list[Any]) -> None:
        nonlocal k
        k = new_k
        for ind in inds:
            del ind.fitness.values
        assign(inds)

    def save(inds: list[Any]) -> list[Any]:
        return [tb.clone(ind) for ind in inds]

    population: list[Any] = tb.population(n=pop)
    k = min(min_routes(inst, np.asarray(ind, dtype=np.int64) + 1) for ind in population)
    assign(population)
    # k_ok: mức K nhỏ nhất đã đạt; saved: quần thể lúc đạt mức đó (fitness tính ở K = k_ok)
    k_ok, saved, final, stall = k, save(population), k == 1, 0
    if not final:
        retarget(k - 1, population)
    curve = [float(best_key[1])]
    for gen in range(1, ngen + 1):
        offspring = algorithms.varAnd(tb.select(population, len(population)), tb, cxpb, mutpb)
        assign(offspring)
        population[:] = offspring
        if not final:
            if reach(population):
                k_ok, saved, stall = k, save(population), 0
                final = k == 1
                if not final:
                    retarget(k - 1, population)
            else:
                stall += 1
                if stall >= g_stall:  # quay về mức k_ok với quần thể đã lưu
                    final, k = True, k_ok
                    population[:] = saved
        curve.append(float(best_key[1]))
        if verbose:
            print(f"gen {gen}: mức K̄ {k}, tốt nhất (K, X̄) = {best_key}")
    return best, curve
