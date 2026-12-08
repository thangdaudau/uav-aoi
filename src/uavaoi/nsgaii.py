"""NSGA-II (DEAP) cho mặt Pareto (K, X̄) của bài toán một vòng (notes/Summary.md, mục 3.2).

Cá thể là hoán vị 0..n-1 (nút IoT = gen + 1, như ga.py) cùng gen số nguyên k: số UAV tối đa.
Giải mã: k được kẹp vào [K*, min(n, K* + k_extra)] (K* của hoán vị) và ghi lại vào cá thể, rồi
phép chia tối ưu X̄ cắt hoán vị thành tối đa k lộ trình (split.aoi_split). Hai mục tiêu cực
tiểu là (K thực dùng, X̄); cắt tối đa k đoạn có thể dùng ít hơn k UAV.

Toán tử: OX và đảo đoạn cho hoán vị, đổi k giữa hai cha mẹ khi lai ghép, đột biến k ± 1.
Chọn lọc tools.selNSGA2, thuật toán algorithms.eaMuPlusLambda. Mặt trả về lấy từ kho lưu lời
giải tốt nhất ở từng K trong mọi lần đánh giá.

NSGA-II không có vòng hạ K̄ như GA (3.1a), nên tự nó thường dừng trên K_min; seeds cho phép đưa
sẵn hoán vị có K* nhỏ (exp4 dùng hoán vị của GA) vào quần thể ban đầu, với k = K* của chúng.
"""

import random
import time
from collections.abc import Sequence
from typing import Any

import numpy as np
from deap import algorithms, base, creator, tools  # kiểu lấy từ stub ở typings/deap/

from uavaoi.evaluate import evaluate_routes
from uavaoi.instance import Instance
from uavaoi.split import aoi_split, min_routes

creator.create("FitnessPareto", base.Fitness, weights=(-1.0, -1.0))
creator.create("IndividualPareto", list, fitness=creator.FitnessPareto, k=0)

ParetoPoint = tuple[int, float, list[int]]  # (K thực dùng, X̄, cá thể gen 0..n-1)


def pareto_filter[T: float](points: Sequence[tuple[T, float]]) -> list[tuple[T, float]]:
    """Các điểm (K, X̄) không bị trội (cực tiểu cả hai), sắp theo K tăng, X̄ giảm ngặt."""
    out: list[tuple[T, float]] = []
    for k, x in sorted(points):
        if not out or x < out[-1][1]:
            out.append((k, x))
    return out


def hypervolume_2d(front: Sequence[tuple[float, float]], ref: tuple[float, float]) -> float:
    """Hypervolume của mặt hai mục tiêu (cực tiểu) so với điểm tham chiếu ref."""
    pts = pareto_filter([(k, x) for k, x in front if k < ref[0] and x < ref[1]])
    hv = 0.0
    for idx, (k, x) in enumerate(pts):
        k_next = pts[idx + 1][0] if idx + 1 < len(pts) else ref[0]
        hv += (k_next - k) * (ref[1] - x)
    return hv


def run_nsga2(inst: Instance, seed: int, mu: int = 60, lambda_: int = 60, ngen: int = 1000,
              cxpb: float = 0.8, mutpb: float = 0.2,
              k_extra: int = 6,
              seeds: Sequence[Sequence[int]] = ()) -> tuple[list[ParetoPoint], float]:
    """Chạy NSGA-II. Trả về (mặt Pareto: K tăng dần, X̄ giảm ngặt; thời gian chạy).

    seeds: cá thể (gen 0..n-1) thay cho các cá thể ngẫu nhiên đầu tiên của quần thể ban đầu.
    """
    random.seed(seed)
    n = inst.n
    archive: dict[int, tuple[float, list[int]]] = {}  # K thực dùng -> (X̄ tốt nhất, cá thể)

    def perm_of(ind: Sequence[int]) -> Any:
        return np.asarray(ind, dtype=np.int64) + 1

    def init() -> Any:
        ind = creator.IndividualPareto(random.sample(range(n), n))
        ind.k = min_routes(inst, perm_of(ind)) + random.randint(0, k_extra)
        return ind

    def evaluate(ind: Any) -> tuple[float, float]:
        perm = perm_of(ind)
        k_star = min_routes(inst, perm)
        ind.k = max(k_star, min(int(ind.k), n, k_star + k_extra))  # sửa gen k (Lamarck)
        res = evaluate_routes(inst, aoi_split(inst, perm, ind.k))
        if res.K not in archive or res.aoi < archive[res.K][0]:
            archive[res.K] = (res.aoi, [int(g) for g in ind])
        return float(res.K), res.aoi

    def mate(a: Any, b: Any) -> tuple[Any, Any]:
        tools.cxOrdered(a, b)
        if random.random() < 0.5:
            a.k, b.k = b.k, a.k
        return a, b

    def mutate(ind: Any) -> tuple[Any]:
        tools.mutInversion(ind)
        if random.random() < 0.5:
            ind.k += random.choice((-1, 1))
        return (ind,)

    tb = base.Toolbox()
    tb.register("individual", init)
    tb.register("population", tools.initRepeat, list, tb.individual)
    tb.register("evaluate", evaluate)
    tb.register("mate", mate)
    tb.register("mutate", mutate)
    tb.register("select", tools.selNSGA2)

    t0 = time.perf_counter()
    pop: list[Any] = tb.population(n=mu)
    for i, s in enumerate(list(seeds)[:mu]):
        pop[i][:] = [int(g) for g in s]
        pop[i].k = min_routes(inst, perm_of(pop[i]))
    for ind in pop:
        ind.fitness.values = evaluate(ind)
    pop = tb.select(pop, mu)  # gán crowding distance trước vòng lặp, như ví dụ NSGA-II của DEAP
    algorithms.eaMuPlusLambda(pop, tb, mu, lambda_, cxpb, mutpb, ngen, verbose=False)
    elapsed = time.perf_counter() - t0
    front = pareto_filter([(k, x) for k, (x, _) in archive.items()])
    return [(k, x, archive[k][1]) for k, x in front], elapsed
