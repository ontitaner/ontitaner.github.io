"""第 14 章一致性测试：并网验收与故障分析（验收判定、三层根因反推），锚定正文 14.2 / 14.3 / 14.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.acceptance import (
    AcceptanceItem,
    all_pass,
    check,
    diagnose,
    report,
)


def test_check_max_pass():
    assert check(AcceptanceItem("频率偏差", 0.2, 0.5, "max")) is True


def test_check_max_fail():
    assert check(AcceptanceItem("频率偏差", 0.8, 0.5, "max")) is False


def test_check_min_pass():
    assert check(AcceptanceItem("SOC下限", 20.0, 20.0, "min")) is True


def test_check_min_fail():
    assert check(AcceptanceItem("SOC下限", 18.0, 20.0, "min")) is False


def test_all_pass():
    items = [
        AcceptanceItem("频率偏差", 0.2, 0.5, "max"),
        AcceptanceItem("电压偏差", 0.3, 0.5, "max"),
        AcceptanceItem("切换时间", 80.0, 100.0, "max"),
        AcceptanceItem("SOC下限", 20.0, 20.0, "min"),
    ]
    assert all_pass(items) is True


def test_all_pass_fail():
    items = [
        AcceptanceItem("频率偏差", 0.8, 0.5, "max"),
    ]
    assert all_pass(items) is False


def test_report():
    items = [AcceptanceItem("频率偏差", 0.2, 0.5, "max")]
    assert report(items) == [("频率偏差", 0.2, 0.5, True)]


def test_diagnose_meter():
    assert diagnose(False, True, True) == "量测"


def test_diagnose_capability():
    assert diagnose(True, False, True) == "能力"


def test_diagnose_config():
    assert diagnose(True, True, False) == "配置"


def test_diagnose_ok():
    assert diagnose(True, True, True) == "无异常"


def test_invalid_direction():
    with pytest.raises(ValueError):
        AcceptanceItem("x", 1.0, 1.0, "eq")
