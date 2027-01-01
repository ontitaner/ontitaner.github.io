# @AI_GENERATED
"""储能经济性：LCOS 构成、盈亏平衡峰价与静态回收期

对应章节：12 经济性评价（LCOS、退化成本与投资回收）

教学示例（默认参数，非项目可研值）：
  - 电站 50 MW / 100 MWh，初始投资 9,000 万元，寿命 15 年
  - 年运维 225 万元，每年 330 天、每天 1 个完整等效循环
  - 每循环并网放电 76 MWh，退化成本 5,000 元/循环
  - 谷段充电价 350 元/MWh，往返效率 0.9025
"""
from __future__ import annotations

import math


def lcos(total_cost: float, total_discharge_mwh: float) -> float:
    """平准化储能成本 LCOS（元/MWh）= 全寿命总成本 / 全寿命并网放电量。"""
    if not math.isfinite(total_cost) or total_cost < 0.0:
        raise ValueError("total_cost must be finite and non-negative")
    if not math.isfinite(total_discharge_mwh) or total_discharge_mwh <= 0.0:
        raise ValueError("total_discharge_mwh must be finite and positive")
    return total_cost / total_discharge_mwh


def lcos_components(capex: float = 90_000_000.0, lifetime_years: int = 15,
                    annual_om: float = 2_250_000.0, days_per_year: int = 330,
                    cycles_per_day: float = 1.0,
                    cost_per_cycle: float = 5000.0,
                    e_out_per_cycle: float = 76.0,
                    charge_price: float | None = 350.0,
                    eta_rt: float = 0.9025) -> dict:
    """全口径 LCOS 分解（元/MWh 并网放电量）。

    分项：capex（初投资摊销）、om（固定运维）、degradation（循环退化）、
    charging（充电电费，= charge_price / η_rt；charge_price=None 时该项为 0）。
    """
    if capex < 0.0 or annual_om < 0.0 or cost_per_cycle < 0.0:
        raise ValueError("cost inputs must be non-negative")
    if lifetime_years <= 0 or days_per_year <= 0 or cycles_per_day <= 0.0:
        raise ValueError("lifetime, days and cycles must be positive")
    if e_out_per_cycle <= 0.0 or not 0.0 < eta_rt <= 1.0:
        raise ValueError("e_out_per_cycle and eta_rt must be positive")
    if charge_price is not None and (not math.isfinite(charge_price) or charge_price < 0.0):
        raise ValueError("charge_price must be finite and non-negative")
    annual_discharge = days_per_year * cycles_per_day * e_out_per_cycle
    lifetime_discharge = annual_discharge * lifetime_years
    capex_part = lcos(capex, lifetime_discharge)
    om_part = lcos(annual_om * lifetime_years, lifetime_discharge)
    deg_part = lcos(cost_per_cycle * days_per_year * cycles_per_day * lifetime_years,
                    lifetime_discharge)
    charge_part = 0.0 if charge_price is None else charge_price / eta_rt
    total = capex_part + om_part + deg_part + charge_part
    return {
        "annual_discharge_mwh": annual_discharge,
        "lifetime_discharge_mwh": lifetime_discharge,
        "capex": capex_part,
        "om": om_part,
        "degradation": deg_part,
        "charging": charge_part,
        "total": total,
    }


def payback_period(investment: float, annual_net_profit: float) -> float:
    """静态投资回收期（年）= 初始投资 / 年净收益。"""
    if not math.isfinite(investment) or investment <= 0.0:
        raise ValueError("investment must be finite and positive")
    if not math.isfinite(annual_net_profit) or annual_net_profit <= 0.0:
        raise ValueError("annual_net_profit must be finite and positive")
    return investment / annual_net_profit


def break_even_peak_price(valley_price: float, eta_chg: float = 0.95,
                          eta_dis: float = 0.95,
                          degradation_per_mwh: float = 0.0,
                          om_per_mwh: float = 0.0) -> float:
    """套利盈亏平衡峰价（元/MWh）= 谷价/(η_chg·η_dis) + 退化 + 运维。"""
    if not math.isfinite(valley_price) or valley_price < 0.0:
        raise ValueError("valley_price must be finite and non-negative")
    if not all(math.isfinite(e) and 0.0 < e <= 1.0 for e in (eta_chg, eta_dis)):
        raise ValueError("efficiencies must be in (0, 1]")
    if degradation_per_mwh < 0.0 or om_per_mwh < 0.0:
        raise ValueError("cost adders must be non-negative")
    return valley_price / (eta_chg * eta_dis) + degradation_per_mwh + om_per_mwh
# @AI_GENERATED: end
