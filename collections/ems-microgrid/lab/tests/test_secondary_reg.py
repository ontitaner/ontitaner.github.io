"""第 04 章一致性测试：二次调频调压 + 多机分配，锚定正文 04.2 / 04.3 / 04.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.droop import droop_gain_mw_per_hz
from ems_lab.secondary_reg import (
    SecondaryConfig,
    pf_share,
    secondary_pf_ref_step,
    secondary_qu_ref_step,
    steady_delta_f,
)

D_P_ESS = 20.0 * 100.0 / (3.0 * 50.0)   # 13.333 MW/Hz
D_P_DG = 2.0 * 100.0 / (3.0 * 50.0)     # 1.333 MW/Hz


def test_secondary_pf_ref_step():
    # Δf=-0.225 → ΔP_ref = +3 MW，P_ref 12 → 15
    assert secondary_pf_ref_step(12.0, -0.225, D_P_ESS, 1.0) == pytest.approx(15.0)


def test_secondary_pf_ref_step_freq_high():
    # Δf>0（频率高）时参考点下调
    assert secondary_pf_ref_step(12.0, 0.225, D_P_ESS, 1.0) == pytest.approx(9.0)


def test_secondary_qu_ref_step():
    # ΔU=-0.1 → ΔQ_ref = +2 Mvar，Q_ref 0 → 2
    assert secondary_qu_ref_step(0.0, -0.1, 20.0, 1.0) == pytest.approx(2.0)


def test_steady_delta_f_single():
    # 单机储能：Δf = −3/13.333 = −0.225 Hz
    assert steady_delta_f(3.0, [D_P_ESS]) == pytest.approx(-0.225)


def test_steady_delta_f_multi():
    # 储能 + 柴发：Δf = −3/14.667 = −0.2045 Hz
    assert steady_delta_f(3.0, [D_P_ESS, D_P_DG]) == pytest.approx(-0.2045454545)


def test_pf_share_equal_droop():
    # 等调差率 → 按容量 10:1 分配
    shares = pf_share(3.0, [D_P_ESS, D_P_DG])
    assert shares[0] == pytest.approx(30.0 / 11.0)  # 2.727 MW
    assert shares[1] == pytest.approx(3.0 / 11.0)   # 0.273 MW
    assert sum(shares) == pytest.approx(3.0)


def test_pf_share_sum_conserved():
    shares = pf_share(3.0, [D_P_ESS, D_P_DG])
    assert sum(shares) == pytest.approx(3.0)


def test_pf_share_empty_raises():
    with pytest.raises(ValueError):
        pf_share(3.0, [])


def test_pf_share_zero_total_raises():
    with pytest.raises(ValueError):
        pf_share(3.0, [0.0, 0.0])


def test_invalid_config():
    with pytest.raises(ValueError):
        SecondaryConfig(k_i=0.0)
    with pytest.raises(ValueError):
        SecondaryConfig(k_iq=0.0)
    with pytest.raises(ValueError):
        SecondaryConfig(dt=0.0)
