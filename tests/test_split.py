"""Kiểm tra phép chia tham lam, phép chia cân bằng và GA."""

import itertools

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.evaluate import evaluate_routes, route_energy
from uavaoi.ga import OBJECTIVES, run_ga
from uavaoi.instance import Instance, build_instance, make_instance
from uavaoi.model import IntArray
from uavaoi.split import (aoi_split, balanced_split, greedy_split, min_excess, min_routes,
                           route_energy_matrix,
                           route_time_matrices)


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


@pytest.mark.parametrize("seed", range(5))
def test_time_matrices_match_evaluate(seed: int) -> None:
    inst, perm = small_battery_instance(9, seed, e_bat=np.inf)
    D, S = route_time_matrices(inst, perm)
    for i in range(9):
        for j in range(i + 1, 10):
            res = evaluate_routes(inst, [perm[i:j]])
            assert D[i, j] == pytest.approx(res.t_end)
            assert S[i, j] == pytest.approx((j - i) * (res.t_end - res.aoi))


def brute_force_aoi(inst: Instance, perm: IntArray, K: int) -> float:
    n = len(perm)
    best = np.inf
    for cuts in itertools.combinations(range(1, n), K - 1):
        c = (0, *cuts, n)
        routes = [perm[i:j] for i, j in zip(c[:-1], c[1:])]
        if all(route_energy(inst, r) <= inst.e_bat for r in routes):
            best = min(best, evaluate_routes(inst, routes).aoi)
    return best


@pytest.mark.parametrize("seed", range(20))
def test_aoi_split_matches_brute_force(seed: int) -> None:
    inst, perm = small_battery_instance(10, seed, e_bat=[30e3, 40e3, 60e3, 100e3][seed % 4])
    a = aoi_split(inst, perm)
    g = greedy_split(inst, perm)
    assert len(a) == len(g)
    assert np.array_equal(np.concatenate(a), perm)
    assert all(route_energy(inst, r) <= inst.e_bat for r in a)
    xa = evaluate_routes(inst, a).aoi
    assert xa == pytest.approx(brute_force_aoi(inst, perm, len(g)))
    assert xa <= evaluate_routes(inst, g).aoi + 1e-9
    assert xa <= evaluate_routes(inst, balanced_split(inst, perm)).aoi + 1e-9


def brute_force_excess(inst: Instance, perm: IntArray, K: int) -> float:
    n = len(perm)
    best = np.inf
    for cuts in itertools.combinations(range(1, n), K - 1):
        c = (0, *cuts, n)
        v = sum(max(0.0, route_energy(inst, perm[i:j]) - inst.e_bat) for i, j in zip(c[:-1], c[1:]))
        best = min(best, v)
    return best


@pytest.mark.parametrize("seed", range(8))
def test_min_excess_matches_brute_force(seed: int) -> None:
    inst, perm = small_battery_instance(8, seed, e_bat=[30e3, 40e3, 60e3, 100e3][seed % 4])
    k_star = min_routes(inst, perm)
    assert k_star == len(greedy_split(inst, perm))
    for K in range(1, 9):
        v = min_excess(inst, perm, K)
        assert v == pytest.approx(brute_force_excess(inst, perm, K), abs=1e-6)
        assert (v == 0.0) == (K >= k_star)


@pytest.mark.parametrize("objective", OBJECTIVES)
def test_ga_runs_and_is_reproducible(objective: str) -> None:
    inst = make_instance(20, P.TAU["ESP32"]["KB-ABE-YCT"], seed=0)
    for split in ("greedy", "balanced", "aoi"):
        best1, res1, curve, _ = run_ga(inst, split, seed=1, pop=10, ngen=5, objective=objective)
        best2, res2, _, _ = run_ga(inst, split, seed=1, pop=10, ngen=5, objective=objective)
        assert sorted(best1) == list(range(20))
        assert best1 == best2 and res1.aoi == res2.aoi
        assert len(curve) == 6
        if objective == "aoi":  # curve: X̄ tốt nhất của quần thể; HallOfFame không kém hơn
            assert res1.aoi <= curve[0] + 1e-9
        if objective == "target":  # curve: lời giải tốt nhất đã gặp, phần tử cuối là kết quả
            assert res1.aoi == pytest.approx(curve[-1])


