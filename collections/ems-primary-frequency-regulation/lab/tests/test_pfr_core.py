# @AI_GENERATED
"""正文手算与 ems_lab.pfr_core 的一致性断言。

运行：python -m pytest lab/tests -q
测试名中的 chNN 对应正文章节。
"""
from __future__ import annotations

import math
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ems_lab.pfr_core import (  # noqa: E402
    CHAIN_EMS, CHAIN_LOCAL, CHAIN_SLOW, FN, GRID, MAIN, REGIONS, STATION, PfrState, allocate_by_soc,
    annual_throughput_mwh, assess, capability, compose_setpoint, cycle_cost_yuan, deadband, energy_reserve_mwh,
    event_window, freq_event_f1, freq_step, frozen_scenario, integral_mwh, k_droop, limit_points,
    loss_cost_yuan, pfr_room, pfr_soc_band, pfr_target, rocof_initial, run_event, simulate_chain,
    simulate_grid, step_metrics,
)


def close(a, b, tol=1e-3):
    return abs(a - b) <= tol


T1, F1 = freq_event_f1()


def s1_metrics(chain, rule=MAIN):
    ts, fs = freq_step(49.90)
    target = [pfr_target(x, rule) for x in fs]
    return step_metrics(ts, simulate_chain(target, 0.01, chain), 1.0, pfr_target(49.90, rule), rule.settle_band * 100)


# ---------------- 01 ----------------
def test_ch01_grid_event():
    assert close(rocof_initial(100.0), -0.10, 1e-9)
    assert close(GRID.k_gov, 1000.0) and close(GRID.d_mw_per_hz, 100.0)
    g = simulate_grid(100.0)
    fmin = min(g["f"])
    assert close(fmin, 49.737, 1e-3) and close(g["t"][g["f"].index(fmin)], 6.3, 0.05)
    assert close(g["f"][-1], 50 - 133 / 1100, 1e-3)


def test_ch01_storage_effect():
    g = simulate_grid(100.0, es_k=100.0, es_limit_mw=10.0, es_delay_s=0.2, es_tau_s=0.1)
    assert close(min(g["f"]), 49.767, 1e-3)
    assert close(g["f"][-1], 50 - 136 / 1200, 1e-3) and close(g["pes"][-1], 8.33, 0.01)


# ---------------- 02 ----------------
def test_ch02_deadband_and_droop():
    cut = replace(MAIN, mode="cut")
    for f, p_shift, p_cut in ((49.98, 0, 0), (49.96, 1.0, 4.0), (49.90, 7.0, 10.0), (49.87, 10.0, 10.0),
                              (50.10, -7.0, -10.0)):
        assert close(pfr_target(f), p_shift, 1e-6) and close(pfr_target(f, cut), p_cut, 1e-6)
    assert deadband(-0.02, 0.03) == 0.0


def test_ch02_s1_and_limit_points():
    assert close(k_droop(100, 0.02), 100.0)
    lo, hi = limit_points()
    assert close(lo, 49.87) and close(hi, 50.13)
    assert close(limit_points(replace(MAIN, mode="cut"))[0], 49.90)
    assert close(pfr_target(49.90, pn_mw=120), 8.4, 1e-6)


# ---------------- 03 ----------------
def test_ch03_energy_reserve():
    assert close(energy_reserve_mwh(10, 900), 2.632, 1e-3)
    assert close(energy_reserve_mwh(10, 900, discharge=False), 2.375, 1e-6)
    lo, hi = pfr_soc_band()
    assert close(lo, 0.1132, 1e-4) and close(hi, 0.8881, 1e-4)
    lo, hi = pfr_soc_band(hold_s=1800)
    assert close(lo, 0.1263, 1e-4) and close(hi, 0.8763, 1e-4)


def test_ch03_room():
    assert close(pfr_room(0.5)[0], 10.0) and close(pfr_room(0.11)[0], 7.6, 1e-6)
    assert close(pfr_room(0.105)[0], 3.8, 1e-6) and pfr_room(0.10)[0] == 0.0
    assert close(capability(95, 0.5)[0], 5.0)


