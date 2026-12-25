# @AI_GENERATED
"""08 章配图（学术风格）。

ch08_timeline  ：A1 阶跃试验的多时刻证据（各环节时标泳道 + 并网点录波对齐）。
ch08_zero_cross：过零试验，停顿 0 / 1 / 2 s 下的响应，以及停顿对不同步长 K1 的影响。
"""
from __future__ import annotations

import numpy as np

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_SERIES, A_WARN, academic, manifest, plt, save)
from ems_lab.agc_core import analyze_segment, region_indices, simulate_step


@academic
def fig_timeline():
    tr = simulate_step(40.0, 70.0, t_end_s=22.0, dt_s=0.01)
    s = analyze_segment(tr, 0.0, 40.0, 70.0)
    k = region_indices(s)
    fig, (ax0, ax) = plt.subplots(2, 1, figsize=(14.6, 7.6), sharex=True,
                                  gridspec_kw={"height_ratios": [1.05, 1.55]})
    fig.subplots_adjust(left=0.085, right=0.985, top=0.92, bottom=0.105, hspace=0.22)

    lanes = ["主站", "通信网关", "EMS", "PCS", "考核测点"]
    marks = [(0.0, 0, "T_cmd 14:30:00.000\nC_SE_NC_1 = 70.0"),
             (0.15, 1, "T_gw +0.150 s"),
             (0.40, 2, "T_ems +0.400 s\n校验通过"),
             (0.60, 2, "T_disp +0.600 s"),
             (0.80, 3, "T_pcs +0.800 s"),
             (s.t_leave_s, 4, f"t_leave +{s.t_leave_s:.3f} s"),
             (s.t_enter_s, 4, f"t_enter +{s.t_enter_s:.3f} s")]
    lane_cols = [A_MUTED, A_NEG, A_GOOD, A_WARN, A_POS]
    y_of = lambda lane: len(lanes) - 1 - lane
    for i, name in enumerate(lanes):
        y = len(lanes) - 1 - i
        ax0.axhline(y, color=A_GRID, lw=0.7, alpha=0.55, zorder=1)

    t_prev, y_prev = None, None
    for t, lane, lab in marks:
        y = y_of(lane)
        ax0.plot(t, y, "o", color=lane_cols[lane], ms=5.0, mec="white", mew=0.6, zorder=5)
        if lab.startswith("T_disp"):
            ax0.text(t + 0.28, y - 0.12, lab, fontsize=8.0, va="center", color=A_INK)
        elif lab.startswith("t_enter"):
            ax0.text(t - 0.30, y + 0.22, lab, fontsize=8.0, va="bottom", ha="right", color=A_INK)
        elif lab.startswith("t_leave"):
            ax0.text(t + 0.28, y - 0.16, lab, fontsize=8.0, va="center", color=A_INK)
        else:
            ax0.text(t + 0.22, y + 0.11, lab, fontsize=8.0, va="bottom", color=A_INK)
        if t_prev is not None:
            ax0.annotate("", xy=(t, y), xytext=(t_prev, y_prev),
                         arrowprops=dict(arrowstyle="->", color=A_MUTED, lw=0.7,
                                         shrinkA=3, shrinkB=3))
        t_prev, y_prev = t, y

    ax0.set_yticks(range(len(lanes)))
    ax0.set_yticklabels(lanes[::-1])
    ax0.tick_params(axis="y", length=0)
    ax0.set_ylim(-0.55, len(lanes) - 0.25)
    ax0.set_title("(a) 各环节时标与传递顺序（教学示例；要求各系统对时偏差 ≤ 10 ms）",
                  loc="left", fontsize=10.5)
    ax0.grid(axis="y", visible=False)

    t = np.array([x[0] for x in tr])
    p = np.array([x[1] for x in tr])
    ax.step([-1, 0, 22], [40, 70, 70], where="post", color=A_MUTED, ls="--", lw=1.1,
            label="主站设点")
    ax.plot(t, p, color=A_POS, lw=1.7, label="考核测点有功（10 ms 录波）")
    ax.axhspan(39, 41, color=A_NEG, alpha=0.14)
    ax.axhspan(69, 71, color=A_GOOD, alpha=0.14)
    for x, c in ((0.8, A_WARN), (s.t_leave_s, A_POS), (s.t_enter_s, A_GOOD)):
        ax.axvline(x, color=c, ls=":", lw=1.0)
        ax0.axvline(x, color=c, ls=":", lw=0.8, alpha=0.75)
    ax.text(8.2, 42.0, "起始判定带 40 ± 1 MW", fontsize=7.4, color=A_NEG, va="bottom")
    ax.text(21.6, 69.0, "目标判定带 70 ± 1 MW", fontsize=7.4, color=A_GOOD,
            ha="right", va="top")
    ax.text(0.985, 0.055,
            f"t_resp = {s.t_resp_s:.2f} s    v = {s.v_mw_s:.2f} MW/s    Δp = {s.dp_mw:.2f} MW\n"
            f"K1 = {k['K1']:.2f}   K2 = {k['K2']:.4f}   K3 = {k['K3']:.2f}   Kp = {k['Kp']:.4f}"
            "    全部合格",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.2, color=A_INK,
            bbox=dict(fc="white", ec="#B0B0B0", lw=0.6, boxstyle="square,pad=0.3"))
    ax.set_xlim(-1, 22)
    ax.set_ylim(36.5, 74.5)
    ax.set_xlabel("相对 T_cmd 的时间（s）")
    ax.set_ylabel("有功（MW）")
    ax.set_title("(b) 考核测点录波、判定带与指标复算（A1 阶跃 40 → 70 MW）",
                 loc="left", fontsize=10.5)
    ax.legend(fontsize=7.8, loc="center right", bbox_to_anchor=(0.995, 0.62))

    manifest("ch08_timeline", [round(m[0], 3) for m in marks]
             + [round(s.t_resp_s, 4), round(s.v_mw_s, 4), round(k["Kp"], 4)])
    save(fig, "ch08_timeline", tight=False)


