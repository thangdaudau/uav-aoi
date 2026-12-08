"""Chia một hoán vị các nút thành lộ trình cho các UAV.

- Phép chia tham lam [1]: nhồi đầy pin từng UAV theo (17e) rồi mới mở UAV mới.
- Phép chia cân bằng năng lượng: giữ K* = số UAV ít nhất, chọn cách chia tối đa năng
  lượng tiêu thụ nhỏ nhất của một UAV (quy hoạch động).
- Phép chia tối ưu X̄ (đóng góp của đồ án): giữ K*, chọn cách chia có X̄ nhỏ nhất.
- Phép chia cực tiểu phần vượt pin (min_excess): cắt thành đúng K đoạn, cho phép vượt pin,
  trả về tổng phần vượt pin nhỏ nhất V_K; chỉ dùng tính fitness của GA, không sinh lộ trình.
Xem notes/Summary.md, mục 2.6.1 và mục 3.

Ba phép chia sinh lộ trình dùng chung tiêu chí khả thi: năng lượng toàn lộ trình 0 -> ... -> 0
(bay + lơ lửng + truyền thông) không vượt pin UAV, như (A.6), (A.7).
"""

from collections.abc import Callable

import numpy as np

from uavaoi import params as P
from uavaoi.instance import Instance
from uavaoi.model import FloatArray, IntArray

Split = Callable[[Instance, IntArray], list[IntArray]]


def segment_energy(inst: Instance, perm: IntArray) -> FloatArray:
    """E[i, j] = năng lượng lộ trình 0 -> π_{i+1} -> ... -> π_j -> 0, với 0 <= i < j <= n.

    perm: hoán vị các nút (giá trị 1..n). Ô có i >= j gán nan; không xét pin.
    """
    n = len(perm)
    d0 = inst.dist[0, perm]  # khoảng cách trạm -> π_k, k = 1..n (chỉ số 0..n-1)
    # C[k]: quãng đường từ π_1 đến π_k dọc hoán vị (k = 1..n), lưu ở C[k-1]
    C = np.concatenate([[0.0], np.cumsum(inst.dist[perm[:-1], perm[1:]])])
    Sv = np.concatenate([[0.0], np.cumsum(inst.e_srv[perm])])  # Sv[j] = tổng dịch vụ π_1..π_j
    a = d0 - C  # theo hàng i = 0..n-1: d(0, π_{i+1}) - C[i+1]
    b = C + d0  # theo cột j = 1..n: C[j] + d(π_j, 0)
    k = inst.p_flg / P.V
    E = np.full((n + 1, n + 1), np.nan)
    E[:n, 1:] = k * (a[:, None] + b[None, :]) + Sv[None, 1:] - Sv[:n, None]
    E[np.tril_indices(n + 1)] = np.nan  # i >= j không hợp lệ
    return E


def route_energy_matrix(inst: Instance, perm: IntArray) -> FloatArray:
    """Như segment_energy, nhưng ô có i >= j hoặc vượt pin gán -inf."""
    E = segment_energy(inst, perm)
    E[np.isnan(E) | (E > inst.e_bat)] = -np.inf
    return E


def _cuts_to_routes(perm: IntArray, cuts: list[int]) -> list[IntArray]:
    """Các đoạn perm[i:j] giữa hai điểm cắt liên tiếp; bỏ đoạn rỗng (i == j)."""
    return [perm[i:j] for i, j in zip(cuts[:-1], cuts[1:]) if j > i]


def _greedy_cuts(E: FloatArray, n: int) -> list[int]:
    cuts = [0]
    i = 0
    while i < n:
        feasible = np.isfinite(E[i, i + 1:])
        if not feasible[0]:
            raise ValueError(f"nút ở vị trí {i + 1} không thể phục vụ bằng một UAV")
        # dừng ở nút đầu tiên làm vượt pin [1]
        i += len(feasible) if feasible.all() else int(np.argmin(feasible))
        cuts.append(i)
    return cuts


def min_routes(inst: Instance, perm: IntArray) -> int:
    """K* = số đoạn liên tiếp khả thi pin ít nhất của hoán vị (số đoạn của phép chia tham lam)."""
    return len(_greedy_cuts(route_energy_matrix(inst, perm), len(perm))) - 1


