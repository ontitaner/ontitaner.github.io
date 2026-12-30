"""第 10 章一致性测试：日内滚动调度与实时功率平衡，锚定正文 10.2 / 10.3 / 10.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.rolling import (
    RollingConfig,
    clamp,
    dg_correction,
    ess_correction,
    forecast_error,
    residual_mw,
)


def test_forecast_error():
    # 9 − 7 = 2
    assert forecast_error(9.0, 7.0) == pytest.approx(2.0)


def test_forecast_error_negative():
    # 6 − 7 = -1（实际缺口比计划小）
    assert forecast_error(6.0, 7.0) == pytest.approx(-1.0)


def test_clamp():
    assert clamp(5.0, 0.0, 20.0) == pytest.approx(5.0)
    assert clamp(30.0, 0.0, 20.0) == pytest.approx(20.0)
    assert clamp(-5.0, -20.0, 20.0) == pytest.approx(-5.0)


def test_ess_correction_full():
    # 误差 2 MW，储能可增发 20 MW → 储能吸收全部 2 MW
    assert ess_correction(2.0, 20.0, 20.0) == pytest.approx(2.0)


def test_ess_correction_limited():
    # 储能可增发 1 MW → 只能吸收 1 MW
    assert ess_correction(2.0, 1.0, 20.0) == pytest.approx(1.0)


def test_dg_correction_full():
    # 储能吸收全部 → 柴发 0
    assert dg_correction(2.0, 20.0, 20.0) == pytest.approx(0.0)


def test_dg_correction_limited():
    # 储能只吸收 1 → 柴发补 1
    assert dg_correction(2.0, 1.0, 20.0) == pytest.approx(1.0)


def test_residual_balanced():
    # 修正后 9 − 9 − 0 = 0
    assert residual_mw(9.0, 9.0, 0.0) == pytest.approx(0.0)


def test_residual_unfixed():
    # 不修正 9 − 7 − 0 = 2
    assert residual_mw(9.0, 7.0, 0.0) == pytest.approx(2.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        RollingConfig(p_net_plan_mw=-1.0)
    with pytest.raises(ValueError):
        RollingConfig(ess_up_mw=-1.0)


def test_invalid_clamp():
    with pytest.raises(ValueError):
        clamp(0.0, 20.0, 0.0)