@academic
def fig_zero_cross():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.4),
                                  gridspec_kw={"width_ratios": [1.38, 1.0]})
    fig.subplots_adjust(left=0.065, right=0.985, top=0.88, bottom=0.145, wspace=0.22)

    ax.step([-2, 0, 25], [10, -10, -10], where="post", color=A_MUTED, ls="--", lw=1.1,
            label="AGC 设点")
    nums = []
    series = ((0.0, A_GOOD), (1.0, A_WARN), (2.0, A_POS))
    for pause, color in series:
        tr = simulate_step(10.0, -10.0, t_end_s=25.0, zero_pause_s=pause)
        s = analyze_segment(tr, 0.0, 10.0, -10.0)
        k = region_indices(s)
        nums += [round(s.v_mw_s, 4), round(k["K1"], 4), round(k["Kp"], 4)]
        ax.plot([x[0] for x in tr], [x[1] for x in tr], color=color, lw=1.6,
                label=f"停顿 {pause:.0f} s：v = {s.v_mw_s:.2f} MW/s，K1 = {k['K1']:.2f}，"
                      f"Kp = {k['Kp']:.3f}")
    ax.axhspan(-0.6, 0.6, color=A_GRID, alpha=0.13)
    ax.axhline(0, color=A_GRID, lw=0.7)
    ax.annotate("过零附近：充放电模式切换\n停顿 0 ~ 2 s",
                xy=(6.0, 0.0), xytext=(14.2, -6.0), fontsize=7.6, color=A_MUTED,
                arrowprops=dict(arrowstyle="->", color=A_MUTED, lw=0.6))
    ax.set_xlim(-2, 25)
    ax.set_ylim(-12, 12)
    ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.set_xlabel("时间（s）")
    ax.set_ylabel("有功（MW）")
    ax.set_title("(a) +10 → -10 MW 过零响应（教学示例）", loc="left", fontsize=10.5)
    ax.legend(fontsize=7.4, loc="center right", bbox_to_anchor=(0.995, 0.62))

    steps = np.array([4, 8, 10, 14, 16, 20, 22, 30, 40])
    ax2.axvspan(8, 16, color=A_GRID, alpha=0.12)
    for pause, color in ((1.0, A_WARN), (2.0, A_POS)):
        k1 = []
        for d in steps:
            span = d - 2.0
            k1.append(span / (span / 2.0 + pause) / (100 / 60))
        ax2.plot(steps, k1, "o-", color=color, lw=1.5, ms=4.0)
    ax2.axhline(1.2, color=A_MUTED, ls="--", lw=0.9)
    ax2.axhline(1.0, color=A_GRID, ls=":", lw=1.0)
    ax2.text(4.4, 1.205, "无停顿 K1 = 1.2", fontsize=7.5, color=A_MUTED, va="bottom")
    ax2.text(4.4, 1.01, "K1 = 1（v = v_N）", fontsize=7.5, color=A_MUTED, va="bottom")
    ax2.text(36.5, 1.135, "停顿 1 s", fontsize=7.5, color=A_WARN, ha="center", va="bottom")
    ax2.text(36.5, 1.045, "停顿 2 s", fontsize=7.5, color=A_POS, ha="center", va="top")
    ax2.text(12.0, 0.50, "M1 步长\n8 ~ 16 MW", fontsize=7.3, color=A_MUTED,
             ha="center", va="center")
    ax2.annotate("2 s 停顿：\n步长 ≥ 22 MW\nK1 才回到 1",
                 xy=(22, 1.0), xytext=(27.5, 0.58), fontsize=7.3, color=A_POS,
                 arrowprops=dict(arrowstyle="->", color=A_POS, lw=0.6))
    ax2.set_xlim(2, 42)
    ax2.set_ylim(0.38, 1.30)
    ax2.set_xticks([4, 8, 16, 24, 32, 40])
    ax2.set_xlabel("过零步长 |ΔP|（MW）")
    ax2.set_ylabel("K1")
    ax2.set_title("(b) 停顿对 K1 的影响：步长越小越明显", loc="left", fontsize=10.5)

    manifest("ch08_zero_cross", nums)
    save(fig, "ch08_zero_cross", tight=False)


def main():
    print("[ch08_tests]")
    fig_timeline()
    fig_zero_cross()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
