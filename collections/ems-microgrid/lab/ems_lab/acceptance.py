"""第 14 章核心模块：并网验收与故障分析（验收判定 + 三层根因反推）。

参数与约定对齐章节 14.2 / 14.3 / 14.4 手算：
- 验收项：频率偏差、电压偏差、切换时间（≤ 上限）、SOC 下限（≥ 下限）。
- 三层根因反推顺序：量测 → 能力 → 配置，返回第一处不通过的层。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_acceptance.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AcceptanceItem:
    """一条验收项：名称、实测值、限值、方向（max=≤限值，min=≥限值）。"""

    name: str
    measured: float
    limit: float
    direction: str = "max"

    def __post_init__(self):
        if self.direction not in ("max", "min"):
            raise ValueError(f"direction 必须为 max 或 min，实际 {self.direction}")


def check(item: AcceptanceItem) -> bool:
    """单项验收是否通过。"""
    if item.direction == "max":
        return item.measured <= item.limit
    return item.measured >= item.limit


def report(items: list[AcceptanceItem]) -> list[tuple[str, float, float, bool]]:
    """返回 [(名称, 实测值, 限值, 是否通过), ...]。"""
    return [(it.name, it.measured, it.limit, check(it)) for it in items]


def all_pass(items: list[AcceptanceItem]) -> bool:
    """所有验收项是否全部通过。"""
    return all(check(it) for it in items)


def diagnose(meter_ok: bool, capability_ok: bool, config_ok: bool) -> str:
    """三层根因反推：按 量测 → 能力 → 配置 顺序返回第一处不通过的层。"""
    if not meter_ok:
        return "量测"
    if not capability_ok:
        return "能力"
    if not config_ok:
        return "配置"
    return "无异常"
