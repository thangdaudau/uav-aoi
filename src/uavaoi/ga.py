"""Giải thuật di truyền (DEAP) cho bài toán một vòng.

Cá thể là hoán vị các nút; giải mã bằng một phép chia trong split.py
(tham lam hoặc cân bằng). Xem notes/Summary.md, mục 3.

Cá thể là hoán vị của 0..n-1 (tools.cxOrdered của DEAP dùng giá trị gen làm chỉ số);
nút IoT tương ứng là gen + 1 vì nút 0 là trạm.
"""

import random
import time
from collections.abc import Sequence
from typing import Any

import numpy as np
from deap import algorithms, base, creator, tools  # kiểu lấy từ stub ở typings/deap/

from uavaoi.evaluate import Result, evaluate_routes
from uavaoi.instance import Instance
from uavaoi.split import SPLITS

# creator.create và Toolbox.register sinh lớp/hàm lúc chạy nên các tên đó (creator.Individual,
# tb.population, ...) có kiểu Any; phần còn lại của DEAP có kiểu đầy đủ từ stub.
creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
creator.create("Individual", list, fitness=creator.FitnessMin)


def decode(inst: Instance, ind: Sequence[int], split: str) -> Result:
    """Cá thể -> phép chia -> các lộ trình -> Result (X̄, K, t_end, năng lượng)."""
    perm = np.asarray(ind, dtype=np.int64) + 1
    return evaluate_routes(inst, SPLITS[split](inst, perm))


def run_ga(inst: Instance, split: str, seed: int, pop: int = 60, ngen: int = 1000,
           cxpb: float = 0.8, mutpb: float = 0.2, tournsize: int = 3,
           verbose: bool = False) -> tuple[list[int], Result, list[float], float]:
    """Chạy GA.

    Trả về (cá thể tốt nhất, Result của nó, X̄ nhỏ nhất của quần thể qua từng thế hệ,
    thời gian chạy).
    """
    random.seed(seed)
    n = inst.n

    def evaluate(ind: Sequence[int]) -> tuple[float]:
        return (decode(inst, ind, split).aoi,)

    def fitness_value(ind: Any) -> float:
        return float(ind.fitness.values[0])

    tb = base.Toolbox()
    tb.register("indices", random.sample, range(n), n)
    tb.register("individual", tools.initIterate, creator.Individual, tb.indices)
    tb.register("population", tools.initRepeat, list, tb.individual)
    tb.register("evaluate", evaluate)
    tb.register("mate", tools.cxOrdered)
    tb.register("mutate", tools.mutInversion)
    tb.register("select", tools.selTournament, tournsize=tournsize)

    stats = tools.Statistics(fitness_value)
    stats.register("min", np.min)
    stats.register("avg", np.mean)
    stats.register("std", np.std)
    hof = tools.HallOfFame(1)

    t0 = time.perf_counter()
    _, logbook = algorithms.eaSimple(tb.population(n=pop), tb, cxpb=cxpb, mutpb=mutpb,
                                     ngen=ngen, stats=stats, halloffame=hof, verbose=verbose)
    elapsed = time.perf_counter() - t0
    best = [int(g) for g in hof[0]]
    curve = [float(v) for v in logbook.select("min")]
    return best, decode(inst, best, split), curve, elapsed
