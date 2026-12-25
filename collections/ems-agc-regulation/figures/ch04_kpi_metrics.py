# @AI_GENERATED
"""04 章配图（学术风格）。

ch04_a1_segment  ：A1 录波的事件分段 (a)、偏差与允许偏差 (b)、t_resp 时间分解 (c)、指标结果 (d)。
ch04_granularity ：秒级瞬时值与 60 s 均值两种上送口径的出力曲线 (a) 与指标对比 (b)。
"""
from __future__ import annotations

import numpy as np

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_SERIES, A_WARN, academic, manifest, plt, save)
from ems_lab.agc_core import A1_K2_STAGES, analyze_segment, moving_average, region_indices, simulate_step

P0, P1, BAND = 40.0, 70.0, 1.0


@academic
def fig_segment():
    trace = simulate_step(P0, P1, t_end_s=55.0)
    s = analyze_segment(trace, 0.0, P0, P1)
    k = region_indices(s)
    t = np.array([x[0] for x in trace])
    p = np.array([x[1] for x in trace])
    fig = plt.figure(figsize=(13.6, 7.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.7, 1.0], height_ratios=[2.3, 1.0],
                          hspace=0.30, wspace=0.20)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.925, bottom=0.10)

    # (a) 事件分段
    ax = fig.add_subplot(gs[0, 0])
    ax.step([-5, 0, 55], [P0, P1, P1], where="post", color=A_GRID, ls="--", lw=1.2,
            label="AGC 设点")
    ax.plot(np.r_[-5, t], np.r_[P0, p], color=A_POS, lw=1.8, label="并网点出力（考核测点）")
    ax.axhspan(P0 - BAND, P0 + BAND, color=A_WARN, alpha=0.14,
               label="起始判定带 P_start ± 1 MW")
    ax.axhspan(P1 - BAND, P1 + BAND, color=A_GOOD, alpha=0.12,
               label="到达判定带 P_target ± 1 MW")
    w0, w1 = s.t_enter_s + 5, s.t_enter_s + 35
    ax.axvspan(w0, w1, color=A_ACCENT, alpha=0.07, label="稳态窗口")
    for x, lab, c in ((0.0, "T_cmd", A_GRID), (s.t_leave_s, f"t_leave {s.t_leave_s:.1f} s", A_WARN),
                      (s.t_enter_s, f"t_enter {s.t_enter_s:.1f} s", A_GOOD)):
        ax.axvline(x, color=c, ls=":", lw=1.1)
        ax.text(x + 0.45, 42.0, lab, fontsize=8.2, color=c, rotation=90, va="bottom", ha="left")
    ax.annotate("", xy=(s.t_enter_s, 61.5), xytext=(s.t_leave_s, 61.5),
                arrowprops=dict(arrowstyle="<->", color=A_POS, lw=0.9))
    ax.text(s.t_enter_s + 1.2, 60.2,
            f"Δt = {s.t_enter_s - s.t_leave_s:.1f} s，ΔP = 30 - 2×1 = 28 MW\n"
            f"v = 28 / 14 = {s.v_mw_s:.1f} MW/s",
            fontsize=8.6, color=A_INK, linespacing=1.4)
    ax.text(w0 + 0.6, 72.4,
            f"Δp = mean|P - 70| = {s.dp_mw:.2f} MW，P_end = {s.p_end_mw:.2f} MW",
            fontsize=8.6, color=A_ACCENT)
    ax.set_xlim(-5, 55)
    ax.set_ylim(36, 75.5)
    ax.set_ylabel("有功（MW）")
    ax.set_xticklabels([])
    ax.set_title("(a) A1：40 → 70 MW 的事件分段", loc="left", fontsize=10.5)
    ax.legend(loc="lower right", fontsize=7.8, ncol=2, handlelength=1.8,
              columnspacing=1.0, labelspacing=0.35)

    # (b) 偏差与允许偏差
    ax = fig.add_subplot(gs[1, 0])
    dev = np.abs(p - P1)
    ax.plot(t, dev, color=A_POS, lw=1.6)
    ax.axhline(1.0, color=A_GRID, ls="--", lw=1.1)
    ax.text(54, 1.12, "Δp_allow = 1.0 MW（K3 = 0）", ha="right", fontsize=8.0, color=A_MUTED)
    ax.axhline(s.dp_mw, color=A_ACCENT, ls=":", lw=1.1)
    ax.text(54, s.dp_mw + 0.12, f"Δp = {s.dp_mw:.2f} MW → K3 = {k['K3']:.2f}",
            ha="right", fontsize=8.0, color=A_ACCENT)
    ax.axvspan(w0, w1, color=A_ACCENT, alpha=0.07)
    ax.set_xlim(-5, 55)
    ax.set_ylim(0, 3.0)
    ax.set_xlabel("时间（s）")
    ax.set_ylabel("|P - P_target|（MW）")
    ax.set_title("(b) 稳态偏差", loc="left", fontsize=9.8)

    # (c) t_resp 构成
    ax = fig.add_subplot(gs[0, 1])
    names = list(A1_K2_STAGES)
    vals = list(A1_K2_STAGES.values())
    left = 0.0
    for i, (n, v) in enumerate(zip(names, vals)):
        ax.barh(0.78, v, left=left, height=0.28, color=A_SERIES[i % len(A_SERIES)],
                alpha=0.82, edgecolor="#333333", lw=0.5)
        ax.text(left + v / 2, 0.78, f"{v:.2f}", ha="center", va="center",
                fontsize=7.6, color="white")
        left += v
    ax.barh(0.40, left, height=0.24, color="#DDDDDD", edgecolor="#333333", lw=0.5)
    ax.text(left + 0.04, 0.40, f"合计 {left:.2f} s", va="center", fontsize=8.4, color=A_INK)
    ax.set_yticks([])
    ax.set_xlim(0, 2.15)
    ax.set_ylim(-0.72, 1.0)
    ax.set_xlabel("时间（s）")
    ax.set_title("(c) t_resp 的时间分解", loc="left", fontsize=9.8)
    short = ["主站→网关", "网关→EMS", "EMS 处理", "EMS→PCS", "爬过起始带"]
    for i, (n, v) in enumerate(zip(short, vals)):
        ax.text(0.02, -0.08 - i * 0.14, f"{chr(9312 + i)} {n} {v:.2f} s",
                ha="left", va="center", fontsize=7.4, color=A_MUTED)

    # (d) 指标结果
    ax = fig.add_subplot(gs[1, 1])
    ax.axis("off")
    ax.set_title("(d) 指标与调节深度", loc="left", fontsize=9.8)
    lines = [
        f"K1 = 2.0 / 1.667 = {k['K1']:.2f}",
        f"K2 = 1 - 1.3 / 30 = {k['K2']:.4f}",
        f"K3 = 1 - 0.15 / 1.0 = {k['K3']:.2f}",
        f"Kp = K1·K2·K3 = {k['Kp']:.4f}",
        f"D = |70.15 - 40.00| = {s.depth_mw:.2f} MW",
    ]
    ax.text(0.0, 0.90, "\n".join(lines), transform=ax.transAxes, va="top",
            fontsize=8.8, color=A_INK, linespacing=1.55)

    manifest("ch04_a1_segment", [s.t_leave_s, s.t_enter_s, s.v_mw_s, s.dp_mw, s.p_end_mw,
                                 round(k["K1"], 4), round(k["K2"], 4), round(k["K3"], 4),
                                 round(k["Kp"], 4)])
    save(fig, "ch04_a1_segment", tight=False)


