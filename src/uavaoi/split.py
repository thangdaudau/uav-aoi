"""Chia một hoán vị các nút thành lộ trình cho các UAV.

- Phép chia tham lam của [1]: nhồi đầy pin từng UAV theo (17e) rồi mới mở UAV mới.
- Phép chia cân bằng (đóng góp của đồ án): giữ K* = số UAV ít nhất, chọn cách chia
  tối đa năng lượng tiêu thụ nhỏ nhất của một UAV (quy hoạch động).
Xem notes/Summary.md, mục 2.6.1 và mục 3.

Cả hai phép chia dùng chung tiêu chí khả thi: năng lượng toàn lộ trình 0 -> ... -> 0
(bay + lơ lửng + truyền thông) không vượt pin UAV, tức (A.9).
"""

from collections.abc import Callable

import numpy as np

from uavaoi import params as P
from uavaoi.instance import Instance
from uavaoi.model import FloatArray, IntArray

Split = Callable[[Instance, IntArray], list[IntArray]]


def route_energy_matrix(inst: Instance, perm: IntArray) -> FloatArray:
    """E[i, j] = năng lượng lộ trình 0 -> π_{i+1} -> ... -> π_j -> 0, với 0 <= i < j <= n.

    perm: hoán vị các nút (giá trị 1..n). Ô có i >= j hoặc vượt pin gán -inf.
    """
    n = len(perm)
    d0 = inst.dist[0, perm]  # khoảng cách trạm -> π_k, k = 1..n (chỉ số 0..n-1)
    # C[k]: quãng đường từ π_1 đến π_k dọc hoán vị (k = 1..n), lưu ở C[k-1]
    C = np.concatenate([[0.0], np.cumsum(inst.dist[perm[:-1], perm[1:]])])
    Sv = np.concatenate([[0.0], np.cumsum(inst.e_srv[perm])])  # Sv[j] = tổng dịch vụ π_1..π_j
    a = d0 - C  # theo hàng i = 0..n-1: d(0, π_{i+1}) - C[i+1]
    b = C + d0  # theo cột j = 1..n: C[j] + d(π_j, 0)
    k = inst.p_flg / P.V
    E = np.full((n + 1, n + 1), -np.inf)
    E[:n, 1:] = k * (a[:, None] + b[None, :]) + Sv[None, 1:] - Sv[:n, None]
    E[np.tril_indices(n + 1)] = -np.inf  # i >= j không hợp lệ
    E[E > inst.e_bat] = -np.inf
    return E


def _cuts_to_routes(perm: IntArray, cuts: list[int]) -> list[IntArray]:
    return [perm[i:j] for i, j in zip(cuts[:-1], cuts[1:])]


def _greedy_cuts(E: FloatArray, n: int) -> list[int]:
    cuts = [0]
    i = 0
    while i < n:
        feasible = np.isfinite(E[i, i + 1:])
        if not feasible[0]:
            raise ValueError(f"nút ở vị trí {i + 1} không thể phục vụ bằng một UAV")
        # dừng ở nút đầu tiên làm vượt pin, như [1]
        i += len(feasible) if feasible.all() else int(np.argmin(feasible))
        cuts.append(i)
    return cuts


def greedy_split(inst: Instance, perm: IntArray) -> list[IntArray]:
    """Phép chia tham lam của [1]: trả về danh sách lộ trình (mảng nút)."""
    E = route_energy_matrix(inst, perm)
    return _cuts_to_routes(perm, _greedy_cuts(E, len(perm)))


def balanced_split(inst: Instance, perm: IntArray) -> list[IntArray]:
    """Phép chia cân bằng: K* đoạn liên tiếp, tối đa min năng lượng của một UAV.

    F[k][j] = max_{i<j} min(F[k-1][i], E[i, j]), F[0][0] = +inf.
    """
    n = len(perm)
    E = route_energy_matrix(inst, perm)
    K = len(_greedy_cuts(E, n)) - 1  # K* = K của phép chia tham lam
    f = np.full(n + 1, -np.inf)  # f = F[k][.] của tầng hiện tại
    f[0] = np.inf
    arg = np.empty((K + 1, n + 1), dtype=np.int64)
    for k in range(1, K + 1):
        cand = np.minimum(f[:, None], E)
        arg[k] = cand.argmax(axis=0)
        f = cand.max(axis=0)
    cuts = [n]
    for k in range(K, 0, -1):
        cuts.append(int(arg[k][cuts[-1]]))
    return _cuts_to_routes(perm, cuts[::-1])


SPLITS: dict[str, Split] = {"greedy": greedy_split, "balanced": balanced_split}
