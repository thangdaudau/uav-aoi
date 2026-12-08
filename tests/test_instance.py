"""Instance từ benchmark Solomon (Summary.md, mục 4)."""

from pathlib import Path

import numpy as np
import pytest

from uavaoi import params as P
from uavaoi.instance import load_solomon
from uavaoi.split import min_routes

SOLOMON = Path(__file__).resolve().parents[1] / "experiments" / "solomon-100" / "In"


def test_solomon_scaling() -> None:
    inst = load_solomon(SOLOMON / "c101.txt", 100, 0.25, seed=0)
    assert inst.n == 100
    # khách 1 của c101 ở (45, 68), trạm ở (40, 50): sau khi dời và co giãn vẫn cùng hướng (5, 18)
    assert inst.coords[0][1] / inst.coords[0][0] == pytest.approx(18 / 5)
    # 101 điểm (cả trạm) trải đúng 1000 m theo chiều rộng nhất
    assert np.ptp(np.vstack([[0.0, 0.0], inst.coords]), axis=0).max() == pytest.approx(1000.0)
    assert set(inst.L.tolist()) <= set(P.PACKET_SIZES)


def test_solomon_first_M_and_seed() -> None:
    a = load_solomon(SOLOMON / "r101.txt", 40, 0.25, seed=3)
    b = load_solomon(SOLOMON / "r101.txt", 100, 0.25, seed=3)
    assert a.n == 40 and np.allclose(a.coords, b.coords[:40])
    c = load_solomon(SOLOMON / "r101.txt", 40, 0.25, seed=3)
    assert np.array_equal(a.L, c.L)


@pytest.mark.parametrize("name", ["c101", "r101", "rc101", "c201", "r201", "rc201"])
def test_solomon_feasible(name: str) -> None:
    inst = load_solomon(SOLOMON / f"{name}.txt", 100, P.TAU["RE-Mote"]["CP-ABE-BSW"], seed=0)
    assert min_routes(inst, np.arange(1, 101)) >= 1  # mọi nút một UAV phục vụ được


def test_solomon_too_many_nodes() -> None:
    with pytest.raises(ValueError):
        load_solomon(SOLOMON / "c101.txt", 120, 0.25, seed=0)
