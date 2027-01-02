# @AI_GENERATED
"""E1 主线端到端复算示例：所有关键数值来自 data/ 并逐项断言。"""
from __future__ import annotations

import csv
from pathlib import Path
import sys

LAB_ROOT = Path(__file__).resolve().parents[1]
ROOT = LAB_ROOT.parent
DATA = ROOT / "data"
if str(LAB_ROOT) not in sys.path:
    sys.path.insert(0, str(LAB_ROOT))

from ems_lab.vpp_core import (  # noqa: E402
    aggregate_capability,
    allocate_resources,
    baseline_average,
    bess_energy_capability,
    compensate_deficit,
    e1_proxy_economics,
    forecast_bias,
    forecast_metrics,
    load_e1_event,
    load_e1_forecast,
    ramp_limited_response,
    response_settlement,
)


def read_resources():
    with (DATA / "_resource_register.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    resources = []
    for row in rows:
        resources.append(
            {
                "id": row["resource_id"],
                "type": row["resource_type"],
                "capability_mw": float(row["raw_up_mw"]),
                "availability": float(row["availability"]),
                "confidence": float(row["confidence"]),
                "priority": int(row["priority"]),
                "room_up_mw": float(row["raw_up_mw"]),
                "baseline_net_mw": float(row["baseline_net_mw"]),
            }
        )
    return resources


resources = read_resources()
event = load_e1_event(DATA / "_event_e1.csv")
forecast_rows = load_e1_forecast(DATA / "_forecast_e1.csv")
predicted = [row["predicted_mw"] for row in forecast_rows]
measured = [row["measured_mw"] for row in forecast_rows]

baseline_net = sum(item["baseline_net_mw"] for item in resources)
assert baseline_net == 22.0

capability = aggregate_capability(resources)
assert abs(capability - 21.935) < 1e-9

forecast_mae, forecast_rmse = forecast_metrics(predicted, measured)
forecast_signed_bias = forecast_bias(predicted, measured)
assert abs(forecast_mae - 0.525) < 1e-9
assert abs(forecast_rmse - 0.614410) < 1e-5
assert abs(forecast_signed_bias - 0.025) < 1e-9

bess_energy = bess_energy_capability(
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
assert abs(bess_energy["headroom_mwh"] - 18.0) < 1e-9
assert abs(bess_energy["up_capability_from_current_mw"] - 12.0) < 1e-9

day_ahead_resources = [
    {"id": "HVAC-01", "priority": 1, "room_up_mw": 5.0},
    {"id": "BESS-01", "priority": 2, "room_up_mw": 12.0},
]
day_ahead_alloc, day_ahead_deficit = allocate_resources(10.0, day_ahead_resources)
assert day_ahead_alloc == {"HVAC-01": 5.0, "BESS-01": 5.0}
assert day_ahead_deficit == 0.0

ramp_to_seven = ramp_limited_response(5.0, 7.0, 2.0, 1.0)
assert ramp_to_seven == 7.0

actual_by_id = {"BESS-01": 6.7, "HVAC-01": 3.0}
dispatch_resources = [
    {"id": "HVAC-01", "priority": 1, "room_up_mw": 3.0},
    {"id": "BESS-01", "priority": 2, "room_up_mw": 12.0},
    {"id": "EV-01", "priority": 3, "room_up_mw": 2.1, "online": False},
]
recovery, recovery_remaining = compensate_deficit(10.0, dispatch_resources, actual_by_id)
assert abs(recovery["BESS-01"] - 0.3) < 1e-9
assert recovery_remaining == 0.0

settlement = response_settlement(
    baseline_mw=event["baseline_mean_mw"],
    measured_mw=event["measured_mean_mw"],
    target_mw=10.0,
    duration_h=0.5,
    price_per_mwh=800.0,
    performance_factor=0.96,
)
assert abs(settlement["response_mw"] - 9.7) < 1e-9
assert abs(settlement["response_rate"] - 0.97) < 1e-9
assert abs(settlement["response_mwh"] - 4.85) < 1e-9
assert abs(settlement["settlement_cny"] - 3724.8) < 1e-9

economics = e1_proxy_economics(
    response_mw=settlement["response_mw"],
    duration_h=0.5,
    response_price_per_mwh=800.0,
    performance_factor=0.96,
    degradation_cost_per_mwh=20.0,
)
assert abs(economics["gross_proxy_revenue_cny"] - 3880.0) < 1e-9
assert abs(economics["settlement_proxy_cny"] - 3724.8) < 1e-9
assert abs(economics["degradation_cost_cny"] - 97.0) < 1e-9
assert abs(economics["net_proxy_revenue_cny"] - 3627.8) < 1e-9

print("基线净注入 = {:.2f} MW".format(baseline_net))
print("同类型日基线示例 = {:.1f} MW".format(baseline_average([[22, 23, 21]] * 3, 0)))
print("折算能力 = {:.3f} MW".format(capability))
print("预测 MAE/RMSE/bias = {:.3f}/{:.3f}/{:+.3f} MW".format(forecast_mae, forecast_rmse, forecast_signed_bias))
print("储能能量上限 = {:.2f} MWh，当前可上调 = {:.2f} MW".format(bess_energy["headroom_mwh"], bess_energy["up_capability_from_current_mw"]))
print("日前分配 = {}，缺口 = {:.2f} MW".format(day_ahead_alloc, day_ahead_deficit))
print("BESS 1 min 爬坡 5->{:.1f} MW".format(ramp_to_seven))
print("实时缺口补差 = {}，剩余缺口 = {:.2f} MW".format(recovery, recovery_remaining))
print("结算代理值 = {}".format({k: round(v, 3) for k, v in settlement.items()}))
print("收益代理值 = {}".format({k: round(v, 2) for k, v in economics.items()}))
# @AI_GENERATED: end
