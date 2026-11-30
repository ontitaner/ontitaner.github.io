# @AI_GENERATED
"""04 ~ 05 章配图：三种执行方案的阶跃响应、三区规则对比。"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.pfr_core import (CHAIN_EMS, CHAIN_LOCAL, CHAIN_SLOW, MAIN, REGIONS, freq_event_f1, freq_step,
                              limit_points, pfr_target, run_event, simulate_chain, step_metrics)

CHAINS = ((CHAIN_LOCAL, C_OK, "① 本地装置"), (CHAIN_EMS, C_DIS, "② EMS 下发"), (CHAIN_SLOW, C_PURPLE, "③ 爬坡 2 MW/s"))


def fig_timing():
    ts, fs = freq_step(49.90, t_end=6.0)
    target = [pfr_target(x) for x in fs]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.4), gridspec_kw={"width_ratios": [1.6, 1]})
    ax.step(ts, target, where="post", color=C_GRID, ls="--", label="理论增量 7.0 MW")
    ax.axhspan(6.0, 8.0, color=C_OK, alpha=0.08, label="调节判定带 ±1 MW")
    ax.axhline(0.7, color=C_GRID, ls=":", lw=0.8)
    ax.axhline(6.3, color=C_GRID, ls=":", lw=0.8)
    ax.text(0.05, 0.85, "10%", fontsize=8.5)
    ax.text(0.05, 5.85, "90%", fontsize=8.5)
    rows = []
    for chain, c, name in CHAINS:
        a = simulate_chain(target, 0.01, chain)
        m = step_metrics(ts, a, 1.0, 7.0, 1.0)
        rows.append((name, m))
        ax.plot(ts, a, color=c, lw=2, label=f"{name}：T_d = {chain.delay_s:.2f} s")
        ax.plot(1.0 + m["t_rise"], 6.3, "o", color=c)
    ax.axvline(1.0, color=C_LIMIT, ls=":")
    ax.text(1.02, 7.6, "t0：频率越过死区", fontsize=8.5, color=C_LIMIT)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("并网点调频增量 (MW)")
    ax.set_title("S1 阶跃：50.00 → 49.90 Hz", fontsize=11)
    ax.legend(loc="center right", fontsize=8.5)
    x = np.arange(3)
    for j, (key, lim, c) in enumerate((("t_lag", MAIN.t_lag_max_s, C_CHG), ("t_rise", MAIN.t_rise_max_s, C_DIS),
                                       ("t_settle", MAIN.t_settle_max_s, C_ACC))):
        vals = [m[key] for _, m in rows]
        ax2.bar(x + (j - 1) * 0.27, vals, 0.27, color=c, label=f"{key}（限值 {lim:g} s）")
        for xi, v in zip(x, vals):
            ax2.text(xi + (j - 1) * 0.27, v + 0.08, f"{v:.2f}", ha="center", fontsize=8.5,
                     color=C_LIMIT if v > lim else "k")
    ax2.axhline(1.0, color=C_CHG, ls=":")
    ax2.axhline(3.0, color=C_DIS, ls=":")
    ax2.set_xticks(x)
    ax2.set_xticklabels([n for n, _ in rows])
    ax2.set_ylabel("s")
    ax2.set_ylim(0, 4.3)
    ax2.set_title("B 区判定：红色数字为超限", fontsize=11)
    ax2.legend(fontsize=8.5, loc="upper left")
    manifest("ch04_timing", [v for _, m in rows for v in m.values()])
    save(fig, "ch04_timing")


def fig_regions():
    f = np.linspace(49.80, 50.20, 801)
    t, fe = freq_event_f1()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.3, 1]})
    cols = {"A": C_CHG, "B": C_DIS, "C": C_PURPLE}
    res = {}
    for k, r in REGIONS.items():
        lo, hi = limit_points(r)
        ax.plot(f, [pfr_target(x, r) for x in f], color=cols[k], lw=2,
                label=f"{r.name}：db {r.deadband_hz} {('平移' if r.mode == 'shift' else '截断')}，δ {r.droop:.0%}，限幅点 {lo:.2f}/{hi:.2f}")
        res[k] = run_event(t, fe, CHAIN_LOCAL, rule=r)
    ax.axvline(49.90, color=C_GRID, ls=":")
    ax.text(49.902, -18, "S1：A 3.33 / B 7.0 / C 10.0 MW", fontsize=9)
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xlabel("频率 (Hz)")
    ax.set_ylabel("ΔP (MW)")
    ax.set_title("三区下垂特性（Pn = 100 MW）", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper right")
    x = np.arange(3)
    wt = [res[k]["w_theory"] for k in "ABC"]
    wa = [res[k]["w_actual"] for k in "ABC"]
    ax2.bar(x - 0.18, wt, 0.36, color=C_GRID, label="理论电量")
    ax2.bar(x + 0.18, wa, 0.36, color=C_OK, label="实际电量（方案①）")
    for xi, k in zip(x, "ABC"):
        r = res[k]
        ax2.text(xi, max(wt[xi], wa[xi]) + 0.004, f"窗口 {REGIONS[k].window_s:.0f} s\n完成率 {r['assess']['ratio']:.1%}",
                 ha="center", fontsize=9)
    ax2.set_xticks(x)
    ax2.set_xticklabels([REGIONS[k].name for k in "ABC"])
    ax2.set_ylabel("MWh")
    ax2.set_ylim(0, 0.19)
    ax2.set_title("同一 F1 事件在三区的积分电量", fontsize=11)
    ax2.legend(fontsize=8.5, loc="upper right")
    manifest("ch05_regional", wt + wa)
    save(fig, "ch05_regional")


def main():
    print("[ch04_ch05]")
    fig_timing()
    fig_regions()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
