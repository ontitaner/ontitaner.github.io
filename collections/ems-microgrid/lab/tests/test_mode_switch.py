"""第 02 章一致性测试：运行方式切换判据与同期并列条件，锚定正文 02.3 / 02.4 手算。"""
from __future__ import annotations

import pytest

from ems_lab.mode_switch import (
    DF_MAX_HZ,
    DTHETA_MAX_DEG,
    DU_MAX_KV,
    frequency_trip,
    phase_voltage_diff_pu,
    sync_ok,
    undervoltage_trip,
)

U_SET = 0.7
T_SET = 0.1  # s


def test_undervoltage_instant_sag_no_trip():
    # 0.5 pu 持续 80 ms（< 100 ms）→ 不动作
    assert undervoltage_trip(0.5, U_SET, 0.080, T_SET) is False


def test_undervoltage_permanent_trip():
    # 0.3 pu 持续 500 ms（> 100 ms）→ 动作
    assert undervoltage_trip(0.3, U_SET, 0.500, T_SET) is True


def test_undervoltage_mild_dip_no_trip():
    # 0.8 pu > 0.7 pu，即使持续 2 s 也不动作
    assert undervoltage_trip(0.8, U_SET, 2.0, T_SET) is False


def test_undervoltage_two_step():
    # 2 拍追踪：80 ms 不动作、120 ms 动作
    assert undervoltage_trip(0.5, U_SET, 0.080, T_SET) is False
    assert undervoltage_trip(0.5, U_SET, 0.120, T_SET) is True


def test_frequency_trip():
    # |50.6 − 50| = 0.6 > 0.5 且 250 ms > 200 ms → 动作
    assert frequency_trip(50.6, 50.0, 0.5, 0.250, 0.200) is True
    # 50.4 Hz 未越限 → 不动作
    assert frequency_trip(50.4, 50.0, 0.5, 0.250, 0.200) is False
    # 49.4 Hz 低频越限 → 动作
    assert frequency_trip(49.4, 50.0, 0.5, 0.250, 0.200) is True
    # 越限但持续时间不足 → 不动作
    assert frequency_trip(50.6, 50.0, 0.5, 0.150, 0.200) is False


def test_phase_voltage_diff_10deg():
    # 幅值相等 1 pu、相角差 10° → 2·sin(5°) ≈ 0.1743 pu
    assert phase_voltage_diff_pu(10.0) == pytest.approx(0.1743, abs=1e-4)


def test_phase_voltage_diff_zero_and_general():
    assert phase_voltage_diff_pu(0.0) == pytest.approx(0.0)
    # 幅值不等且相角差为 0 → 幅值差 0.1 pu
    assert phase_voltage_diff_pu(0.0, 1.0, 1.1) == pytest.approx(0.1)


def test_sync_ok():
    # 预同步前 0.3 kV / 0.4 Hz / 20° 全越限 → False
    assert sync_ok(0.3, 0.4, 20.0) is False
    # 预同步后 0.05 kV / 0.1 Hz / 5° 全达标 → True
    assert sync_ok(0.05, 0.1, 5.0) is True
    # 边界值恰好等于允许上限 → True
    assert sync_ok(DU_MAX_KV, DF_MAX_HZ, DTHETA_MAX_DEG) is True
    # 任一条件越限 → False
    assert sync_ok(0.05, 0.1, 15.0) is False
    assert sync_ok(0.2, 0.1, 5.0) is False
    assert sync_ok(0.05, 0.3, 5.0) is False