def test_ch03_compose():
    c = compose_setpoint(95, 7.0, 0.5)
    assert close(c["dp_exec"], 7.0) and close(c["agc_eff"], 93.0) and close(c["p_cmd"], 100.0)
    c = compose_setpoint(-98, -7.0, 0.5)
    assert close(c["p_cmd"], -100.0) and close(c["agc_eff"], -93.0)
    c = compose_setpoint(0, 7.0, 0.10)
    assert c["p_cmd"] == 0.0 and close(c["pfr_cut"], 7.0)


def test_ch03_allocation():
    up = allocate_by_soc(7.0, [0.3, 0.5, 0.6, 0.8], 25)
    dn = allocate_by_soc(-7.0, [0.3, 0.5, 0.6, 0.8], 25)
    assert [round(x, 2) for x in up] == [0.78, 1.56, 1.94, 2.72] and close(sum(up), 7.0)
    assert [round(x, 2) for x in dn] == [-3.0, -2.0, -1.5, -0.5]


def test_ch03_recovery_energy():
    e_batt = 9 * 0.25 / STATION.eta_d
    assert close(e_batt / STATION.e_mwh, 0.01184, 1e-5)
    assert close(e_batt / STATION.eta_c / 2 * 60, 74.8, 0.1)


# ---------------- 04 ----------------
def test_ch04_step_metrics():
    m = s1_metrics(CHAIN_LOCAL)
    assert close(m["t_lag"], 0.21, 0.011) and close(m["t_rise"], 0.43, 0.011) and close(m["t_settle"], 0.39, 0.011)
    m = s1_metrics(CHAIN_EMS)
    assert close(CHAIN_EMS.delay_s, 1.10, 1e-9) and close(m["t_lag"], 1.11, 0.011) and m["t_lag"] > MAIN.t_lag_max_s
    m = s1_metrics(CHAIN_SLOW)
    assert close(m["t_rise"], 3.35, 0.011) and m["t_rise"] > MAIN.t_rise_max_s


def test_ch04_speed_effects():
    for chain, ratio in ((CHAIN_LOCAL, 0.996), (CHAIN_EMS, 0.980), (CHAIN_SLOW, 0.961)):
        assert close(run_event(T1, F1, chain)["assess"]["ratio"], ratio, 1e-3)
    nadir = lambda d, tau: min(simulate_grid(100.0, es_k=100.0, es_limit_mw=10.0, es_delay_s=d, es_tau_s=tau)["f"])
    assert close(nadir(1.1, 0.15), 49.762, 1e-3) and close(nadir(3.0, 0.15), 49.746, 1e-3)


# ---------------- 05 ----------------
def test_ch05_region_curves():
    a, b, c = REGIONS["A"], REGIONS["B"], REGIONS["C"]
    assert close(limit_points(a)[0], 49.86) and close(limit_points(c)[0], 49.95) and close(limit_points(c)[1], 50.10)
    assert close(pfr_target(49.90, a), 3.333, 1e-3) and close(pfr_target(49.90, c), 10.0)
    assert pfr_target(49.97, c) == 0.0 and close(pfr_target(49.96, c), 8.0, 1e-6)


def test_ch05_same_event_three_regions():
    expect = {"A": (1.6, 0.0792, 0.0789), "B": (1.4, 0.1487, 0.1481), "C": (1.4, 0.0833, 0.0827)}
    for k, (t0, wt, wa) in expect.items():
        r = run_event(T1, F1, CHAIN_LOCAL, rule=REGIONS[k])
        assert close(r["window"][0], t0, 1e-6) and close(r["w_theory"], wt, 1e-4) and close(r["w_actual"], wa, 1e-4)
    ok = lambda m, r: m["t_lag"] <= r.t_lag_max_s and m["t_rise"] <= r.t_rise_max_s and m["t_settle"] <= r.t_settle_max_s
    assert ok(s1_metrics(CHAIN_EMS, REGIONS["A"]), REGIONS["A"]) and not ok(s1_metrics(CHAIN_EMS), MAIN)
    assert close(s1_metrics(CHAIN_SLOW, REGIONS["A"])["t_rise"], 1.70, 0.011)
    assert close(s1_metrics(CHAIN_SLOW, REGIONS["C"])["t_rise"], 4.70, 0.011)


