"""Thuật toán đàn kiến MAX-MIN (MMAS) cho bài toán một vòng (notes/Summary.md, mục 3.1c).

Mỗi con kiến dựng một hoán vị các nút 1..n xuất phát từ trạm; hoán vị được cắt thành lộ
trình, cải thiện bằng local search (local_search_op.py), nối lại thành hoán vị và đánh giá
bằng fitness (V_K̄, K*, X̄) như GA (ga.py, objective="target"). Vết mùi cập nhật theo
hyper-cube với một lời giải bồi đắp (rb, ib hoặc bs), kẹp trong [tau_min, tau_max], tái khởi
tạo khi hội tụ. Mức K̄ hạ dần như GA; kẹt G_stall lần lặp thì quay về mức đã đạt cùng vết
mùi, rb và bs đã lưu.
"""

import time

import numpy as np

from uavaoi import params as P
from uavaoi.evaluate import Result, evaluate_routes
from uavaoi.instance import Instance
from uavaoi.local_search_op import local_search, neighbor_lists
from uavaoi.model import FloatArray, IntArray
from uavaoi.nn import nearest_neighbor
from uavaoi.split import SPLITS, min_excess, min_excess_split, min_routes

Fit = tuple[float, float, float]  # (V_K̄, K*, X̄), cực tiểu theo thứ tự từ điển

TAU_MAX = 1.0
EPS_BRANCH = 0.05  # ε của hệ số rẽ nhánh
B_RESTART = 1.00001  # ngưỡng b để tái khởi tạo
RESTART_EVERY = 100  # số lần lặp giữa hai lần tính b
RB_STALL_RESTART = 250  # rb không cải thiện quá số lần lặp này thì được tái khởi tạo
BS_AFTER = 250  # sau số lần lặp này kể từ lần tái khởi tạo, bs có thể thay rb
BS_RB_STALL = 25  # ... khi rb không cải thiện quá số lần lặp này


def fitness(inst: Instance, perm: IntArray, k: int, split: str) -> Fit:
    """Fitness ở mức K̄ = k, như GA (Summary.md, 3.1a)."""
    k_star = min_routes(inst, perm)
    if k_star > k:
        return (min_excess(inst, perm, k), float(k_star), 0.0)
    return (0.0, float(k_star), evaluate_routes(inst, SPLITS[split](inst, perm)).aoi)


def f_rb(i: int) -> int | None:
    """Chu kỳ dùng rb theo số lần lặp i kể từ lần tái khởi tạo; None là không dùng (∞)."""
    if i <= 25:
        return None
    if i <= 75:
        return 5
    if i <= 125:
        return 3
    if i <= 250:
        return 2
    return 1


def branching(tau: FloatArray) -> float:
    """Hệ số rẽ nhánh trung bình b: số cạnh (i, j), j ∈ S, j ≠ i, có tau_ij > c_i, chia cho n."""
    n = tau.shape[0] - 1
    t = tau[:, 1:].copy()
    t[np.arange(1, n + 1), np.arange(n)] = np.nan  # bỏ cạnh (i, i)
    lo = np.nanmin(t, axis=1)
    c = lo + EPS_BRANCH * (np.nanmax(t, axis=1) - lo)
    return float(np.sum(t > c[:, None])) / n


def heuristic(inst: Instance) -> FloatArray:
    """η_ij = 1 / (T_flg_ij + T_hov_j); cột trạm và đường chéo gán 0."""
    with np.errstate(divide="ignore"):
        eta = 1.0 / (inst.dist / P.V + inst.t_hov[None, :])
    eta[:, 0] = 0.0
    np.fill_diagonal(eta, 0.0)
    return eta


def construct(w: FloatArray, rng: np.random.Generator) -> IntArray:
    """Một con kiến: từ trạm, ở nút i chọn nút j chưa thăm với xác suất tỉ lệ w_ij."""
    n = w.shape[0] - 1
    left = np.ones(n + 1, dtype=bool)
    left[0] = False
    out = np.empty(n, dtype=np.int64)
    cur = 0
    for k in range(n):
        c: FloatArray = np.cumsum(np.where(left, w[cur], 0.0))
        j = min(int(np.searchsorted(c, rng.random() * float(c[-1]), side="right")), n)
        if not left[j]:  # sai số làm tròn ở mép
            j = int(np.argmax(np.where(left, w[cur], -1.0)))
        out[k] = j
        left[j] = False
        cur = j
    return out


def deposit(tau: FloatArray, best: IntArray, rho: float, tau_min: float) -> None:
    """τ ← (1 − ρ)τ + ρ·1[(i, j) ∈ best], rồi kẹp trong [tau_min, TAU_MAX]."""
    tau *= 1.0 - rho
    tau[0, best[0]] += rho
    tau[best[:-1], best[1:]] += rho
    np.clip(tau, tau_min, TAU_MAX, out=tau)


