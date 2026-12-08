"""Mô phỏng nhiều vòng (Summary.md, mục 2, 2.3.2): năng lượng IoT (11'), lọc nút (17f)."""

import numpy as np
import pytest

from uavaoi import model
from uavaoi import params as P
from uavaoi.instance import make_instance
from uavaoi.model import iot_round_energy
from uavaoi.simulation import RoundState, round_instance, simulate_energy


def test_iot_round_energy_hand() -> None:
    e = iot_round_energy([16, 64], 0.5, 0.2)
    assert e[0] == pytest.approx(P.E_ACQ + P.P_TX * 8 * 16 / model.data_rate() + 0.2 * 16 * 0.5)
    assert e[1] == pytest.approx(P.E_ACQ + P.P_TX * 8 * 64 / model.data_rate() + 0.2 * 64 * 0.5)


def test_no_death_with_default_battery() -> None:
    # pin 10 kJ: một vòng tốn nhiều nhất ~9 J (ESP32, CP-ABE-BSW, 64 byte) nên 100 vòng không ai chết
    states = simulate_energy(100, P.TAU["ESP32"]["CP-ABE-BSW"], P.P_PROC["ESP32"], 100, seed=0)
    assert len(states) == 100
    assert [s.round for s in states] == list(range(1, 101))
    assert all(len(s.alive) == 100 for s in states)


def test_energy_accounting_and_death_is_permanent() -> None:
    tau, p_proc, e0 = 0.625, 0.2244, 300.0
    states = simulate_energy(30, tau, p_proc, 100, seed=1, e_bat_iot=e0)
    used = np.zeros(30)
    prev_alive: set[int] = set(range(1, 31))
    for s in states:
        alive = set(int(i) for i in s.alive)
        assert alive <= prev_alive  # nút chết không sống lại
        e = iot_round_energy(s.L, tau, p_proc)
        idx = np.array(sorted(alive), dtype=np.int64) - 1
        # (17f): nút sống ở vòng này còn đủ năng lượng cho gói của vòng này
        assert np.all(e0 - used[idx] > e[idx] - P.E_ACQ)
        used[idx] += e[idx]
        assert s.energy_left == pytest.approx(e0 - used)
        prev_alive = alive
    assert len(states[-1].alive) < 30


def test_round_instance_maps_alive_nodes() -> None:
    coords = make_instance(5, 0.25, seed=0).coords
    L = np.array([16, 32, 64, 16, 32], dtype=np.int64)
    st = RoundState(round=1, L=L, alive=np.array([2, 5], dtype=np.int64),
                    energy_left=np.zeros(5))
    inst = round_instance(coords, st, 0.25)
    assert inst is not None and inst.n == 2
    assert np.array_equal(inst.coords, coords[[1, 4]])
    assert np.array_equal(inst.L, L[[1, 4]])
    st1 = RoundState(round=1, L=L, alive=np.array([3], dtype=np.int64), energy_left=np.zeros(5))
    inst1 = round_instance(coords, st1, 0.25)
    assert inst1 is not None and inst1.n == 1
    empty = RoundState(round=1, L=L, alive=np.array([], dtype=np.int64), energy_left=np.zeros(5))
    assert round_instance(coords, empty, 0.25) is None


def test_same_seed_same_packets() -> None:
    a = simulate_energy(10, 0.25, 0.2, 5, seed=7)
    b = simulate_energy(10, 0.25, 0.2, 5, seed=7)
    c = simulate_energy(10, 0.25, 0.2, 5, seed=8)
    assert all(np.array_equal(x.L, y.L) for x, y in zip(a, b))
    assert not all(np.array_equal(x.L, y.L) for x, y in zip(a, c))
    assert not np.array_equal(a[0].L, a[1].L) or not np.array_equal(a[1].L, a[2].L)
