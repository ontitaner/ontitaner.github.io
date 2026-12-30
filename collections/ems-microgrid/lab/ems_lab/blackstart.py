"""第 12 章核心模块：黑启动与负荷分级恢复（分级分批带载）。

参数与约定对齐章节 12.2 / 12.3 / 12.4 手算：
- 负荷分级：一级 3 MW（不间断）、二级 5 MW（重要）、三级 7 MW（一般）。
- 分批带载：每批 ≤ 单批上限 ΔP_max（教学值 5 MW），避免单次冲击过大。
- 恢复顺序：一级 → 二级 → 三级，同一级内按 ΔP_max 拆分。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_blackstart.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BlackStartConfig:
    """黑启动参数（教学示例默认值，对齐正文 12.1 / 12.2 / 12.3）。"""

    l1_mw: float = 3.0        # 一级负荷（不间断）
    l2_mw: float = 5.0        # 二级负荷（重要）
    l3_mw: float = 7.0        # 三级负荷（一般）
    step_max_mw: float = 5.0  # 单批最大带载量（教学值，MW）

    def __post_init__(self):
        if self.l1_mw < 0 or self.l2_mw < 0 or self.l3_mw < 0:
            raise ValueError("各级负荷不能为负")
        if self.step_max_mw <= 0:
            raise ValueError(f"单批上限必须为正，实际 {self.step_max_mw}")


def split_batch(load_mw: float, step_max_mw: float) -> list[float]:
    """把一段负荷拆成若干批，每批不超过 step_max_mw，求和等于 load_mw。"""
    if load_mw < 0:
        raise ValueError(f"负荷不能为负，实际 {load_mw}")
    if step_max_mw <= 0:
        raise ValueError(f"单批上限必须为正，实际 {step_max_mw}")
    batches: list[float] = []
    remaining = load_mw
    while remaining > 0:
        b = min(step_max_mw, remaining)
        batches.append(b)
        remaining -= b
    return batches


def restore_plan(l1_mw: float, l2_mw: float, l3_mw: float, step_max_mw: float) -> list[float]:
    """按一级 → 二级 → 三级顺序分批带载，返回各批带载量（MW）。"""
    return (
        split_batch(l1_mw, step_max_mw)
        + split_batch(l2_mw, step_max_mw)
        + split_batch(l3_mw, step_max_mw)
    )


def cumulative_load(batches: list[float]) -> list[float]:
    """各批后的累计带载量（MW）。"""
    out: list[float] = []
    total = 0.0
    for b in batches:
        total += b
        out.append(total)
    return out
