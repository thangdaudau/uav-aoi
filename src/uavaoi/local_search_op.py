"""Local search của ACO trên các lộ trình (notes/Summary.md, mục 3.1c).

Ba nước đi: 2-opt trong một lộ trình; Relocate (chuyển u sang lộ trình chứa v, ngay trước
hoặc sau v) và Swap (đổi chỗ u, v) giữa hai lộ trình, với v thuộc Γ nút gần u nhất. Duyệt u
theo thứ tự ngẫu nhiên, nhận nước đầu tiên làm giảm chi phí, lặp đến khi không còn nước nào.

Chi phí, so theo thứ tự từ điển:
- reached (con kiến đạt mức K̄): (số lộ trình khác rỗng, X̄), pin là ràng buộc cứng.
- chưa reached: (Σ max(0, E_u - pin), Σ E_u), không ràng buộc pin.

Relocate/Swap làm T (15) của mọi nút phía sau chỗ sửa dời cùng một lượng δ, nên tổng T, thời
điểm về trạm và năng lượng của lộ trình tính được trong O(1); lộ trình chỉ được dựng lại khi
nước đi được nhận.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from uavaoi import params as P
from uavaoi.instance import Instance
from uavaoi.model import IntArray

_EPS_V = 1e-6  # sai số khi so phần vượt pin (J) và số lộ trình
_EPS = 1e-9  # sai số khi so thành phần thứ hai

Key = tuple[float, float]


@dataclass(slots=True)
class _Route:
    r: list[int]
    T: list[float]  # thời điểm đến từng nút theo (15)
    s: float  # tổng T
    end: float  # thời điểm về trạm
    e: float  # năng lượng lộ trình 0 -> r -> 0


# Tóm tắt một lộ trình để tính chi phí: (khác rỗng, tổng T, thời điểm về trạm, năng lượng).
# Lộ trình rỗng là (False, 0, 0, 0).
Part = tuple[bool, float, float, float]
_EMPTY: Part = (False, 0.0, 0.0, 0.0)


def neighbor_lists(inst: Instance, gamma: int) -> list[list[int]]:
    """near[u] = Γ nút gần u nhất theo khoảng cách (u = 1..n); near[0] rỗng."""
    near: list[list[int]] = [[]]
    for u in range(1, inst.n + 1):
        order = np.argsort(inst.dist[u, 1:]) + 1
        near.append([int(v) for v in order if v != u][:gamma])
    return near


class _Search:
    def __init__(self, inst: Instance, routes: Sequence[IntArray], reached: bool) -> None:
        self.dt: list[list[float]] = (inst.dist / P.V).tolist()  # thời gian bay (s)
        self.h: list[float] = inst.t_hov.tolist()
        self.es: list[float] = inst.e_srv.tolist()
        self.pf = inst.p_flg
        self.bat = inst.e_bat
        self.reached = reached
        self.R = [self.build([int(u) for u in r]) for r in routes]
        self.n = sum(len(x.r) for x in self.R)
        self.pos: dict[int, tuple[int, int]] = {}
        for a in range(len(self.R)):
            self.reindex(a)
        # tổng hợp của các lộ trình ngoài một/hai lộ trình đang sửa, tính lại sau mỗi nước nhận
        self.rest_cache: dict[tuple[int, int], tuple[float, float, float]] = {}
        self.cur = self.key(self.rest(-1, -1), _EMPTY, _EMPTY)

    def build(self, r: list[int]) -> _Route:
        if not r:
            return _Route([], [], 0.0, 0.0, 0.0)
        T: list[float] = []
        t = fly = 0.0
        prev = 0
        for u in r:
            fly += self.dt[prev][u]
            t += self.dt[prev][u] + self.h[u]
            T.append(t)
            prev = u
        fly += self.dt[prev][0]
        return _Route(r, T, sum(T), t + self.dt[prev][0],
                      self.pf * fly + sum(self.es[u] for u in r))

    def reindex(self, a: int) -> None:
        for i, u in enumerate(self.R[a].r):
            self.pos[u] = (a, i)

    def rest(self, a: int, b: int) -> tuple[float, float, float]:
        """Tổng hợp các lộ trình khác a, b. reached: (số khác rỗng, max về trạm, tổng T);
        không reached: (tổng vượt pin, tổng năng lượng, 0)."""
        got = self.rest_cache.get((a, b))
        if got is not None:
            return got
        x0 = x1 = x2 = 0.0
        for t, x in enumerate(self.R):
            if t == a or t == b or not x.r:
                continue
            if self.reached:
                x0 += 1.0
                x1 = max(x1, x.end)
                x2 += x.s
            else:
                x0 += max(0.0, x.e - self.bat)
                x1 += x.e
        self.rest_cache[(a, b)] = (x0, x1, x2)
        return x0, x1, x2

    def key(self, rest: tuple[float, float, float], p: Part, q: Part) -> Key:
        """Chi phí khi các lộ trình đang sửa có tóm tắt p, q (_EMPTY nếu không dùng)."""
        if self.reached:
            ne = rest[0] + p[0] + q[0]
            end = max(rest[1], p[2], q[2])
            return ne, end - (rest[2] + p[1] + q[1]) / self.n
        bat = self.bat
        return (rest[0] + max(0.0, p[3] - bat) * p[0] + max(0.0, q[3] - bat) * q[0],
                rest[1] + p[3] + q[3])

    def better(self, k: Key) -> bool:
        c = self.cur
        return k[0] < c[0] - _EPS_V or (k[0] <= c[0] + _EPS_V and k[1] < c[1] - _EPS)

    def ok(self, p: Part) -> bool:
        return not (self.reached and p[0] and p[3] > self.bat)

    def accept(self, routes: dict[int, list[int]]) -> None:
        for a, r in routes.items():
            self.R[a] = self.build(r)
            self.reindex(a)
        self.rest_cache.clear()
        self.cur = self.key(self.rest(-1, -1), _EMPTY, _EMPTY)

    def two_opt(self) -> bool:
        """Một lượt 2-opt trên mọi lộ trình: đảo đoạn r[i..j]."""
        dt = self.dt
        improved = False
        for a in range(len(self.R)):
            L = len(self.R[a].r)
            for i in range(L - 1):
                for j in range(i + 1, L):
                    x = self.R[a]
                    p = x.r[i - 1] if i > 0 else 0
                    q = x.r[j + 1] if j + 1 < L else 0
                    d_fly = dt[p][x.r[j]] + dt[x.r[i]][q] - dt[p][x.r[i]] - dt[x.r[j]][q]
                    e = x.e + self.pf * d_fly
                    if self.reached:
                        if e > self.bat:
                            continue
                        y = self.build(x.r[:i] + x.r[i:j + 1][::-1] + x.r[j + 1:])
                        part: Part = (True, y.s, y.end, y.e)
                    else:
                        part = (True, 0.0, 0.0, e)
                    if self.better(self.key(self.rest(a, -1), part, _EMPTY)):
                        self.accept({a: x.r[:i] + x.r[i:j + 1][::-1] + x.r[j + 1:]})
                        improved = True
        return improved

    def inter(self, order: Sequence[int], near: list[list[int]]) -> bool:
        """Một lượt Relocate/Swap, u theo thứ tự order."""
        dt, h, es, pf = self.dt, self.h, self.es, self.pf
        improved = False
        for u in order:
            for v in near[u]:
                if v not in self.pos:
                    continue
                (a, i), (b, j) = self.pos[u], self.pos[v]
                if a == b:
                    continue
                xa, xb = self.R[a], self.R[b]
                La, Lb = len(xa.r), len(xb.r)
                rest = self.rest(a, b)
                p = xa.r[i - 1] if i > 0 else 0
                q = xa.r[i + 1] if i + 1 < La else 0
                # bỏ u khỏi a: các nút sau u dời dA
                fA = dt[p][q] - dt[p][u] - dt[u][q]
                dA = fA - h[u]
                A_rm: Part = ((True, xa.s - xa.T[i] + (La - 1 - i) * dA, xa.end + dA,
                               xa.e + pf * fA - es[u]) if La > 1 else _EMPTY)
                done = False
                if self.ok(A_rm):
                    for jj in (j, j + 1):  # chèn u vào giữa vị trí jj-1 và jj của b
                        p2 = xb.r[jj - 1] if jj > 0 else 0
                        q2 = xb.r[jj] if jj < Lb else 0
                        fB = dt[p2][u] + dt[u][q2] - dt[p2][q2]
                        dB = fB + h[u]
                        Tu = (xb.T[jj - 1] if jj > 0 else 0.0) + dt[p2][u] + h[u]
                        B: Part = (True, xb.s + Tu + (Lb - jj) * dB, xb.end + dB,
                                   xb.e + pf * fB + es[u])
                        if self.ok(B) and self.better(self.key(rest, A_rm, B)):
                            self.accept({a: xa.r[:i] + xa.r[i + 1:],
                                         b: xb.r[:jj] + [u] + xb.r[jj:]})
                            done = True
                            break
                if not done:  # đổi chỗ u (ở a) và v (ở b)
                    pb = xb.r[j - 1] if j > 0 else 0
                    qb = xb.r[j + 1] if j + 1 < Lb else 0
                    tA = dt[p][v] - dt[p][u] + h[v] - h[u]  # T tại vị trí i đổi tA
                    fA2 = dt[p][v] + dt[v][q] - dt[p][u] - dt[u][q]
                    dA2 = fA2 + h[v] - h[u]  # các nút sau dời dA2
                    tB = dt[pb][u] - dt[pb][v] + h[u] - h[v]
                    fB2 = dt[pb][u] + dt[u][qb] - dt[pb][v] - dt[v][qb]
                    dB2 = fB2 + h[u] - h[v]
                    A_sw: Part = (True, xa.s + tA + (La - 1 - i) * dA2, xa.end + dA2,
                                  xa.e + pf * fA2 + es[v] - es[u])
                    B_sw: Part = (True, xb.s + tB + (Lb - 1 - j) * dB2, xb.end + dB2,
                                  xb.e + pf * fB2 + es[u] - es[v])
                    if self.ok(A_sw) and self.ok(B_sw) and self.better(self.key(rest, A_sw, B_sw)):
                        ra, rb = list(xa.r), list(xb.r)
                        ra[i], rb[j] = v, u
                        self.accept({a: ra, b: rb})
                        done = True
                if done:
                    improved = True
                    break  # đã nhận một nước cho u: sang u kế tiếp
        return improved


def local_search(inst: Instance, routes: Sequence[IntArray], reached: bool,
                 near: list[list[int]], rng: np.random.Generator) -> list[IntArray]:
    """Cải thiện các lộ trình đến cực tiểu địa phương; trả về các lộ trình khác rỗng.

    near: từ neighbor_lists. Với reached=True, mọi lộ trình đầu vào phải đủ pin.
    """
    s = _Search(inst, routes, reached)
    nodes = list(s.pos)
    improved = True
    while improved:
        improved = s.two_opt()
        order = [nodes[int(k)] for k in rng.permutation(len(nodes))]
        improved = s.inter(order, near) or improved
    return [np.array(x.r, dtype=np.int64) for x in s.R if x.r]
