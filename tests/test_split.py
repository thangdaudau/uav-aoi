"""Kiểm tra phép chia tham lam, phép chia cân bằng và GA."""

import itertools

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.evaluate import route_energy
from uavaoi.ga import run_ga
from uavaoi.instance import Instance, build_instance, make_instance
from uavaoi.model import IntArray
from uavaoi.split import balanced_split, greedy_split, route_energy_matrix


def small_battery_instance(M: int, seed: int, e_bat: float = 40e3,
                           tau: float = 0.25) -> tuple[Instance, IntArray]:
    """Pin nhỏ để ép K >= 2 (pin vẫn đủ cho một nút xa nhất: ~25 kJ bay + ~11 kJ dịch vụ)."""
    rng = np.random.default_rng(seed)
    inst = build_instance(rng.uniform(0, P.AREA, (M, 2)), rng.choice(P.PACKET_SIZES, M), tau,
                          e_bat=e_bat)
    return inst, rng.permutation(M) + 1


@pytest.mark.parametrize("seed", range(5))
def test_energy_matrix_matches_direct(seed: int) -> None:
    inst, perm = small_battery_instance(10, seed, e_bat=np.inf)
    E = route_energy_matrix(inst, perm)
    for i in range(10):
        for j in range(i + 1, 11):
            assert E[i, j] == pytest.approx(route_energy(inst, perm[i:j]))


@pytest.mark.parametrize("seed", range(10))
def test_splits_valid_and_same_K(seed: int) -> None:
    inst, perm = small_battery_instance(40, seed)
    g = greedy_split(inst, perm)
    b = balanced_split(inst, perm)
    assert len(g) >= 2
    assert len(b) == len(g)
    for routes in (g, b):
        assert np.array_equal(np.concatenate(routes), perm)
        assert all(route_energy(inst, r) <= inst.e_bat for r in routes)
    eg = [route_energy(inst, r) for r in g]
    eb = [route_energy(inst, r) for r in b]
    assert min(eb) >= min(eg) - 1e-6


def brute_force_maxmin(inst: Instance, perm: IntArray, K: int) -> float:
    n = len(perm)
    best = -np.inf
    for cuts in itertools.combinations(range(1, n), K - 1):
        c = (0, *cuts, n)
        es = [route_energy(inst, perm[i:j]) for i, j in zip(c[:-1], c[1:])]
        if max(es) <= inst.e_bat:
            best = max(best, min(es))
    return best


@pytest.mark.parametrize("seed", range(10))
def test_balanced_matches_brute_force(seed: int) -> None:
    inst, perm = small_battery_instance(8, seed, tau=1.0)
    b = balanced_split(inst, perm)
    assert len(b) >= 2
    dp = min(route_energy(inst, r) for r in b)
    assert dp == pytest.approx(brute_force_maxmin(inst, perm, len(b)))


def test_ga_runs_and_is_reproducible() -> None:
    inst = make_instance(20, P.TAU["ESP32"]["KB-ABE-YCT"], seed=0)
    for split in ("greedy", "balanced"):
        best1, res1, curve, _ = run_ga(inst, split, seed=1, pop=10, ngen=5)
        best2, res2, _, _ = run_ga(inst, split, seed=1, pop=10, ngen=5)
        assert sorted(best1) == list(range(20))
        assert best1 == best2 and res1.aoi == res2.aoi
        assert len(curve) == 6
        assert res1.aoi <= curve[0] + 1e-9
