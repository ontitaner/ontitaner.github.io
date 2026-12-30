"""第 01 章一致性测试：IEC104 点表量程换算与功率平衡校验，锚定正文 01.4 / 01.5 手算。"""
from __future__ import annotations

import pytest

from ems_lab.point_table import (
    power_balance_ok,
    power_balance_residual,
    quantize_raw,
    scale_physical_to_raw,
    scale_raw_to_physical,
)

RAW_MIN, RAW_MAX = 0, 4095
PHY_MIN, PHY_MAX = -20.0, 20.0


def test_scale_slope():
    # 每码 40/4095 ≈ 0.009768 MW/码
    per_code = (PHY_MAX - PHY_MIN) / (RAW_MAX - RAW_MIN)
    assert per_code == pytest.approx(0.009768, abs=1e-6)


def test_physical_to_raw_5mw():
    # (5 − (−20)) / 40 × 4095 = 2559.375 码
    raw = scale_physical_to_raw(5.0, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX)
    assert raw == pytest.approx(2559.375)


def test_quantize_raw_5mw():
    # 取整到 2559 码
    assert quantize_raw(2559.375) == 2559


def test_raw_to_physical_2559():
    # −20 + 2559 × 40/4095 ≈ 4.996 MW
    assert scale_raw_to_physical(2559, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX) == pytest.approx(4.996, abs=1e-3)


def test_scale_endpoints():
    assert scale_raw_to_physical(0, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX) == pytest.approx(-20.0)
    assert scale_raw_to_physical(4095, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX) == pytest.approx(20.0)
    assert scale_physical_to_raw(-20.0, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX) == pytest.approx(0.0)
    assert scale_physical_to_raw(20.0, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX) == pytest.approx(4095.0)


def test_power_balance_grid_charge():
    # 并网+储能充电补足：12 + 8 + 0 − 5 = 15
    assert power_balance_residual(12.0, 8.0, 0.0, -5.0, 15.0) == pytest.approx(0.0)
    assert power_balance_ok(12.0, 8.0, 0.0, -5.0, 15.0) is True


def test_power_balance_island():
    # 孤岛+储能放电兜底：0 + 8 + 4 + 3 = 15
    assert power_balance_residual(0.0, 8.0, 4.0, 3.0, 15.0) == pytest.approx(0.0)
    assert power_balance_ok(0.0, 8.0, 4.0, 3.0, 15.0) is True


def test_power_balance_unbalanced():
    # 第一行对照：−3 + 8 + 0 − 2 = 3 ≠ 15，差 12 MW
    assert power_balance_residual(-3.0, 8.0, 0.0, -2.0, 15.0) == pytest.approx(-12.0)
    assert power_balance_ok(-3.0, 8.0, 0.0, -2.0, 15.0) is False


def test_invalid_ranges():
    with pytest.raises(ValueError):
        scale_raw_to_physical(1, 0, 0, -20, 20)
    with pytest.raises(ValueError):
        scale_physical_to_raw(1, 0, 4095, 0, 0)
    with pytest.raises(ValueError):
        power_balance_ok(12.0, 8.0, 0.0, -5.0, 15.0, tol_mw=-1.0)
