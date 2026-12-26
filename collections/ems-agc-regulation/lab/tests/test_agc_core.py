# @AI_GENERATED
"""正文手算与 ems_lab.agc_core 的一致性断言。

运行：python -m pytest lab/tests -q    或    python lab/tests/test_agc_core.py
测试名中的 chNN 对应正文章节。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ems_lab.agc_core import (  # noqa: E402
    A1_K2_STAGES, AgcState, AgcStateMachine, M1_SEG_S, MAIN_RULE, PfrAgcCoordinator,
    REGIONS, STATION, Unit, accept_target, allocate, analyze_segment, availability,
    b_from_nerc, build_setpoint_frame, capacity_revenue, check_104_params, clear_market,
    day_segments, deadband_upper_limit, decode_qds, degradation_cost, energy_flow,
    k1_index, k2_budget, k2_index, k3_index, kp_combine, kp_weighted_by_depth,
    mileage_revenue, mode_signal, parse_i_frame, pn_per_min_to_mw_s, ramp_chain,
    ramp_step, ramp_time_s, region_indices, simulate_step, supplement, two_area_event,
    u_frame, unit_limits, validate_target, ace, arbitrage_day, month_economics,
    pcs_active_limit_mw, pfr_delta_mw, reserve_adjusted_range, investment_metrics,
    A0_AREA_OTHER, A0_AREA_SELF, AreaModel, moving_average, soc_allocation_sim, two_area_sim,
)

ETA = math.sqrt(0.88)


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def a1_segment():
    return analyze_segment(simulate_step(40.0, 70.0), 0.0, 40.0, 70.0)


def a2_units():
    return [Unit("U1", 0.60, 10.0), Unit("U2", 0.55, 10.0),
            Unit("U3", 0.40, 10.0), Unit("U4", 0.15, 10.0)]


# ---------------- 01 ----------------
def test_ch01_two_area_fault_in_self():
    df, tie = two_area_event(1000, 5000, 600, fault_in_self=True)
    assert close(df, -0.10) and close(tie, -500.0)
    assert close(ace(tie, 1000, df), -600.0)


def test_ch01_two_area_fault_in_neighbor():
    df, tie = two_area_event(1000, 5000, 600, fault_in_self=False)
    assert close(tie, 100.0)
    assert close(ace(tie, 1000, df), 0.0)


def test_ch01_bias_mismatch():
    df, tie = two_area_event(1000, 5000, 600, fault_in_self=False)
    assert close(ace(tie, 1500, df), -50.0)   # 过偏置：非故障区多发
    assert close(ace(tie, 500, df), 50.0)     # 欠偏置：非故障区反向减发


def test_ch01_modes():
    df, tie = two_area_event(1000, 5000, 600, fault_in_self=False)
    assert close(mode_signal("FFC", tie, 1000, df), -100.0)
    assert close(mode_signal("FTC", tie, 1000, df), 100.0)
    assert close(mode_signal("TBC", tie, 1000, df), 0.0)
    df, tie = two_area_event(1000, 5000, 600, fault_in_self=True)
    assert close(mode_signal("FFC", tie, 1000, df), -100.0)
    assert close(mode_signal("FTC", tie, 1000, df), -500.0)


def test_ch01_nerc_conversion():
    assert close(b_from_nerc(-100.0), 1000.0)


# ---------------- 02 ----------------
def test_ch02_rate_conversion():
    assert close(pn_per_min_to_mw_s(1.0), 100.0 / 60.0)


def test_ch02_ramp_chain_bottleneck_moves():
    v_n = pn_per_min_to_mw_s(1.0)
    r = ramp_chain({"PCS": 0.8, "EMS": 1.0, "分配": 1.2}, v_n)
    assert r["bottleneck"] == "PCS" and close(r["effective_mw_s"], 0.8) and not r["pass"]
    r = ramp_chain({"PCS": 2.0, "EMS": 1.0, "分配": 1.2}, v_n)
    assert r["bottleneck"] == "EMS"
    r = ramp_chain({"PCS": 2.0, "EMS": 2.0, "分配": 2.0}, v_n)
    assert r["pass"] and close(r["target_mw_s"], 2.0)


def test_ch02_ramp_time_a1():
    assert close(ramp_time_s(30.0, 2.0), 15.0)


def test_ch02_deadband_accumulates():
    tgt = 70.0
    seq = [70.2, 70.4, 70.2]
    accepted = []
    for p in seq:
        if accept_target(p, tgt, 0.3):
            tgt = p
        accepted.append(tgt)
    assert accepted == [70.0, 70.4, 70.4]
    assert accept_target(70.3, 70.0, 0.3)   # 等于死区：更新


def test_ch02_deadband_limit():
    assert close(deadband_upper_limit(1.0, 1.0), 0.3)
    assert close(deadband_upper_limit(0.4, 1.0), 0.2)


def test_ch02_trajectory_does_not_rewrite_target():
    p = 40.0
    for _ in range(4):
        p = ramp_step(p, 70.0, 2.0, 1.0)
    assert close(p, 48.0)


# ---------------- 03 ----------------
def test_ch03_unit_limits():
    lim = {u.name: unit_limits(u) for u in a2_units()}
    assert close(lim["U4"][1], 10.0) and close(lim["U4"][0], -25.0)
    assert close(lim["U1"][1], 25.0)


def test_ch03_allocate_available_a1():
    r = allocate(a2_units(), 70.0, "available")
    assert r["setpoints"] == {"U1": 20.0, "U2": 20.0, "U3": 20.0, "U4": 10.0}
    assert close(r["shortfall"], 0.0)


def test_ch03_allocate_capacity_water_fill():
    r = allocate(a2_units(), 70.0, "capacity")
    assert r["setpoints"] == {"U1": 20.0, "U2": 20.0, "U3": 20.0, "U4": 10.0}


def test_ch03_allocate_soc():
    r = allocate(a2_units(), 70.0, "soc")
    sp = r["setpoints"]
    assert close(sp["U1"], 22.0) and close(sp["U2"], 20.8) and close(sp["U3"], 17.2)


def test_ch03_allocate_charging_uses_negative_range():
    r = allocate(a2_units(), -20.0, "available")
    assert all(close(v, -5.0) for v in r["setpoints"].values())


def test_ch03_supplement():
    units = a2_units()
    sp = allocate(units, 70.0)["setpoints"]
    act = dict(sp)
    act["U2"] = 15.0
    new = supplement(units, sp, act)
    assert new == {"U1": 22.5, "U2": 15.0, "U3": 22.5, "U4": 10.0}


def test_ch03_shortfall_when_no_room():
    units = [Unit("U1", 0.15, 10.0), Unit("U2", 0.15, 10.0)]
    r = allocate(units, 30.0)
    assert close(r["shortfall"], 10.0)


def test_ch03_pq_bms_temp_soh_limits():
    assert close(pcs_active_limit_mw(25.0, 15.0), 20.0)
    assert close(pcs_active_limit_mw(25.0, 20.0), 15.0)
    u = Unit("U1", 0.60, 10.0, q_mvar=15.0, s_mva=25.0, bms_limit_mw=18.0,
             charge_limit_mw=15.0, temp_derate=0.9, soh=0.9)
    p_min, p_max = unit_limits(u)
    assert close(p_max, 16.2) and close(p_min, -13.5)
    low = Unit("U1", 0.12, 0.0, soh=0.8)
    assert close(unit_limits(low)[1], 3.2)   # (0.12−0.10)×50×0.8/0.25 = 3.2


# ---------------- 04 ----------------
def test_ch04_a1_segment():
    s = a1_segment()
    assert close(s.t_resp_s, 1.3) and close(s.t_enter_s, 15.3)
    assert close(s.v_mw_s, 2.0) and close(s.dp_mw, 0.15) and close(s.depth_mw, 30.15)


def test_ch04_a1_indices_product():
    k = region_indices(a1_segment(), MAIN_RULE)
    assert close(k["K1"], 1.2) and close(k["K2"], 1 - 1.3 / 30) and close(k["K3"], 0.85)
    assert close(k["Kp"], 0.9758, 1e-4)


def test_ch04_weighted_form():
    assert close(kp_combine(1.2, 1 - 1.3 / 30, 0.85, "weighted"), 1.0517, 1e-4)


def test_ch04_k2_budget():
    assert close(k2_budget(A1_K2_STAGES), 1.3)


def test_ch04_no_response_scores_zero():
    flat = [(i * 0.1, 40.0) for i in range(600)]
    s = analyze_segment(flat, 0.0, 40.0, 41.0)
    assert s.t_resp_s is None
    assert region_indices(s)["Kp"] == 0.0


def test_ch04_k1_cap_and_k2_floor():
    assert close(k1_index(20.0), 5.0)
    assert k2_index(45.0) == 0.0
    assert close(k3_index(0.3), 0.7)


# ---------------- 05 ----------------
def test_ch05_regions():
    s = a1_segment()
    a = region_indices(s, REGIONS["A"])
    c = region_indices(s, REGIONS["C"])
    assert close(a["Kp"], 1.0696, 1e-4) and close(c["K1"], 0.8) and close(c["Kp"], 0.6505, 1e-4)
    s3 = analyze_segment(simulate_step(40.0, 70.0, ramp_mw_s=3.0), 0.0, 40.0, 70.0)
    assert close(region_indices(s3, REGIONS["C"])["K1"], 1.2)


def test_ch05_market_kp_and_price_caps():
    assert close(REGIONS["C"].kp_max, 2.0) and close(REGIONS["C"].mileage_price_cap, 15.0)
    fast = analyze_segment(simulate_step(40.0, 70.0, ramp_mw_s=8.0), 0.0, 40.0, 70.0)
    assert close(region_indices(fast, REGIONS["C"])["Kp"], 2.0)
    uncapped = clear_market([("A", 30, 3, 100), ("B", 12, 1, 100)], 50)
    capped = clear_market([("A", 30, 3, 100), ("B", 12, 1, 100)], 50, kp_max=2.0)
    assert close(uncapped["clearing_price"], 10.0) and uncapped["order"][0] == "A"
    assert capped["order"] == ["B", "A"] and close(capped["clearing_price"], 12.0)
    price_capped = clear_market([("A", 40, 1, 100), ("B", 50, 1, 100)], 150, price_cap=15.0)
    assert close(price_capped["clearing_price"], 15.0)
    assert close(price_capped["unit_price"]["A"], 15.0)


# ---------------- 06 ----------------
def test_ch06_setpoint_frame():
    f = build_setpoint_frame(0x6001, 70.0, ca=1, ns=5, nr=3)
    assert f.hex(" ").upper() == "68 12 0A 00 06 00 32 01 06 00 01 00 01 60 00 00 00 8C 42 00"
    p = parse_i_frame(f)
    assert p["type_id"] == 50 and p["cot"] == 6 and close(p["value"], 70.0) and not p["select"]


def test_ch06_confirmation_frames():
    pos = parse_i_frame(build_setpoint_frame(0x6001, 70.0, ns=3, nr=6, cot=7))
    neg = parse_i_frame(build_setpoint_frame(0x6001, 70.0, ns=3, nr=6, cot=7, negative=True))
    assert pos["cot"] == 7 and not pos["negative"] and neg["negative"]


def test_ch06_u_frames_and_qds():
    assert u_frame("STARTDT_ACT").hex(" ").upper() == "68 04 07 00 00 00"
    assert u_frame("TESTFR_CON").hex(" ").upper() == "68 04 83 00 00 00"
    assert decode_qds(0x00)["usable"] and not decode_qds(0x80)["usable"]


def test_ch06_timer_constraints():
    assert check_104_params(30, 15, 10, 20, 12, 8) == []
    assert "t2 应小于 t1" in check_104_params(30, 15, 20, 20, 12, 8)


def test_ch06_validate_target():
    assert not validate_target(130.0, -100, 100, -100, 75)["accept"]
    r = validate_target(80.0, -100, 100, -100, 75)
    assert r["accept"] and r["target"] == 75 and r["reason"] == "截断到可调范围"


def test_ch06_pfr_agc_coordination():
    c = PfrAgcCoordinator(unlock_delay_s=10.0)
    out = [c.update(0, 70, 0.0, False, -100, 100)["p_total"],
           c.update(10, 70, 4.0, True, -100, 100)["p_total"],
           c.update(12, 65, 4.0, True, -100, 100),
           c.update(16, 75, 4.0, True, -100, 100)["p_total"],
           c.update(30, 75, 0.0, False, -100, 100)["p_total"],
           c.update(32, 72, 0.0, False, -100, 100),
           c.update(41, 72, 0.0, False, -100, 100)["p_total"]]
    assert out[0] == 70 and out[1] == 74
    assert out[2]["blocked"] and out[2]["p_total"] == 74
    assert out[3] == 79 and out[4] == 75
    assert out[5]["blocked"] and out[5]["p_total"] == 75
    assert out[6] == 72


def test_ch06_pfr_priority_at_limit():
    c = PfrAgcCoordinator()
    c.update(0, 98, 0.0, False, -100, 100)
    r = c.update(1, 98, 4.0, True, -100, 100)
    assert r["p_total"] == 100


def test_ch06_pfr_calculation_and_reserve():
    assert close(pfr_delta_mw(-0.07, 100.0, 1.85, 0.033, 10.0, 10.0), 4.0, 1e-6)
    assert pfr_delta_mw(-0.02, 100.0, 5.0, 0.033) == 0.0
    assert close(pfr_delta_mw(-0.50, 100.0, 5.0, 0.033, reserve_up_mw=4.0), 4.0)
    assert close(pfr_delta_mw(0.07, 100.0, 1.85, 0.033, reserve_down_mw=10.0), -4.0, 1e-6)
    r = reserve_adjusted_range(-100.0, 100.0, 4.0, 4.0)
    assert close(r["p_min"], -96.0) and close(r["p_max"], 96.0) and r["feasible"]


def test_ch06_state_machine():
    sm = AgcStateMachine()
    for e in ("remote_on", "reached", "comm_lost", "cmd_valid", "reached", "fault", "reset",
              "cmd_valid", "reached"):
        sm.fire(e)
    assert sm.state == AgcState.ON and sm.in_service
    sm.fire("to_local")
    assert sm.state == AgcState.OFF
    sm.fire("remote_on")
    assert sm.state == AgcState.OFF   # 就地状态下远方投入无效


def test_ch06_daily_link_drops():
    assert close(availability(43200, 5 * 30 * 30 / 60), 0.998264, 1e-6)


# ---------------- 07 ----------------
def test_ch07_availability_fault():
    a = availability(43200, 600 + 240 + 30)
    assert close(a, 0.979861, 1e-6) and a < 0.98


def test_ch07_a1_revenue():
    s = a1_segment()
    kp = region_indices(s)["Kp"]
    assert close(mileage_revenue(s.depth_mw, kp, 6.0), 176.52, 0.01)


def test_ch07_capacity_mode():
    assert close(capacity_revenue(100, 720 * 0.99, 1.0, 1.0696, 0.8), 71280.0)
    assert capacity_revenue(100, 720, 1.0, 0.75, 0.8) == 0.0


def test_ch07_month_m1():
    segs = day_segments()
    assert len(segs) == int(86400 / M1_SEG_S) == 240
    d_day = sum(x["res"].depth_mw for x in segs)
    kp = kp_weighted_by_depth([(x["res"].depth_mw, region_indices(x["res"])["Kp"]) for x in segs])
    assert close(d_day, 2880.0, 1e-6) and close(kp, 0.9758, 1e-4)
    assert close(mileage_revenue(d_day * 30, kp, 6.0), 505854.7, 1.0)


def test_ch07_k3_sensitivity():
    k1, k2 = 1.2, 1 - 1.3 / 30
    assert close(kp_combine(k1, k2, k3_index(0.5)), 0.574, 1e-3)


# ---------------- 07b ----------------
def _m1_day_trace():
    segs = day_segments()
    full, off = [], 0.0
    for x in segs:
        full += [(t + off, p) for t, p in x["trace"][:-1]]
        off += M1_SEG_S
    full.append((off, segs[-1]["trace"][-1][1]))
    return full


def test_ch07b_energy_and_costs():
    e = energy_flow(_m1_day_trace(), ETA)
    assert close(e["discharge_mwh"], 73.25, 0.01) and close(e["charge_mwh"], 69.55, 0.01)
    assert close(e["battery_delta_mwh"], -12.84, 0.01)
    assert close(degradation_cost(e["discharge_mwh"] * 30, 200, 1.2e8, 8000), 164813.6, 1.0)


def test_ch08_zero_crossing_pause():
    s = analyze_segment(simulate_step(10.0, -10.0, zero_pause_s=2.0), 0.0, 10.0, -10.0)
    assert close(s.t_resp_s, 1.3) and close(s.v_mw_s, 18.0 / 11.0, 1e-4)
    assert close(region_indices(s)["K1"], 0.9818, 1e-4)


def test_ch07b_month_economics():
    m = month_economics()
    assert close(m["net"], 251142.8, 1.0) and close(m["breakeven_price"], 3.02, 0.01)
    assert close(arbitrage_day(160, 476.634, 300) * 30, m["net"], 50.0)
    assert close(m["annual_net"], m["net"] * 12, 1.0)
    assert close(m["roi"], m["annual_net"] / 1.2e8, 1e-9)
    assert close(m["payback_years"], 1.2e8 / m["annual_net"], 1e-6)
    assert m["irr"] is not None and m["irr"] < 0


def test_ch07b_investment_metrics_and_aux():
    inv = investment_metrics(251142.8, 1.2e8, years=15)
    assert close(inv["roi"], 0.02511, 1e-4) and close(inv["payback_years"], 39.82, 0.02)
    assert inv["irr"] is not None and inv["irr"] < 0
    # 0.3 MW 辅助用电、300 元/MWh：0.3×24×30×300 = 64 800 元/月
    assert close(0.3 * 24 * 30 * 300, 64800.0)
    assert close(251142.8 - 64800.0 - 100000.0, 86342.8, 1e-6)


def test_ch07b_market_clearing():
    r = clear_market([("本站", 8.0, 0.976, 100), ("火电甲", 5.0, 0.5, 100),
                      ("储能乙", 9.0, 0.95, 100), ("火电丙", 4.0, 0.35, 100)], 250)
    assert r["order"] == ["本站", "储能乙", "火电甲", "火电丙"]
    assert close(r["clearing_price"], 10.0) and close(r["unit_price"]["本站"], 9.76)


# ---------------- 扩展仿真（配图） ----------------
def _area_run(fault, mode):
    import statistics
    a1 = AreaModel(**A0_AREA_SELF, mode=mode)
    a2 = AreaModel(**A0_AREA_OTHER)
    r = two_area_sim(a1, a2, 600.0, fault, t_end_s=300.0, t_agc_start_s=40.0)
    w = [i for i, t in enumerate(r["t"]) if 30 <= t < 40]
    qs = {k: statistics.mean(r[k][i] for i in w) for k in ("df1", "tie", "ace1")}
    return r, qs


def test_ch01_dynamic_matches_quasi_static():
    r, qs = _area_run(True, "TBC")
    assert abs(qs["df1"] + 0.10) < 0.005 and abs(qs["tie"] + 500) < 10 and abs(qs["ace1"] + 600) < 10
    assert abs(r["agc1"][-1] - 600) < 1 and abs(r["df1"][-1]) < 1e-3
    r, qs = _area_run(False, "TBC")
    assert abs(qs["ace1"]) < 10 and abs(r["agc2"][-1] - 600) < 1


def test_ch01_dynamic_modes_neighbor_fault():
    peaks = {m: max(_area_run(False, m)[0]["agc1"], key=abs) for m in ("TBC", "FFC", "FTC")}
    assert abs(peaks["TBC"]) < 10 and peaks["FFC"] > 50 and peaks["FTC"] < -30


def test_ch03_soc_sim_incremental_vs_absolute():
    seq = [5.0, -3.0, 7.0, -9.0] * 60
    inc = soc_allocation_sim([0.60, 0.55, 0.40, 0.15], seq, 0.1, "soc", "incremental")
    ab = soc_allocation_sim([0.60, 0.55, 0.40, 0.15], seq, 0.1, "soc", "absolute")
    spread = lambda r: max(h[-1] for h in r["soc"].values()) - min(h[-1] for h in r["soc"].values())
    assert sum(inc["circulation"]) / len(seq) > 5.0 and max(ab["circulation"]) < 1e-9
    assert spread(ab) < 0.07 < spread(inc)


def test_ch04_granularity_60s_average():
    tr = simulate_step(40.0, 70.0, t_end_s=130.0)
    s = analyze_segment(moving_average(tr, 60.0), 0.0, 40.0, 70.0)
    assert close(s.t_resp_s, 2.3, 0.05) and s.v_mw_s < 0.5
    assert region_indices(s)["Kp"] < 0.25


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
