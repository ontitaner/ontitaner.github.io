"""第 05 章核心模块：储能 SOC 约束与可调能力评估。

参数与约定对齐章节 05.2 / 05.3 / 05.4 手算：
- SOC 库仑计数：SOC[k+1] = SOC[k] − P[k]·Δt / E_n（放电为正 P>0 → SOC 下降）。
- 可放电量：E_avail = max(0, SOC − SOC_min) × E_n。
- 可持续时长：t_sus = E_avail / P（恒功率放电下的支撑时长）。
- 可放功率：SOP = min(P_max, E_avail / T_hold)（功率约束 vs 能量约束取小）。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_soc.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SocConfig:
    """储能 SOC 约束参数（教学示例默认值，对齐正文 05.1 / 05.2 / 05.3 / 05.4）。"""

    e_n_mwh: float = 40.0    # 额定能量（MWh）
    soc_min: float = 0.2     # SOC 下限（0~1）
    p_max_mw: float = 20.0   # PCS 额定有功（MW）

    def __post_init__(self):
        if self.e_n_mwh <= 0:
            raise ValueError(f"E_n 必须为正，实际 {self.e_n_mwh}")
        if not 0.0 <= self.soc_min < 1.0:
            raise ValueError(f"SOC_min 必须在 [0, 1) 内，实际 {self.soc_min}")
        if self.p_max_mw <= 0:
            raise ValueError(f"P_max 必须为正，实际 {self.p_max_mw}")


def soc_step(soc: float, p_mw: float, e_n_mwh: float, dt_h: float) -> float:
    """SOC 库仑计数一步：SOC[k+1] = SOC[k] − P[k]·Δt / E_n（放电 P>0 → SOC 下降）。"""
    return soc - p_mw * dt_h / e_n_mwh


def available_energy(soc: float, soc_min: float, e_n_mwh: float) -> float:
    """可放电量 E_avail = max(0, SOC − SOC_min) × E_n（低于下限 clamp 到 0）。"""
    return max(0.0, soc - soc_min) * e_n_mwh


def sustain_hours(available_energy_mwh: float, p_mw: float) -> float:
    """可持续时长 t_sus = E_avail / P（恒功率放电下的支撑时长）。"""
    if p_mw <= 0:
        raise ValueError(f"P 必须为正，实际 {p_mw}")
    return available_energy_mwh / p_mw


def sop_discharge(soc: float, soc_min: float, e_n_mwh: float, p_max_mw: float, t_hold_h: float) -> float:
    """可放功率 SOP = min(P_max, E_avail / T_hold)，功率约束与能量约束取小。"""
    if t_hold_h <= 0:
        raise ValueError(f"T_hold 必须为正，实际 {t_hold_h}")
    return min(p_max_mw, available_energy(soc, soc_min, e_n_mwh) / t_hold_h)


def sop_hold_kink(available_energy_mwh: float, p_max_mw: float) -> float:
    """SOP 两段约束的拐点 T_hold* = E_avail / P_max（能量刚好够满功率放满 T_hold）。"""
    if p_max_mw <= 0:
        raise ValueError(f"P_max 必须为正，实际 {p_max_mw}")
    return available_energy_mwh / p_max_mw
