# @AI_GENERATED
"""04 章配图。

ch04_a1_segment  ：A1 录波的事件分段（上）、偏差与允许偏差（中）、t_resp 时间分解（右）。
ch04_granularity ：秒级瞬时值与 60 s 均值两种上送口径对 t_resp、v、Δp 与 Kp 的影响。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import A1_K2_STAGES, analyze_segment, moving_average, region_indices, simulate_step

P0, P1, BAND = 40.0, 70.0, 1.0


def fig_segment():
    trace = simulate_step(P0, P1, t_end_s=55.0)
    s = analyze_segment(trace, 0.0, P0, P1)
    k = region_indices(s)
    t = np.array([x[0] for x in trace])
    p = np.array([x[1] for x in trace])
    fig = plt.figure(figsize=(14.5, 7.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.6, 1], height_ratios=[2.4, 1], hspace=0.12, wspace=0.22)
    ax = fig.add_subplot(gs[0, 0])
    ax.step([-5, 0, 55], [P0, P1, P1], where="post", color=C_GRID, ls="--", lw=1.4, label="AGC 设点")
    ax.plot(np.r_[-5, t], np.r_[P0, p], color=C_DIS, lw=2.3, label="并网点出力（考核测点）")
    ax.axhspan(P0 - BAND, P0 + BAND, color=C_ACC, alpha=0.18, label="起始判定带 P_start ± 1 MW")
    ax.axhspan(P1 - BAND, P1 + BAND, color=C_OK, alpha=0.15, label="到达判定带 P_target ± 1 MW")
    w0, w1 = s.t_enter_s + 5, s.t_enter_s + 35
    ax.axvspan(w0, w1, color=C_PURPLE, alpha=0.07, label="稳态窗口")
    for x, lab, c in ((0.0, "T_cmd", C_GRID), (s.t_leave_s, f"t_leave {s.t_leave_s:.1f} s", C_LIMIT),
                      (s.t_enter_s, f"t_enter {s.t_enter_s:.1f} s", C_OK)):
        ax.axvline(x, color=c, ls=":", lw=1.3)
        ax.text(x + 0.4, 43, lab, fontsize=9, color=c, rotation=90, va="bottom")
    ax.annotate("", xy=(s.t_enter_s, 62), xytext=(s.t_leave_s, 62),
                arrowprops=dict(arrowstyle="<->", color=C_DIS))
    ax.text(s.t_enter_s + 1, 61.2, f"Δt = {s.t_enter_s - s.t_leave_s:.1f} s，ΔP = 30 − 2×1 = 28 MW\n"
            f"v = 28 / 14 = {s.v_mw_s:.1f} MW/s", fontsize=9, color=C_DIS)
    ax.text(w0 + 0.5, 72.3, f"Δp = mean|P − 70| = {s.dp_mw:.2f} MW，P_end = {s.p_end_mw:.2f} MW",
            fontsize=9.5, color=C_PURPLE)
    ax.set_xlim(-5, 55)
    ax.set_ylim(36, 75)
    ax.set_ylabel("有功 (MW)")
    ax.set_xticklabels([])
    ax.set_title("A1：40 → 70 MW 的事件分段与指标取值", fontsize=11.5)
    ax.legend(loc="lower right", fontsize=8.5)

    ax = fig.add_subplot(gs[1, 0])
    dev = np.abs(p - P1)
    ax.plot(t, dev, color=C_DIS, lw=2)
    ax.axhline(1.0, color=C_LIMIT, ls="--", lw=1.4)
    ax.text(54, 1.1, "Δp_allow = 1.0 MW（K3 = 0）", ha="right", fontsize=8.5, color=C_LIMIT)
    ax.axhline(s.dp_mw, color=C_PURPLE, ls=":", lw=1.4)
    ax.text(54, s.dp_mw + 0.1, f"Δp = {s.dp_mw:.2f} MW → K3 = {k['K3']:.2f}", ha="right", fontsize=8.5, color=C_PURPLE)
    ax.axvspan(w0, w1, color=C_PURPLE, alpha=0.07)
    ax.set_xlim(-5, 55)
    ax.set_ylim(0, 3)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("|P − P_target| (MW)")

    ax = fig.add_subplot(gs[0, 1])
    short = ["主站→网关", "网关→EMS", "EMS 处理", "EMS→PCS", "爬过起始带\n1 MW ÷ 2 MW/s"]
    names = list(A1_K2_STAGES)
    vals = list(A1_K2_STAGES.values())
    left = 0.0
    cols = [C_CHG, C_ACC, C_PURPLE, C_OK, C_DIS]
    for i, (n, v) in enumerate(zip(names, vals)):
        ax.barh(len(names) - i, v, left=left, color=cols[i], height=0.6)
        ax.text(left + v + 0.03, len(names) - i, f"{v:.2f} s", va="center", fontsize=9)
        left += v
    ax.barh(0, left, color=C_GRID, height=0.6)
    ax.text(left + 0.03, 0, f"t_resp = {left:.2f} s", va="center", fontsize=9.5, fontweight="bold")
    ax.set_yticks(range(len(names) + 1))
    ax.set_yticklabels(["合计"] + short[::-1], fontsize=8.5)
    ax.set_xlim(0, 2.1)
    ax.set_title("t_resp 的时间分解，单位 s（主站指令周期不计入）", fontsize=10.5)
    axk = fig.add_subplot(gs[1, 1])
    axk.axis("off")
    axk.text(0.02, 0.95, f"K1 = v/v_N = 2.0/1.667 = {k['K1']:.2f}\nK2 = 1 − t_resp/t_N = 1 − 1.3/30 = {k['K2']:.4f}\n"
             f"K3 = 1 − Δp/Δp_allow = 1 − 0.15/1.0 = {k['K3']:.2f}\nKp = K1·K2·K3 = {k['Kp']:.4f}\n"
             f"D = |70.15 − 40.00| = {s.depth_mw:.2f} MW",
             transform=axk.transAxes, va="top", fontsize=10, bbox=dict(fc="#f7f7f9", ec=C_GRID))
    manifest("ch04_a1_segment", [s.t_leave_s, s.t_enter_s, s.v_mw_s, s.dp_mw, s.p_end_mw,
                                 round(k["K1"], 4), round(k["K2"], 4), round(k["K3"], 4), round(k["Kp"], 4)])
    save(fig, "ch04_a1_segment")


def fig_granularity():
    trace = simulate_step(P0, P1, t_end_s=130.0)
    avg = moving_average(trace, 60.0)
    s0 = analyze_segment(trace, 0.0, P0, P1)
    s1 = analyze_segment(avg, 0.0, P0, P1)
    k0, k1 = region_indices(s0), region_indices(s1)
    fig, (ax, axt) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={"width_ratios": [2.2, 1]})
    ax.step([-5, 0, 130], [P0, P1, P1], where="post", color=C_GRID, ls="--", lw=1.3, label="AGC 设点")
    ax.plot([x[0] for x in trace], [x[1] for x in trace], color=C_DIS, lw=2.2, label="秒级瞬时值")
    ax.plot([x[0] for x in avg], [x[1] for x in avg], color=C_CHG, lw=2.2, label="60 s 尾随均值")
    for s, c in ((s0, C_DIS), (s1, C_CHG)):
        ax.plot(s.t_enter_s, 69, "o", color=c, ms=7)
        ax.text(s.t_enter_s + 1, 66.5, f"t_enter {s.t_enter_s:.1f} s", fontsize=8.5, color=c)
    ax.axhspan(69, 71, color=C_OK, alpha=0.12)
    ax.set_xlim(-5, 130)
    ax.set_ylim(36, 74)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("有功 (MW)")
    ax.set_title("同一段出力，按两种数据粒度计算", fontsize=11)
    ax.legend(fontsize=9, loc="lower right")
    axt.axis("off")
    rows = [["t_resp (s)", f"{s0.t_resp_s:.2f}", f"{s1.t_resp_s:.2f}"],
            ["v (MW/s)", f"{s0.v_mw_s:.2f}", f"{s1.v_mw_s:.2f}"],
            ["Δp (MW)", f"{s0.dp_mw:.3f}", f"{s1.dp_mw:.3f}"],
            ["K1", f"{k0['K1']:.3f}", f"{k1['K1']:.3f}"],
            ["K2", f"{k0['K2']:.4f}", f"{k1['K2']:.4f}"],
            ["K3", f"{k0['K3']:.3f}", f"{k1['K3']:.3f}"],
            ["Kp（B区）", f"{k0['Kp']:.4f}", f"{k1['Kp']:.4f}"]]
    tb = axt.table(cellText=rows, colLabels=["指标", "秒级", "60 s 均值"], loc="center", cellLoc="center")
    tb.auto_set_font_size(False)
    tb.set_fontsize(10)
    tb.scale(1, 1.7)
    axt.set_title("均值会把爬坡拉长，主要压低 K1", fontsize=10.5)
    manifest("ch04_granularity", [s1.t_resp_s, round(s1.v_mw_s, 4), round(s1.dp_mw, 4), round(k1["Kp"], 4)])
    save(fig, "ch04_granularity")


def main():
    print("[ch04_kpi_metrics]")
    fig_segment()
    fig_granularity()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
