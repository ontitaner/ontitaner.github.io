"""第 09 章一致性测试：微网日前经济调度（边际成本、储能优先排程、节省），锚定正文 09.2 / 09.3 / 09.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.dispatch import (
    DispatchConfig,
    dg_fuel_cost_per_mwh,
    dispatch_cost,
    dispatch_energy,
    ess_cycle_cost_per_mwh,
    save_vs_all_dg,
)

COST_ESS = 500.0
COST_DG = 2100.0


def test_dg_fuel_cost():
    # 0.3 L/kWh × 7 元/L × 1000 = 2100 元/MWh
    assert dg_fuel_cost_per_mwh(0.3, 7.0) == pytest.approx(2100.0)


def test_ess_cycle_cost():
    # 900 / (2500 × 0.8 × 0.9) × 1000 = 500 元/MWh
    assert ess_cycle_cost_per_mwh(900.0, 2500.0, 0.8, 0.9) == pytest.approx(500.0)


def test_dispatch_energy_ess_only():
    # 7 MWh ≤ E_avail 12 → 储能 7、柴发 0
    assert dispatch_energy(7.0, 12.0) == pytest.approx((7.0, 0.0))


def test_dispatch_energy_dg_backup():
    # 7 MWh > E_avail 4 → 储能 4、柴发 3
    assert dispatch_energy(7.0, 4.0) == pytest.approx((4.0, 3.0))


def test_dispatch_energy_zero_avail():
    # E_avail=0 → 全柴发
    assert dispatch_energy(7.0, 0.0) == pytest.approx((0.0, 7.0))


def test_dispatch_cost_ess_only():
    # 7 × 500 = 3500 元
    assert dispatch_cost(7.0, 12.0, COST_ESS, COST_DG) == pytest.approx(3500.0)


def test_dispatch_cost_mixed():
    # 4 × 500 + 3 × 2100 = 8300 元
    assert dispatch_cost(7.0, 4.0, COST_ESS, COST_DG) == pytest.approx(8300.0)


def test_save_vs_all_dg_ess_only():
    # 7 × 2100 − 3500 = 11200 元
    assert save_vs_all_dg(7.0, 12.0, COST_ESS, COST_DG) == pytest.approx(11200.0)


def test_save_vs_all_dg_mixed():
    # 14700 − 8300 = 6400 元
    assert save_vs_all_dg(7.0, 4.0, COST_ESS, COST_DG) == pytest.approx(6400.0)


def test_save_vs_all_dg_zero():
    # E_avail=0 → 无节省
    assert save_vs_all_dg(7.0, 0.0, COST_ESS, COST_DG) == pytest.approx(0.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        DispatchConfig(fuel_rate_l_per_kwh=0.0)
    with pytest.raises(ValueError):
        DispatchConfig(ess_dod=0.0)
    with pytest.raises(ValueError):
        DispatchConfig(ess_efficiency=0.0)


def test_invalid_energy():
    with pytest.raises(ValueError):
        dispatch_energy(-1.0, 4.0)
    with pytest.raises(ValueError):
        ess_cycle_cost_per_mwh(900.0, 0.0, 0.8, 0.9)