def run_aco(inst: Instance, split: str, seed: int, n_ants: int = 5, n_iter: int = 1000,
            alpha: float = 1.0, beta: float = 2.0, rho: float = 0.2, gamma: int = 20,
            g_stall: int = 100, time_limit: float | None = None,
            verbose: bool = False) -> tuple[list[int], Result, list[float], float]:
    """Chạy MMAS. Dừng sau n_iter lần lặp hoặc khi đã chạy time_limit giây.

    Trả về như run_ga: (lời giải tốt nhất dạng gen 0..n-1, Result của nó, X̄ của lời giải tốt
    nhất ở mức K nhỏ nhất đạt được theo từng lần lặp, thời gian chạy).
    """
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed)
    n = inst.n
    near = neighbor_lists(inst, gamma)
    eta_b = heuristic(inst) ** beta
    tau_min = TAU_MAX / (2 * n)
    tau = np.full((n + 1, n + 1), TAU_MAX)

    p_nn = nearest_neighbor(inst)
    k = min_routes(inst, p_nn)  # mức K̄
    bs: IntArray = p_nn
    rb: IntArray | None = p_nn
    # k_ok: mức nhỏ nhất đã đạt; tau_ok, rb_ok, bs_ok: lưu lúc đạt mức đó; bs_ok_x: X̄ của bs_ok
    k_ok, tau_ok, rb_ok, bs_ok = k, tau.copy(), p_nn, p_nn
    bs_ok_x = fitness(inst, p_nn, k, split)[2]
    final, stall = k == 1, 0
    if not final:
        k -= 1
    bs_fit = fitness(inst, bs, k, split)
    rb_fit: Fit | None = bs_fit
    i = 0  # số lần lặp kể từ lần tái khởi tạo vết mùi gần nhất
    rb_found = 0  # lần lặp rb cải thiện gần nhất

    def ant(perm: IntArray) -> tuple[IntArray, Fit]:
        reached = min_routes(inst, perm) <= k
        routes = (SPLITS[split](inst, perm) if reached else min_excess_split(inst, perm, k))
        new = np.concatenate(local_search(inst, routes, reached, near, rng))
        return new, fitness(inst, new, k, split)

    def reached_best() -> tuple[IntArray, float]:
        """Lời giải tốt nhất ở mức nhỏ nhất đã đạt: bs nếu bs đạt mức hiện tại, không thì bs_ok."""
        return (bs, bs_fit[2]) if bs_fit[0] == 0.0 else (bs_ok, bs_ok_x)

    curve = [reached_best()[1]]
    for it in range(1, n_iter + 1):
        i += 1
        w = tau ** alpha * eta_b
        ants = [ant(construct(w, rng)) for _ in range(n_ants)]
        ib, ib_fit = min(ants, key=lambda a: a[1])
        if rb is None or rb_fit is None or ib_fit < rb_fit:
            rb, rb_fit, rb_found = ib, ib_fit, it
        if ib_fit < bs_fit:
            bs, bs_fit = ib, ib_fit

        f = f_rb(i)
        if f is not None and i % f == 0:
            use_bs = i > BS_AFTER and it - rb_found > BS_RB_STALL
            best = bs if use_bs else rb
        else:
            best = ib
        deposit(tau, best, rho, tau_min)

        if (it % RESTART_EVERY == 0 and branching(tau) < B_RESTART
                and it - rb_found > RB_STALL_RESTART):
            tau.fill(TAU_MAX)
            rb, rb_fit, i = None, None, 0

        if not final:
            if any(fit[0] == 0.0 for _, fit in ants):  # đạt mức K̄
                k_ok, tau_ok, stall = k, tau.copy(), 0
                rb_ok = rb if rb is not None else bs
                bs_ok, bs_ok_x = bs, bs_fit[2]
                final = k == 1
                if not final:
                    k -= 1
                    bs_fit = fitness(inst, bs, k, split)
                    rb_fit = fitness(inst, rb, k, split) if rb is not None else None
            else:
                stall += 1
                if stall >= g_stall:  # quay về mức k_ok với vết mùi, rb, bs đã lưu
                    final, k = True, k_ok
                    tau, rb, bs = tau_ok.copy(), rb_ok, bs_ok
                    bs_fit = fitness(inst, bs, k, split)
                    rb_fit = fitness(inst, rb, k, split)
        curve.append(reached_best()[1])
        if verbose:
            print(f"lần lặp {it}: mức K̄ {k}, bs {bs_fit}")
        if time_limit is not None and time.perf_counter() - t0 >= time_limit:
            break

    sol = reached_best()[0]
    res = evaluate_routes(inst, SPLITS[split](inst, sol))
    return [int(g) - 1 for g in sol], res, curve, time.perf_counter() - t0
