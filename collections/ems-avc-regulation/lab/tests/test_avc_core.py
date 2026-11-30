# @AI_GENERATED
"""正文手算与 ems_lab.avc_core 的一致性断言。

运行：python -m pytest lab/tests -q    或    python lab/tests/test_avc_core.py
测试名中的 chNN 对应正文章节。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ems_lab.avc_core import (  # noqa: E402
    AVC_REGIONS, GRID, STATION, AvcState, AvcStateMachine, MultiResourceConfig, PIController,
    allocate_q, assessment_penalty, block_average, build_setpoint_frame, bus35_voltage, calibrate_us,
    capacity_compensation, comm_loss_scenario, deadband_cut, dual_integrator_sim, deadband_shift, droop_steady_error, du_approx,
    energy_compensation, is_frozen, is_spike, limit_cycle_sim, loop_sim, multi_resource_sim,
    opportunity_cost, parse_setpoint, pass_coef, pass_rate, pcc_voltage, pcs_oversize_annual_cost,
    pcs_reactive_loss, pi_loop_eig, pq_priority, pt_ratio_reading, q_capability, q_device_side, q_droop, q_pf,
    q_to_target, response_time_90, reverse_regulation, sensitivity, settle_value, svg_annual_cost,
)


def close(a, b, tol=1e-3):
    return abs(a - b) <= tol


US0 = calibrate_us(40, 0, 1.010)
US1 = calibrate_us(40, 0, 1.025)
S = sensitivity(40, 0, US1)[1]


# ---------------- 01 ----------------
def test_ch01_grid_parameters():
    assert close(GRID.r_pu, 0.00995, 1e-5) and close(GRID.x_pu, 0.0995, 1e-4)
    assert close(STATION.s_total_mva, 55.0)


def test_ch01_v1_reactive_need():
    assert close(q_to_target(40, US1, 1.010), -15.20, 0.01)
    assert close(S, 0.000972, 2e-6)
    assert close(du_approx(0, -15), -0.01493, 1e-4)


def test_ch01_active_power_effect():
    assert close(pcc_voltage(50, 0, US1) - pcc_voltage(0, 0, US1), 0.0037, 1e-4)
    assert close(du_approx(50, 0), 0.0050, 1e-4)
    assert close(pcc_voltage(50, 0, US0) - pcc_voltage(-50, 0, US0), 0.0099, 1e-4)
    assert close(sensitivity(40, 0, US1)[1], 0.0995 / (1.025 * 100), 2e-6)


def test_ch01_four_modes():
    assert close(pcc_voltage(40, -10, US1), 1.0152, 1e-4)
    q = q_pf(40, 0.98, absorb=True)
    assert close(q, -8.12, 0.01) and close(pcc_voltage(40, q, US1), 1.0170, 1e-4)
    q = 0.0
    for _ in range(200):
        q = 0.5 * q + 0.5 * q_droop(pcc_voltage(40, q, US1), 1.010, 1000.0)
    assert close(q, -7.58, 0.01) and close(pcc_voltage(40, q, US1), 1.0176, 1e-4)


def test_ch01_droop_formula():
    assert close(droop_steady_error(0.015, 1000.0, S), 0.00761, 1e-5)


# ---------------- 02 ----------------
def test_ch02_deadband_types():
    assert deadband_cut(0.0015, 0.002) == 0.0 and deadband_shift(0.0015, 0.002) == 0.0
    assert close(deadband_cut(0.003, 0.002), 0.003) and close(deadband_shift(0.003, 0.002), 0.001)
    assert close(deadband_shift(-0.006, 0.002), -0.004)


def test_ch02_pi_table():
    pi = PIController(500, 500, 1.0, -37.7, 37.7)
    r = loop_sim(pi, [lambda q: pcc_voltage(40, q, US1)] * 10, S)
    assert close(r[0]["q_cmd"], -7.5, 0.01) and close(r[1]["u"], 1.01766, 1e-5)
    assert close(r[1]["q_cmd"], -11.33, 0.01) and close(r[3]["q_cmd"], -14.23, 0.01)
    assert abs(r[5]["u"] - 1.010) < 0.001
    # 平移型死区 0.001：电压停在死区边界
    r = loop_sim(PIController(500, 500, 1.0, -37.7, 37.7, db=0.001), [lambda q: pcc_voltage(40, q, US1)] * 40, S)
    assert close(r[-1]["u"], 1.0110, 1e-4) and close(r[-1]["q_act"], -14.20, 0.01)


def test_ch02_stability():
    assert close(pi_loop_eig(500, 500, S), 0.514, 1e-3)
    assert pi_loop_eig(1500, 500, S) > 1.0
    assert close(pi_loop_eig(500, 500, 0.0005), 0.75, 1e-3)


def test_ch02_anti_windup():
    uo = [pcc_voltage(40, 0, US1)] * 20 + [pcc_voltage(40, 0, US0)] * 25
    plain = loop_sim(PIController(500, 500, 1.0, -10, 10), uo, S)
    back = loop_sim(PIController(500, 500, 1.0, -10, 10, kb=1.0), uo, S)
    low = lambda r: sum(1 for x in r[20:] if x["u"] < 1.006)
    assert close(plain[19]["i"], -56.2, 0.1) and low(plain) == 12 and low(back) == 2


def test_ch02_bumpless():
    pi = PIController(500, 500)
    pi.bumpless_init(-12.0, -0.002)
    assert close(pi.step(-0.002)["q"], -12.0)


def test_ch02_pq():
    assert close(q_capability(40, 55), 37.75, 0.01) and close(q_capability(50, 55), 22.91, 0.01)
    assert close(q_capability(50, 50), 0.0)
    p, q = pq_priority(50, -30, 55, "p")
    assert p == 50 and close(q, -22.91, 0.01)
    p, q = pq_priority(50, -30, 55, "q")
    assert q == -30 and close(p, 46.10, 0.01)


# ---------------- 03 ----------------
def test_ch03_allocation():
    res = {"SVG": (-15, 15), "PCS": (-37.75, 37.75)}
    a = allocate_q(-15.2, res, "capacity")
    assert close(a["SVG"], -4.32, 0.01) and close(a["PCS"], -10.88, 0.01)
    b = allocate_q(-25.3, {"PCS": (-22.91, 22.91), "SVG": (-15, 15)}, "priority", ["PCS", "SVG"])
    assert close(b["PCS"], -22.91, 0.01) and close(b["SVG"], -2.39, 0.01)


def test_ch03_time_hierarchy():
    o = multi_resource_sim(US1, US0)
    t = o["t"]
    assert close(settle_value(o["q_pcs"], t, 60), -15.20, 0.01)
    assert abs(settle_value(o["q_svg"], t, 60)) < 0.01
    i = int(round(2.1 / 0.01))
    assert o["q_svg"][i] < -6 and abs(o["q_pcs"][i]) < 0.01
    assert close(o["u"][i], 1.0186, 1e-4)
    assert abs(o["q_svg"][int(round(6.5 / 0.01))]) < 0.01


def test_ch03_reactor_and_release():
    cfg = MultiResourceConfig(p_mw=50, n_reactor=2, oltc=True)
    o = multi_resource_sim(calibrate_us(50, 0, 1.040), calibrate_us(50, 0, 1.010), cfg, t_end=90)
    t = o["t"]
    assert close(min(o["q_pcs"]), -22.91, 0.02)
    t_on = next(t[i] for i, v in enumerate(o["q_reac"]) if v < 0)
    assert close(t_on, 15.0, 0.02)
    assert settle_value(o["q_reac"], t, 60) == -10.0
    assert close(settle_value(o["q_pcs"], t, 60), -20.38, 0.02)
    assert o["tap"][-1] == -1 and close(o["u35"][-1], 0.9756, 1e-3)


def test_ch03_device_side_conversion():
    assert close(q_device_side(40, -15.2), -12.21, 0.01)
    assert close(q_device_side(40, -30.4), -26.28, 0.01)
    q_v2 = q_to_target(50, calibrate_us(50, 0, 1.040), 1.010)
    assert close(q_v2, -30.38, 0.01) and close(q_device_side(50, q_v2), -24.79, 0.01)
    assert q_device_side(50, q_v2) < -q_capability(50, 55)


def test_ch03_bus35_and_oltc():
    assert close(bus35_voltage(1.010, 40, -15.2), 0.987, 1e-3)
    assert close(bus35_voltage(1.010, 40, -30.4), 0.962, 1e-3)
    assert close(bus35_voltage(1.010, 40, -30.4, tap=-1), 0.974, 1e-3)
    cfg = MultiResourceConfig(p_mw=40, oltc=True)
    o = multi_resource_sim(calibrate_us(40, 0, 1.040), US0, cfg, t_end=150)
    assert o["tap"][-1] == -1 and o["u35"][-1] > 0.97


# ---------------- 04 ----------------
def test_ch04_pass_rate_granularity():
    vals = [1.010, 1.016, 1.004, 1.012, 1.015, 1.005, 1.010, 1.010, 1.016, 1.004, 1.010, 1.010]
    assert close(pass_rate(vals, 1.006, 1.014), 0.5)
    assert close(pass_rate(block_average(vals, 3), 1.006, 1.014), 1.0)


def test_ch04_response_time():
    o = multi_resource_sim(US1, US0)
    assert close(response_time_90(o["t"], o["q_total"], 2.0, 0.0, -15.2), 4.54, 0.02)


def test_ch04_spike_frozen_reverse():
    assert is_spike(1.002, 1.080, 1.003) and not is_spike(1.002, 1.080, 1.079)
    assert is_frozen([1.01] * 30, 30) and not is_frozen([1.01] * 29 + [1.011], 30)
    assert reverse_regulation(1.016, 1.010, +2.0, 0.002) and not reverse_regulation(1.016, 1.010, -2.0, 0.002)


# ---------------- 05 ----------------
def test_ch05_regions():
    assert AVC_REGIONS["B"].track_band_pu == 0.004 and AVC_REGIONS["C"].settlement == "energy"


# ---------------- 06 ----------------
def test_ch06_setpoint_frame():
    f = build_setpoint_frame(0x6101, 111.1, ns=7, nr=4)
    assert f.hex(" ").upper() == "68 12 0E 00 08 00 32 01 06 00 01 00 01 61 00 33 33 DE 42 00"
    assert close(parse_setpoint(f), 111.1, 1e-4)


def test_ch06_state_machine():
    sm = AvcStateMachine(freeze_to_local_s=120)
    sm.on(0)
    sm.comm_lost(100, -15.2, 1.010)
    assert sm.state == AvcState.FREEZE and sm.q_output(0) == -15.2
    sm.tick(219)
    assert sm.state == AvcState.FREEZE
    sm.tick(220)
    assert sm.state == AvcState.LOCAL and close(sm.q_output(0, 1.010), -15.2)
    sm.comm_back(400)
    assert sm.state == AvcState.REMOTE
    # 测量无效：超时转闭锁，不进本地自治
    sm2 = AvcStateMachine()
    sm2.on(0)
    sm2.meas_invalid(10, -15.2)
    sm2.tick(130)
    assert sm2.state == AvcState.BLOCK
    sm2.reset(200, comm_ok=True, target_ok=True)
    assert sm2.state == AvcState.REMOTE and sm2.freeze_q is None


def test_ch06_comm_loss_scenario():
    o = comm_loss_scenario(US1, calibrate_us(40, 0, 1.030))
    assert close(o["q"][150], -15.20, 0.01) and close(o["q"][221], -15.20, 0.01)
    assert close(o["q"][350], -16.56, 0.01) and close(o["u"][350], 1.0137, 1e-4)
    assert abs(o["q"][401] - o["q"][399]) < 0.01
    assert close(o["q"][-1], -20.27, 0.01) and close(o["u"][-1], 1.010, 1e-4)


# ---------------- 07 ----------------
def test_ch07_compensation():
    assert close(capacity_compensation(37.9, 720 * 0.99, 3.0, 1.0), 81045.36, 0.01)
    assert close(pass_coef(0.985), 0.95) and close(assessment_penalty(0.985), 1500.0)
    assert close(energy_compensation(5000, 1.5, 1.0), 7500.0)


# ---------------- 07b ----------------
def test_ch07b_costs():
    svg = svg_annual_cost(15)
    assert close(svg["total"], 536693, 1) and close(svg["loss_cost"], 315360, 1)
    assert close(pcs_oversize_annual_cost(5)["total"], 84722, 1)
    oc50 = opportunity_cost(50, 15, [(50, 300), (48, 200)], 300)
    assert close(oc50["p_cap"], 47.70, 0.01) and close(oc50["cost"], 225456, 1)
    assert opportunity_cost(55, 15, [(50, 300), (48, 200)], 300)["cost"] == 0
    assert close(pcs_reactive_loss(15, 2000), 90000)


# ---------------- 08 ----------------
def test_ch08_target_step_with_deadband():
    for db, q_end, u_end in ((0.0, -4.04, 1.0060), (0.001, -3.03, 1.0070)):
        pi = PIController(500, 500, 1.0, -37.7, 37.7, db=db)
        q, qs, us = 0.0, [], []
        for _ in range(20):
            u = pcc_voltage(40, q, US0)
            qs.append(q)
            us.append(u)
            q = pi.step(1.006 - u)["q"]
        assert close(qs[-1], q_end, 0.01) and close(us[-1], u_end, 1e-4)
        assert next(k for k, v in enumerate(qs) if v <= 0.9 * qs[-1]) == 4


# ---------------- 09 ----------------
def test_ch09_pt_ratio():
    assert close(pt_ratio_reading(113.3, 1100, 1000), 103.0, 0.01)


def test_ch09_pcs_internal_limit():
    import math
    ql = 40 * math.tan(math.acos(0.95))
    r = loop_sim(PIController(500, 500, 1.0, -37.7, 37.7), [lambda q: pcc_voltage(40, q, US1)] * 60, S,
                 q_lim_actual=(-ql, ql))
    assert close(ql, 13.15, 0.01) and close(r[-1]["u"], 1.0121, 1e-4)
    assert close(r[30]["i"], -41.0, 0.1) and close(r[-1]["i"], -70.8, 0.1)
    assert next(x["k"] for x in r if x["q_cmd"] <= -37.69) == 26
    rb = loop_sim(PIController(500, 500, 1.0, -37.7, 37.7, kb=1.0), [lambda q: pcc_voltage(40, q, US1)] * 60, S,
                  q_lim_actual=(-ql, ql))
    assert close(rb[-1]["i"], -37.7, 0.1)


def test_ch09_dual_integrators():
    h = dual_integrator_sim(US1)
    assert close(h[5][1], 1.0114, 1e-4) and close(h[60][2], -20.1, 0.1) and close(h[60][3], 6.3, 0.1)
    assert next(x[0] for x in h if x[3] >= 15.0) == 107
    assert close(h[200][2], -29.2, 0.1) and close(h[200][1], 1.011, 1e-4)
    h1 = dual_integrator_sim(US1, target_svg=1.011)
    assert close(h1[-1][2], -8.9, 0.1) and close(h1[-1][3], -5.3, 0.1)
    assert close(pcc_voltage(40, 37.7, calibrate_us(40, 0, 1.030)), 1.0653, 1e-4)


def test_ch09_limit_cycle():
    assert limit_cycle_sim(0.003, "cut")["toggles"] >= 30
    assert limit_cycle_sim(0.003, "cut", hysteresis=0.002)["toggles"] <= 2


if __name__ == "__main__":
    import traceback
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS {t.__name__}")
        except Exception:
            failed += 1
            print(f"  FAIL {t.__name__}")
            traceback.print_exc()
    print(f"\n{len(tests) - failed}/{len(tests)} 通过")
    sys.exit(1 if failed else 0)
# @AI_GENERATED: end
