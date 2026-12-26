# @AI_GENERATED
"""09b 章十个判断偏差案例的数值断言。

运行：python -m pytest lab/tests -q    或    python lab/tests/test_ch09b_deviation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ems_lab.agc_core import (  # noqa: E402
    A0_AREA_OTHER, A0_AREA_SELF, PfrAgcCoordinator, Unit, accept_target, ace,
    allocate, allocate_absolute, analyze_segment, availability, circulation_mw,
    k1_index, kp_combine, month_economics, moving_average, region_indices, simulate_step,
    soc_allocation_sim, two_area_event, unit_limits,
)


def close_both(a, b, tol=1e-4):
    return abs(a - b) <= tol


def test_case01_ace_needs_tie_line():
    beta_self = A0_AREA_SELF["d_mw_per_hz"] + A0_AREA_SELF["k_droop_mw_per_hz"]
    beta_other = A0_AREA_OTHER["d_mw_per_hz"] + A0_AREA_OTHER["k_droop_mw_per_hz"]
    df1, tie1 = two_area_event(beta_self, beta_other, 600, True)
    df2, tie2 = two_area_event(beta_self, beta_other, 600, False)
    assert close_both(df1, -0.10) and close_both(tie1, -500.0)
    assert close_both(ace(tie1, beta_self, df1), -600.0)
    assert close_both(df2, -0.10) and close_both(tie2, 100.0)
    assert abs(ace(tie2, beta_self, df2)) < 1e-9


def test_case02_k1_linear_gain():
    assert close_both(kp_combine(1.0, 0.9567, 0.85), 0.813195)
    assert close_both(kp_combine(1.2, 0.9567, 0.85), 0.975834)


def test_case03_deadband_too_large():
    tgt, accepted, ignored = 50.0, [], 0
    for p in (51.0, 52.0, 53.0, 54.0):
        if accept_target(p, tgt, 2.0):
            tgt = p
            accepted.append(p)
        else:
            ignored += 1
    assert ignored == 2 and accepted == [52.0, 54.0]


def test_case04_pfr_coordination_a3():
    c = PfrAgcCoordinator(unlock_delay_s=10.0)
    events = [(0, 70, 0, False), (10, 70, 4, True), (12, 65, 4, True),
              (16, 75, 4, True), (30, 75, 0, False), (32, 72, 0, False),
              (41, 72, 0, False)]
    out = []
    for t, cmd, pfr, active in events:
        r = c.update(t, cmd, pfr, active, -100, 100)
        out.append((r["blocked"], round(r["p_total"])))
    assert out == [(False, 70), (False, 74), (True, 74), (False, 79),
                   (False, 75), (True, 75), (False, 72)]
    assert 65 + 4 == 69 < 70


def test_case05_soc_high_downward_capability():
    units = [Unit(f"U{i}", 0.88, 10.0) for i in range(1, 5)]
    assert close_both(unit_limits(units[0])[0], -4.0)
    r = allocate(units, -60.0)
    assert close_both(r["shortfall"], 44.0)
    assert close_both(40.0 - (-16.0), 56.0)
    # 82.5% 边界：四单元合计下限恰为 −60 MW
    assert close_both(4 * unit_limits(Unit("U", 0.825, 0.0))[0], -60.0)


def test_case06_soc_allocation_circulation():
    eta = 0.88 ** 0.5
    socs = [0.60, 0.55, 0.40, 0.15]
    for scheme, expected in (("incremental", 0.90), ("absolute", 0.0)):
        us = [Unit(f"U{i + 1}", s, 0.0) for i, s in enumerate(socs)]
        for p in (5.0, -3.0):
            r = allocate_absolute(us, p, "soc") if scheme == "absolute" else allocate(us, p, "soc")
            for u in us:
                q = r["setpoints"][u.name]
                de = (-q / eta * 0.1) if q > 0 else (-q * eta * 0.1)
                u.soc = max(0.0, min(1.0, u.soc + de / u.e_mwh))
                u.p_mw = q
        assert close_both(circulation_mw(r["setpoints"]), expected, 0.01)
    seq = [5.0, -3.0, 7.0, -9.0] * 60
    expect = (("incremental", "available", 28.9, 0.05),
              ("incremental", "soc", 16.8, 8.71),
              ("absolute", "soc", 6.4, 0.00))
    for scheme, mode, spread, circ in expect:
        sim = soc_allocation_sim(socs, seq, 0.1, mode, scheme)
        s = (max(h[-1] for h in sim["soc"].values())
             - min(h[-1] for h in sim["soc"].values())) * 100
        c = sum(sim["circulation"]) / len(sim["circulation"])
        assert close_both(s, spread, 0.1) and close_both(c, circ, 0.01)


def test_case07_availability_month():
    assert close_both(availability(43200, 870), 0.979861, 1e-5)
    assert close_both(availability(43200, 270), 0.99375, 1e-5)


def test_case08_recalculation_granularity():
    tr = simulate_step(40.0, 70.0, t_end_s=130.0)
    k0 = region_indices(analyze_segment(tr, 0.0, 40.0, 70.0))
    k1 = region_indices(analyze_segment(moving_average(tr, 60.0), 0.0, 40.0, 70.0))
    assert close_both(k0["K1"], 1.200) and close_both(k0["Kp"], 0.9758)
    assert close_both(k1["K1"], 0.258, 0.001) and close_both(k1["Kp"], 0.2037)


def test_case09_month_economics():
    m = month_economics()
    assert round(m["revenue"]) == 505855
    assert round(m["degradation"]) == 164814
    assert round(m["loss_cost"]) == 89898
    assert round(m["net"]) == 251143
    assert close_both(m["breakeven_price"], 3.02, 0.01)


def test_case10_zero_pause():
    expect = ((0.0, 1.20, 0.9758), (1.0, 1.08, 0.8782), (2.0, 0.98, 0.7984))
    for pause, k1, kp in expect:
        tr = simulate_step(10.0, -10.0, t_end_s=40.0, zero_pause_s=pause)
        k = region_indices(analyze_segment(tr, 0.0, 10.0, -10.0))
        assert close_both(k["K1"], k1, 0.005) and close_both(k["Kp"], kp, 0.0005)
    # 2 s 停顿下 8 / 16 / 22 MW 过零步长的 K1（08 章表）
    for dp, expected in ((8.0, 0.72), (16.0, 0.9333), (22.0, 1.0)):
        internal = dp - 2.0
        k = k1_index(internal / (internal / 2.0 + 2.0))
        assert close_both(k, expected, 0.001)
# @AI_GENERATED: end
