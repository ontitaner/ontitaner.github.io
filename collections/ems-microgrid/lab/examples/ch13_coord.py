"""第 13 章端到端示例：微网协调控制策略实现（命令仲裁）手算复现。

运行：python examples/ch13_coord.py
预期输出与章节 13.2 / 13.3 / 13.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.coord import Command, arbitrate, clamp, highest_priority_target  # noqa: E402


def main():
    print("微网协调控制策略实现  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    freq_cmd = Command("频率支撑", 2, 8.0)
    econ_cmd = Command("经济调度", 3, 5.0)

    # ---- 13.2 优先级 ----
    print("[13.2] 指令优先级（仅频率/经济层下发 Command）:")
    print("  保护层只输出可行域 [p_min, p_max]，不下发 Command")
    print("  频率支撑层(2) > 经济调度(3)")
    print(f"  最高优先级目标 = 频率支撑 +{highest_priority_target([econ_cmd, freq_cmd]):.0f} MW")
    print()

    # ---- 13.3 仲裁：SOC 正常 ----
    p_ess_a = arbitrate([freq_cmd, econ_cmd], -20.0, 20.0)
    print("[13.3] 命令仲裁:")
    print(f"  保护层可行域 [-20, +20]（SOC 正常）-> 最终指令 P_ess = {p_ess_a:+.0f} MW")
    print()

    # ---- 13.4 仲裁：SOC 过低 ----
    p_ess_b = arbitrate([freq_cmd, econ_cmd], -20.0, 0.0)
    print("[13.4] SOC 过低（保护层收紧可行域 [-20, 0]）:")
    print(f"  频率想增发 +8，但 clamp(+8, -20, 0) -> 最终指令 P_ess = {p_ess_b:+.0f} MW")
    print()

    ok = (
        abs(highest_priority_target([econ_cmd, freq_cmd]) - 8.0) < 1e-9
        and abs(p_ess_a - 8.0) < 1e-9
        and abs(p_ess_b - 0.0) < 1e-9
        and abs(clamp(8.0, -20.0, 20.0) - 8.0) < 1e-9
        and abs(clamp(8.0, -20.0, 0.0) - 0.0) < 1e-9
        and abs(clamp(-10.0, -5.0, 20.0) - (-5.0)) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
