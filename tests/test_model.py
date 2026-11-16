"""Kiểm tra công thức mô hình và hàm đánh giá trên ví dụ tính tay."""

import numpy as np
import pytest

from uavaoi import model
from uavaoi import params as P
from uavaoi.evaluate import evaluate_routes
from uavaoi.instance import build_instance


def test_power_and_rate() -> None:
    assert model.data_rate() == pytest.approx(18.61e6, rel=1e-3)
    assert model.p_flight() == pytest.approx(178.3, abs=0.1)
    assert model.p_hover() == pytest.approx(168.5, abs=0.1)


def test_evaluate_two_routes() -> None:
    # nút 1 tại (100, 0), nút 2 tại (0, 200); mỗi UAV một nút; tau = 0.5 s/byte, L = 16 byte
    inst = build_instance(np.array([[100.0, 0.0], [0.0, 200.0]]), np.array([16, 16]), 0.5)
    t_hov = 8 + 8 * 16 / model.data_rate()
    T1 = 100 / P.V + t_hov
    T2 = 200 / P.V + t_hov
    t_end = T2 + 200 / P.V
    res = evaluate_routes(inst, [np.array([1]), np.array([2])])
    assert res.K == 2
    assert res.t_end == pytest.approx(t_end)
    assert res.aoi == pytest.approx(((t_end - T1) + (t_end - T2)) / 2)
    e_srv = model.p_hover() * t_hov + P.P_C * 8 * 16 / model.data_rate()
    assert res.energies[0] == pytest.approx(model.p_flight() * 200 / P.V + e_srv)


def test_evaluate_one_route_order() -> None:
    # một UAV đi 0 -> 1 -> 2 -> 0, T_2 cộng dồn theo (15)
    inst = build_instance(np.array([[100.0, 0.0], [100.0, 100.0]]), np.array([32, 64]), 0.0)
    res = evaluate_routes(inst, [np.array([1, 2])])
    T1 = 100 / P.V + inst.t_hov[1]
    T2 = T1 + 100 / P.V + inst.t_hov[2]
    t_end = T2 + np.hypot(100, 100) / P.V
    assert res.t_end == pytest.approx(t_end)
    assert res.aoi == pytest.approx(((t_end - T1) + (t_end - T2)) / 2)
