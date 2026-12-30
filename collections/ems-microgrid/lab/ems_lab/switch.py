"""第 11 章核心模块：并网与离网无缝切换（预同步判断 + 冲击限幅 + 离网准备）。

参数与约定对齐章节 11.2 / 11.3 / 11.4 / 11.5 手算：
- 预同步三条件（孤岛→并网合闸前）：|ΔU| ≤ ΔU_max、|Δf| ≤ Δf_max、|Δθ| ≤ Δθ_max。
- 冲击功率幅值（教学近似）：|P_shock| = k_shock × |Δθ|（真实有功方向由 U1·U2/X · sin(Δθ) 决定）。
- 冲击限幅：abs(P_shock) ≤ P_shock_max 才允许合闸。
- 离网准备（并网→孤岛分闸前）：构网待命已投入、并网点交换功率 |P_pcc| ≤ 容差、柴发后备就绪。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_switch.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SwitchConfig:
    """无缝切换参数（教学示例默认值，对齐正文 11.1 / 11.2 / 11.3）。"""

    du_max_kv: float = 0.1      # 电压幅值差允许上限（kV）
    df_max_hz: float = 0.2      # 频率差允许上限（Hz）
    dtheta_max_deg: float = 10.0  # 相位差允许上限（°）
    k_shock_mw_per_deg: float = 0.2   # 冲击功率系数（教学近似，MW/°）
    p_shock_max_mw: float = 2.0  # 冲击功率限幅（MW）
    pcc_tol_mw: float = 0.5     # 离网准备时并网点交换功率允许容差（MW）

    def __post_init__(self):
        if self.du_max_kv <= 0 or self.df_max_hz <= 0 or self.dtheta_max_deg <= 0:
            raise ValueError("预同步允许上限必须为正")
        if self.k_shock_mw_per_deg <= 0 or self.p_shock_max_mw <= 0:
            raise ValueError("冲击系数与限幅必须为正")
        if self.pcc_tol_mw < 0:
            raise ValueError("并网点功率容差不能为负")


def sync_ready(du_kv: float, df_hz: float, dtheta_deg: float,
               du_max_kv: float, df_max_hz: float, dtheta_max_deg: float) -> bool:
    """预同步是否达标：三条件全部满足（幅值/频率/相位差均在允许范围内）。"""
    return (
        abs(du_kv) <= du_max_kv
        and abs(df_hz) <= df_max_hz
        and abs(dtheta_deg) <= dtheta_max_deg
    )


def sync_violations(du_kv: float, df_hz: float, dtheta_deg: float,
                    du_max_kv: float, df_max_hz: float, dtheta_max_deg: float) -> tuple[bool, bool, bool]:
    """返回三条件各自是否越限（越限为 True）：(电压越限, 频率越限, 相位越限)。"""
    return (
        abs(du_kv) > du_max_kv,
        abs(df_hz) > df_max_hz,
        abs(dtheta_deg) > dtheta_max_deg,
    )


def shock_power(dtheta_deg: float, k_shock_mw_per_deg: float) -> float:
    """冲击功率幅值（教学近似）= k_shock × |Δθ|（MW）。"""
    return k_shock_mw_per_deg * abs(dtheta_deg)


def shock_ok(p_shock_mw: float, p_shock_max_mw: float) -> bool:
    """冲击功率是否在限幅内。"""
    return p_shock_mw <= p_shock_max_mw


def offgrid_prepare_passed(grid_forming_standby: bool, p_pcc_mw: float,
                           dg_backup_ready: bool, pcc_tol_mw: float = 0.5) -> bool:
    """离网准备（并网→孤岛分闸前）是否通过。

    三条件全部满足才允许执行计划分闸：
    1. 储能/构网单元已进入构网待命（并网即构网，随时可切 V/f 与下垂）；
    2. 并网点交换功率 |P_pcc| ≤ pcc_tol_mw（功率预平衡，分闸后缺额由储能/柴发即时承担）；
    3. 柴发后备就绪（SOC 偏低或负荷上升时能按第 06 章及时启动）。
    """
    if pcc_tol_mw < 0:
        raise ValueError(f"pcc_tol_mw 不能为负，实际 {pcc_tol_mw}")
    return (
        bool(grid_forming_standby)
        and abs(p_pcc_mw) <= pcc_tol_mw
        and bool(dg_backup_ready)
    )
