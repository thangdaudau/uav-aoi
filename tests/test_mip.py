"""Kiểm tra MIP với lời giải vét cạn trên bài toán nhỏ."""

import itertools

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.evaluate import evaluate_routes, route_energy
from uavaoi.ga import decode, run_ga
from uavaoi.instance import Instance, build_instance
from uavaoi.mip import solve_mip


def brute_force(inst: Instance, K: int) -> float:
    """X̄ nhỏ nhất trên mọi hoán vị x mọi cách cắt thành <= K đoạn khả thi pin."""
    n = inst.n
    best = np.inf
    for perm in itertools.permutations(range(1, n + 1)):
        p = np.array(perm, dtype=np.int64)
        for k in range(1, K + 1):
            for cuts in itertools.combinations(range(1, n), k - 1):
                b = (0, *cuts, n)
                routes = [p[i:j] for i, j in zip(b[:-1], b[1:])]
                if all(route_energy(inst, r) <= inst.e_bat for r in routes):
                    best = min(best, evaluate_routes(inst, routes).aoi)
    return best


@pytest.mark.parametrize(("seed", "K", "e_bat"),
                         [(0, 1, np.inf), (1, 2, 40e3), (2, 2, 60e3), (3, 3, 40e3), (4, 3, 30e3)])
def test_mip_matches_brute_force(seed: int, K: int, e_bat: float) -> None:
    rng = np.random.default_rng(seed)
    inst = build_instance(rng.uniform(0, P.AREA, (6, 2)), rng.choice(P.PACKET_SIZES, 6), 0.25,
                          e_bat=e_bat)
    sol = solve_mip(inst, K, mip_rel_gap=1e-9)
    assert sol.optimal and sol.result is not None
    assert sol.result.K <= K
    assert np.all(sol.result.energies <= inst.e_bat + 1e-6)
    assert sorted(int(i) for r in sol.routes for i in r) == list(range(1, 7))
    assert sol.result.aoi == pytest.approx(brute_force(inst, K), rel=1e-6)
    assert sol.lower_bound <= sol.result.aoi + 1e-6


@pytest.mark.parametrize(("M", "seed", "e_bat"), [(5, 0, 30e3), (5, 1, 40e3), (6, 2, 40e3),
                                                 (6, 3, 30e3), (6, 4, 60e3)])
def test_lex_best_permutation_matches_mip_at_min_K(M: int, seed: int, e_bat: float) -> None:
    """Mục tiêu (K, X̄) không mất lời giải: min theo thứ tự (K*, X̄) trên mọi hoán vị, giải mã
    bằng phép chia tối ưu X̄, bằng tối ưu MIP ở K nhỏ nhất khả thi."""
    rng = np.random.default_rng(seed)
    inst = build_instance(rng.uniform(0, P.AREA, (M, 2)), rng.choice(P.PACKET_SIZES, M), 0.25,
                          e_bat=e_bat)
    k_min = 1
    while (sol := solve_mip(inst, k_min, mip_rel_gap=1e-9)).result is None:
        k_min += 1
    assert sol.optimal and sol.result is not None
    best = min((r.K, r.aoi) for r in (decode(inst, list(p), "aoi")
                                      for p in itertools.permutations(range(M))))
    assert best[0] == k_min
    assert best[1] == pytest.approx(sol.result.aoi, rel=1e-6)


@pytest.mark.parametrize(("M", "seed", "e_bat"), [(5, 0, 30e3), (5, 1, 40e3), (6, 2, 40e3),
                                                 (6, 3, 30e3), (6, 4, 60e3)])
def test_target_ga_matches_mip_at_min_K(M: int, seed: int, e_bat: float) -> None:
    """GA với K mục tiêu đạt K nhỏ nhất và X̄ tối ưu ở K đó. (5, 1, 40 kJ): chỉ 2/120 hoán vị
    cho K* = 1; GA với fitness (K*, X̄) không có K mục tiêu dừng ở K = 2."""
    rng = np.random.default_rng(seed)
    inst = build_instance(rng.uniform(0, P.AREA, (M, 2)), rng.choice(P.PACKET_SIZES, M), 0.25,
                          e_bat=e_bat)
    k_min = 1
    while (sol := solve_mip(inst, k_min, mip_rel_gap=1e-9)).result is None:
        k_min += 1
    assert sol.result is not None
    _, res, _, _ = run_ga(inst, "aoi", seed=seed, pop=30, ngen=150, objective="target")
    assert res.K == k_min
    assert res.aoi == pytest.approx(sol.result.aoi, rel=1e-6)
