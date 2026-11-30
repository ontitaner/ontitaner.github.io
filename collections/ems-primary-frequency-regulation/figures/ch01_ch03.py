# @AI_GENERATED
"""01 ~ 03 章配图：F1 频率动态、下垂曲线、SOC 与能力窗口。"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_ES, C_F, C_GOV, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.pfr_core import (GRID, MAIN, STATION, allocate_by_soc, compose_setpoint, k_droop, limit_points,
                              pfr_room, pfr_soc_band, pfr_target, simulate_grid)


def fig_frequency():
    g0 = simulate_grid(100.0)
    g1 = simulate_grid(100.0, es_k=100.0, es_limit_mw=10.0)
    t = np.array(g0["t"])
    fig = plt.figure(figsize=(15, 8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.6, 1])
    ax = fig.add_subplot(gs[0, 0])
    ax.plot(t, g0["f"], color=C_GRID, lw=2, label="不含储能")
    ax.plot(t, g1["f"], color=C_ES, lw=2, label="含储能（K = 100 MW/Hz，限幅 10 MW）")
    ax.axhline(50 - 0.03, color=C_OK, ls=":", lw=1)
    ax.text(59, 49.973, "储能死区 49.97", ha="right", fontsize=8.5, color=C_OK)
    for g, c, dy in ((g0, C_GRID, -0.022), (g1, C_ES, 0.012)):
        fmin = min(g["f"])
        tm = g["t"][g["f"].index(fmin)]
        ax.annotate(f"最低点 {fmin:.3f} Hz（{tm:.1f} s）", xy=(tm, fmin), xytext=(tm + 8, fmin + dy), fontsize=9,
                    color=c, arrowprops=dict(arrowstyle="->", color=c))
    ax.plot([1, 3], [50, 50 - 0.2], color=C_LIMIT, ls="--", lw=1)
    ax.annotate("初始 RoCoF = −0.10 Hz/s", xy=(2.2, 49.88), xytext=(4.5, 49.955), color=C_LIMIT, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=C_LIMIT))
    ax.text(59, g0["f"][-1] - 0.015, f"稳态 {g0['f'][-1]:.3f}", ha="right", fontsize=9, color=C_GRID)
    ax.text(59, g1["f"][-1] + 0.006, f"稳态 {g1['f'][-1]:.3f}", ha="right", fontsize=9, color=C_ES)
    ax.set_ylim(49.70, 50.02)
    ax.set_ylabel("频率 (Hz)")
    ax.set_title("F1：区域电网 1 s 时失去 100 MW（5000 MW，H = 5 s）", fontsize=11)
    ax.legend(loc="lower right")
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(t, g1["pm"], color=C_GOV, lw=2, label="常规机组一次调频（τ = 6 s）")
    ax.plot(t, g1["pes"], color=C_ES, lw=2, label="储能一次调频")
    d = [GRID.d_mw_per_hz * (50 - f) for f in g1["f"]]
    ax.plot(t, d, color=C_PURPLE, lw=1.6, ls="--", label="负荷频率特性 D·|Δf|")
    ax.plot(t, np.array(g1["pm"]) + np.array(g1["pes"]) + np.array(d), color="k", lw=1.2, label="合计")
    ax.axhline(100, color=C_LIMIT, ls=":", lw=1)
    ax.text(59, 102, "缺额 100 MW", ha="right", color=C_LIMIT, fontsize=9)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("功率 (MW)")
    ax.legend(loc="center right", fontsize=8.5)
    ax = fig.add_subplot(gs[:, 1])
    names = ["常规机组", "负荷频率特性", "储能"]
    k_es = k_droop(100, MAIN.droop)
    dfs = 0.1133
    vals = [GRID.k_gov * (dfs - GRID.gov_db_hz), GRID.d_mw_per_hz * dfs, k_es * (dfs - MAIN.deadband_hz)]
    ax.bar(names, vals, color=[C_GOV, C_PURPLE, C_ES])
    for i, v in enumerate(vals):
        ax.text(i, v + 1.5, f"{v:.1f} MW", ha="center", fontsize=10)
    ax.set_ylabel("稳态出力 (MW)")
    ax.set_title(f"含储能时的稳态分担：|Δf| = 136/1200 = {dfs:.4f} Hz", fontsize=11)
    ax.text(1, 70, "储能只占在线容量 2%，\n稳态贡献 8%；\n价值主要在速度：\n最低点改善 0.030 Hz", ha="center",
            fontsize=9.5, bbox=dict(boxstyle="round", fc="white", ec=C_GRID))
    manifest("ch01_frequency_event", [min(g0["f"]), min(g1["f"]), g0["f"][-1], g1["f"][-1]] + vals)
    save(fig, "ch01_frequency_event")


def fig_droop():
    f = np.linspace(49.75, 50.25, 1001)
    cut = replace(MAIN, mode="cut")
    ps = np.array([pfr_target(x) for x in f])
    pc = np.array([pfr_target(x, cut) for x in f])
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.5, 1]})
    ax.plot(f, ps, color=C_DIS, lw=2.2, label="平移型（主线）")
    ax.plot(f, pc, color=C_CHG, lw=1.8, ls="--", label="截断型")
    ax.axvspan(49.97, 50.03, color=C_GRID, alpha=0.12, label="死区 ±0.03 Hz")
    lo, hi = limit_points()
    for x, y, lab, xt, yt in ((49.90, 7.0, "S1：49.90 Hz → +7.0 MW（截断型 +10.0）", 49.93, 8.0),
                              (49.96, 1.0, "49.96 Hz：+1.0（截断型 +4.0）", 49.99, 2.6),
                              (lo, 10.0, f"限幅点 {lo:.2f} Hz", 49.76, 7.6), (hi, -10.0, f"限幅点 {hi:.2f} Hz", 50.15, -7.6)):
        ax.plot(x, y, "o", color="k", ms=5)
        ax.annotate(lab, xy=(x, y), xytext=(xt, yt), fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_ylim(-11.5, 12)
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("调频增量 ΔP (MW，放电为正)")
    ax.set_title("B 区下垂特性：K = 100 MW/Hz，限幅 ±10 MW", fontsize=11)
    ax.legend(loc="upper right")
    m = (f >= 49.80) & (f <= 50.0)
    ax2.plot(f[m], (pc - ps)[m], color=C_PURPLE, lw=2.2)
    ax2.axhline(3.0, color=C_GRID, ls=":")
    ax2.text(49.905, 3.12, "K·db = 3.0 MW，与频差无关", fontsize=9)
    ax2.set_ylim(-0.2, 3.5)
    ax2.axvline(lo, color=C_LIMIT, ls=":")
    ax2.text(lo - 0.003, 1.2, "平移型到限幅后\n差值逐渐消失", ha="right", fontsize=9, color=C_LIMIT)
    ax2.set_xlabel("频率 (Hz)")
    ax2.set_ylabel("截断型 − 平移型 (MW)")
    ax2.set_title("两种死区的差值", fontsize=11)
    manifest("ch02_droop_curve", [pfr_target(49.90), pfr_target(49.90, cut), lo, hi])
    save(fig, "ch02_droop_curve")


def fig_soc():
    soc = np.linspace(0.08, 0.92, 421)
    up = [pfr_room(s)[0] for s in soc]
    dn = [pfr_room(s)[1] for s in soc]
    up30 = [pfr_room(s, hold_s=1800)[0] for s in soc]
    fig, axes = plt.subplots(1, 3, figsize=(17, 5), gridspec_kw={"width_ratios": [1.4, 1, 1]})
    ax = axes[0]
    ax.plot(soc * 100, up, color=C_DIS, lw=2.2, label="上调空间（放电，15 min）")
    ax.plot(soc * 100, dn, color=C_CHG, lw=2.2, label="下调空间（充电，15 min）")
    ax.plot(soc * 100, up30, color=C_DIS, lw=1.4, ls=":", label="上调空间（30 min）")
    lo, hi = pfr_soc_band()
    ax.axvspan(lo * 100, hi * 100, color=C_OK, alpha=0.08, label=f"满限幅可用区间 {lo:.1%} ~ {hi:.1%}")
    ax.plot(10.5, 3.8, "o", color="k")
    ax.annotate("E1：SOC 10.5%，上调只有 3.8 MW", xy=(10.5, 3.8), xytext=(20, 2.0), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(8, 92)
    ax.set_ylim(0, 11.5)
    ax.set_xlabel("SOC (%)")
    ax.set_ylabel("MW")
    ax.set_title("能量约束下的一次调频空间（200 MWh，限幅 10 MW）", fontsize=11)
    ax.legend(loc="center right", fontsize=8.5)
    ax = axes[1]
    cases = [("AGC 95\n+ 调频 7", compose_setpoint(95, 7.0, 0.5)), ("AGC −98\n− 调频 7", compose_setpoint(-98, -7.0, 0.5)),
             ("SOC 10%\n调频 7", compose_setpoint(0, 7.0, 0.10))]
    x = np.arange(len(cases))
    ax.bar(x - 0.2, [c["agc_eff"] for _, c in cases], 0.4, color=C_GRID, label="AGC 让出后")
    ax.bar(x + 0.2, [c["dp_exec"] for _, c in cases], 0.4, color=C_DIS, label="一次调频执行")
    for xi, (_, c) in zip(x, cases):
        ax.text(xi, max(c["p_cmd"], 0) + 6, f"P_cmd = {c['p_cmd']:.0f}", ha="center", fontsize=9)
    ax.axhline(100, color=C_LIMIT, ls=":")
    ax.axhline(-100, color=C_LIMIT, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels([n for n, _ in cases])
    ax.set_ylabel("MW")
    ax.set_ylim(-115, 125)
    ax.set_title("合成：安全约束 > 一次调频 > AGC", fontsize=11)
    ax.legend(fontsize=8.5, loc="lower left")
    ax = axes[2]
    socs = [0.3, 0.5, 0.6, 0.8]
    a_up = allocate_by_soc(7.0, socs, 25)
    a_dn = allocate_by_soc(-7.0, socs, 25)
    x = np.arange(4)
    ax.bar(x - 0.2, a_up, 0.4, color=C_DIS, label="ΔP = +7 MW")
    ax.bar(x + 0.2, a_dn, 0.4, color=C_CHG, label="ΔP = −7 MW")
    for xi, a, b in zip(x, a_up, a_dn):
        ax.text(xi - 0.2, a + 0.1, f"{a:.2f}", ha="center", fontsize=8.5)
        ax.text(xi + 0.2, b - 0.35, f"{b:.2f}", ha="center", fontsize=8.5)
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"簇{i + 1}\nSOC {s:.0%}" for i, s in enumerate(socs)])
    ax.set_ylabel("MW")
    ax.set_title("按 SOC 偏离分配（四簇）", fontsize=11)
    ax.legend(fontsize=8.5, loc="lower right")
    manifest("ch03_soc_capability", [lo, hi, pfr_room(0.105)[0]] + a_up + a_dn)
    save(fig, "ch03_soc_capability")


def main():
    print("[ch01_ch03]")
    fig_frequency()
    fig_droop()
    fig_soc()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
