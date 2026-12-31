# @AI_GENERATED
"""能量流换算与 SOC 递推

对应章节：01 峰谷套利（效率），04 可行调度域（SOC 递推）

约定（附录B）：放电为正（P>0 放电），SOC 0~1。
"""
from __future__ import annotations

import math

from .feasibility import available_energy

ETA_CHG = 0.95
ETA_DIS = 0.95
E_NOM = 100.0   # MWh
SOC_MIN = 0.10
SOC_MAX = 0.90


def stored_from_grid(e_grid_mwh: float, eta_chg: float = ETA_CHG) -> float:
    """充电：从电网吸收 e_grid（MWh），电池存入的能量（MWh）。"""
    return e_grid_mwh * eta_chg


def out_from_stored(e_stored_mwh: float, eta_dis: float = ETA_DIS) -> float:
    """放电：电池放出 e_stored（MWh），并网输出的能量（MWh）。"""
    return e_stored_mwh * eta_dis


def step_soc(soc: float, p_mw: float, dt_h: float, e_nom: float = E_NOM,
             eta_chg: float = ETA_CHG, eta_dis: float = ETA_DIS,
             soc_min: float = SOC_MIN, soc_max: float = SOC_MAX) -> float:
    """单步 SOC 递推。p_mw 是并网侧有符号功率，越过工作 SOC 边界时抛出 ValueError。"""
    available_energy(soc, e_nom, soc_min, soc_max)
    if not math.isfinite(p_mw):
        raise ValueError("p_mw must be finite")
    if not math.isfinite(dt_h) or dt_h <= 0.0:
        raise ValueError("dt_h must be finite and positive")
    if not all(math.isfinite(eta) and 0.0 < eta <= 1.0 for eta in (eta_chg, eta_dis)):
        raise ValueError("charge and discharge efficiencies must be in (0, 1]")
    if p_mw >= 0:
        delta = -p_mw * dt_h / eta_dis / e_nom
    else:
        delta = -p_mw * eta_chg * dt_h / e_nom
    next_soc = soc + delta
    if not soc_min <= next_soc <= soc_max:
        raise ValueError(f"dispatch would move SOC outside [{soc_min}, {soc_max}]")
    return next_soc
# @AI_GENERATED: end