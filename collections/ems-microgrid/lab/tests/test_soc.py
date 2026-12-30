"""第 05 章一致性测试：SOC 库仑计数、可放电量、可持续时长、可放功率 SOP，锚定正文 05.2 / 05.3 / 05.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.soc import (
    SocConfig,
    available_energy,
    soc_step,
    sop_discharge,
    sop_hold_kink,
    sustain_hours,
)

E_N = 40.0
SOC_MIN = 0.2
P_MAX = 20.0
SOC0 = 0.8
P_DIS = 15.0


def test_soc_step_discharge():
    # P=15 MW 放 1 h → ΔSOC = 15/40 = 0.375，SOC 0.8 → 0.425
    assert soc_step(SOC0, P_DIS, E_N, 1.0) == pytest.approx(0.425)


def test_soc_step_delta():
    # ΔSOC = 37.5 个百分点
    assert SOC0 - soc_step(SOC0, P_DIS, E_N, 1.0) == pytest.approx(0.375)


def test_soc_step_charge():
    # 充电 P<0 → SOC 上升：0.5 + 15/40 = 0.875
    assert soc_step(0.5, -15.0, E_N, 1.0) == pytest.approx(0.875)


def test_available_energy():
    # E_avail = (80%−20%)×40 = 24 MWh
    assert available_energy(SOC0, SOC_MIN, E_N) == pytest.approx(24.0)


def test_available_energy_clamp():
    # SOC 低于下限 → clamp 到 0
    assert available_energy(0.15, SOC_MIN, E_N) == pytest.approx(0.0)


def test_sustain_hours():
    # t_sus = 24/15 = 1.6 h
    assert sustain_hours(24.0, P_DIS) == pytest.approx(1.6)


def test_sustain_hours_zero_p_raises():
    with pytest.raises(ValueError):
        sustain_hours(24.0, 0.0)


def test_sop_discharge_short():
    # 撑 1 h → SOP = min(20, 24/1) = 20 MW（功率约束）
    assert sop_discharge(SOC0, SOC_MIN, E_N, P_MAX, 1.0) == pytest.approx(20.0)


def test_sop_discharge_long():
    # 撑 2 h → SOP = min(20, 24/2) = 12 MW（能量约束）
    assert sop_discharge(SOC0, SOC_MIN, E_N, P_MAX, 2.0) == pytest.approx(12.0)


def test_sop_hold_kink():
    # 拐点 T_hold* = 24/20 = 1.2 h
    assert sop_hold_kink(24.0, P_MAX) == pytest.approx(1.2)


def test_sop_discharge_zero_hold_raises():
    with pytest.raises(ValueError):
        sop_discharge(SOC0, SOC_MIN, E_N, P_MAX, 0.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        SocConfig(e_n_mwh=0.0)
    with pytest.raises(ValueError):
        SocConfig(soc_min=1.0)
    with pytest.raises(ValueError):
        SocConfig(soc_min=-0.1)
    with pytest.raises(ValueError):
        SocConfig(p_max_mw=0.0)
