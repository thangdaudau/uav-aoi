"""Đánh giá lời giải của bài toán một vòng.

Từ các lộ trình: tính AoI trung bình X̄, số UAV K, kiểm tra ràng buộc pin UAV.
Xem notes/Summary.md, mục 2.5 và 2.6.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from uavaoi import params as P
from uavaoi.instance import Instance
from uavaoi.model import FloatArray, IntArray


@dataclass
class Result:
    aoi: float  # X̄ theo (16)
    K: int
    t_end: float  # thời điểm UAV cuối cùng về trạm
    energies: FloatArray  # (K,) năng lượng từng lộ trình 0 -> ... -> 0


def route_energy(inst: Instance, route: IntArray) -> float:
    """Năng lượng lộ trình 0 -> route -> 0: bay (4) + lơ lửng (6) + truyền thông (10)."""
    path = np.concatenate([[0], route, [0]])
    d = float(inst.dist[path[:-1], path[1:]].sum())
    return inst.p_flg * d / P.V + float(inst.e_srv[route].sum())


def evaluate_routes(inst: Instance, routes: Sequence[IntArray]) -> Result:
    """X̄, K, t_end và năng lượng các lộ trình. routes: các mảng chỉ số nút (1..n)."""
    T_parts: list[FloatArray] = []
    t_end = 0.0
    energies: list[float] = []
    for r in routes:
        prev = np.concatenate([[0], r[:-1]])
        # (15): T_i = T_{i-1} + d/v + T_hov_i, mọi UAV xuất phát tại t = 0
        Ti = np.cumsum(inst.dist[prev, r] / P.V + inst.t_hov[r])
        T_parts.append(Ti)
        t_end = max(t_end, float(Ti[-1] + inst.dist[r[-1], 0] / P.V))
        energies.append(route_energy(inst, r))
    T = np.concatenate(T_parts)
    return Result(aoi=float(np.mean(t_end - T)), K=len(routes), t_end=t_end,
                  energies=np.array(energies))
