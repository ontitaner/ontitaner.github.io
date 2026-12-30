"""第 12 章端到端示例：黑启动与负荷分级恢复（分级分批带载）手算复现。

运行：python examples/ch12_blackstart.py
预期输出与章节 12.2 / 12.3 / 12.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.blackstart import (  # noqa: E402
    BlackStartConfig,
    cumulative_load,
    restore_plan,
    split_batch,
)


def main():
    print("黑启动与负荷分级恢复  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = BlackStartConfig()

    # ---- 12.2 负荷分级 ----
    print(f"[12.2] 负荷分级:")
    print(f"  一级(不间断) {cfg.l1_mw:.0f} MW, 二级(重要) {cfg.l2_mw:.0f} MW, 三级(一般) {cfg.l3_mw:.0f} MW")
    print(f"  总负荷 = {cfg.l1_mw + cfg.l2_mw + cfg.l3_mw:.0f} MW")
    print()

    # ---- 12.3 分批带载 ----
    plan = restore_plan(cfg.l1_mw, cfg.l2_mw, cfg.l3_mw, cfg.step_max_mw)
    cum = cumulative_load(plan)

    print(f"[12.3] 分批带载（单批上限 {cfg.step_max_mw:.0f} MW）:")
    for i, (b, c) in enumerate(zip(plan, cum), start=1):
        print(f"  批{i}: 带 {b:.0f} MW -> 累计 {c:.0f} MW")
    print()

    # ---- 12.4 拆分规则 ----
    print(f"[12.4] 拆分规则（split_batch）:")
    print(f"  一级 {cfg.l1_mw:.0f} MW -> {split_batch(cfg.l1_mw, cfg.step_max_mw)}")
    print(f"  二级 {cfg.l2_mw:.0f} MW -> {split_batch(cfg.l2_mw, cfg.step_max_mw)}")
    print(f"  三级 {cfg.l3_mw:.0f} MW -> {split_batch(cfg.l3_mw, cfg.step_max_mw)}")
    print()

    ok = (
        abs(cfg.l1_mw + cfg.l2_mw + cfg.l3_mw - 15.0) < 1e-9
        and plan == [3.0, 5.0, 5.0, 2.0]
        and cum == [3.0, 8.0, 13.0, 15.0]
        and split_batch(7.0, 5.0) == [5.0, 2.0]
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
