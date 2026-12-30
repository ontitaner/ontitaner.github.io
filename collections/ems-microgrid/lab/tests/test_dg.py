"""第 06 章一致性测试：柴发最小出力钳制、爬坡限幅、启停触发，锚定正文 06.2 / 06.3 / 06.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.dg import (
    DgConfig,
    clamp_dg_power,
    dg_can_stop,
    dg_start_trigger,
    full_time_from_zero_min,
    min_power,
    ramp_limit,
    ramp_rate,
    ramp_time_min,
    start_energy_mwh,
    start_soc,
)

P_N = 2.0
P_MIN = 0.6
P_MAX = 2.0
R = 0.4


def test_min_power():
    # P_min = 30% × 2 = 0.6 MW
    assert min_power(P_N, 0.3) == pytest.approx(0.6)


def test_ramp_rate():
    # R = 20%/min × 2 = 0.4 MW/min
    assert ramp_rate(P_N, 0.2) == pytest.approx(0.4)


def test_clamp_forbidden_zone():
    # 0.273 MW 落禁区 → 抬到 P_min=0.6
    assert clamp_dg_power(0.273, P_MIN, P_MAX) == pytest.approx(0.6)


def test_clamp_zero():
    # 目标 0 → 停机
    assert clamp_dg_power(0.0, P_MIN, P_MAX) == pytest.approx(0.0)


def test_clamp_negative():
    # 负目标（充电侧）→ 停机
    assert clamp_dg_power(-0.5, P_MIN, P_MAX) == pytest.approx(0.0)


def test_clamp_within_range():
    # 在可调区间内保持原值
    assert clamp_dg_power(1.0, P_MIN, P_MAX) == pytest.approx(1.0)


def test_clamp_above_max():
    # 高于 P_max → 钳到 2.0
    assert clamp_dg_power(2.5, P_MIN, P_MAX) == pytest.approx(2.0)


def test_full_time_from_zero():
    # 0→2 MW，R=0.4 → 5 min
    assert full_time_from_zero_min(P_N, R) == pytest.approx(5.0)


def test_ramp_time_min_to_max():
    # 0.6→2 MW = 1.4/0.4 = 3.5 min
    assert ramp_time_min(0.6, 2.0, R) == pytest.approx(3.5)


def test_ramp_limit_beat0():
    # P_prev=0.6、P_target=2.0、Δt=1 → clamp(2, 0.2, 1.0) = 1.0
    assert ramp_limit(2.0, 0.6, R, 1.0) == pytest.approx(1.0)


def test_ramp_limit_beat1():
    # P_prev=1.0、P_target=2.0、Δt=1 → clamp(2, 0.6, 1.4) = 1.4
    assert ramp_limit(2.0, 1.0, R, 1.0) == pytest.approx(1.4)


def test_start_energy():
    # E_start = 15 × 20/60 = 5 MWh
    assert start_energy_mwh(15.0, 20.0) == pytest.approx(5.0)


def test_start_soc():
    # SOC_start = 0.2 + 5/40 = 32.5%
    assert start_soc(0.2, 5.0, 40.0) == pytest.approx(0.325)


def test_start_trigger_boundary():
    # E_avail=24 → 不启动；E_avail=5 → 启动（≤ 算触发）
    assert dg_start_trigger(24.0, 5.0) is False
    assert dg_start_trigger(5.0, 5.0) is True


def test_can_stop():
    # 出力 < P_min 且 运行 ≥ 15 min → 可停机
    assert dg_can_stop(0.4, P_MIN, 20.0, 15.0) is True


def test_can_stop_not_below_min():
    # 出力 = P_min → 不可停机
    assert dg_can_stop(0.6, P_MIN, 20.0, 15.0) is False


def test_can_stop_not_enough_run():
    # 运行 < 15 min → 不可停机
    assert dg_can_stop(0.4, P_MIN, 10.0, 15.0) is False


def test_invalid_config():
    with pytest.raises(ValueError):
        DgConfig(p_n_mw=0.0)
    with pytest.raises(ValueError):
        DgConfig(p_min_ratio=1.0)
    with pytest.raises(ValueError):
        DgConfig(ramp_ratio_per_min=0.0)
    with pytest.raises(ValueError):
        DgConfig(ramp_ratio_per_min=1.5)
    with pytest.raises(ValueError):
        DgConfig(t_lead_min=0.0)
    with pytest.raises(ValueError):
        DgConfig(t_min_run_min=0.0)
