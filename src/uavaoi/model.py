"""Các công thức của mô hình.

Tốc độ truyền R (1), năng lượng UAV (3)-(10), năng lượng IoT (11)-(13), (11'),
thời gian lấy mẫu (15) và AoI (14), (16). Xem notes/Summary.md, mục 2.2-2.5.

Năng lượng bay (4) tỉ lệ với quãng đường nên được biểu diễn qua công suất bay
p_flight() nhân thời gian bay d/v.
"""

import math

import numpy as np
import numpy.typing as npt

from uavaoi import params as P

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]


def data_rate() -> float:
    """R (bit/s) theo (1)."""
    return P.B * math.log2(1 + P.BETA0 * P.P_TX / (P.H**2 * P.SIGMA2))


def p_blade() -> float:
    """P_0 theo (5a)."""
    return P.DELTA / 8 * P.RHO * P.S * P.A * P.OMEGA**3 * P.R_ROTOR**3


def p_induced() -> float:
    """P_ind theo (5b)."""
    return (1 + P.KAPPA) * P.W**1.5 / math.sqrt(2 * P.RHO * P.A)


def p_flight() -> float:
    """Công suất bay thẳng ở vận tốc V: (4) chia cho d/V."""
    v = P.V
    return (p_blade() * (1 + 3 * v**2 / P.U_TIP**2)
            + p_induced() * P.V0 / v
            + 0.5 * P.D0 * P.RHO * P.S * P.A * v**3)


def p_hover() -> float:
    """Công suất lơ lửng P_0 + P_ind, dùng trong (6)."""
    return p_blade() + p_induced()


def iot_round_energy(L: npt.ArrayLike, tau: float, p_proc: float) -> FloatArray:
    """Năng lượng một vòng của mỗi nút IoT theo (11'): E_acq + E_tx (12) + E_enc (13).

    L: kích thước gói của vòng (byte), tau: thời gian mã hóa mỗi byte (s/byte), p_proc: công
    suất vi xử lý (W).
    """
    size = np.asarray(L, dtype=np.float64)
    return P.E_ACQ + P.P_TX * 8 * size / data_rate() + p_proc * size * tau


def node_service(L: npt.ArrayLike, tau: float) -> tuple[FloatArray, FloatArray]:
    """Thời gian lơ lửng và năng lượng phục vụ của UAV tại mỗi nút.

    L: kích thước gói (byte), tau: thời gian mã hóa mỗi byte (s/byte).
    Trả về (T_hov theo (7)-(9), E_hov + E_com theo (6), (10)).
    """
    size = np.asarray(L, dtype=np.float64)
    t_com = 8 * size / data_rate()
    t_hov = size * tau + t_com
    return t_hov, p_hover() * t_hov + P.P_C * t_com
