"""Kiểm tra MIP với lời giải vét cạn trên bài toán nhỏ."""

import itertools

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.evaluate import evaluate_routes, route_energy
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