def brute_force_aoi_at_most(inst: Instance, perm: IntArray, K: int) -> float:
    """X̄ nhỏ nhất trên mọi cách cắt perm thành 1..K đoạn liên tiếp khả thi pin."""
    return min(brute_force_aoi(inst, perm, k) for k in range(1, min(K, len(perm)) + 1))


@pytest.mark.parametrize("seed", range(6))
def test_aoi_split_K_matches_brute_force(seed: int) -> None:
    inst, perm = small_battery_instance(8, seed, e_bat=[30e3, 40e3, 60e3][seed % 3])
    k_star = min_routes(inst, perm)
    for K in (k_star, k_star + 1, k_star + 2):
        routes = aoi_split(inst, perm, K)
        assert len(routes) <= K and all(len(r) > 0 for r in routes)
        assert np.array_equal(np.concatenate(routes), perm)
        assert all(route_energy(inst, r) <= inst.e_bat for r in routes)
        assert evaluate_routes(inst, routes).aoi == pytest.approx(
            brute_force_aoi_at_most(inst, perm, K))


@pytest.mark.parametrize("seed", range(6))
def test_aoi_split_K_monotone(seed: int) -> None:
    inst, perm = small_battery_instance(12, seed)
    k_star = min_routes(inst, perm)
    xs = [evaluate_routes(inst, aoi_split(inst, perm, K)).aoi for K in range(k_star, k_star + 4)]
    assert all(b <= a + 1e-9 for a, b in zip(xs, xs[1:]))


def test_aoi_split_K_default_and_errors() -> None:
    inst, perm = small_battery_instance(10, 0)
    k_star = min_routes(inst, perm)
    assert ([r.tolist() for r in aoi_split(inst, perm)]
            == [r.tolist() for r in aoi_split(inst, perm, k_star)])
    with pytest.raises(ValueError):
        aoi_split(inst, perm, k_star - 1)
    assert len(aoi_split(inst, perm, 100)) <= 10


def test_run_ga_operators() -> None:
    inst = make_instance(15, 0.25, seed=0)
    base = run_ga(inst, "aoi", seed=1, pop=20, ngen=20)
    same = run_ga(inst, "aoi", seed=1, pop=20, ngen=20, crossover="ox", mutation="inversion")
    assert same[0] == base[0] and same[1].aoi == base[1].aoi
    for cx, mut in (("pmx", "inversion"), ("ox", "shuffle")):
        ind, _, _, _ = run_ga(inst, "aoi", seed=1, pop=20, ngen=20, crossover=cx, mutation=mut)
        assert sorted(ind) == list(range(15))
    with pytest.raises(ValueError):
        run_ga(inst, "aoi", seed=1, ngen=1, crossover="x")
    with pytest.raises(ValueError):
        run_ga(inst, "aoi", seed=1, ngen=1, mutation="x")


def test_make_instance_packet_sizes_keeps_coords() -> None:
    a = make_instance(20, 0.25, seed=5)
    b = make_instance(20, 0.25, seed=5, packet_sizes=(64,))
    assert np.array_equal(a.coords, b.coords)
    assert np.all(b.L == 64)
    assert np.array_equal(make_instance(20, 0.25, seed=5, packet_sizes=P.PACKET_SIZES).L, a.L)


def test_make_instance_default_unchanged() -> None:
    """Instance của Thí nghiệm 1–3 không đổi: gói chọn từ tuple PACKET_SIZES như bản gốc."""
    for seed in (40_000, 120_014):
        rng = np.random.default_rng(seed)
        coords = rng.uniform(0, P.AREA, size=(40, 2))
        L = rng.choice(P.PACKET_SIZES, size=40)
        inst = make_instance(40, 0.25, seed=seed)
        assert np.array_equal(inst.coords, coords) and np.array_equal(inst.L, L)
