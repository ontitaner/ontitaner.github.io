"""第 13 章一致性测试：微网协调控制策略实现（命令仲裁），锚定正文 13.2 / 13.3 / 13.4 手算。

保护层只输出可行域 [p_min, p_max]，不下发 Command；Command 只来自频率支撑层与经济层。
"""
from __future__ import annotations

import pytest

from ems_lab.coord import Command, arbitrate, clamp, highest_priority_target


def test_highest_priority():
    cmds = [Command("经济调度", 3, 5.0), Command("频率支撑", 2, 8.0)]
    # 优先级最小的是频率支撑（2 < 3）→ +8
    assert highest_priority_target(cmds) == pytest.approx(8.0)


def test_arbitrate_soc_normal():
    cmds = [Command("频率支撑", 2, 8.0), Command("经济调度", 3, 5.0)]
    # 频率优先 +8，限幅 [-20, 20] 不限制 → 8
    assert arbitrate(cmds, -20.0, 20.0) == pytest.approx(8.0)


def test_arbitrate_soc_low():
    cmds = [Command("频率支撑", 2, 8.0), Command("经济调度", 3, 5.0)]
    # 频率优先 +8，但保护限幅 [-20, 0] 禁放 → 0
    assert arbitrate(cmds, -20.0, 0.0) == pytest.approx(0.0)


def test_arbitrate_protection_clamps_econ():
    cmds = [Command("经济调度", 3, 5.0)]
    # 只有经济指令，但保护可行域上限 0 → 0
    assert arbitrate(cmds, -20.0, 0.0) == pytest.approx(0.0)


def test_arbitrate_protection_lower_bound():
    # 保护层下限 -5 MW（如充电功率受限），经济目标 -10 MW → 被向下限幅到 -5
    cmds = [Command("经济调度", 3, -10.0)]
    assert arbitrate(cmds, -5.0, 20.0) == pytest.approx(-5.0)


def test_arbitrate_protection_feasible_region_from_soc():
    # 正文 13.3：SOC 过低时保护层把可行域收紧为 [-20, 0] → +8 被 clamp 到 0
    cmds = [Command("经济调度", 3, 5.0), Command("频率支撑", 2, 8.0)]
    assert arbitrate(cmds, -20.0, 0.0) == pytest.approx(0.0)


def test_clamp():
    assert clamp(8.0, -20.0, 20.0) == pytest.approx(8.0)
    assert clamp(8.0, -20.0, 0.0) == pytest.approx(0.0)
    assert clamp(-30.0, -20.0, 20.0) == pytest.approx(-20.0)
    assert clamp(-30.0, -5.0, 20.0) == pytest.approx(-5.0)


def test_invalid_command():
    with pytest.raises(ValueError):
        Command("x", 0, 1.0)


def test_invalid_arbitrate():
    with pytest.raises(ValueError):
        arbitrate([], -20.0, 20.0)
    with pytest.raises(ValueError):
        clamp(0.0, 20.0, -20.0)