"""Sinh dữ liệu bài toán.

Vị trí nút: M thiết bị IoT đặt ngẫu nhiên trong vùng 1000 m x 1000 m, trạm tại (0, 0).
Kích thước gói L_P thuộc {16, 32, 64} byte, sinh lại ở mỗi vòng. Có seed để tái lập.
Xem notes/Summary.md, mục 2.1.
"""

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from uavaoi import model
from uavaoi import params as P
from uavaoi.model import FloatArray, IntArray


@dataclass
class Instance:
    """Bài toán một vòng. Nút IoT đánh số 1..n, trạm là 0."""

    coords: FloatArray  # (n, 2) tọa độ nút IoT (m)
    L: IntArray  # (n,) kích thước gói (byte)
    tau: float  # thời gian mã hóa mỗi byte (s/byte)
    dist: FloatArray  # (n+1, n+1) khoảng cách, chỉ số 0 là trạm
    t_hov: FloatArray  # (n+1,) thời gian lơ lửng, t_hov[0] = 0
    e_srv: FloatArray  # (n+1,) E_hov + E_com, e_srv[0] = 0
    p_flg: float  # công suất bay (W)
    e_bat: float = P.E_BAT_UAV

    @property
    def n(self) -> int:
        return len(self.L)


def build_instance(coords: npt.ArrayLike, L: npt.ArrayLike, tau: float,
                   e_bat: float = P.E_BAT_UAV) -> Instance:
    xy = np.asarray(coords, dtype=np.float64)
    pts = np.vstack([np.zeros((1, 2)), xy])
    dist = np.linalg.norm(pts[:, None, :] - pts[None, :, :], axis=-1)
    t_hov, e_srv = model.node_service(L, tau)
    return Instance(coords=xy, L=np.asarray(L, dtype=np.int64), tau=tau, dist=dist,
                    t_hov=np.concatenate([[0.0], t_hov]),
                    e_srv=np.concatenate([[0.0], e_srv]),
                    p_flg=model.p_flight(), e_bat=e_bat)


def make_instance(M: int, tau: float, seed: int, e_bat: float = P.E_BAT_UAV) -> Instance:
    """Vị trí nút và kích thước gói ngẫu nhiên, tái lập theo seed."""
    rng = np.random.default_rng(seed)
    coords = rng.uniform(0, P.AREA, size=(M, 2))
    L = rng.choice(P.PACKET_SIZES, size=M)
    return build_instance(coords, L, tau, e_bat=e_bat)
