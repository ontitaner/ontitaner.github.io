"""第 08 章核心模块：光伏出力波动与净负荷特性（净负荷折算 + 爬坡率量化）。

参数与约定对齐章节 08.2 / 08.3 / 08.4 / 08.5 手算：
- 净负荷：P_net = P_load − P_pv（光伏先扣掉，剩余由储能 + 柴发承担）。
- 爬坡率：R = ΔP / Δt（MW/min），负荷短时近似不变时 R_net = −R_pv。
- 云层爬坡：光伏从 P_pv_clear 掉到 P_pv_cloud，drop_ratio = 1 − P_pv_cloud / P_pv_clear。
- 柴发爬坡能力：R_dg = 单台爬坡率 × 台数，跟不上时由储能补差。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_netload.py。
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


@dataclass
class NetLoadConfig:
    """净负荷参数（教学示例默认值，对齐正文 08.1 / 08.3 / 08.4）。"""

    p_load_mw: float = 15.0         # 负荷有功（MW）
    p_pv_clear_mw: float = 8.0      # 晴空光伏出力（MW）
    cloud_drop_ratio: float = 0.6   # 云层遮挡导致的出力跌落占比（0~1）
    cloud_dt_min: float = 5.0       # 云层爬坡持续时长（min）
    dg_ramp_mw_per_min: float = 0.4  # 单台柴发爬坡率（MW/min，20%/min × 2MW）
    dg_units: int = 2               # 柴发台数（2 × 2 MW）

    def __post_init__(self):
        if self.p_load_mw < 0:
            raise ValueError(f"P_load 不能为负，实际 {self.p_load_mw}")
        if self.p_pv_clear_mw < 0:
            raise ValueError(f"P_pv_clear 不能为负，实际 {self.p_pv_clear_mw}")
        if not 0.0 <= self.cloud_drop_ratio <= 1.0:
            raise ValueError(f"cloud_drop_ratio 必须在 [0, 1] 内，实际 {self.cloud_drop_ratio}")
        if self.cloud_dt_min <= 0:
            raise ValueError(f"cloud_dt_min 必须为正，实际 {self.cloud_dt_min}")
        if self.dg_ramp_mw_per_min < 0:
            raise ValueError(f"dg_ramp 不能为负，实际 {self.dg_ramp_mw_per_min}")
        if self.dg_units <= 0:
            raise ValueError(f"dg_units 必须为正，实际 {self.dg_units}")


def net_load(p_load_mw: float, p_pv_mw: float) -> float:
    """净负荷 P_net = P_load − P_pv（MW）。"""
    return p_load_mw - p_pv_mw


def pv_ramp_rate(p_pv_from_mw: float, p_pv_to_mw: float, dt_min: float) -> float:
    """光伏爬坡率 R_pv = (P_pv_to − P_pv_from) / Δt（MW/min，负值=出力跌落）。"""
    if dt_min <= 0:
        raise ValueError(f"Δt 必须为正，实际 {dt_min}")
    return (p_pv_to_mw - p_pv_from_mw) / dt_min


def net_load_ramp_rate(p_load_from_mw: float, p_load_to_mw: float,
                       p_pv_from_mw: float, p_pv_to_mw: float, dt_min: float) -> float:
    """净负荷爬坡率 R_net = (ΔP_load − ΔP_pv) / Δt（MW/min）。"""
    if dt_min <= 0:
        raise ValueError(f"Δt 必须为正，实际 {dt_min}")
    return ((p_load_to_mw - p_load_from_mw) - (p_pv_to_mw - p_pv_from_mw)) / dt_min


def dg_ramp_capacity(ramp_per_unit_mw_per_min: float, units: int) -> float:
    """柴发总爬坡能力 R_dg = 单台爬坡率 × 台数（MW/min）。"""
    if ramp_per_unit_mw_per_min < 0:
        raise ValueError(f"爬坡率不能为负，实际 {ramp_per_unit_mw_per_min}")
    if units <= 0:
        raise ValueError(f"台数必须为正，实际 {units}")
    return ramp_per_unit_mw_per_min * units


def ramp_gap_mw_per_min(ramp_net_mw_per_min: float, ramp_capacity_mw_per_min: float) -> float:
    """储能补差量 = max(0, |R_net| − R_cap)，柴发爬坡跟不上时储能先顶（MW/min）。"""
    return max(0.0, abs(ramp_net_mw_per_min) - ramp_capacity_mw_per_min)


def max_abs_ramp(values: Sequence[float], dt_min: float) -> float:
    """最大绝对爬坡率 = max|ΔP| / Δt（MW/min），序列相邻差的最大值。"""
    if dt_min <= 0:
        raise ValueError(f"Δt 必须为正，实际 {dt_min}")
    if len(values) < 2:
        return 0.0
    max_delta = max(abs(values[i + 1] - values[i]) for i in range(len(values) - 1))
    return max_delta / dt_min


def series_mean(values: Sequence[float]) -> float:
    """序列均值（MW）。"""
    if not values:
        raise ValueError("序列不能为空")
    return float(sum(values)) / len(values)


def series_std(values: Sequence[float]) -> float:
    """序列标准差（MW，总体标准差 /N，与正文手算一致）。"""
    if not values:
        raise ValueError("序列不能为空")
    m = series_mean(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / len(values))
