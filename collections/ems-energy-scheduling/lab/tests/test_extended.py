# @AI_GENERATED
"""扩展一致性测试：退化成本、预测指标、滚动仿真、桥式归因、P-Q 能力圆。"""
import pytest

from lab.ems_lab.schedule import (
    degradation_cost, degradation_per_mwh, one_cycle, optimize_dispatch, two_cycle,
)
from lab.ems_lab.rolling import mae, rmse, mape, rolling_simulate
from lab.ems_lab.backtest import bridge_attribution
from lab.ems_lab.economics import (
    break_even_peak_price, lcos, lcos_components, payback_period,
)
from lab.ems_lab.stack import (
    arbitrage_active_limit, pfr_energy_margin, pmax_for_q,
)
from lab.ems_lab.spot import discharge_cost
from lab.ems_lab.tariff import PRICES


def _prices_24h():
    return ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
            + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def test_degradation_cost_cycle():
    assert degradation_cost(1.0) == 5000.0
    assert degradation_cost(2.0) == 10000.0
    assert degradation_cost(0.5) == 2500.0
    assert degradation_per_mwh() == pytest.approx(5000.0 / 76.0)
    with pytest.raises(ValueError):
        degradation_cost(-1.0)
    with pytest.raises(ValueError):
        degradation_per_mwh(e_out_per_cycle=0.0)


def test_one_and_two_cycle_net_profit():
    one = one_cycle(80.0)
    assert one["degradation"] == 5000.0
    assert one["net_profit"] == pytest.approx(61726.315789 - 5000.0)
    two = two_cycle(80.0)
    assert two["degradation"] == 10000.0
    assert two["profit"] == pytest.approx(93978.947368)
    assert two["net_profit"] == pytest.approx(83978.947368)


def test_optimize_dispatch_with_degradation():
    prices = _prices_24h()
    gross = optimize_dispatch(prices, 0.10, terminal_soc=0.10)
    net = optimize_dispatch(prices, 0.10, terminal_soc=0.10,
                            degradation_per_mwh=degradation_per_mwh())
    assert gross["profit"] == pytest.approx(93978.947368)
    assert net["profit"] == pytest.approx(93978.947368 - 10000.0)
    with pytest.raises(ValueError):
        optimize_dispatch(prices, 0.10, degradation_per_mwh=-1.0)


def test_mae_rmse():
    forecast = [100.0, 200.0]
    actual = [110.0, 180.0]
    assert mae(forecast, actual) == pytest.approx(15.0)
    assert rmse(forecast, actual) == pytest.approx((250.0) ** 0.5)
    with pytest.raises(ValueError):
        mae([1.0], [])
    with pytest.raises(ValueError):
        rmse([], [])


def test_rolling_simulate_peak_drop():
    forecast = _prices_24h()
    actual = [600.0 if p == 1200.0 else p for p in forecast]
    r = rolling_simulate(forecast, actual, initial_soc=0.10, terminal_soc=0.10)
    assert r["fixed_profit"] == pytest.approx(2778.947368)
    assert r["rolling_profit"] == pytest.approx(23726.315789)
    assert r["ideal_profit"] == pytest.approx(29073.684211)
    assert r["improvement"] == pytest.approx(20947.368421)
    assert r["regret"] == pytest.approx(5347.368421)
    assert len(r["rolling_p_mw"]) == 24
    assert len(r["rolling_soc"]) == 25


def test_bridge_attribution_consistent():
    plan = {"e_dis_mwh": 76.0, "price_dis": 1200.0,
            "e_chg_mwh": 80.0 / 0.95, "price_chg": 350.0,
            "degradation": 5000.0, "other": 0.0}
    actual = {"e_dis_mwh": 70.0, "price_dis": 1100.0,
              "e_chg_mwh": 78.0, "price_chg": 360.0,
              "degradation": 5000.0, "other": 1200.0}
    r = bridge_attribution(plan, actual)
    assert r["plan_net"] == pytest.approx(56726.315789)
    assert r["actual_net"] == pytest.approx(42720.0)
    assert r["price_effect"] == pytest.approx(-8442.105263)
    assert r["energy_effect"] == pytest.approx(-5026.315789)
    assert r["cross_effect"] == pytest.approx(662.105263)
    assert r["degradation_effect"] == pytest.approx(0.0)
    assert r["other_effect"] == pytest.approx(-1200.0)
    assert r["residual"] == pytest.approx(0.0, abs=1e-6)
    assert r["check"] is True