def min_excess(inst: Instance, perm: IntArray, K: int) -> float:
    """V_K = min tổng phần vượt pin max(0, E_u - pin) trên các cách chia thành đúng K đoạn.

    F[k][j] = min_{i<j} F[k-1][i] + max(0, E[i, j] - pin), F[0][0] = 0. Bằng 0 khi và chỉ
    khi K >= K*.
    """
    n = len(perm)
    over = np.maximum(segment_energy(inst, perm) - inst.e_bat, 0.0)
    over[np.isnan(over)] = np.inf
    f = np.full(n + 1, np.inf)
    f[0] = 0.0
    for _ in range(min(K, n)):
        f = (f[:, None] + over).min(axis=0)
    return float(f[n])


def min_excess_split(inst: Instance, perm: IntArray, K: int) -> list[IntArray]:
    """Các đoạn của cách chia đạt V_K (min_excess): min(K, n) đoạn khác rỗng, cho phép vượt pin.

    Dùng cho local search của ACO khi con kiến chưa đạt mức K̄ (Summary.md, 3.1c).
    """
    n = len(perm)
    over = np.maximum(segment_energy(inst, perm) - inst.e_bat, 0.0)
    over[np.isnan(over)] = np.inf
    f = np.full(n + 1, np.inf)
    f[0] = 0.0
    args: list[IntArray] = []
    for _ in range(min(K, n)):
        cand = f[:, None] + over
        args.append(cand.argmin(axis=0))
        f = cand.min(axis=0)
    cuts = [n]
    for arg in reversed(args):
        cuts.append(int(arg[cuts[-1]]))
    return _cuts_to_routes(perm, cuts[::-1])


def greedy_split(inst: Instance, perm: IntArray) -> list[IntArray]:
    """Phép chia tham lam [1]: trả về danh sách lộ trình (mảng nút)."""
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


def route_time_matrices(inst: Instance, perm: IntArray) -> tuple[FloatArray, FloatArray]:
    """Thời gian của lộ trình 0 -> π_{i+1} -> ... -> π_j -> 0, với 0 <= i < j <= n.

    Trả về (D, S): D[i, j] là thời điểm UAV về trạm, S[i, j] là tổng T_k theo (15) của các
    nút trên lộ trình (UAV xuất phát lúc t = 0). Ô có i >= j gán nan.
    """
    n = len(perm)
    s0 = inst.dist[0, perm] / P.V + inst.t_hov[perm]  # T của π_{i+1} nếu là nút đầu lộ trình
    c = np.concatenate([[0.0], inst.dist[perm[:-1], perm[1:]] / P.V + inst.t_hov[perm[1:]]])
    Pc = np.cumsum(c)  # Pc[m] - Pc[i]: thời gian từ π_{i+1} đến π_{m+1}
    Q = np.concatenate([[0.0], np.cumsum(Pc)])  # Q[j] = Pc[0] + ... + Pc[j-1]
    back = inst.dist[perm, 0] / P.V
    i = np.arange(n)[:, None]
    j = np.arange(1, n + 1)[None, :]
    base = (s0 - Pc)[:, None]  # T_m = base_i + Pc[m]
    D = np.full((n + 1, n + 1), np.nan)
    S = np.full((n + 1, n + 1), np.nan)
    D[:n, 1:] = base + (Pc + back)[None, :]
    S[:n, 1:] = (j - i) * base + Q[None, 1:] - Q[:n, None]
    D[np.tril_indices(n + 1)] = np.nan
    S[np.tril_indices(n + 1)] = np.nan
    return D, S


def _max_sum(W: FloatArray, K: int) -> tuple[float, IntArray]:
    """max tổng W[i, j] trên các cách chia thành đúng K đoạn liên tiếp (W = -inf: cấm)."""
    n = W.shape[0] - 1
    g = np.full(n + 1, -np.inf)
    g[0] = 0.0
    arg = np.empty((K + 1, n + 1), dtype=np.int64)
    for k in range(1, K + 1):
        cand = g[:, None] + W
        arg[k] = cand.argmax(axis=0)
        g = cand.max(axis=0)
    return float(g[n]), arg


