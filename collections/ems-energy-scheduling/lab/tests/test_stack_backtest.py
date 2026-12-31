# @AI_GENERATED
"""一致性测试：辅助服务叠加 + 收益复盘 — 正文 08/09 章手算验证"""
import pytest

from lab.ems_lab.stack import (apparent_power, capacity_split,
                               mvar_to_mw_equivalent, pq_within_rating)
from lab.ems_lab.backtest import net_profit, attribution


def test_capacity_split():
    assert capacity_split(50.0, 10.0, 0.0) == {
        "pfr": 10.0, "volt": 0.0, "arbitrage": 40.0, "total": 50.0,
        "pfr_shortfall": 0.0, "volt_shortfall": 0.0}
    assert mvar_to_mw_equivalent(-5.0) == 5.0
    assert apparent_power(30.0, 40.0) == 50.0
    assert pq_within_rating(30.0, 40.0, 50.0)
    assert not pq_within_rating(40.0, 40.0, 50.0)


def test_capacity_split_with_volt():
    r = capacity_split(50.0, 10.0, 5.0)
    assert r == {"pfr": 10.0, "volt": 5.0, "arbitrage": 35.0, "total": 50.0,
                 "pfr_shortfall": 0.0, "volt_shortfall": 0.0}
    over = capacity_split(50.0, 60.0, 5.0)
    assert over["pfr"] == 50.0
    assert over["volt"] == over["arbitrage"] == 0.0
    assert over["pfr_shortfall"] == 10.0
    for args in ((0.0, 1.0, 0.0), (50.0, -1.0, 0.0), (50.0, 1.0, -1.0)):
        with pytest.raises(ValueError):
            capacity_split(*args)
    with pytest.raises(ValueError):
        pq_within_rating(1.0, 1.0, 0.0)


def test_net_profit():
    assert net_profit(91200.0, 29474.0, 5000.0) == 56726.0


def test_attribution():
    r = attribution(61726.0, 46526.0, {"price": -11800.0, "energy": -3400.0})
    assert r["gap"] == -15200.0
    assert r["explained"] == -15200.0
    assert r["residual"] == 0.0
    assert r["check"] is True
# @AI_GENERATED: end