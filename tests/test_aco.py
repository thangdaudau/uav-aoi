"""ACO (Summary.md, 3.1c): min_excess_split, nearest-neighbor, local search, MMAS."""

import itertools

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.aco import branching, run_aco
from uavaoi.evaluate import evaluate_routes, route_energy
from uavaoi.instance import Instance, build_instance
from uavaoi.local_search_op import local_search, neighbor_lists
from uavaoi.mip import solve_mip
from uavaoi.model import IntArray
from uavaoi.nn import nearest_neighbor
from uavaoi.split import SPLITS, min_excess, min_excess_split, min_routes

from test_split import small_battery_instance


def excess_key(inst: Instance, routes: list[IntArray]) -> tuple[float, float]:
    e = [route_energy(inst, r) for r in routes]
    return sum(max(0.0, x - inst.e_bat) for x in e), sum(e)


def feasible_key(inst: Instance, routes: list[IntArray]) -> tuple[float, float]:
    return float(len(routes)), evaluate_routes(inst, routes).aoi


def same_nodes(a: list[IntArray], b: list[IntArray]) -> bool:
    return sorted(np.concatenate(a).tolist()) == sorted(np.concatenate(b).tolist())


def neighbors(routes: list[IntArray], near: list[list[int]]) -> list[list[IntArray]]:
    """Mọi lời giải láng giềng: 2-opt trong lộ trình, Relocate trước/sau v, Swap u-v."""
    R: list[list[int]] = [[int(u) for u in r] for r in routes]
    pos = {u: (a, i) for a, r in enumerate(R) for i, u in enumerate(r)}
    out: list[list[list[int]]] = []
    for a, r in enumerate(R):
        for i, j in itertools.combinations(range(len(r)), 2):
            s = [list(x) for x in R]
            s[a] = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
            out.append(s)
    for u in pos:
        for v in near[u]:
            (a, i), (b, j) = pos[u], pos[v]
            if a == b:
                continue
            for jj in (j, j + 1):
                s = [list(x) for x in R]
                del s[a][i]
                s[b].insert(jj, u)
                out.append(s)
            s = [list(x) for x in R]
            s[a][i], s[b][j] = v, u
            out.append(s)
    return [[np.array(r, dtype=np.int64) for r in s if r] for s in out]


@pytest.mark.parametrize("seed", range(5))
def test_min_excess_split_matches_min_excess(seed: int) -> None:
    inst, perm = small_battery_instance(10, seed, e_bat=30e3)
    for K in range(1, 5):
        routes = min_excess_split(inst, perm, K)
        assert len(routes) == K and all(len(r) > 0 for r in routes)
        assert np.array_equal(np.concatenate(routes), perm)
        assert excess_key(inst, routes)[0] == pytest.approx(min_excess(inst, perm, K), abs=1e-6)


def test_nearest_neighbor_is_permutation() -> None:
    inst, _ = small_battery_instance(30, 0)
    assert sorted(nearest_neighbor(inst).tolist()) == list(range(1, 31))


@pytest.mark.parametrize("seed", range(5))
def test_local_search_reached_is_local_optimum(seed: int) -> None:
    """Không tệ hơn đầu vào, đủ pin, và không còn nước đi nào cải thiện khi tính lại toàn bộ
    (kiểm tra cách tính O(1) không bỏ sót nước cải thiện)."""
    inst, perm = small_battery_instance(14, seed, e_bat=60e3)
    near = neighbor_lists(inst, 5)
    routes = SPLITS["aoi"](inst, perm)
    out = local_search(inst, routes, True, near, np.random.default_rng(seed))
    assert same_nodes(out, routes)
    assert all(route_energy(inst, r) <= inst.e_bat for r in out)
    key = feasible_key(inst, out)
    k0 = feasible_key(inst, routes)
    assert key[0] < k0[0] or (key[0] == k0[0] and key[1] <= k0[1] + 1e-9)
    for nb in neighbors(out, near):
        if any(route_energy(inst, r) > inst.e_bat for r in nb):
            continue
        ks = feasible_key(inst, nb)
        assert not (ks[0] < key[0] or (ks[0] == key[0] and ks[1] < key[1] - 1e-6))


@pytest.mark.parametrize("seed", range(5))
def test_local_search_not_reached_is_local_optimum(seed: int) -> None:
    inst, perm = small_battery_instance(14, seed, e_bat=60e3)
    near = neighbor_lists(inst, 5)
    K = min_routes(inst, perm) - 1
    routes = min_excess_split(inst, perm, K)
    out = local_search(inst, routes, False, near, np.random.default_rng(seed))
    assert same_nodes(out, routes)
    key = excess_key(inst, out)
    k0 = excess_key(inst, routes)
    assert key[0] < k0[0] - 1e-6 or (key[0] <= k0[0] + 1e-6 and key[1] <= k0[1] + 1e-6)
    for nb in neighbors(out, near):
        ks = excess_key(inst, nb)
        assert not (ks[0] < key[0] - 1e-3 or (ks[0] <= key[0] + 1e-3 and ks[1] < key[1] - 1e-3))


def test_branching_converged_is_one() -> None:
    """Chỉ cạnh của một hoán vị ở tau_max, mọi cạnh khác ở tau_min: b = 1."""
    n = 8
    tau = np.full((n + 1, n + 1), 1.0 / (2 * n))
    perm = np.random.default_rng(0).permutation(n) + 1
    tau[0, perm[0]] = 1.0
    tau[perm[:-1], perm[1:]] = 1.0
    assert branching(tau) == pytest.approx(1.0)


@pytest.mark.parametrize(("M", "seed", "e_bat"), [(5, 0, 30e3), (5, 1, 40e3), (6, 2, 40e3),
                                                 (6, 3, 30e3), (6, 4, 60e3)])
def test_aco_matches_mip_at_min_K(M: int, seed: int, e_bat: float) -> None:
    """Cùng 5 bài với test_target_ga_matches_mip_at_min_K."""
    rng = np.random.default_rng(seed)
    inst = build_instance(rng.uniform(0, P.AREA, (M, 2)), rng.choice(P.PACKET_SIZES, M), 0.25,
                          e_bat=e_bat)
    k_min = 1
    while (sol := solve_mip(inst, k_min, mip_rel_gap=1e-9)).result is None:
        k_min += 1
    assert sol.result is not None
    _, res, _, _ = run_aco(inst, "aoi", seed=seed, n_iter=150)
    assert res.K == k_min
    assert res.aoi == pytest.approx(sol.result.aoi, rel=1e-6)


def test_aco_result_consistent_and_reproducible() -> None:
    inst, _ = small_battery_instance(15, 0, e_bat=50e3)
    g1, res1, curve1, _ = run_aco(inst, "aoi", seed=3, n_iter=40)
    g2, res2, curve2, _ = run_aco(inst, "aoi", seed=3, n_iter=40)
    assert g1 == g2 and curve1 == curve2
    assert sorted(g1) == list(range(15))
    perm = np.asarray(g1, dtype=np.int64) + 1
    assert res1.K == min_routes(inst, perm)
    assert res1.aoi == pytest.approx(curve1[-1])
    assert all(e <= inst.e_bat for e in res1.energies)
    assert res2.aoi == res1.aoi


def test_aco_time_limit_stops_early() -> None:
    inst, _ = small_battery_instance(15, 0, e_bat=50e3)
    _, _, curve, _ = run_aco(inst, "aoi", seed=0, n_iter=10_000, time_limit=0.5)
    assert len(curve) < 10_001
