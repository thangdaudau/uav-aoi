"""MIP cho bài toán một vòng với K cố định, giải bằng HiGHS (scipy.optimize.milp).

Mô hình VRP (A.1)-(A.11) ở notes/Summary.md, mục 2.6, viết dưới dạng hai chỉ số:
các UAV giống nhau nên x_ij = 1 nếu có một UAV bay thẳng từ i đến j, thay cho x_ij^u.
Mỗi nút được ghé đúng một lần nên mỗi nút có một mốc thời gian t_i và một năng lượng
tích lũy e_i (năng lượng UAV đã tiêu thụ khi xong nút i, tính từ lúc rời trạm).

- Luồng: mỗi nút IoT có đúng một cung vào, một cung ra; tối đa K cung rời trạm.
- Thời gian (A.5a), (A.5b): t_j = t_i + d_ij/v + T_hov_j trên cung được dùng (Big-M).
- Năng lượng (A.9): e_j >= e_i + E_ij + E_srv_j trên cung được dùng, e_i + E_i0 <= pin.
- t_end >= t_i + d_i0/v với mọi i: lộ trình qua i về trạm không sớm hơn bay thẳng
  từ i về trạm (bất đẳng thức tam giác), dấu bằng ở nút cuối của lộ trình dài nhất.
"""

import time
from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_array

from uavaoi import model
from uavaoi import params as P
from uavaoi.evaluate import Result, evaluate_routes
from uavaoi.instance import Instance
from uavaoi.model import IntArray


@dataclass
class MipResult:
    result: Result | None  # lời giải tốt nhất tìm được, None nếu không có
    routes: list[IntArray]  # các lộ trình của lời giải đó
    optimal: bool  # đã chứng minh tối ưu (trong mip_rel_gap)
    infeasible: bool  # đã chứng minh không có lời giải với K UAV
    lower_bound: float  # cận dưới của X̄
    gap: float  # (X̄ - cận dưới) / X̄ theo HiGHS
    time: float  # thời gian giải (s)


class _Rows:
    """Gom các ràng buộc lb <= a·z <= ub dạng thưa."""

    def __init__(self) -> None:
        self.r: list[int] = []
        self.c: list[int] = []
        self.v: list[float] = []
        self.lb: list[float] = []
        self.ub: list[float] = []

    def add(self, terms: dict[int, float], lb: float, ub: float) -> None:
        row = len(self.lb)
        for col, val in terms.items():
            self.r.append(row)
            self.c.append(col)
            self.v.append(val)
        self.lb.append(lb)
        self.ub.append(ub)

    def build(self, ncols: int) -> LinearConstraint:
        A = coo_array((self.v, (self.r, self.c)), shape=(len(self.lb), ncols))
        return LinearConstraint(A, self.lb, self.ub)


def solve_mip(inst: Instance, K: int, time_limit: float = 60.0,
              mip_rel_gap: float = 1e-4) -> MipResult:
    """Cực tiểu X̄ với tối đa K UAV."""
    n = inst.n
    S = range(1, n + 1)
    T = inst.dist / P.V  # thời gian bay
    Ef = inst.p_flg * T  # năng lượng bay
    s, hov = inst.e_srv, inst.t_hov
    # Cận thời gian lộ trình: năng lượng >= min(công suất bay, lơ lửng) x thời gian, và
    # không vượt lộ trình qua mọi nút với chặng dài nhất từ mỗi nút. Cận năng lượng tương ứng.
    t_max = min(inst.e_bat / min(inst.p_flg, model.p_hover()),
                float(T.max(axis=1).sum() + hov.sum()))
    e_max = min(inst.e_bat, max(inst.p_flg, model.p_hover() + P.P_C) * t_max)
    t_lo = T[0] + hov  # bay thẳng từ trạm
    t_hi = t_max - T[:, 0]
    e_lo = Ef[0] + s
    e_hi = e_max - Ef[:, 0]

    # Bỏ các cung mà lộ trình 0 -> i -> j -> 0 đã vượt pin.
    arcs = [(i, j) for i in range(n + 1) for j in range(n + 1)
            if i != j and (i == 0 or j == 0 or e_lo[i] + Ef[i, j] + s[j] <= e_hi[j])]
    na = len(arcs)
    xi = {a: k for k, a in enumerate(arcs)}

    def ti(i: int) -> int:
        return na + i - 1

    def ei(i: int) -> int:
        return na + n + i - 1

    tend = na + 2 * n
    nv = tend + 1

    rows = _Rows()
    for i in S:
        rows.add({xi[a]: 1.0 for a in arcs if a[0] == i}, 1.0, 1.0)  # một cung ra
        rows.add({xi[a]: 1.0 for a in arcs if a[1] == i}, 1.0, 1.0)  # một cung vào (A.2)
    rows.add({xi[a]: 1.0 for a in arcs if a[0] == 0}, 0.0, K)  # (A.3)
    for (i, j), k in xi.items():
        if j == 0:
            continue
        c = T[i, j] + hov[j]
        if i == 0:  # t_0 = 0; chiều >= đã có trong cận dưới t_lo
            m = t_hi[j] - c
            rows.add({ti(j): 1.0, k: m}, -np.inf, c + m)  # (A.5b)
            continue
        m = t_hi[i] + c - t_lo[j]
        rows.add({ti(j): 1.0, ti(i): -1.0, k: -m}, c - m, np.inf)  # (A.5a)
        m = t_hi[j] - t_lo[i] - c
        rows.add({ti(j): 1.0, ti(i): -1.0, k: m}, -np.inf, c + m)  # (A.5b)
        ce = Ef[i, j] + s[j]
        m = e_hi[i] + ce - e_lo[j]
        rows.add({ei(j): 1.0, ei(i): -1.0, k: -m}, ce - m, np.inf)  # (A.9)
    for i in S:
        rows.add({tend: 1.0, ti(i): -1.0}, T[i, 0], np.inf)

    lb = np.zeros(nv)
    ub = np.ones(nv)
    for i in S:
        lb[ti(i)], ub[ti(i)] = t_lo[i], t_hi[i]
        lb[ei(i)], ub[ei(i)] = e_lo[i], e_hi[i]
    ub[tend] = t_max
    cost = np.zeros(nv)  # (A.1): X̄ = t_end - (1/n) Σ t_i
    cost[tend] = 1.0
    cost[na:na + n] = -1.0 / n
    integrality = np.zeros(nv, dtype=np.int64)
    integrality[:na] = 1

    t0 = time.perf_counter()
    res = milp(cost, integrality=integrality, bounds=Bounds(lb, ub),
               constraints=rows.build(nv),
               options={"time_limit": time_limit, "mip_rel_gap": mip_rel_gap})
    elapsed = time.perf_counter() - t0
    optimal = res.status == 0
    bound = float(res.mip_dual_bound) if res.mip_dual_bound is not None else -np.inf
    if res.x is None:
        return MipResult(None, [], optimal, res.status == 2, bound, np.inf, elapsed)
    succ = {i: j for (i, j), k in xi.items() if res.x[k] > 0.5}
    routes: list[IntArray] = []
    for (i, j), k in xi.items():
        if i == 0 and res.x[k] > 0.5:
            route = [j]
            while succ[route[-1]] != 0:
                route.append(succ[route[-1]])
            routes.append(np.array(route, dtype=np.int64))
    return MipResult(evaluate_routes(inst, routes), routes, optimal, False, bound,
                     float(res.mip_gap), elapsed)
