# @AI_GENERATED
"""第 10/11 章一致性测试：参数一致性校验对象切换 + 四状态并离网状态机。

锚定正文 10.x/11.x 手算：
  参数校验（构网三参数 J/D/V_ref）：J>0、D>0 且 δ%=100/D ∈ [1,10]、V_ref ∈ [0.9,1.1]
    J=4.0/D=20/V_ref=1.0 合法；J=0、D=0、D=200(δ=0.5%)、V_ref=1.2 非法
  状态机（四状态：STANDBY/ON_GRID/ISLAND/BLACK_START）：
    待机+并网连接→并网；并网+转入离网→离网（计划解列）；
    并网+电网失电→离网（非计划孤岛）；离网+再并网→并网；
    待机+电网全黑→黑启动；黑启动+带载完成→离网；离网+停机→待机；
    非法迁移（如并网状态下带载完成/电网全黑、离网状态下电网全黑）抛 ValueError
  时序：解列 0.4+0.1=0.5 s；再并网 0.318+0.2+0.4≈0.92 s
"""
from __future__ import annotations

import pytest

from ems_lab.ems_control import (
    EV_BLACKOUT,
    EV_CONNECT,
    EV_GRID_LOSS,
    EV_LOADED,
    EV_RESYNC,
    EV_SHUTDOWN,
    EV_UNLOAD,
    GridMode,
    resync_duration_s,
    transition,
    unload_duration_s,
    validate_vsg_params,
)
from ems_lab.inertia import D_to_droop_pct


# ---------- 10.3 参数一致性校验 ----------

def test_validate_vsg_params_valid():
    # J=4.0、D=20、V_ref=1.0（03 章早期教学值）→ 合法，错误列表为空
    assert validate_vsg_params(4.0, 20.0, 1.0) == []


def test_validate_vsg_params_mainline():
    # 主线参数 J_vsg=13.333、D=33.333（δ=3%）、V_ref=1.0 → 合法
    assert validate_vsg_params(13.333, 33.333, 1.0) == []


def test_validate_vsg_params_j_zero():
    # J=0 → 退回无惯量电流源，非法
    errors = validate_vsg_params(0.0, 20.0, 1.0)
    assert errors and "J" in errors[0]


def test_validate_vsg_params_d_zero():
    # D=0 → 无阻尼会振荡，非法
    errors = validate_vsg_params(4.0, 0.0, 1.0)
    assert errors and "D" in errors[0]


def test_validate_vsg_params_droop_high():
    # D=200 → δ=0.5% < 1%，非法（D 过大 → 调差率过小、响应过陡）
    errors = validate_vsg_params(4.0, 200.0, 1.0)
    assert errors and "调差率" in errors[0]


def test_validate_vsg_params_droop_low():
    # D=5 → δ=20% > 10%，非法（D 过小 → 调差率过大、响应过弱）
    errors = validate_vsg_params(4.0, 5.0, 1.0)
    assert errors and "调差率" in errors[0]


def test_validate_vsg_params_droop_boundary():
    # δ% 边界语义：D=10→10%（含上限）、D=100→1%（含下限）均合法
    assert validate_vsg_params(4.0, 10.0, 1.0) == []
    assert validate_vsg_params(4.0, 100.0, 1.0) == []


def test_validate_vsg_params_vref_high():
    # V_ref=1.2 > 1.1，非法
    errors = validate_vsg_params(4.0, 20.0, 1.2)
    assert errors and "V_ref" in errors[0]


def test_validate_vsg_params_vref_boundary():
    # V_ref 边界语义：0.9 / 1.1（含端点）均合法
    assert validate_vsg_params(4.0, 20.0, 0.9) == []
    assert validate_vsg_params(4.0, 20.0, 1.1) == []


def test_droop_pct_from_D():
    # D=20 → δ=5%（复用 04/05 章倒数关系）
    assert D_to_droop_pct(20.0) == pytest.approx(5.0)


# ---------- 11.1 并离网状态机 ----------

def test_transition_connect():
    # 待机 + 并网连接 → 并网
    assert transition(GridMode.STANDBY, EV_CONNECT) is GridMode.ON_GRID


def test_transition_unload():
    # 并网 + 转入离网 → 离网（计划解列）
    assert transition(GridMode.ON_GRID, EV_UNLOAD) is GridMode.ISLAND


def test_transition_grid_loss():
    # 并网 + 电网失电 → 离网（非计划孤岛）
    assert transition(GridMode.ON_GRID, EV_GRID_LOSS) is GridMode.ISLAND


def test_transition_resync():
    # 离网 + 再并网 → 并网
    assert transition(GridMode.ISLAND, EV_RESYNC) is GridMode.ON_GRID


def test_transition_blackout_from_standby():
    # 待机（已确认失电/停机）+ 电网全黑 → 黑启动
    assert transition(GridMode.STANDBY, EV_BLACKOUT) is GridMode.BLACK_START


def test_transition_loaded():
    # 黑启动 + 带载完成 → 离网
    assert transition(GridMode.BLACK_START, EV_LOADED) is GridMode.ISLAND


def test_transition_shutdown():
    # 离网 + 停机 → 待机
    assert transition(GridMode.ISLAND, EV_SHUTDOWN) is GridMode.STANDBY


def test_transition_invalid_loaded_on_grid():
    # 非法迁移：并网状态下不允许「带载完成」
    with pytest.raises(ValueError):
        transition(GridMode.ON_GRID, EV_LOADED)


def test_transition_invalid_blackout_on_grid():
    # 非法迁移：并网状态下不直接进入黑启动（必须先解列/确认失电并停机）
    with pytest.raises(ValueError):
        transition(GridMode.ON_GRID, EV_BLACKOUT)


def test_transition_invalid_blackout_on_island():
    # 非法迁移：离网状态下不直接进入黑启动（必须先停机到 STANDBY）
    with pytest.raises(ValueError):
        transition(GridMode.ISLAND, EV_BLACKOUT)


def test_transition_invalid_unload_standby():
    # 非法迁移：待机状态下没有可解列的并网功率
    with pytest.raises(ValueError):
        transition(GridMode.STANDBY, EV_UNLOAD)


# ---------- 11.2 状态机时序（复用 07/09 章时序门） ----------

def test_unload_duration():
    # 解列：回零 0.4 s + 延时 0.1 s = 0.5 s
    assert unload_duration_s() == pytest.approx(0.5)


def test_resync_duration():
    # 再并网：预同步 0.318 s + 窗口 0.2 s + 功率转移 0.4 s ≈ 0.92 s
    assert resync_duration_s() == pytest.approx(0.9183, abs=1e-3)


def test_invalid_inputs():
    # D 必须为正
    with pytest.raises(ValueError):
        D_to_droop_pct(0.0)
# @AI_GENERATED: end
