"""第 10 章核心模块：日内滚动调度与实时功率平衡。

参数与约定对齐章节 10.2 / 10.3 / 10.4 手算：
- 预测误差 ε = 实际净负荷 − 日前计划净负荷。
- 滚动修正：储能优先吸收误差（受可调功率限幅），剩余交给柴发。
- 实时平衡：残差 P_res = P_net − P_ess − P_dg，修正后应趋近 0。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_rolling.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RollingConfig:
    """日内滚动调度参数（教学示例默认值，对齐正文 10.1 / 10.2 / 10.3）。"""

    p_net_plan_mw: float = 7.0     # 日前计划净负荷（MW）
    p_net_act_mw: float = 9.0      # 实际净负荷（MW），光伏比预测少 2 MW
    ess_up_mw: float = 20.0        # 储能可增发放电上限（MW）
    ess_down_mw: float = 20.0      # 储能可增充（减少放电）上限（MW）

    def __post_init__(self):
        if self.p_net_plan_mw < 0:
            raise ValueError(f"计划净负荷不能为负，实际 {self.p_net_plan_mw}")
        if self.p_net_act_mw < 0:
            raise ValueError(f"实际净负荷不能为负，实际 {self.p_net_act_mw}")
        if self.ess_up_mw < 0 or self.ess_down_mw < 0:
            raise ValueError("储能可调功率上限不能为负")


def forecast_error(p_net_act_mw: float, p_net_plan_mw: float) -> float:
    """预测误差 ε = 实际净负荷 − 日前计划净负荷（MW）。

    正值表示实际缺口比计划大（需增发），负值表示比计划小（需减发）。
    """
    return p_net_act_mw - p_net_plan_mw


def clamp(value: float, lo: float, hi: float) -> float:
    """把 value 限制在 [lo, hi] 内。"""
    if lo > hi:
        raise ValueError(f"lo 不能大于 hi，lo={lo} hi={hi}")
    return max(lo, min(value, hi))


def ess_correction(error_mw: float, ess_up_mw: float, ess_down_mw: float) -> float:
    """储能滚动修正量：储能优先吸收误差，受可调功率限幅（MW）。"""
    return clamp(error_mw, -ess_down_mw, ess_up_mw)


def dg_correction(error_mw: float, ess_up_mw: float, ess_down_mw: float) -> float:
    """柴发滚动修正量 = 误差 − 储能修正量（MW）。"""
    return error_mw - ess_correction(error_mw, ess_up_mw, ess_down_mw)


def residual_mw(p_net_act_mw: float, p_ess_mw: float, p_dg_mw: float) -> float:
    """实时功率残差 P_res = P_net − P_ess − P_dg（MW）。

    修正到位的标志是残差趋近 0。
    """
    return p_net_act_mw - p_ess_mw - p_dg_mw
