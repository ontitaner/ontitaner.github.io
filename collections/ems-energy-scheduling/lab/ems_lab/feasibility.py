# @AI_GENERATED
"""SOC/SOP 约束下的可行调度域

对应章节：04 可行调度域

约定（附录B）：放电为正，SOC 0~1，能量 MWh，功率 MW。
"""
from __future__ import annotations

import math

E_NOM = 100.0
SOC_MIN = 0.10
SOC_MAX = 0.90


def _validate_bounds(soc: float, e_nom: float, soc_min: float, soc_max: float) -> None:
    if not all(math.isfinite(value) for value in (soc, e_nom, soc_min, soc_max)):
        raise ValueError("SOC and energy bounds must be finite")
    if e_nom <= 0.0:
        raise ValueError("e_nom must be positive")
    if not 0.0 <= soc_min < soc_max <= 1.0:
        raise ValueError("SOC bounds must satisfy 0 <= soc_min < soc_max <= 1")
    if not soc_min <= soc <= soc_max:
        raise ValueError(f"soc must be within [{soc_min}, {soc_max}]")


def available_energy(soc: float, e_nom: float = E_NOM,
                     soc_min: float = SOC_MIN, soc_max: float = SOC_MAX) -> tuple[float, float]:
    """返回 (可放能量, 可充能量) MWh（均为非负幅值）。"""
    _validate_bounds(soc, e_nom, soc_min, soc_max)
    e_discharge = (soc - soc_min) * e_nom
    e_charge = (soc_max - soc) * e_nom
    return e_discharge, e_charge


def feasible_p(soc: float, dt_h: float, p_max: float = 50.0, e_nom: float = E_NOM,
               soc_min: float = SOC_MIN, soc_max: float = SOC_MAX,
               eta_chg: float = 0.95, eta_dis: float = 0.95) -> tuple[float, float]:
    """返回 (p_dis_max, p_chg_max) MW：本时段 dt_h 内可行的放电/充电功率上限。

    放电上限受 SOC 下限（可放能量×效率/时长）与额定功率双重约束；
    充电上限受 SOC 上限（可充能量/效率/时长）与额定功率双重约束。
    """
    _validate_bounds(soc, e_nom, soc_min, soc_max)
    if not math.isfinite(dt_h) or dt_h <= 0.0:
        raise ValueError("dt_h must be finite and positive")
    if not math.isfinite(p_max) or p_max <= 0.0:
        raise ValueError("p_max must be finite and positive")
    if not all(math.isfinite(eta) and 0.0 < eta <= 1.0 for eta in (eta_chg, eta_dis)):
        raise ValueError("charge and discharge efficiencies must be in (0, 1]")
    e_discharge, e_charge = available_energy(soc, e_nom, soc_min, soc_max)
    p_dis_max = min(p_max, e_discharge * eta_dis / dt_h)
    p_chg_max = min(p_max, e_charge / eta_chg / dt_h)
    return p_dis_max, p_chg_max
# @AI_GENERATED: end