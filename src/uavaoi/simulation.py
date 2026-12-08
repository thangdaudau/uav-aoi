"""Mô phỏng nhiều vòng.

Mỗi vòng: sinh kích thước gói, lọc nút còn sống theo (17f), giải bài toán một vòng,
cộng dồn năng lượng IoT theo (11'). Xem notes/Summary.md, mục 2 (phần vòng lặp mô phỏng).

Năng lượng IoT không phụ thuộc lộ trình (Summary.md, mục 2): nút nào còn sống ở vòng nào chỉ
phụ thuộc chuỗi kích thước gói. Vì vậy simulate_energy chạy vòng lặp năng lượng cho mọi vòng mà
không cần bộ giải, còn bài toán một vòng (round_instance) chỉ cần giải ở các vòng cần báo cáo.
"""

from dataclasses import dataclass

import numpy as np

from uavaoi import params as P
from uavaoi.instance import Instance, build_instance
from uavaoi.model import FloatArray, IntArray, iot_round_energy


@dataclass
class RoundState:
    round: int  # 1..n_rounds
    L: IntArray  # (M,) kích thước gói của vòng (byte), cả nút đã chết
    alive: IntArray  # chỉ số nút gốc 1..M còn sống ở vòng này, tăng dần
    energy_left: FloatArray  # (M,) năng lượng còn lại sau vòng này (J)


def simulate_energy(M: int, tau: float, p_proc: float, n_rounds: int, seed: int,
                    e_bat_iot: float = P.E_BAT_IOT) -> list[RoundState]:
    """Vòng lặp năng lượng IoT qua n_rounds vòng.

    Gói của vòng r sinh bằng default_rng([seed, r]). Nút sống ở vòng r khi chưa chết ở vòng
    trước và năng lượng còn lại lớn hơn E_th = E_enc + E_tx của gói vòng r (17f); nút đã chết
    thì chết vĩnh viễn. Nút sống bị trừ năng lượng của vòng theo (11').
    """
    left = np.full(M, e_bat_iot, dtype=np.float64)
    alive = np.ones(M, dtype=bool)
    out: list[RoundState] = []
    for r in range(1, n_rounds + 1):
        L = np.random.default_rng([seed, r]).choice(P.PACKET_SIZES, size=M).astype(np.int64)
        e = iot_round_energy(L, tau, p_proc)
        alive &= left > e - P.E_ACQ  # (17f): E_th = E_enc + E_tx
        left[alive] -= e[alive]
        out.append(RoundState(round=r, L=L, alive=np.flatnonzero(alive) + 1,
                              energy_left=left.copy()))
    return out


def round_instance(coords: FloatArray, state: RoundState, tau: float,
                   e_bat: float = P.E_BAT_UAV) -> Instance | None:
    """Bài toán một vòng trên các nút còn sống; nút i của instance là state.alive[i - 1].

    Trả về None khi không còn nút nào.
    """
    if len(state.alive) == 0:
        return None
    idx = state.alive - 1
    return build_instance(coords[idx], state.L[idx], tau, e_bat=e_bat)