# ---------------- 06 ----------------
def test_ch06_frozen_source():
    o = frozen_scenario()
    i = lambda x: int(round(x / 0.1))
    assert o["state"][i(5.5)] == PfrState.BLOCKED and close(o["sm"][i(5.5)], 4.5, 1e-6)
    assert o["sm"][i(6.5)] == 0.0 and close(o["naive"][i(30)], 5.0, 1e-9)
    assert o["state"][i(65)] == PfrState.ARMED
    wrong = integral_mwh(o["t"], [p if fr == FN else 0 for p, fr in zip(o["naive"], o["f_real"])], 0, 80)
    assert close(wrong, 0.0694, 1e-4)


# ---------------- 07 ----------------
def test_ch07_f1_assessment():
    r = run_event(T1, F1, CHAIN_LOCAL)
    assert r["window"] == (1.4, 61.4)
    assert close(r["w_theory"], 0.1487, 1e-4) and close(r["w_actual"], 0.1481, 1e-4)
    assert r["assess"]["passed"] and close(r["assess"]["comp"], 44.4, 0.05)
    i = lambda x: int(round(x / 0.1))
    assert close(r["theory"][i(60)], 9.09, 0.01) and r["theory"][i(5)] == 10.0


def test_ch07_e1_and_reverse():
    r = run_event(T1, F1, CHAIN_LOCAL, soc0=0.105)
    assert close(r["w_actual"], 0.0609, 1e-4) and close(r["assess"]["ratio"], 0.410, 1e-3)
    assert close(r["assess"]["penalty"], 56.6, 0.05)
    base = run_event(T1, F1, CHAIN_LOCAL)
    rev = assess(base["w_theory"], -base["w_actual"])
    assert not rev["passed"] and close(rev["penalty"], 474.7, 0.05)
    assert close(assess(0.20, 0.10)["penalty"], 40.0, 1e-6)
    mis = run_event(T1, F1, CHAIN_LOCAL, rule=replace(MAIN, mode="cut"), mode_override="shift")
    assert close(mis["assess"]["ratio"], 0.900, 1e-3)


# ---------------- 07b ----------------
def test_ch07b_throughput():
    th = annual_throughput_mwh(0.02)
    assert close(th, 1027, 1) and close(annual_throughput_mwh(0.015), 223, 1) and close(annual_throughput_mwh(0.03), 4379, 1)
    assert close(cycle_cost_yuan(th), 64182, 50) and close(loss_cost_yuan(th), 16641, 20)


def test_ch07b_rule_sensitivity():
    cost = lambda r: (lambda th: cycle_cost_yuan(th) + loss_cost_yuan(th))(annual_throughput_mwh(0.02, r))
    assert close(cost(MAIN), 80823, 100)
    assert close(annual_throughput_mwh(0.02, replace(MAIN, deadband_hz=0.05)), 70, 1)
    cut = annual_throughput_mwh(0.02, replace(MAIN, mode="cut"))
    assert close(cut, 4538, 1) and close(cut / annual_throughput_mwh(0.02), 4.42, 0.01)
    assert close(annual_throughput_mwh(0.02, REGIONS["C"]), 9006, 2)
    # 截断型的闭式解：2·K·σ·φ(db/σ)·8760（未到限幅的部分占绝大多数）
    s, db, k = 0.02, 0.03, 100.0
    closed = 2 * k * s * math.exp(-(db / s) ** 2 / 2) / math.sqrt(2 * math.pi) * 8760
    assert abs(cut - closed) / closed < 0.002


# ---------------- 08 ----------------
def test_ch08_step_table():
    table = {49.975: 0.0, 49.96: 1.0, 49.90: 7.0, 49.80: 10.0, 50.04: -1.0, 50.10: -7.0, 50.20: -10.0}
    for f, p in table.items():
        assert close(pfr_target(f), p, 1e-6)
    assert close(pfr_target(49.85), 10.0)


# ---------------- 09 ----------------
def test_ch09_faults():
    cut = replace(MAIN, mode="cut")
    assert close(pfr_target(49.96, cut) - pfr_target(49.96), 3.0, 1e-6)
    assert close(pfr_target(49.80, cut) - pfr_target(49.80), 0.0, 1e-6)
    assert close(7.0 / pfr_target(49.90, pn_mw=120), 0.833, 1e-3)
    assert close(7.0 * (18 - 2) / 20, 5.6)
    assert close(7 * (1 - math.exp(-1)), 4.42, 0.01)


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
