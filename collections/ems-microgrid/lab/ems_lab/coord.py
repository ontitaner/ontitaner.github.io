"""第 13 章核心模块：微网协调控制策略实现（命令仲裁）。

参数与约定对齐章节 13.2 / 13.3 / 13.4 手算：
- 保护层只输出可行域 [p_min, p_max]（由 arbitrate 的 p_min/p_max 形参承载），不下发 Command；频率支撑层与经济层下发 Command。
- 优先级：频率(2) > 经济(3)，数字越小优先级越高。
- 仲裁：取频率/经济层中最高优先级目标，再 clamp 到保护层可行域内。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Command:
    """一条控制指令（只由频率支撑层与经济层下发）：优先级（数字越小越高）+ 目标值（MW）。"""

    name: str
    priority: int
    target_mw: float

    def __post_init__(self):
        if self.priority < 1:
            raise ValueError(f"优先级必须 ≥ 1，实际 {self.priority}")


def clamp(value: float, lo: float, hi: float) -> float:
    """把 value 限制在 [lo, hi] 内。"""
    if lo > hi:
        raise ValueError(f"lo 不能大于 hi，lo={lo} hi={hi}")
    return max(lo, min(value, hi))


def highest_priority_target(commands: list[Command]) -> float:
    """返回优先级最高（priority 最小）的指令目标值（MW）。"""
    if not commands:
        raise ValueError("指令列表不能为空")
    return min(commands, key=lambda c: c.priority).target_mw


def arbitrate(commands: list[Command], p_min_mw: float, p_max_mw: float) -> float:
    """命令仲裁：取最高优先级目标，再 clamp 到保护层可行域 [p_min, p_max]（MW）。"""
    target = highest_priority_target(commands)
    return clamp(target, p_min_mw, p_max_mw)
