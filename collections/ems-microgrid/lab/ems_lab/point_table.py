"""第 01 章核心模块：IEC104 点表量程换算与微网功率平衡校验。

参数与约定对齐章节 01.4 / 01.5 手算：
- 遥测量程线性换算：量程 −20 ~ +20 MW，码值 0 ~ 4095，每码 40/4095 ≈ 0.009768 MW/码。
- 码值取整：物理量反算码值先四舍五入为整型（5 MW → 2559.375 → 2559 码），
  反解 −20 + 2559 × 40/4095 ≈ 4.996 MW。
- 功率平衡（受电为正）：P_pcc + P_pv + P_gen + P_bess = P_load。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_point_table.py。
"""
from __future__ import annotations


def scale_raw_to_physical(raw: float, raw_min: float, raw_max: float,
                           phy_min: float, phy_max: float) -> float:
    """码值 → 物理量：phy_min + (raw − raw_min)/(raw_max − raw_min) × (phy_max − phy_min)。"""
    if raw_max == raw_min:
        raise ValueError("码值量程上下限不能相等")
    if phy_max == phy_min:
        raise ValueError("物理量量程上下限不能相等")
    return phy_min + (raw - raw_min) / (raw_max - raw_min) * (phy_max - phy_min)


def scale_physical_to_raw(physical: float, raw_min: float, raw_max: float,
                          phy_min: float, phy_max: float) -> float:
    """物理量 → 码值（浮点，未取整）：raw_min + (physical − phy_min)/(phy_max − phy_min) × (raw_max − raw_min)。"""
    if raw_max == raw_min:
        raise ValueError("码值量程上下限不能相等")
    if phy_max == phy_min:
        raise ValueError("物理量量程上下限不能相等")
    return raw_min + (physical - phy_min) / (phy_max - phy_min) * (raw_max - raw_min)


def quantize_raw(raw: float) -> int:
    """把浮点码值四舍五入为整型码值（round half to even，Python 内置 round）。"""
    return int(round(raw))


def power_balance_residual(p_pcc_mw: float, p_pv_mw: float, p_gen_mw: float,
                           p_bess_mw: float, p_load_mw: float) -> float:
    """功率平衡残差 = (P_pcc + P_pv + P_gen + P_bess) − P_load（MW）。

    约定：并网点受电为正（P_pcc > 0 从主网取电），储能放电为正（充电为负）。
    """
    return (p_pcc_mw + p_pv_mw + p_gen_mw + p_bess_mw) - p_load_mw


def power_balance_ok(p_pcc_mw: float, p_pv_mw: float, p_gen_mw: float,
                     p_bess_mw: float, p_load_mw: float, tol_mw: float = 1e-6) -> bool:
    """功率平衡是否成立（残差绝对值 ≤ tol_mw）。"""
    if tol_mw < 0:
        raise ValueError(f"tol_mw 不能为负，实际 {tol_mw}")
    return abs(power_balance_residual(p_pcc_mw, p_pv_mw, p_gen_mw, p_bess_mw, p_load_mw)) <= tol_mw
