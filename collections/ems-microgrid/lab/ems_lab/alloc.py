"""第 07 章核心模块：多电源有功功率分配（光伏消纳 / 储能优先 / 柴发兜底）。

参数与约定对齐章节 07.2 / 07.3 / 07.4 / 07.5 手算：
- 净负荷：P_net = P_load − P_pv（光伏先扣掉，剩余由储能 + 柴发承担）。
- 储能优先：P_net ≤ P_ess_max 时储能独自承担，柴发停机。
- 柴发兜底：P_net > P_ess_max 时储能顶满，剩余由柴发兜底。
- 最小出力收口：兜底量落在禁区 (0, P_dg_min) 时抬到 P_dg_min，储能让出空间。
- 容量校验：柴发兜底量先剔除最小出力禁区，再以 P_dg_max 为上限；若 P_net 超过
  储能 + 柴发合计可发能力，储能仍不超过 P_ess_max，超出部分由 supply_shortfall 给出。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_alloc.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AllocConfig:
    """多源有功分配参数（教学示例默认值，对齐正文 07.1 / 07.2）。"""

    p_load_mw: float = 15.0    # 负荷有功（MW）
    p_pv_mw: float = 8.0       # 光伏出力（MW）
    p_ess_max_mw: float = 20.0  # 储能可放功率上限（MW，PCS 额定，无 SOC 约束时）
    p_dg_min_mw: float = 0.6    # 柴发最小出力（MW，单台 30% 额定；双机合计 1.2 MW 时按台数折算）
    p_dg_max_mw: float = 4.0    # 柴发最大出力（MW，2×2MW 合计）

    def __post_init__(self):
        if self.p_load_mw < 0:
            raise ValueError(f"P_load 不能为负，实际 {self.p_load_mw}")
        if self.p_pv_mw < 0:
            raise ValueError(f"P_pv 不能为负，实际 {self.p_pv_mw}")
        if self.p_ess_max_mw <= 0:
            raise ValueError(f"P_ess_max 必须为正，实际 {self.p_ess_max_mw}")
        if self.p_dg_min_mw < 0:
            raise ValueError(f"P_dg_min 不能为负，实际 {self.p_dg_min_mw}")
        if self.p_dg_max_mw <= self.p_dg_min_mw:
            raise ValueError(f"P_dg_max 必须大于 P_dg_min，实际 {self.p_dg_max_mw} <= {self.p_dg_min_mw}")


def net_load(p_load_mw: float, p_pv_mw: float) -> float:
    """净负荷 P_net = P_load − P_pv（MW）。"""
    return p_load_mw - p_pv_mw


def pv_curtailment(p_pv_mw: float, p_load_mw: float) -> float:
    """储能吸收前的光伏盈余上界：max(0, P_pv − P_load)（MW）。

    实际弃光量还要扣除储能可吸收的功率，并受 SOC 与充电上限约束。
    """
    return max(0.0, p_pv_mw - p_load_mw)


def dg_backup_raw(p_net_mw: float, p_ess_max_mw: float) -> float:
    """柴发兜底原始量 = 储能顶满后的缺口 P_net − P_ess_max（MW，负值 clamp 到 0）。"""
    return max(0.0, p_net_mw - p_ess_max_mw)


def dg_min_power_clamp(p_dg_raw_mw: float, p_dg_min_mw: float) -> float:
    """最小出力收口：0 保持停机，落禁区 (0, P_dg_min) 抬到 P_dg_min。"""
    if p_dg_raw_mw <= 0:
        return 0.0
    return max(p_dg_raw_mw, p_dg_min_mw)


def supply_shortfall(p_net_mw: float, p_ess_max_mw: float, p_dg_max_mw: float) -> float:
    """供电缺口 = max(0, P_net − P_ess_max − P_dg_max)（MW）。

    表示储能与柴发合计可发能力仍覆盖不了的净负荷。孤岛下由低频减载/切负荷
    或储能 SOC 放尽后的保护动作承担；并网下由主网补足（P_pcc > 0）。
    """
    if p_ess_max_mw <= 0:
        raise ValueError(f"P_ess_max 必须为正，实际 {p_ess_max_mw}")
    if p_dg_max_mw < 0:
        raise ValueError(f"P_dg_max 不能为负，实际 {p_dg_max_mw}")
    return max(0.0, p_net_mw - p_ess_max_mw - p_dg_max_mw)


def allocate(p_net_mw: float, p_ess_max_mw: float, p_dg_min_mw: float, p_dg_max_mw: float) -> tuple[float, float]:
    """储能优先 / 柴发兜底分配，返回 (P_ess, P_dg)。

    - P_net ≤ 0：光伏过剩，储能吸收盈余（负值=充电），柴发停。
    - P_net ≤ P_ess_max：储能独自承担，柴发停。
    - P_net > P_ess_max：先算柴发原始兜底量 raw = P_net − P_ess_max，经最小出力
      收口后以 P_dg_max 为上限得 P_dg；储能出力取 min(P_net − P_dg, P_ess_max)，
      因此不会越过 P_ess_max。仍有缺口时见 supply_shortfall()。
    """
    if p_ess_max_mw <= 0:
        raise ValueError(f"P_ess_max 必须为正，实际 {p_ess_max_mw}")
    if p_dg_min_mw < 0:
        raise ValueError(f"P_dg_min 不能为负，实际 {p_dg_min_mw}")
    if p_dg_max_mw <= p_dg_min_mw:
        raise ValueError(f"P_dg_max 必须大于 P_dg_min，实际 {p_dg_max_mw} <= {p_dg_min_mw}")
    if p_net_mw <= 0:
        return (p_net_mw, 0.0)
    if p_net_mw <= p_ess_max_mw:
        return (p_net_mw, 0.0)
    raw = dg_backup_raw(p_net_mw, p_ess_max_mw)
    p_dg = min(dg_min_power_clamp(raw, p_dg_min_mw), p_dg_max_mw)
    p_ess = min(p_net_mw - p_dg, p_ess_max_mw)
    return (p_ess, p_dg)