def aoi_split(inst: Instance, perm: IntArray, K: int | None = None) -> list[IntArray]:
    """Phép chia tối ưu X̄: tối đa K đoạn liên tiếp khả thi pin, cực tiểu X̄ = t_end - ΣT/n.

    K = None: K = K* (số đoạn ít nhất, mặc định của GA/ACO). K < K* thì ValueError; K > n
    coi như n. Với K > K* cho phép tối đa K đoạn chứ không ép đúng K: thêm một đoạn làm T của
    các nút phía sau sớm hơn nên X̄ có thể tăng; "tối đa K" bảo đảm X̄ không tăng theo K
    (NSGA-II, Summary.md 3.2). Cài bằng cách cho phép đoạn rỗng (đường chéo: S = 0, D = -inf)
    trong quy hoạch động "đúng K đoạn".

    Với mỗi ngưỡng θ của t_end, G(θ) = max ΣT trên các cách chia có mọi D <= θ (quy hoạch
    động). X̄ tối ưu = min_θ [θ - G(θ)/n], θ chạy trên các giá trị D. G không giảm theo θ nên
    trên đoạn ứng viên (a, b) có cận dưới a - G(b)/n; nhánh cận trên các đoạn đó.
    """
    n = len(perm)
    E = route_energy_matrix(inst, perm)
    k_star = len(_greedy_cuts(E, n)) - 1
    if K is not None and K < k_star:
        raise ValueError(f"K = {K} nhỏ hơn K* = {k_star} của hoán vị")
    m = k_star if K is None else min(K, n)  # số đoạn tối đa
    D, S = route_time_matrices(inst, perm)
    ok = np.isfinite(E)
    if m > k_star:  # đoạn rỗng: "đúng K đoạn, có thể rỗng" = "tối đa K đoạn"
        diag = np.arange(n + 1)
        ok[diag, diag] = True
        D[diag, diag] = -np.inf
        S[diag, diag] = 0.0
    # θ nhỏ nhất có cách chia khả thi: min_cách chia max D (quy hoạch động min-max)
    f = np.full(n + 1, np.inf)
    f[0] = -np.inf
    Dok = np.where(ok, D, np.inf)
    for _ in range(m):
        f = np.maximum(f[:, None], Dok).min(axis=0)
    tau_min = float(f[n])
    g_lo, _ = _max_sum(np.where(ok & (D <= tau_min), S, -np.inf), m)
    g_hi, _ = _max_sum(np.where(ok, S, -np.inf), m)
    # θ > tau_min + (g_hi - g_lo)/n cho θ - G(θ)/n > tau_min - g_lo/n: không cần xét
    cand = np.unique(D[ok])
    cand = cand[(cand >= tau_min) & (cand <= tau_min + (g_hi - g_lo) / n + 1e-9)]

    memo: dict[int, float] = {}
    best_val = np.inf
    best_arg = np.empty((0, 0), dtype=np.int64)

    def G(idx: int) -> float:
        nonlocal best_val, best_arg
        if idx not in memo:
            tau = float(cand[idx])
            g, arg = _max_sum(np.where(ok & (D <= tau), S, -np.inf), m)
            memo[idx] = g
            if tau - g / n < best_val:
                best_val, best_arg = tau - g / n, arg
        return memo[idx]

    stack = [(0, len(cand) - 1)]
    G(0)
    G(len(cand) - 1)
    while stack:
        lo, hi = stack.pop()
        if hi - lo <= 1 or cand[lo + 1] - G(hi) / n >= best_val:
            continue
        mid = (lo + hi) // 2
        G(mid)
        stack += [(lo, mid), (mid, hi)]
    cuts = [n]
    for k in range(m, 0, -1):
        cuts.append(int(best_arg[k][cuts[-1]]))
    return _cuts_to_routes(perm, cuts[::-1])


SPLITS: dict[str, Split] = {"greedy": greedy_split, "balanced": balanced_split, "aoi": aoi_split}