@academic
def fig_granularity():
    trace = simulate_step(P0, P1, t_end_s=130.0)
    avg = moving_average(trace, 60.0)
    s0 = analyze_segment(trace, 0.0, P0, P1)
    s1 = analyze_segment(avg, 0.0, P0, P1)
    k0, k1 = region_indices(s0), region_indices(s1)
    fig, (ax, axb) = plt.subplots(1, 2, figsize=(12.8, 4.9),
                                  gridspec_kw={"width_ratios": [2.2, 1.0]})
    fig.subplots_adjust(left=0.07, right=0.985, top=0.88, bottom=0.16, wspace=0.28)
    ax.step([-5, 0, 130], [P0, P1, P1], where="post", color=A_GRID, ls="--", lw=1.1,
            label="AGC 设点")
    ax.plot([x[0] for x in trace], [x[1] for x in trace], color=A_POS, lw=1.8,
            label="秒级瞬时值")
    ax.plot([x[0] for x in avg], [x[1] for x in avg], color=A_NEG, lw=1.8,
            label="60 s 尾随均值")
    for s, c, lab in ((s0, A_POS, "秒级"), (s1, A_NEG, "60 s 均值")):
        ax.plot(s.t_enter_s, 69, "o", color=c, ms=5.5, mec="white", mew=0.8)
        ax.text(s.t_enter_s + 1.5, 65.2 if lab == "秒级" else 63.0,
                f"{lab} t_enter = {s.t_enter_s:.1f} s", fontsize=7.9, color=c)
    ax.axhspan(69, 71, color=A_GOOD, alpha=0.10)
    ax.set_xlim(-5, 130)
    ax.set_ylim(36, 74)
    ax.set_xlabel("时间（s）")
    ax.set_ylabel("有功（MW）")
    ax.set_title("(a) 同一段出力，按两种数据粒度计算", loc="left", fontsize=10.2)
    ax.legend(fontsize=8.0, loc="lower right")
    ax.text(0.98, 0.93, "t < 60 s 为从 t=0 起的扩展窗口", transform=ax.transAxes,
            ha="right", va="top", fontsize=7.4, color=A_MUTED)

    labels = ["K1", "K2", "K3", "Kp"]
    v0 = [k0["K1"], k0["K2"], k0["K3"], k0["Kp"]]
    v1 = [k1["K1"], k1["K2"], k1["K3"], k1["Kp"]]
    y = np.arange(len(labels))[::-1]
    h = 0.32
    axb.barh(y + h / 2, v0, height=h, color=A_POS, alpha=0.72, edgecolor="#333333",
             lw=0.5, label="秒级")
    axb.barh(y - h / 2, v1, height=h, color=A_NEG, alpha=0.72, edgecolor="#333333",
             lw=0.5, label="60 s 均值")
    for yi, a, b in zip(y, v0, v1):
        axb.text(a + 0.025, yi + h / 2, f"{a:.3f}", va="center", fontsize=7.4, color=A_INK)
        axb.text(b + 0.025, yi - h / 2, f"{b:.3f}", va="center", fontsize=7.4, color=A_INK)
    axb.set_yticks(y)
    axb.set_yticklabels(labels)
    axb.set_xlim(0, 1.48)
    axb.set_xlabel("指标值")
    axb.set_title("(b) 指标对比", loc="left", fontsize=10.2)
    axb.legend(fontsize=7.8, loc="lower right")
    axb.grid(axis="y", visible=False)

    manifest("ch04_granularity", [s1.t_resp_s, round(s1.v_mw_s, 4), round(s1.dp_mw, 4),
                                  round(k1["Kp"], 4)])
    save(fig, "ch04_granularity", tight=False)


def main():
    print("[ch04_kpi_metrics]")
    fig_segment()
    fig_granularity()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
