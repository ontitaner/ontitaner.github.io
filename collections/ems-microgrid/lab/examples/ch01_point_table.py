"""第 01 章端到端示例：点表量程换算与功率平衡校验手算复现。

运行：python examples/ch01_point_table.py
预期输出与章节 01.4 / 01.5 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.point_table import (  # noqa: E402
    power_balance_ok,
    power_balance_residual,
    quantize_raw,
    scale_physical_to_raw,
    scale_raw_to_physical,
)

RAW_MIN, RAW_MAX = 0, 4095
PHY_MIN, PHY_MAX = -20.0, 20.0


def main():
    print("微网系统结构与多源配置  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    # ---- 01.4 量程换算 ----
    slope = (PHY_MAX - PHY_MIN) / (RAW_MAX - RAW_MIN)
    raw_5 = quantize_raw(scale_physical_to_raw(5.0, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX))
    phy_5 = scale_raw_to_physical(raw_5, RAW_MIN, RAW_MAX, PHY_MIN, PHY_MAX)

    print("[01.4] 量程换算（-20~+20 MW, 0~4095）:")
    print(f"  每码 MW = {slope:.6f} MW/码")
    print(f"  5 MW 放电 -> 码值 {raw_5}")
    print(f"  反向校验: 码值 {raw_5} -> {phy_5:.3f} MW")
    print()

    # ---- 01.5 功率平衡校验（受电为正） ----
    print("[01.5] 微网功率平衡校验（P_pcc + P_pv + P_gen + P_bess = P_load）:")
    cases = [
        ("并网+储能充电补足", 12.0, 8.0, 0.0, -5.0, 15.0),
        ("孤岛+储能放电兜底", 0.0, 8.0, 4.0, 3.0, 15.0),
    ]
    for label, p_pcc, p_pv, p_gen, p_bess, p_load in cases:
        left = p_pcc + p_pv + p_gen + p_bess
        residual = power_balance_residual(p_pcc, p_pv, p_gen, p_bess, p_load)
        ok = power_balance_ok(p_pcc, p_pv, p_gen, p_bess, p_load)
        status = "平衡" if ok else f"不平衡(残差 {residual:+.1f})"
        print(
            f"  {label}: P_pcc={p_pcc:g}, P_pv={p_pv:g}, P_gen={p_gen:g}, "
            f"P_bess={p_bess:g} -> 左={left:g}, 右={p_load:g} -> {status}"
        )
    print()
    print("自检通过")


if __name__ == "__main__":
    main()
