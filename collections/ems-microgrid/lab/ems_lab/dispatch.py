"""第 09 章核心模块：微网日前经济调度（边际成本排序 + 储能优先排程）。

参数与约定对齐章节 09.2 / 09.3 / 09.4 手算：
- 柴发度电燃料成本：C_dg = 燃油耗率 × 油价（元/kWh → 元/MWh ×1000）。
- 储能度电循环成本：C_ess = 电池成本 / (循环寿命 × DoD × 效率)。
- 边际成本排序：光伏 0 < 储能 C_ess < 柴发 C_dg。
- 储能优先排程：储能能放多少先放多少，剩余缺口由柴发兜底。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_dispatch.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DispatchConfig:
    """日前调度参数（教学示例默认值，对齐正文 09.1 / 09.2 / 09.3）。"""

    fuel_rate_l_per_kwh: float = 0.3     # 柴发燃油耗率（L/kWh）
    fuel_price_yuan_per_l: float = 7.0   # 柴油价格（元/L）
    ess_capex_yuan_per_kwh: float = 900.0  # 电池系统成本（元/kWh）
    ess_cycle_life: float = 2500.0       # 循环寿命（次）
    ess_dod: float = 0.8                 # 放电深度（0~1）
    ess_efficiency: float = 0.9          # 循环效率（0~1）

    def __post_init__(self):
        if self.fuel_rate_l_per_kwh <= 0:
            raise ValueError(f"燃油耗率必须为正，实际 {self.fuel_rate_l_per_kwh}")
        if self.fuel_price_yuan_per_l <= 0:
            raise ValueError(f"油价必须为正，实际 {self.fuel_price_yuan_per_l}")
        if self.ess_capex_yuan_per_kwh <= 0:
            raise ValueError(f"电池成本必须为正，实际 {self.ess_capex_yuan_per_kwh}")
        if self.ess_cycle_life <= 0:
            raise ValueError(f"循环寿命必须为正，实际 {self.ess_cycle_life}")
        if not 0.0 < self.ess_dod <= 1.0:
            raise ValueError(f"DoD 必须在 (0, 1] 内，实际 {self.ess_dod}")
        if not 0.0 < self.ess_efficiency <= 1.0:
            raise ValueError(f"效率必须在 (0, 1] 内，实际 {self.ess_efficiency}")


def dg_fuel_cost_per_mwh(fuel_rate_l_per_kwh: float, fuel_price_yuan_per_l: float) -> float:
    """柴发度电燃料成本 C_dg = 燃油耗率 × 油价 × 1000（元/MWh）。"""
    return fuel_rate_l_per_kwh * fuel_price_yuan_per_l * 1000.0


def ess_cycle_cost_per_mwh(capex_yuan_per_kwh: float, cycle_life: float,
                           dod: float, efficiency: float) -> float:
    """储能度电循环成本 C_ess = capex / (cycle_life × DoD × η) × 1000（元/MWh）。"""
    if cycle_life <= 0:
        raise ValueError(f"循环寿命必须为正，实际 {cycle_life}")
    if not 0.0 < dod <= 1.0:
        raise ValueError(f"DoD 必须在 (0, 1] 内，实际 {dod}")
    if not 0.0 < efficiency <= 1.0:
        raise ValueError(f"效率必须在 (0, 1] 内，实际 {efficiency}")
    return capex_yuan_per_kwh / (cycle_life * dod * efficiency) * 1000.0


def dispatch_energy(energy_mwh: float, ess_avail_mwh: float) -> tuple[float, float]:
    """储能优先排程：返回 (储能承担, 柴发承担)（MWh）。

    储能能放多少先放多少（上限为可放电量 E_avail），剩余缺口柴发兜底。
    """
    if energy_mwh < 0:
        raise ValueError(f"能量不能为负，实际 {energy_mwh}")
    if ess_avail_mwh < 0:
        raise ValueError(f"E_avail 不能为负，实际 {ess_avail_mwh}")
    ess = min(energy_mwh, ess_avail_mwh)
    return (ess, energy_mwh - ess)


def dispatch_cost(energy_mwh: float, ess_avail_mwh: float,
                  cost_ess_per_mwh: float, cost_dg_per_mwh: float) -> float:
    """排程总成本 = 储能承担量 × C_ess + 柴发承担量 × C_dg（元）。"""
    ess, dg = dispatch_energy(energy_mwh, ess_avail_mwh)
    return ess * cost_ess_per_mwh + dg * cost_dg_per_mwh


def save_vs_all_dg(energy_mwh: float, ess_avail_mwh: float,
                   cost_ess_per_mwh: float, cost_dg_per_mwh: float) -> float:
    """相对"全柴发"的节省 = energy × C_dg − 排程成本（元）。"""
    return energy_mwh * cost_dg_per_mwh - dispatch_cost(
        energy_mwh, ess_avail_mwh, cost_ess_per_mwh, cost_dg_per_mwh
    )
