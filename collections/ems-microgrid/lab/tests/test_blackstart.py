"""第 12 章一致性测试：黑启动与负荷分级恢复（分级分批带载），锚定正文 12.2 / 12.3 / 12.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.blackstart import (
    BlackStartConfig,
    cumulative_load,
    restore_plan,
    split_batch,
)


def test_split_batch_fits():
    # 3 ≤ 5 → 一批 [3]
    assert split_batch(3.0, 5.0) == pytest.approx([3.0])


def test_split_batch_exact():
    # 5 ≤ 5 → 一批 [5]
    assert split_batch(5.0, 5.0) == pytest.approx([5.0])


def test_split_batch_split():
    # 7 > 5 → [5, 2]
    assert split_batch(7.0, 5.0) == pytest.approx([5.0, 2.0])


def test_split_batch_zero():
    # 0 负荷 → 空批次
    assert split_batch(0.0, 5.0) == []


def test_restore_plan():
    # 3 + 5 + 7 = [3] + [5] + [5, 2] = [3, 5, 5, 2]
    assert restore_plan(3.0, 5.0, 7.0, 5.0) == pytest.approx([3.0, 5.0, 5.0, 2.0])


def test_cumulative_load():
    assert cumulative_load([3.0, 5.0, 5.0, 2.0]) == pytest.approx([3.0, 8.0, 13.0, 15.0])


def test_total_equals_sum():
    plan = restore_plan(3.0, 5.0, 7.0, 5.0)
    assert sum(plan) == pytest.approx(15.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        BlackStartConfig(l1_mw=-1.0)
    with pytest.raises(ValueError):
        BlackStartConfig(step_max_mw=0.0)


def test_invalid_split():
    with pytest.raises(ValueError):
        split_batch(-1.0, 5.0)
    with pytest.raises(ValueError):
        split_batch(3.0, 0.0)
