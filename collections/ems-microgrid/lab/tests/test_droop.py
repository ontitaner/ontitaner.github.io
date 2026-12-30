"""第 03 章一致性测试：P-f / Q-U 下垂，锚定正文 03.2 / 03.3 手算。"""
from __future__ import annotations

import pytest

from ems_lab.droop import (
    DroopConfig,
    droop_gain_mvar_per_kv,
    droop_gain_mw_per_hz,
    pf_droop_delta_f,
    pf_droop_delta_p,
    qu_droop_delta_q,
    qu_droop_delta_u,
)

D_P = 20.0 * 100.0 / (3.0 * 50.0)  # 13.333 MW/Hz
D_Q = 10.0 * 100.0 / (5.0 * 10.0)  # 20 Mvar/kV


def test_droop_gain_p():
    assert droop_gain_mw_per_hz(20.0, 3.0, 50.0) == pytest.approx(D_P)


def test_pf_droop_delta_f():
    # 负荷突增 3 MW → Δf = −3 / 13.333 = −0.225 Hz
    assert pf_droop_delta_f(3.0, D_P) == pytest.approx(-0.225)


def test_pf_droop_delta_p():
    # 频率掉 −0.225 Hz → 增发 +3 MW
    assert pf_droop_delta_p(-0.225, D_P) == pytest.approx(3.0)


def test_pf_droop_roundtrip():
    # 正反解互为逆运算
    assert pf_droop_delta_p(pf_droop_delta_f(3.0, D_P), D_P) == pytest.approx(3.0)
    assert pf_droop_delta_f(pf_droop_delta_p(-0.225, D_P), D_P) == pytest.approx(-0.225)


def test_droop_gain_q():
    assert droop_gain_mvar_per_kv(10.0, 5.0, 10.0) == pytest.approx(D_Q)


def test_qu_droop_delta_u():
    # 无功缺口 2 Mvar → ΔU = −2 / 20 = −0.1 kV
    assert qu_droop_delta_u(2.0, D_Q) == pytest.approx(-0.1)


def test_qu_droop_delta_q():
    # 电压掉 −0.1 kV → 增发 +2 Mvar
    assert qu_droop_delta_q(-0.1, D_Q) == pytest.approx(2.0)


def test_qu_droop_roundtrip():
    assert qu_droop_delta_q(qu_droop_delta_u(2.0, D_Q), D_Q) == pytest.approx(2.0)
    assert qu_droop_delta_u(qu_droop_delta_q(-0.1, D_Q), D_Q) == pytest.approx(-0.1)


def test_invalid_config():
    with pytest.raises(ValueError):
        DroopConfig(p_n_mw=0.0)
    with pytest.raises(ValueError):
        DroopConfig(droop_pct=0.0)
    with pytest.raises(ValueError):
        DroopConfig(q_n_mvar=0.0)
    with pytest.raises(ValueError):
        DroopConfig(droop_q_pct=0.0)
