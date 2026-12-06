"""Lời giải nearest-neighbor: điểm khởi đầu của ACO (notes/Summary.md, mục 3.1c)."""

import numpy as np

from uavaoi import params as P
from uavaoi.instance import Instance
from uavaoi.model import IntArray


def nearest_neighbor(inst: Instance) -> IntArray:
    """Hoán vị các nút 1..n: từ trạm, mỗi bước tới nút chưa thăm có T_flg + T_hov nhỏ nhất.

    Cùng heuristic η_ij = 1 / (T_flg_ij + T_hov_j) với kiến, chọn η lớn nhất.
    """
    cost = inst.dist / P.V + inst.t_hov[None, :]
    left = np.ones(inst.n + 1, dtype=bool)
    left[0] = False
    out = np.empty(inst.n, dtype=np.int64)
    cur = 0
    for k in range(inst.n):
        cur = int(np.argmin(np.where(left, cost[cur], np.inf)))
        out[k] = cur
        left[cur] = False
    return out