def test_bridge_attribution_nonzero_residual():
    plan = {"e_dis_mwh": 76.0, "price_dis": 1200.0,
            "e_chg_mwh": 80.0 / 0.95, "price_chg": 350.0,
            "degradation": 5000.0}
    actual = {"e_dis_mwh": 70.0, "price_dis": 1100.0,
              "e_chg_mwh": 78.0, "price_chg": 360.0,
              "degradation": 5000.0, "other": 1200.0}
    r = bridge_attribution(plan, actual, actual_profit=42420.0)
    assert r["gap"] == pytest.approx(-14306.315789)
    assert r["residual"] == pytest.approx(-300.0)
    assert r["check"] is False


def test_bridge_missing_field():
    with pytest.raises(ValueError):
        bridge_attribution({}, {})


def test_pmax_for_q():
    assert pmax_for_q(50.0, 0.0) == pytest.approx(50.0)
    assert pmax_for_q(50.0, 5.0) == pytest.approx((50.0 ** 2 - 5.0 ** 2) ** 0.5)
    assert pmax_for_q(50.0, 5.0) == pytest.approx(49.749371855)
    with pytest.raises(ValueError):
        pmax_for_q(50.0, 51.0)
    with pytest.raises(ValueError):
        pmax_for_q(0.0, 0.0)


def test_arbitrage_active_limit():
    assert arbitrage_active_limit(50.0, 5.0, 10.0) == pytest.approx(39.749371855)
    assert arbitrage_active_limit(50.0, 0.0, 10.0) == pytest.approx(40.0)
    assert arbitrage_active_limit(50.0, 5.0, 60.0) == 0.0
    with pytest.raises(ValueError):
        arbitrage_active_limit(50.0, 5.0, -1.0)


def test_pfr_energy_margin():
    m = pfr_energy_margin(10.0, 0.25)
    assert m["up_mwh_battery"] == pytest.approx(10.0 * 0.25 / 0.95)
    assert m["down_mwh_battery"] == pytest.approx(10.0 * 0.25 * 0.95)
    assert pfr_energy_margin(0.0)["up_mwh_battery"] == 0.0
    with pytest.raises(ValueError):
        pfr_energy_margin(10.0, 0.0)


def test_discharge_cost():
    assert discharge_cost(350.0) == pytest.approx(450.0, abs=0.01)
    assert discharge_cost(350.0) == pytest.approx(350.0 / 0.95 + 5000.0 / 76.0 + 15.79)
    with pytest.raises(ValueError):
        discharge_cost(350.0, eta_chg=0.0)
    with pytest.raises(ValueError):
        discharge_cost(-1.0)
    assert len(PRICES) == 24


def test_rolling_metrics_24h():
    forecast = _prices_24h()
    actual = [600.0 if p == 1200.0 else p for p in forecast]
    assert mape(forecast, actual) == pytest.approx(25.0)
    assert mae(forecast, actual) == pytest.approx(150.0)
    assert rmse(forecast, actual) == pytest.approx(300.0)


def test_lcos_components():
    assert lcos(1000.0, 100.0) == 10.0
    with pytest.raises(ValueError):
        lcos(1000.0, 0.0)
    c = lcos_components()
    assert c["annual_discharge_mwh"] == pytest.approx(25080.0)
    assert c["lifetime_discharge_mwh"] == pytest.approx(376200.0)
    assert c["capex"] == pytest.approx(239.23445, rel=1e-4)
    assert c["om"] == pytest.approx(89.71292, rel=1e-4)
    assert c["degradation"] == pytest.approx(65.78947, rel=1e-4)
    assert c["charging"] == pytest.approx(387.81163, rel=1e-4)
    assert c["total"] == pytest.approx(782.55, abs=0.05)
    c0 = lcos_components(charge_price=None)
    assert c0["charging"] == 0.0
    assert c0["total"] == pytest.approx(394.74, abs=0.05)


def test_payback_and_break_even():
    annual = 56726.315789 * 330.0 - 2_250_000.0
    assert payback_period(90_000_000.0, annual) == pytest.approx(5.4646, abs=1e-3)
    with pytest.raises(ValueError):
        payback_period(0.0, annual)
    with pytest.raises(ValueError):
        payback_period(90_000_000.0, -1.0)
    assert break_even_peak_price(350.0) == pytest.approx(387.8116, abs=0.01)
    assert break_even_peak_price(350.0, degradation_per_mwh=5000.0 / 76.0) == pytest.approx(
        453.6011, abs=0.01)
    with pytest.raises(ValueError):
        break_even_peak_price(350.0, eta_chg=0.0)
# @AI_GENERATED: end
