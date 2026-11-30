# @AI_GENERATED
"""08 章配图。

ch08_timeline  ：A1 阶跃试验的多时刻证据（各环节时标泳道 + 并网点录波对齐）。
ch08_zero_cross：过零试验，停顿 0 / 1 / 2 s 下的响应，以及停顿对不同步长 K1 的影响。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import A1_K2_STAGES, analyze_segment, region_indices, simulate_step


def fig_timeline():
    tr = simulate_step(40.0, 70.0, t_end_s=22.0, dt_s=0.01)
    s = analyze_segment(tr, 0.0, 40.0, 70.0)
    fig, (ax0, ax) = plt.subplots(2, 1, figsize=(13, 7), sharex=True, gridspec_kw={"height_ratios": [1.2, 2]})
    lanes = ["主站", "通信网关", "EMS", "PCS", "考核测点"]
    marks = [(0.0, 0, "T_cmd 14:30:00.000\nC_SE_NC_1 = 70.0"), (0.15, 1, "T_gw +0.150"),
             (0.40, 2, "T_ems +0.400\n校验通过"), (0.60, 2, "T_disp +0.600"), (0.80, 3, "T_pcs +0.800"),
             (s.t_leave_s, 4, f"t_leave +{s.t_leave_s:.3f}"), (s.t_enter_s, 4, f"t_enter +{s.t_enter_s:.3f}")]
    cols = [C_GRID, C_CHG, C_PURPLE, C_ACC, C_DIS]
    for i, n in enumerate(lanes):
        ax0.axhline(len(lanes) - 1 - i, color=cols[i], lw=6, alpha=0.18)
    t_prev, y_prev = None, None
    for t, lane, lab in marks:
        y = len(lanes) - 1 - lane
        ax0.plot(t, y, "o", color=cols[lane], ms=8)
        if lab.startswith("T_disp"):
            ax0.text(t + 1.0, y - 0.05, lab, fontsize=8.3, va="center")
        else:
            ax0.text(t + 0.15, y + 0.18, lab, fontsize=8.3, va="bottom")
        if t_prev is not None:
            ax0.annotate("", xy=(t, y), xytext=(t_prev, y_prev), arrowprops=dict(arrowstyle="->", color=C_GRID, lw=0.9))
        t_prev, y_prev = t, y
    ax0.set_yticks(range(len(lanes)))
    ax0.set_yticklabels(lanes[::-1])
    ax0.set_ylim(-0.6, len(lanes) - 0.1)
    ax0.set_title("A1 阶跃试验：各环节时标（需统一对时，偏差 ≤ 10 ms）", fontsize=11)
    t = np.array([x[0] for x in tr])
    p = np.array([x[1] for x in tr])
    ax.step([-1, 0, 22], [40, 70, 70], where="post", color=C_GRID, ls="--", label="主站设点")
    ax.plot(t, p, color=C_DIS, lw=2.3, label="考核测点有功（10 ms 录波）")
    ax.axhspan(39, 41, color=C_ACC, alpha=0.15)
    ax.axhspan(69, 71, color=C_OK, alpha=0.15)
    for x, c in ((0.8, C_ACC), (s.t_leave_s, C_LIMIT), (s.t_enter_s, C_OK)):
        ax.axvline(x, color=c, ls=":", lw=1.2)
        ax0.axvline(x, color=c, ls=":", lw=1.2)
    k = region_indices(s)
    ax.text(0.99, 0.05, f"t_resp = {s.t_resp_s:.2f} s　v = {s.v_mw_s:.2f} MW/s　Δp = {s.dp_mw:.2f} MW\n"
            f"K1 {k['K1']:.2f}  K2 {k['K2']:.4f}  K3 {k['K3']:.2f}  Kp {k['Kp']:.4f}　全部合格",
            transform=ax.transAxes, ha="right", fontsize=10, bbox=dict(fc="white", ec=C_GRID))
    ax.set_xlim(-1, 22)
    ax.set_ylim(36, 74)
    ax.set_xlabel("相对 T_cmd 的时间 (s)")
    ax.set_ylabel("有功 (MW)")
    ax.legend(fontsize=9, loc="center right")
    manifest("ch08_timeline", [m[0] for m in marks] + [round(k["Kp"], 4)])
    save(fig, "ch08_timeline")


def fig_zero_cross():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={"width_ratios": [1.4, 1]})
    ax.step([-3, 0, 25], [10, -10, -10], where="post", color=C_GRID, ls="--", label="AGC 设点")
    nums = []
    for pause, color in ((0.0, C_CHG), (1.0, C_ACC), (2.0, C_DIS)):
        tr = simulate_step(10.0, -10.0, t_end_s=25.0, zero_pause_s=pause)
        s = analyze_segment(tr, 0.0, 10.0, -10.0)
        k = region_indices(s)
        nums += [round(s.v_mw_s, 4), round(k["K1"], 4), round(k["Kp"], 4)]
        ax.plot([x[0] for x in tr], [x[1] for x in tr], color=color, lw=2,
                label=f"停顿 {pause:.0f} s：v = {s.v_mw_s:.2f}，K1 = {k['K1']:.2f}，Kp = {k['Kp']:.3f}")
    ax.axhspan(-0.6, 0.6, color=C_LIMIT, alpha=0.08)
    ax.text(24, 0.8, "零功率附近：充放电模式切换", ha="right", fontsize=8.5, color=C_LIMIT)
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xlim(-3, 25)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("有功 (MW)")
    ax.set_title("过零试验 +10 → −10 MW（2 MW/s）", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper right")

    steps = np.array([4, 8, 10, 14, 16, 20, 30, 40])
    for pause, color in ((1.0, C_ACC), (2.0, C_DIS)):
        k1 = []
        for d in steps:
            span = d - 2.0
            k1.append(span / (span / 2.0 + pause) / (100 / 60))
        ax2.plot(steps, k1, "o-", color=color, lw=2, label=f"停顿 {pause:.0f} s")
    ax2.axhline(1.2, color=C_CHG, ls="--", label="无停顿 K1 = 1.2")
    ax2.axhline(1.0, color=C_LIMIT, ls=":", label="K1 = 1（v = v_N）")
    for d in (8, 16):
        ax2.axvline(d, color=C_GRID, ls=":", lw=0.8)
    ax2.text(8.3, 0.52, "M1 最小步长 8", fontsize=8.5, color=C_GRID)
    ax2.text(16.3, 0.52, "M1 最大步长 16", fontsize=8.5, color=C_GRID)
    ax2.set_xlabel("过零步长 |ΔP| (MW)")
    ax2.set_ylabel("K1")
    ax2.set_ylim(0.45, 1.3)
    ax2.set_title("停顿对 K1 的影响：步长越小越明显", fontsize=11)
    ax2.legend(fontsize=8.5, loc="lower right")
    manifest("ch08_zero_cross", nums)
    save(fig, "ch08_zero_cross")


def main():
    print("[ch08_tests]")
    fig_timeline()
    fig_zero_cross()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
