"""第 11 章一致性测试：并网与离网无缝切换（预同步、冲击限幅、离网准备），锚定正文 11.2 / 11.3 / 11.4 / 11.5 手算。"""
from __future__ import annotations

import pytest

from ems_lab.switch import (
    SwitchConfig,
    offgrid_prepare_passed,
    shock_ok,
    shock_power,
    sync_ready,
    sync_violations,
)

DU_MAX = 0.1
DF_MAX = 0.2
DTHETA_MAX = 10.0
K_SHOCK = 0.2


def test_sync_ready_pass():
    # 预同步后 0.05/0.1/5 → 达标
    assert sync_ready(0.05, 0.1, 5.0, DU_MAX, DF_MAX, DTHETA_MAX) is True


def test_sync_ready_fail():
    # 预同步前 0.3/0.4/20 → 不达标
    assert sync_ready(0.3, 0.4, 20.0, DU_MAX, DF_MAX, DTHETA_MAX) is False


def test_sync_violations_pre():
    # 三条件全越限
    assert sync_violations(0.3, 0.4, 20.0, DU_MAX, DF_MAX, DTHETA_MAX) == (True, True, True)


def test_sync_violations_post():
    # 三条件全达标
    assert sync_violations(0.05, 0.1, 5.0, DU_MAX, DF_MAX, DTHETA_MAX) == (False, False, False)


def test_sync_violations_partial():
    # 只有相位越限
    assert sync_violations(0.05, 0.1, 15.0, DU_MAX, DF_MAX, DTHETA_MAX) == (False, False, True)


def test_shock_power():
    # 0.2 × 20 = 4 MW；0.2 × 5 = 1 MW
    assert shock_power(20.0, K_SHOCK) == pytest.approx(4.0)
    assert shock_power(5.0, K_SHOCK) == pytest.approx(1.0)


def test_shock_power_abs():
    # 相位差取绝对值（负相差也产生冲击）
    assert shock_power(-5.0, K_SHOCK) == pytest.approx(1.0)


def test_shock_ok():
    assert shock_ok(1.0, 2.0) is True
    assert shock_ok(4.0, 2.0) is False


def test_offgrid_prepare_passed():
    # 构网待命 + 并网点交换功率 0.2 MW（≤ 0.5）+ 柴发后备就绪 → 通过
    assert offgrid_prepare_passed(True, 0.2, True) is True
    assert offgrid_prepare_passed(True, -0.5, True) is True


def test_offgrid_prepare_not_standby():
    # 储能未进入构网待命 → 不通过
    assert offgrid_prepare_passed(False, 0.0, True) is False


def test_offgrid_prepare_pcc_unbalanced():
    # 并网点交换功率 1.5 MW > 0.5 MW 容差 → 先做功率预平衡，不通过
    assert offgrid_prepare_passed(True, 1.5, True) is False


def test_offgrid_prepare_no_dg_backup():
    # 柴发后备未就绪 → 不通过
    assert offgrid_prepare_passed(True, 0.0, False) is False


def test_invalid_config():
    with pytest.raises(ValueError):
        SwitchConfig(du_max_kv=0.0)
    with pytest.raises(ValueError):
        SwitchConfig(k_shock_mw_per_deg=0.0)
    with pytest.raises(ValueError):
        SwitchConfig(pcc_tol_mw=-0.1)