"""第 07 章一致性测试：多源有功分配（净负荷、储能优先、柴发兜底、最小出力收口、供电缺口），锚定正文 07.3 / 07.4 / 07.5 手算。"""
from __future__ import annotations

import pytest

from ems_lab.alloc import (
    AllocConfig,
    allocate,
    dg_backup_raw,
    dg_min_power_clamp,
    net_load,
    pv_curtailment,
    supply_shortfall,
)
from ems_lab.soc import sop_discharge

P_NET = 7.0
P_DG_MIN = 0.6
P_DG_MAX = 4.0
SOP_50 = 12.0
SOP_30 = 4.0


def test_net_load():
    # P_net = 15 − 8 = 7 MW
    assert net_load(15.0, 8.0) == pytest.approx(7.0)


def test_pv_curtailment_none():
    # 光伏 8 < 负荷 15 → 不弃光
    assert pv_curtailment(8.0, 15.0) == pytest.approx(0.0)


def test_pv_curtailment_reverse():
    # 光伏 18 > 负荷 15 → 储能吸收前的盈余上界为 3 MW
    assert pv_curtailment(18.0, 15.0) == pytest.approx(3.0)


def test_sop_50():
    # SOC=50% → E_avail=12 MWh → SOP=min(20, 12)=12 MW
    assert sop_discharge(0.5, 0.2, 40.0, 20.0, 1.0) == pytest.approx(12.0)


def test_sop_30():
    # SOC=30% → E_avail=4 MWh → SOP=min(20, 4)=4 MW
    assert sop_discharge(0.3, 0.2, 40.0, 20.0, 1.0) == pytest.approx(4.0)


def test_allocate_ess_priority():
    # P_net=7 ≤ SOP=12 → 储能 7、柴发 0
    assert allocate(P_NET, SOP_50, P_DG_MIN, P_DG_MAX) == pytest.approx((7.0, 0.0))


def test_allocate_boundary():
    # P_net=12 = SOP → 储能 12、柴发 0（≤ 算储能能接）
    assert allocate(12.0, SOP_50, P_DG_MIN, P_DG_MAX) == pytest.approx((12.0, 0.0))


def test_allocate_dg_backup():
    # P_net=7 > SOP=4 → 储能 4、柴发 3
    assert allocate(P_NET, SOP_30, P_DG_MIN, P_DG_MAX) == pytest.approx((4.0, 3.0))


def test_allocate_min_power_clamp():
    # 兜底 0.4 < 0.6 → 抬到 0.6、储能 3.8
    assert allocate(4.4, SOP_30, P_DG_MIN, P_DG_MAX) == pytest.approx((3.8, 0.6))


def test_dg_backup_raw():
    # 兜底原始量 = 7 − 4 = 3 MW
    assert dg_backup_raw(7.0, 4.0) == pytest.approx(3.0)


def test_dg_backup_raw_clamp():
    # 储能未顶满 → 兜底 0
    assert dg_backup_raw(3.0, 4.0) == pytest.approx(0.0)


def test_dg_min_power_clamp_forbidden():
    # 0.273 落禁区 → 抬到 0.6
    assert dg_min_power_clamp(0.273, P_DG_MIN) == pytest.approx(0.6)


def test_dg_min_power_clamp_zero():
    # 0 保持停机
    assert dg_min_power_clamp(0.0, P_DG_MIN) == pytest.approx(0.0)


def test_dg_min_power_clamp_legal():
    # 3 ≥ 0.6 → 保持 3
    assert dg_min_power_clamp(3.0, P_DG_MIN) == pytest.approx(3.0)


def test_allocate_dg_max_cap_and_ess_limit():
    # P_net=26 > SOP=20 + DG_max=4（合计 24）→ 储能 20、柴发 4，缺口 2 MW 由 supply_shortfall 给出
    ess, dg = allocate(26.0, 20.0, P_DG_MIN, P_DG_MAX)
    assert ess == pytest.approx(20.0)
    assert dg == pytest.approx(4.0)
    assert supply_shortfall(26.0, 20.0, P_DG_MAX) == pytest.approx(2.0)


def test_allocate_shortfall_case():
    # 正文 07.6 算例：P_net=10、SOP=4、DG_max=4 → 储能 4、柴发 4、缺口 2 MW
    assert allocate(10.0, SOP_30, P_DG_MIN, P_DG_MAX) == pytest.approx((4.0, 4.0))
    assert supply_shortfall(10.0, SOP_30, P_DG_MAX) == pytest.approx(2.0)


def test_supply_shortfall_none():
    # 储能 + 柴发能力足够 → 缺口 0
    assert supply_shortfall(7.0, SOP_30, P_DG_MAX) == pytest.approx(0.0)
    assert supply_shortfall(8.0, SOP_30, P_DG_MAX) == pytest.approx(0.0)


def test_allocate_net_negative():
    # 光伏过剩（P_net<0）→ 储能吸收盈余（负值=充电）、柴发 0
    ess, dg = allocate(-2.0, SOP_50, P_DG_MIN, P_DG_MAX)
    assert ess == pytest.approx(-2.0)
    assert dg == pytest.approx(0.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        AllocConfig(p_load_mw=-1.0)
    with pytest.raises(ValueError):
        AllocConfig(p_pv_mw=-1.0)
    with pytest.raises(ValueError):
        AllocConfig(p_ess_max_mw=0.0)
    with pytest.raises(ValueError):
        AllocConfig(p_dg_min_mw=-0.1)
    with pytest.raises(ValueError):
        AllocConfig(p_dg_max_mw=0.5)


def test_allocate_invalid_ess_max():
    with pytest.raises(ValueError):
        allocate(P_NET, 0.0, P_DG_MIN, P_DG_MAX)