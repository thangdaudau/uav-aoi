"""Sinh dữ liệu bài toán.

Vị trí nút: M thiết bị IoT đặt ngẫu nhiên trong vùng 1000 m x 1000 m, trạm tại (0, 0).
Kích thước gói L_P thuộc {16, 32, 64} byte, sinh lại ở mỗi vòng. Có seed để tái lập.
Vị trí nút cũng có thể lấy từ benchmark Solomon [10] (load_solomon).
Xem notes/Summary.md, mục 2.1 và 4.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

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


def make_instance(M: int, tau: float, seed: int, e_bat: float = P.E_BAT_UAV,
                  packet_sizes: Sequence[int] = P.PACKET_SIZES) -> Instance:
    """Vị trí nút và kích thước gói ngẫu nhiên, tái lập theo seed.

    packet_sizes: tập kích thước gói để chọn đều (Thí nghiệm 7 dùng một giá trị cho mọi nút).
    Tọa độ sinh trước gói nên cùng seed cho cùng tọa độ với mọi packet_sizes.
    """
    rng = np.random.default_rng(seed)
    coords = rng.uniform(0, P.AREA, size=(M, 2))
    L = rng.choice(np.asarray(packet_sizes, dtype=np.int64), size=M)
    return build_instance(coords, L, tau, e_bat=e_bat)


def load_solomon(path: Path, M: int, tau: float, seed: int,
                 e_bat: float = P.E_BAT_UAV) -> Instance:
    """Vị trí nút từ một file benchmark Solomon [10] (Summary.md, mục 4).

    Dòng 0 của bảng CUSTOMER là trạm, lấy M khách đầu tiên. Tọa độ được dời để trạm về gốc
    (0, 0) rồi nhân hệ số 1000 / (chiều rộng lớn nhất của 101 điểm), nên cả bản đồ trải đúng
    1000 m theo chiều rộng nhất. Bỏ qua nhu cầu và cửa sổ thời gian; kích thước gói sinh ngẫu
    nhiên bằng default_rng(seed) như make_instance.
    """
    pts: list[tuple[float, float]] = []
    for line in path.read_text().splitlines():
        f = line.split()
        if len(f) == 7 and all(x.replace(".", "", 1).isdigit() for x in f):
            pts.append((float(f[1]), float(f[2])))
    xy = np.array(pts)
    if M > len(xy) - 1:
        raise ValueError(f"{path.name} chỉ có {len(xy) - 1} khách, không đủ M = {M}")
    scale = P.AREA / float(np.ptp(xy, axis=0).max())
    coords = (xy[1:M + 1] - xy[0]) * scale
    L = np.random.default_rng(seed).choice(P.PACKET_SIZES, size=M)
    return build_instance(coords, L, tau, e_bat=e_bat)
