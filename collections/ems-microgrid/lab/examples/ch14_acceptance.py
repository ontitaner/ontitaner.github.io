"""第 14 章端到端示例：并网验收与故障分析（验收判定 + 三层根因反推）手算复现。

运行：python examples/ch14_acceptance.py
预期输出与章节 14.2 / 14.3 / 14.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.acceptance import (  # noqa: E402
    AcceptanceItem,
    all_pass,
    diagnose,
    report,
)


def main():
    print("并网验收与故障分析  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    # ---- 14.2 验收清单 ----
    items = [
        AcceptanceItem("频率偏差", 0.2, 0.5, "max"),
        AcceptanceItem("电压偏差", 0.3, 0.5, "max"),
        AcceptanceItem("切换时间", 80.0, 100.0, "max"),
        AcceptanceItem("SOC下限", 20.0, 20.0, "min"),
    ]

    print(f"[14.2] 验收清单:")
    for name, measured, limit, ok in report(items):
        print(f"  {name}: 实测 {measured} vs 限值 {limit} -> {'通过' if ok else '不通过'}")
    print(f"  全部通过? {all_pass(items)}")
    print()

    # ---- 14.3 验收判定（含一项超标） ----
    items_fail = items + [AcceptanceItem("频率偏差(复测)", 0.8, 0.5, "max")]
    print(f"[14.3] 验收判定（复测频率偏差 0.8 Hz）:")
    for name, measured, limit, ok in report(items_fail):
        print(f"  {name}: 实测 {measured} vs 限值 {limit} -> {'通过' if ok else '不通过'}")
    print(f"  全部通过? {all_pass(items_fail)}")
    print()

    # ---- 14.4 三层根因反推 ----
    print(f"[14.4] 三层根因反推（量测 → 能力 → 配置）:")
    print(f"  量测异常 -> 根因在 {diagnose(False, True, True)} 层")
    print(f"  能力不足 -> 根因在 {diagnose(True, False, True)} 层")
    print(f"  配置错误 -> 根因在 {diagnose(True, True, False)} 层")
    print(f"  全部正常 -> {diagnose(True, True, True)}")
    print()

    ok = (
        all_pass(items)
        and not all_pass(items_fail)
        and diagnose(False, True, True) == "量测"
        and diagnose(True, False, True) == "能力"
        and diagnose(True, True, False) == "配置"
        and diagnose(True, True, True) == "无异常"
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
