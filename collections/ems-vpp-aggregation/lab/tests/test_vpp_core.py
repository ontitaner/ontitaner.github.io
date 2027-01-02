# @AI_GENERATED
"""E1 主线一致性、边界条件与非法输入测试。"""
from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path

import pytest

from ems_lab.vpp_core import (
    CommandValidator,
    aggregate_capability,
    allocate_resources,
    baseline_average,
    bess_degradation_cost,
    bess_energy_capability,
    bess_reserve_energy,
    bess_soh_after,
    implied_cycle_life,
    compensate_deficit,
    e1_proxy_economics,
    forecast_bias,
    forecast_metrics,
    load_e1_event,
    load_e1_forecast,
    ramp_limited_response,
    response_settlement,
    rolling_reallocate,
    validate_command,
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def mainline_resources():
    return [
        {"capability_mw": 12, "availability": 1.0, "confidence": 1.0},
        {"capability_mw": 2, "availability": 0.9, "confidence": 0.9},
        {"capability_mw": 5, "availability": 0.95, "confidence": 0.9},
        {"capability_mw": 3, "availability": 0.8, "confidence": 0.85},
        {"capability_mw": 2, "availability": 1.0, "confidence": 1.0},
    ]


def test_mainline_capability():
    assert aggregate_capability(mainline_resources()) == pytest.approx(21.935, abs=1e-3)


def test_capability_invalid_inputs():
    with pytest.raises(ValueError):
        aggregate_capability([{"capability_mw": float("nan")}])
    with pytest.raises(ValueError):
        aggregate_capability([{"capability_mw": 1, "availability": 1.1}])
    with pytest.raises(ValueError):
        aggregate_capability([{"capability_mw": -1}])


def test_baseline_average():
    assert baseline_average([[22, 23, 21], [22, 23, 21], [22, 23, 21]], 0) == pytest.approx(22.0)
    with pytest.raises(ValueError):
        baseline_average([], 0)
    with pytest.raises(ValueError):
        baseline_average([[22]], 1)
    with pytest.raises(ValueError):
        baseline_average([[float("nan")]], 0)


def test_forecast_metrics_and_bias_from_csv():
    rows = load_e1_forecast(DATA / "_forecast_e1.csv")
    predicted = [row["predicted_mw"] for row in rows]
    measured = [row["measured_mw"] for row in rows]
    mae, rmse = forecast_metrics(predicted, measured)
    assert mae == pytest.approx(0.525)
    assert rmse == pytest.approx(math.sqrt(0.3775))
    assert forecast_bias(predicted, measured) == pytest.approx(0.025)
    assert predicted == [29.0, -6.5, -5.5, -2.9]
    assert measured == [28.0, -6.0, -5.0, -3.0]


def test_e1_event_closure_and_window():
    result = load_e1_event(DATA / "_event_e1.csv")
    assert len(result["rows"]) == 9
    assert len(result["event_rows"]) == 6
    assert result["baseline_mean_mw"] == pytest.approx(22.0)
    assert result["target_mean_mw"] == pytest.approx(32.0)
    assert result["measured_mean_mw"] == pytest.approx(31.7)
    assert result["response_mw"] == pytest.approx(9.7)
    means = result["resource_means_mw"]
    assert means["bess_actual_mw"] == pytest.approx(14.7)
    assert means["pv_actual_mw"] == pytest.approx(28.0)
    assert means["hvac_actual_mw"] == pytest.approx(-3.0)
    assert means["ev_actual_mw"] == pytest.approx(-5.0)
    assert means["ind_actual_mw"] == pytest.approx(-3.0)
    assert sum(means.values()) == pytest.approx(31.7)
    endpoint = result["rows"][-1]
    assert endpoint["_timestamp"] == datetime.fromisoformat("2027-01-01T14:30:00+08:00")
    assert endpoint["_in_event"] is False
    assert endpoint["target_mw"] == ""
    assert endpoint["measured_mw"] == pytest.approx(22.0)
    assert result["event_rows"][0]["_timestamp"] == datetime.fromisoformat(
        "2027-01-01T14:00:00+08:00"
    )
    assert result["event_rows"][-1]["_timestamp"] == datetime.fromisoformat(
        "2027-01-01T14:25:00+08:00"
    )


def test_settlement_mainline():
    event = load_e1_event(DATA / "_event_e1.csv")
    result = response_settlement(
        event["baseline_mean_mw"],
        event["measured_mean_mw"],
        10.0,
        0.5,
        800.0,
        0.96,
    )
    assert result["response_mw"] == pytest.approx(9.7)
    assert result["response_rate"] == pytest.approx(0.97)
    assert result["response_mwh"] == pytest.approx(4.85)
    assert result["settlement_cny"] == pytest.approx(3724.8)


def test_proxy_economics_mainline():
    result = e1_proxy_economics(
        response_mw=9.7,
        duration_h=0.5,
        response_price_per_mwh=800.0,
        performance_factor=0.96,
        degradation_cost_per_mwh=20.0,
    )
    assert result["gross_proxy_revenue_cny"] == pytest.approx(3880.0)
    assert result["settlement_proxy_cny"] == pytest.approx(3724.8)
    assert result["degradation_cost_cny"] == pytest.approx(97.0)
    assert result["net_proxy_revenue_cny"] == pytest.approx(3627.8)


def test_bess_energy_capability_e1():
    capability = bess_energy_capability(
        soc=0.55,
        energy_capacity_mwh=40.0,
        soc_min=0.10,
        soc_max=0.90,
        pcs_mw=20.0,
        duration_h=0.5,
        eta_dis=0.95,
        eta_chg=0.95,
        current_output_mw=8.0,
    )
    assert capability["headroom_mwh"] == pytest.approx(18.0)
    assert capability["room_mwh"] == pytest.approx(14.0)
    assert capability["discharge_capability_mw"] == pytest.approx(20.0)
    assert capability["up_capability_from_current_mw"] == pytest.approx(12.0)
    assert capability["charge_capability_mw"] == pytest.approx(20.0)
    energy_for_7_737_mwh = 14.7 * 0.5 / 0.95
    assert energy_for_7_737_mwh == pytest.approx(7.736842, abs=1e-4)
    assert energy_for_7_737_mwh < capability["headroom_mwh"]


def test_bess_energy_capability_energy_limited_and_invalid():
    limited = bess_energy_capability(0.20, 10.0, 0.10, 0.90, 20.0, 1.0, 0.95, 0.95, 0.0)
    assert limited["discharge_capability_mw"] == pytest.approx(0.95)
    with pytest.raises(ValueError):
        bess_energy_capability(1.2, 10.0, 0.1, 0.9, 5.0, 1.0)
    with pytest.raises(ValueError):
        bess_energy_capability(0.5, 10.0, 0.1, 0.9, 5.0, 0.0)
    with pytest.raises(ValueError):
        bess_energy_capability(0.5, 10.0, 0.1, 0.9, 5.0, 1.0, eta_dis=0.0)


def test_allocation_saturation_and_offline():
    resources = [
        {"id": "hvac", "priority": 1, "room_up_mw": 3.0},
        {"id": "bess", "priority": 2, "room_up_mw": 12.0},
        {"id": "ev", "priority": 3, "room_up_mw": 2.1, "online": False},
    ]
    allocations, deficit = allocate_resources(10.0, resources)
    assert allocations == {"hvac": 3.0, "bess": 7.0, "ev": 0.0}
    assert deficit == 0.0
    allocations, deficit = allocate_resources(10.0, [{"id": "bess", "priority": 1, "room_up_mw": 4}])
    assert allocations["bess"] == 4.0
    assert deficit == 6.0


def test_rolling_reallocation_before_and_after():
    before = [
        {"id": "hvac", "priority": 1, "room_up_mw": 3.0},
        {"id": "bess", "priority": 2, "room_up_mw": 5.0},
        {"id": "ev", "priority": 3, "room_up_mw": 2.1, "online": False},
    ]
    allocations, deficit = rolling_reallocate(10.0, before)
    assert allocations["hvac"] == 3.0
    assert allocations["bess"] == 5.0
    assert deficit == 2.0
    revised = [
        {"id": "hvac", "priority": 1, "room_up_mw": 3.0},
        {"id": "bess", "priority": 2, "room_up_mw": 12.0},
        {"id": "ev", "priority": 3, "room_up_mw": 2.1, "online": False},
    ]
    allocations, deficit = rolling_reallocate(10.0, revised)
    assert allocations == {"hvac": 3.0, "bess": 7.0, "ev": 0.0}
    assert deficit == 0.0


def test_compensate_deficit_e1():
    resources = [
        {"id": "hvac", "priority": 1, "room_up_mw": 3.0},
        {"id": "bess", "priority": 2, "room_up_mw": 12.0},
        {"id": "ev", "priority": 3, "room_up_mw": 2.1, "online": False},
    ]
    allocations, remaining = compensate_deficit(
        10.0, resources, {"hvac": 3.0, "bess": 6.7}
    )
    assert allocations["bess"] == pytest.approx(0.3)
    assert allocations["hvac"] == pytest.approx(0.0)
    assert allocations["ev"] == pytest.approx(0.0)
    assert remaining == pytest.approx(0.0)


def test_compensate_deficit_reports_shortfall():
    resources = [{"id": "bess", "priority": 1, "room_up_mw": 1.0}]
    allocations, remaining = compensate_deficit(10.0, resources, {"bess": 1.0})
    assert allocations["bess"] == pytest.approx(0.0)
    assert remaining == pytest.approx(9.0)


def test_ramp_limited_response():
    assert ramp_limited_response(5.0, 7.0, 2.0, 0.5) == pytest.approx(6.0)
    assert ramp_limited_response(5.0, 7.0, 2.0, 1.0) == pytest.approx(7.0)
    assert ramp_limited_response(7.0, 3.0, 2.0, 1.0) == pytest.approx(5.0)
    assert ramp_limited_response(5.0, 7.0, 2.0, 1.0, upper_mw=6.5) == pytest.approx(6.5)
    with pytest.raises(ValueError):
        ramp_limited_response(5.0, 7.0, -1.0, 1.0)
    with pytest.raises(ValueError):
        ramp_limited_response(5.0, 7.0, 1.0, 1.0, lower_mw=8.0, upper_mw=7.0)


def test_command_validator_replay_stale_and_expiry():
    validator = CommandValidator()
    bounds = (0, 20000)
    base = {
        "resource_id": "BESS-01",
        "command_id": "E1-001",
        "sequence": 42,
        "target_kw": 15000,
        "valid_from": "2027-01-01T13:59:00+08:00",
        "valid_to": "2027-01-01T14:01:00+08:00",
    }
    now = datetime.fromisoformat("2027-01-01T14:00:10+08:00")
    assert validator.validate(base, bounds, now) == (True, "ACCEPTED")
    assert validator.validate(base, bounds, now) == (False, "REJECT_DUPLICATE")
    stale = dict(base, command_id="E1-002", sequence=41)
    assert validator.validate(stale, bounds, now) == (False, "REJECT_STALE")
    equal_sequence = dict(base, command_id="E1-003", sequence=42)
    assert validator.validate(equal_sequence, bounds, now)[1] in {"REJECT_DUPLICATE", "REJECT_STALE"}
    expired = dict(
        base,
        command_id="E1-004",
        sequence=43,
        valid_to="2027-01-01T14:00:00+08:00",
    )
    assert validator.validate(expired, bounds, now) == (False, "EXPIRED")
    future = dict(
        base,
        command_id="E1-005",
        sequence=44,
        valid_from="2027-01-01T14:05:00+08:00",
    )
    assert validator.validate(future, bounds, now) == (False, "NOT_YET_VALID")
    out_of_range = dict(base, command_id="E1-006", sequence=45, target_kw=20001)
    assert validator.validate(out_of_range, bounds, now) == (False, "OUT_OF_RANGE")
    nan_value = dict(base, command_id="E1-007", sequence=46, target_kw=float("nan"))
    assert validator.validate(nan_value, bounds, now) == (False, "INVALID_COMMAND")


def test_legacy_validate_command_idempotency():
    seen = set()
    command = {"resource_id": "BESS-01", "command_id": "E1-001", "sequence": 42, "target_kw": 15000}
    bounds = (0, 20000)
    assert validate_command(command, seen, bounds)[1] == "ACCEPTED"
    assert validate_command(command, seen, bounds)[1] == "REJECT_DUPLICATE"
    out_of_range = dict(command, command_id="E1-002", sequence=43, target_kw=20001)
    assert validate_command(out_of_range, seen, bounds)[1] == "OUT_OF_RANGE"
    nan_command = dict(command, command_id="E1-003", sequence=44, target_kw=float("nan"))
    assert validate_command(nan_command, seen, bounds)[1] == "INVALID_COMMAND"
    assert validate_command(dict(command, command_id="E1-004", sequence=45.5), seen, bounds)[1] == "INVALID_COMMAND"


def test_invalid_inputs():
    with pytest.raises(ValueError):
        forecast_metrics([1], [])
    with pytest.raises(ValueError):
        forecast_metrics([1], [float("nan")])
    with pytest.raises(ValueError):
        allocate_resources(-1, [])
    with pytest.raises(ValueError):
        allocate_resources(1, [{"id": "bess", "room_up_mw": -1}])
    with pytest.raises(ValueError):
        response_settlement(22, 31, -1, 0.5, 800, 1)
    with pytest.raises(ValueError):
        response_settlement(22, 31.7, 10, 0.5, 800, 1.01)
    with pytest.raises(ValueError):
        response_settlement(22, 31.7, 10, 0.0, 800, 0.96)
    with pytest.raises(ValueError):
        e1_proxy_economics(9.7, 0.5, 800, 1.01, 20)
    with pytest.raises(ValueError):
        e1_proxy_economics(float("inf"), 0.5, 800, 0.96, 20)


def test_generated_chapter_json_mainline_values():
    def read(name):
        return json.loads((DATA / name).read_text(encoding="utf-8"))

    ch00 = read("ch00_vpp_loop.json")
    assert ch00["baseline_mw"] == pytest.approx(22.0)
    assert ch00["target_mw"] == pytest.approx(32.0)
    assert ch00["measured_mw"] == pytest.approx(31.7)
    assert ch00["response_mw"] == pytest.approx(9.7)
    assert ch00["duration_min"] == 30

    ch01 = read("ch01_resource_register.json")
    assert ch01["baseline_net_mw"] == [8.0, 28.0, -6.0, -5.0, -3.0]
    assert ch01["raw_up_mw"] == [12.0, 2.0, 5.0, 3.0, 2.0]

    ch02 = read("ch02_capability.json")
    assert sum(ch02["available_mw"]) == pytest.approx(21.935)
    assert ch02["total_available_mw"] == pytest.approx(21.935)

    ch05 = read("ch05_economics.json")
    assert ch05["inputs"]["performance_factor"] == pytest.approx(0.96)
    assert ch05["derived"]["performance_adjusted_revenue_cny"] == pytest.approx(3724.8)
    assert ch05["derived"]["net_profit_proxy_cny"] == pytest.approx(3627.8)

    ch07 = read("ch07_rolling.json")
    assert ch07["before_mw"] == [8, 8, 8, 8]
    assert ch07["revised_mw"] == [10, 10, 10, 10]

    ch08 = read("ch08_realtime.json")
    assert ch08["actual_bess_mw"][-1] == pytest.approx(6.7)
    assert ch08["actual_hvac_mw"][-1] == pytest.approx(3.0)
    assert ch08["actual_hvac_mw"] == pytest.approx([3.0] * len(ch08["actual_hvac_mw"]))
    assert ch08["actual_bess_mw"][0] == pytest.approx(0.0)
    assert ch08["actual_bess_mw"][-1] + ch08["actual_hvac_mw"][-1] == pytest.approx(9.7)

    ch11 = read("ch11_settlement.json")
    assert ch11["measured_mw"] == [31.7, 31.8, 31.6, 31.7, 31.7, 31.7, 22.0]
    assert ch11["settlement_proxy_cny"] == pytest.approx(3724.8)

    ch14 = read("ch14_acceptance.json")
    assert ch14["baseline_mw"] == pytest.approx(22.0)
    assert ch14["target_mw"] == pytest.approx(32.0)
    assert ch14["settlement_cny"] == pytest.approx(3724.8)

def test_bess_degradation_cost_and_implied_life():
    cost = bess_degradation_cost(capex_cny_per_kwh=600.0, cycle_life=6000.0)
    assert cost["c_deg_cny_per_mwh"] == pytest.approx(600000.0 / 5130.0, abs=1e-6)
    assert cost["c_deg_cny_per_mwh"] == pytest.approx(116.959, abs=1e-3)
    assert cost["a_per_cycle"] == pytest.approx(0.2 / 6000.0)
    assert implied_cycle_life(20.0, 600.0) == pytest.approx(600000.0 / 17.1, abs=1e-6)
    assert implied_cycle_life(cost["c_deg_cny_per_mwh"], 600.0) == pytest.approx(6000.0, abs=1e-6)
    # 0.5 元/Wh、8000 次 -> 73.1 元/MWh；0.8 元/Wh、6000 次 -> 155.9 元/MWh
    assert bess_degradation_cost(500.0, 8000.0)["c_deg_cny_per_mwh"] == pytest.approx(73.099, abs=1e-2)
    assert bess_degradation_cost(800.0, 6000.0)["c_deg_cny_per_mwh"] == pytest.approx(155.945, abs=1e-2)
    with pytest.raises(ValueError):
        bess_degradation_cost(0.0, 6000.0)
    with pytest.raises(ValueError):
        bess_degradation_cost(600.0, 0.0)
    with pytest.raises(ValueError):
        implied_cycle_life(0.0, 600.0)


def test_bess_soh_after_e1_event():
    result = bess_soh_after(1.0, 3.35, 40.0, 6000.0)
    assert result["equivalent_cycles_delta"] == pytest.approx(3.35 / 34.2, abs=1e-9)
    assert result["soh_after"] == pytest.approx(1.0 - (0.2 / 6000.0) * (3.35 / 34.2), abs=1e-12)
    assert result["soh_after"] == pytest.approx(0.99999673, abs=1e-8)
    assert result["below_eol"] is False
    e2 = bess_soh_after(1.0, 0.0, 40.0, 6000.0)
    assert e2["equivalent_cycles_delta"] == pytest.approx(0.0)
    with pytest.raises(ValueError):
        bess_soh_after(1.2, 1.0, 40.0, 6000.0)
    with pytest.raises(ValueError):
        bess_soh_after(1.0, -1.0, 40.0, 6000.0)


def test_bess_reserve_energy_and_soh():
    check = bess_reserve_energy(8.0, 2.0, 0.55, 40.0, 0.10)
    assert check["required_ac_mwh"] == pytest.approx(16.0)
    assert check["required_side_mwh"] == pytest.approx(16.0 / 0.95, abs=1e-9)
    assert check["available_ac_mwh"] == pytest.approx(17.1)
    assert check["min_soc_pct"] == pytest.approx(52.105263, abs=1e-4)
    assert check["max_reserve_mw"] == pytest.approx(8.55)
    assert check["feasible"] is True

    low = bess_reserve_energy(8.0, 2.0, 0.55, 40.0, 0.10, soh=0.92)
    assert low["energy_now_mwh"] == pytest.approx(36.8)
    assert low["min_soc_pct"] == pytest.approx(55.767, abs=1e-3)
    assert low["max_reserve_mw"] == pytest.approx(7.866, abs=1e-3)
    assert low["feasible"] is False

    too_big = bess_reserve_energy(9.0, 2.0, 0.55, 40.0, 0.10)
    assert too_big["feasible"] is False
    with pytest.raises(ValueError):
        bess_reserve_energy(-1.0, 2.0, 0.55, 40.0, 0.10)
    with pytest.raises(ValueError):
        bess_reserve_energy(8.0, 2.0, 0.55, 40.0, 0.10, soh=1.2)


def test_bess_energy_capability_scales_with_soh():
    base = bess_energy_capability(0.55, 40.0, 0.10, 0.90, 20.0, 0.5, 0.95, 0.95, 8.0, soh=1.0)
    aged = bess_energy_capability(0.55, 40.0, 0.10, 0.90, 20.0, 0.5, 0.95, 0.95, 8.0, soh=0.92)
    assert aged["soh"] == pytest.approx(0.92)
    assert aged["capacity_now_mwh"] == pytest.approx(36.8)
    assert aged["headroom_mwh"] == pytest.approx(16.56)
    assert aged["room_mwh"] == pytest.approx(12.88)
    assert aged["up_capability_from_current_mw"] == pytest.approx(12.0)  # 0.5 h 仍受 PCS 限制
    two_hours = bess_energy_capability(0.55, 40.0, 0.10, 0.90, 20.0, 2.0, 0.95, 0.95, 0.0, soh=0.92)
    assert two_hours["discharge_capability_mw"] == pytest.approx(16.56 * 0.95 / 2.0)
    assert base["headroom_mwh"] == pytest.approx(18.0)
    with pytest.raises(ValueError):
        bess_energy_capability(0.55, 40.0, 0.10, 0.90, 20.0, 0.5, soh=0.0)


def test_resource_register_storage_columns():
    import csv
    with (DATA / "_resource_register.csv").open(encoding="utf-8", newline="") as source:
        rows = {row["resource_id"]: row for row in csv.DictReader(source)}
    bess = rows["BESS-01"]
    assert float(bess["soh"]) == pytest.approx(1.00)
    assert float(bess["soc_init"]) == pytest.approx(0.55)
    assert float(bess["cycle_life"]) == pytest.approx(6000.0)
    assert float(bess["cycle_count"]) == pytest.approx(0.0)
    assert float(bess["dod_ref"]) == pytest.approx(0.90)
    assert float(bess["p_dis_max_mw"]) == pytest.approx(20.0)
    assert float(bess["p_chg_max_mw"]) == pytest.approx(20.0)
    assert rows["PV-01"]["soh"] == ""
# @AI_GENERATED: end
