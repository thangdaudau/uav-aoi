"""NSGA-II cho mặt Pareto (K, X̄) (Summary.md, 3.2)."""

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.instance import build_instance, make_instance
from uavaoi.mip import solve_mip
from uavaoi.nsgaii import hypervolume_2d, pareto_filter, run_nsga2
from uavaoi.evaluate import evaluate_routes
from uavaoi.split import aoi_split, min_routes


def test_hypervolume_2d_hand() -> None:
    assert hypervolume_2d([(1, 10.0), (2, 6.0)], (4.0, 12.0)) == pytest.approx(14.0)
    assert hypervolume_2d([], (4.0, 12.0)) == 0.0


def test_pareto_filter() -> None:
    pts = [(2, 6.0), (1, 10.0), (3, 6.0), (2, 7.0), (4, 5.0)]
    assert pareto_filter(pts) == [(1, 10.0), (2, 6.0), (4, 5.0)]


def test_nsga2_front_matches_mip() -> None:
    # bài 6 nút, pin 40 kJ: mỗi điểm của mặt có X̄ bằng tối ưu MIP với tối đa K UAV
    rng = np.random.default_rng(1)
    inst = build_instance(rng.uniform(0, P.AREA, (6, 2)), rng.choice(P.PACKET_SIZES, 6), 0.25,
                          e_bat=40e3)
    front, elapsed = run_nsga2(inst, seed=0, ngen=150)
    assert elapsed > 0
    Ks = [k for k, _, _ in front]
    assert Ks == sorted(Ks) and len(set(Ks)) == len(Ks)
    assert all(b[1] < a[1] for a, b in zip(front, front[1:]))
    for K, aoi, ind in front:
        sol = solve_mip(inst, K, mip_rel_gap=1e-9)
        assert sol.result is not None
        assert aoi == pytest.approx(sol.result.aoi, rel=1e-6)
        assert sorted(ind) == list(range(6))
    # bài này chỉ 12/720 hoán vị có K* = 1; NSGA-II không có vòng hạ K̄ như GA (3.1a) nên có
    # thể dừng ở K > K_min (exp4 so K đầu của mặt với K của GA)
    k_min = next(k for k in range(1, 7) if solve_mip(inst, k).result is not None)
    assert Ks[0] >= k_min
    assert len(front) >= 2


def test_nsga2_respects_k_extra() -> None:
    inst = make_instance(20, 0.25, seed=3, e_bat=40e3)
    front, _ = run_nsga2(inst, seed=1, ngen=30, k_extra=2)
    assert front
    for K, _, ind in front:
        assert K <= min_routes(inst, np.asarray(ind, dtype=np.int64) + 1) + 2


def test_nsga2_reproducible() -> None:
    inst = make_instance(15, 0.25, seed=0)
    a, _ = run_nsga2(inst, seed=4, ngen=10)
    b, _ = run_nsga2(inst, seed=4, ngen=10)
    assert [(k, x) for k, x, _ in a] == [(k, x) for k, x, _ in b]


def test_nsga2_seeds_reach_k_min() -> None:
    # bài 6 nút có K_min = 1 nhưng chỉ 12/720 hoán vị đạt: đưa sẵn một hoán vị như vậy vào quần
    # thể (exp4 dùng hoán vị của GA) thì mặt phải bắt đầu ở K_min
    rng = np.random.default_rng(1)
    inst = build_instance(rng.uniform(0, P.AREA, (6, 2)), rng.choice(P.PACKET_SIZES, 6), 0.25,
                          e_bat=40e3)
    import itertools
    seed_ind = next([g - 1 for g in p] for p in itertools.permutations(range(1, 7))
                    if min_routes(inst, np.array(p, dtype=np.int64)) == 1)
    front, _ = run_nsga2(inst, seed=0, ngen=50, seeds=[seed_ind])
    assert front[0][0] == 1
    perm = np.asarray(seed_ind, dtype=np.int64) + 1
    seed_aoi = evaluate_routes(inst, aoi_split(inst, perm)).aoi
    assert front[0][1] <= seed_aoi + 1e-9  # kho lưu không làm lời giải hạt giống kém đi
