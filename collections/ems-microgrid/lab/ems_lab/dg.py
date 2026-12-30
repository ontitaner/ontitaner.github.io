"""第 06 章核心模块：柴油发电机协调控制与启停策略。

参数与约定对齐章节 06.2 / 06.3 / 06.4 手算：
- 最小出力：P_min = 30% × P_n（低于下限只能停机，禁区 (0, P_min)）。
- 爬坡率：R = 20%/min × P_n，每拍最多爬 R·Δt。
- 爬坡限幅：P[k+1] = clamp(P_target, P_prev − R·Δt, P_prev + R·Δt)。
- 启动触发：E_avail ≤ E_start（能量约束驱动的提前量）。
- 停机触发：P_dg < P_min 且 run ≥ T_min_run（功率约束驱动的禁区判定）。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_dg.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DgConfig:
    """柴发协调控制参数（教学示例默认值，对齐正文 06.1 / 06.2 / 06.3 / 06.4）。"""

    p_n_mw: float = 2.0            # 单台额定有功（MW）
    p_min_ratio: float = 0.3       # 最小出力占比（0~1）
    ramp_ratio_per_min: float = 0.2  # 爬坡率占比（/min，额定）
    t_lead_min: float = 20.0       # 提前启动时长（min）
    t_min_run_min: float = 15.0    # 最短运行时间（min）

    @property
    def p_min_mw(self) -> float:
        """最小出力 P_min = p_min_ratio × P_n（MW）。"""
        return self.p_n_mw * self.p_min_ratio

    @property
    def p_max_mw(self) -> float:
        """最大出力 P_max = P_n（MW）。"""
        return self.p_n_mw

    @property
    def ramp_rate_mw_per_min(self) -> float:
        """爬坡率 R = ramp_ratio_per_min × P_n（MW/min）。"""
        return self.p_n_mw * self.ramp_ratio_per_min

    def __post_init__(self):
        if self.p_n_mw <= 0:
            raise ValueError(f"P_n 必须为正，实际 {self.p_n_mw}")
        if not 0.0 <= self.p_min_ratio < 1.0:
            raise ValueError(f"P_min 占比必须在 [0, 1) 内，实际 {self.p_min_ratio}")
        if not 0.0 < self.ramp_ratio_per_min <= 1.0:
            raise ValueError(f"爬坡率占比必须在 (0, 1] 内，实际 {self.ramp_ratio_per_min}")
        if self.t_lead_min <= 0:
            raise ValueError(f"T_lead 必须为正，实际 {self.t_lead_min}")
        if self.t_min_run_min <= 0:
            raise ValueError(f"T_min_run 必须为正，实际 {self.t_min_run_min}")


def min_power(p_n_mw: float, p_min_ratio: float) -> float:
    """最小出力 P_min = p_min_ratio × P_n（MW）。"""
    return p_n_mw * p_min_ratio


def ramp_rate(p_n_mw: float, ramp_ratio_per_min: float) -> float:
    """爬坡率 R = ramp_ratio_per_min × P_n（MW/min）。"""
    return p_n_mw * ramp_ratio_per_min


def clamp_dg_power(p_ref_mw: float, p_min_mw: float, p_max_mw: float) -> float:
    """最小出力钳制：目标 ≤0 停机，否则 clamp 到 [P_min, P_max]。

    禁区 (0, P_min) 会被抬到 P_min，0 是唯一合法的低功率状态。
    """
    if p_ref_mw <= 0:
        return 0.0
    return min(max(p_ref_mw, p_min_mw), p_max_mw)


def ramp_limit(p_target_mw: float, p_prev_mw: float, ramp_rate_mw_per_min: float, dt_min: float) -> float:
    """爬坡限幅：P = clamp(P_target, P_prev − R·Δt, P_prev + R·Δt)。"""
    if ramp_rate_mw_per_min < 0:
        raise ValueError(f"爬坡率不能为负，实际 {ramp_rate_mw_per_min}")
    if dt_min < 0:
        raise ValueError(f"Δt 不能为负，实际 {dt_min}")
    step = ramp_rate_mw_per_min * dt_min
    return min(max(p_target_mw, p_prev_mw - step), p_prev_mw + step)


def ramp_time_min(p_from_mw: float, p_to_mw: float, ramp_rate_mw_per_min: float) -> float:
    """从 p_from 爬到 p_to 所需时间 t = |p_to − p_from| / R（min）。"""
    if ramp_rate_mw_per_min <= 0:
        raise ValueError(f"爬坡率必须为正，实际 {ramp_rate_mw_per_min}")
    return abs(p_to_mw - p_from_mw) / ramp_rate_mw_per_min


def full_time_from_zero_min(p_n_mw: float, ramp_rate_mw_per_min: float) -> float:
    """从 0 满发到 P_n 所需时间 t = P_n / R（min）。"""
    return ramp_time_min(0.0, p_n_mw, ramp_rate_mw_per_min)


def start_energy_mwh(p_mw: float, t_lead_min: float) -> float:
    """启动能量阈值 E_start = P × T_lead / 60（MWh）。"""
    if p_mw <= 0:
        raise ValueError(f"P 必须为正，实际 {p_mw}")
    if t_lead_min <= 0:
        raise ValueError(f"T_lead 必须为正，实际 {t_lead_min}")
    return p_mw * t_lead_min / 60.0


def start_soc(soc_min: float, e_start_mwh: float, e_n_mwh: float) -> float:
    """启动触发 SOC = SOC_min + E_start / E_n（0~1）。"""
    return soc_min + e_start_mwh / e_n_mwh


def dg_start_trigger(available_energy_mwh: float, e_start_mwh: float) -> bool:
    """启动触发：E_avail ≤ E_start（≤ 算触发，宁可早开不能晚开）。"""
    return available_energy_mwh <= e_start_mwh


def dg_can_stop(p_dg_mw: float, p_min_mw: float, run_min: float, t_min_run_min: float) -> bool:
    """停机触发：P_dg < P_min 且 已运行时间 run ≥ T_min_run。"""
    return p_dg_mw < p_min_mw and run_min >= t_min_run_min
