"""第 08 章一致性测试：光伏出力波动与净负荷特性（净负荷、爬坡率、储能补差、滚动统计），锚定正文 08.3 / 08.4 / 08.5 手算。"""
from __future__ import annotations

import pytest

from ems_lab.netload import (
    NetLoadConfig,
    dg_ramp_capacity,
    max_abs_ramp,
    net_load,
    net_load_ramp_rate,
    pv_ramp_rate,
    ramp_gap_mw_per_min,
    series_mean,
    series_std,
)

P_LOAD = 15.0
P_PV_CLEAR = 8.0
P_PV_CLOUD = 3.2
DT = 5.0


def test_net_load():
    # P_net = 15 − 8 = 7 MW
    assert net_load(15.0, 8.0) == pytest.approx(7.0)


def test_net_load_cloud():
    # 云遮后 P_net = 15 − 3.2 = 11.8 MW
    assert net_load(P_LOAD, P_PV_CLOUD) == pytest.approx(11.8)


def test_pv_ramp_rate():
    # R_pv = (3.2 − 8)/5 = −0.96 MW/min
    assert pv_ramp_rate(P_PV_CLEAR, P_PV_CLOUD, DT) == pytest.approx(-0.96)


def test_net_load_ramp_rate():
    # 负荷不变，R_net = (11.8 − 7)/5 = +0.96 MW/min
    assert net_load_ramp_rate(P_LOAD, P_LOAD, P_PV_CLEAR, P_PV_CLOUD, DT) == pytest.approx(0.96)


def test_dg_ramp_capacity():
    # 2 台 × 0.4 MW/min = 0.8 MW/min
    assert dg_ramp_capacity(0.4, 2) == pytest.approx(0.8)


def test_ramp_gap():
    # |0.96| − 0.8 = 0.16 MW/min，储能补差
    assert ramp_gap_mw_per_min(0.96, 0.8) == pytest.approx(0.16)


def test_ramp_gap_zero():
    # 柴发爬坡够 → 储能无需补
    assert ramp_gap_mw_per_min(0.5, 0.8) == pytest.approx(0.0)


def test_max_abs_ramp():
    # 净负荷序列 [7,7,11.8,7,7,7]，最大差 4.8 MW / 5 min = 0.96 MW/min
    net_series = [7.0, 7.0, 11.8, 7.0, 7.0, 7.0]
    assert max_abs_ramp(net_series, DT) == pytest.approx(0.96)


def test_max_abs_ramp_single():
    # 单点序列无相邻差 → 0
    assert max_abs_ramp([7.0], DT) == pytest.approx(0.0)


def test_series_mean():
    assert series_mean([7.0, 7.0, 11.8, 7.0, 7.0, 7.0]) == pytest.approx(7.8)


def test_series_std():
    # 总体标准差 = sqrt(19.2/6) ≈ 1.78885
    assert series_std([7.0, 7.0, 11.8, 7.0, 7.0, 7.0]) == pytest.approx(1.7888543819998317)


def test_series_std_constant():
    # 全相等 → 标准差 0
    assert series_std([5.0, 5.0, 5.0]) == pytest.approx(0.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        NetLoadConfig(p_load_mw=-1.0)
    with pytest.raises(ValueError):
        NetLoadConfig(cloud_drop_ratio=1.5)
    with pytest.raises(ValueError):
        NetLoadConfig(cloud_dt_min=0.0)
    with pytest.raises(ValueError):
        NetLoadConfig(dg_units=0)


def test_invalid_dt():
    with pytest.raises(ValueError):
        pv_ramp_rate(8.0, 3.2, 0.0)
    with pytest.raises(ValueError):
        max_abs_ramp([7.0, 7.0], 0.0)
