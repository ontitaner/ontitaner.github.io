# @AI_GENERATED
"""现货市场报价决策

对应章节：10 电力现货市场

教学示例（对齐 10.3）：
  放电边际成本拆解：谷段充电 350/0.95 = 368.42 + 退化 65.79 + 运维 15.79
  ≈ 450 元/MWh；预测 LMP = 600 元/MWh。价格接受者报价贴近边际成本/机会成本，
  margin 只作为预测误差缓冲与风险溢价，不是"利润加成"。
"""
from __future__ import annotations

import math


def should_discharge(forecast_lmp: float, cost_per_mwh: float) -> bool:
    """预测价高于放电边际成本才放电。"""
    return forecast_lmp > cost_per_mwh


def bid_price(cost_per_mwh: float, forecast_lmp: float, margin: float = 0.1) -> float:
    """报价（元/MWh）= max(成本, 预测价 × (1 + margin))。"""
    if not all(math.isfinite(v) for v in (cost_per_mwh, forecast_lmp, margin)):
        raise ValueError("cost, forecast and margin must be finite")
    if margin < 0.0:
        raise ValueError("margin must be non-negative")
    return max(cost_per_mwh, forecast_lmp * (1.0 + margin))


def discharge_cost(charge_price: float, eta_chg: float = 0.95,
                   degradation_per_mwh: float = 5000.0 / 76.0,
                   om_per_mwh: float = 15.79) -> float:
    """放电边际成本（元/MWh）= 充电成本/η_chg + 度电退化 + 运维。

    默认参数下 350/0.95 + 65.79 + 15.79 ≈ 450 元/MWh（教学取整）。
    """
    if not math.isfinite(charge_price) or charge_price < 0.0:
        raise ValueError("charge_price must be finite and non-negative")
    if not math.isfinite(eta_chg) or not 0.0 < eta_chg <= 1.0:
        raise ValueError("eta_chg must be in (0, 1]")
    if (not math.isfinite(degradation_per_mwh) or degradation_per_mwh < 0.0
            or not math.isfinite(om_per_mwh) or om_per_mwh < 0.0):
        raise ValueError("degradation and O&M costs must be non-negative")
    return charge_price / eta_chg + degradation_per_mwh + om_per_mwh
# @AI_GENERATED: end