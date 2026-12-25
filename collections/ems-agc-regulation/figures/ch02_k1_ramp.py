# @AI_GENERATED
"""02 章配图。

ch02_k1_bottleneck：限速链三层取最小值（左）+ 现场配置下 A1 的响应与"应有轨迹"之间的缺失电量（右）。
ch02_k1_repair    ：逐层修复四个阶段的 A1 响应曲线与 v、K1、t_resp、Kp 对照表。
ch02_deadband     ：小步长设点序列在 0.3 MW 与 2 MW 死区下的有效目标、出力与偏差；目标与轨迹的区别。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_K1, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import (accept_target, analyze_segment, pn_per_min_to_mw_s, ramp_step,
                              region_indices, simulate_step)

V_N = pn_per_min_to_mw_s(1.0)
TARGET = V_N * 1.2
_trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz


def seg(ramp):
    tr = simulate_step(40.0, 70.0, ramp_mw_s=ramp, t_end_s=60.0)
    s = analyze_segment(tr, 0.0, 40.0, 70.0)
    return tr, s, region_indices(s)


def fig_k1_bottleneck():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1, 1.4]})
    labels = ["PCS 斜率参数\n(4 × 0.2 MW/s)", "EMS 安全限速", "分配模块"]
    vals = [0.8, 1.0, 1.2]
    y = np.arange(3)[::-1]
    bars = ax.barh(y, vals, 0.5, color=[C_K1, C_ACC, C_OK])
    bars[0].set_edgecolor(C_LIMIT)
    bars[0].set_linewidth(2.6)
    ax.axvline(V_N, color=C_LIMIT, ls="--", lw=2, label=f"v_N = {V_N:.3f} MW/s")
    ax.axvline(TARGET, color=C_OK, ls=":", lw=2, label=f"整定目标 1.2·v_N = {TARGET:.1f} MW/s")
    for yi, v in zip(y, vals):
        ax.text(2.08, yi, f"{v:.1f} MW/s\n= {v * 60 / 100:.2f} Pn/min", va="center", fontsize=9.5)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 2.75)
    ax.set_xlabel("限速 (MW/s)")
    ax.set_title("限速链：有效速率 = min(0.8, 1.0, 1.2) = 0.8 MW/s", fontsize=11)
    ax.legend(fontsize=8.5, loc="lower right")

    tr, s, k = seg(0.8)
    t = np.array([x[0] for x in tr])
    p = np.array([x[1] for x in tr])
    t_req = np.clip(40 + V_N * np.clip(t - 0.8, 0, None), 40, 70)
    ax2.step([-3, 0, 60], [40, 70, 70], where="post", color=C_GRID, ls="--", lw=1.3, label="AGC 设点")
    ax2.plot(t, t_req, color=C_OK, lw=1.8, label=f"按 v_N 爬坡的参考轨迹（{V_N:.2f} MW/s）")
    ax2.plot(t, p, color=C_DIS, lw=2.4, label="现场配置实际出力（0.8 MW/s）")
    ax2.fill_between(t, p, t_req, where=t_req > p, color=C_LIMIT, alpha=0.15)
    lost = float(_trapz(np.clip(t_req - p, 0, None), t)) / 3600
    ax2.text(19.5, 61, f"相对参考轨迹\n少发 {lost * 1000:.0f} kWh", color=C_LIMIT, fontsize=9.5)
    ax2.axvline(s.t_enter_s, color=C_DIS, ls=":")
    ax2.text(s.t_enter_s + 0.5, 42, f"t_enter = {s.t_enter_s:.1f} s", fontsize=9, color=C_DIS)
    ax2.text(0.98, 0.05, f"v = {s.v_mw_s:.2f} MW/s → K1 = {k['K1']:.2f}\nKp = {k['Kp']:.3f}（规则乙）",
             transform=ax2.transAxes, ha="right", fontsize=10, bbox=dict(fc="white", ec=C_GRID))
    ax2.set_xlim(-3, 60)
    ax2.set_ylim(36, 74)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("并网点有功 (MW)")
    ax2.set_title("A1（40 → 70 MW）在现场配置下的响应", fontsize=11)
    ax2.legend(fontsize=8.5, loc="lower right", bbox_to_anchor=(1.0, 0.18))
    manifest("ch02_k1_bottleneck", [0.8, 1.0, 1.2, round(V_N, 3), round(s.t_enter_s, 2), round(k["Kp"], 4)])
    save(fig, "ch02_k1_bottleneck")


def fig_k1_repair():
    stages = [("现场配置", 0.8, "PCS"), ("修 PCS", 1.0, "EMS"), ("修 EMS", 1.2, "分配"), ("三层均修", 2.0, "—")]
    colors = [C_LIMIT, C_ACC, C_PURPLE, C_OK]
    fig = plt.figure(figsize=(13, 6.8))
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 1.25], hspace=0.22)
    ax = fig.add_subplot(gs[0])
    rows = []
    ax.step([-3, 0, 60], [40, 70, 70], where="post", color=C_GRID, ls="--", lw=1.3, label="AGC 设点")
    ax.axhspan(69, 71, color=C_OK, alpha=0.12)
    ax.axhspan(39, 41, color=C_ACC, alpha=0.12)
    for (name, v, bott), c in zip(stages, colors):
        tr, s, k = seg(v)
        ax.plot([x[0] for x in tr], [x[1] for x in tr], color=c, lw=2.2, label=f"{name}：有效 {v:.1f} MW/s")
        ax.plot(s.t_enter_s, 69, "o", color=c)
        rows.append([name, f"{v:.1f}", bott, f"{s.t_resp_s:.2f}", f"{s.t_enter_s:.1f}",
                     f"{k['K1']:.2f}", f"{k['K2']:.4f}", f"{k['Kp']:.4f}"])
    ax.set_xlim(-3, 60)
    ax.set_ylim(36, 74)
    ax.set_ylabel("并网点有功 (MW)")
    ax.set_title("逐层修复：每修一层，瓶颈转移到下一个最小层（圆点为进入目标带 69 MW 的时刻）", fontsize=11)
    ax.legend(fontsize=9, loc="lower right")
    ax.set_xlabel("时间 (s)")
    axt = fig.add_subplot(gs[1])
    axt.axis("off")
    tb = axt.table(cellText=rows, colLabels=["阶段", "有效速率 MW/s", "当前瓶颈", "t_resp s", "t_enter s",
                                             "K1", "K2", "Kp（规则乙）"], loc="center", cellLoc="center")
    tb.auto_set_font_size(False)
    tb.set_fontsize(9.5)
    tb.scale(1, 1.45)
    for i, c in enumerate(colors, start=1):
        tb[i, 0].set_text_props(color=c, fontweight="bold")
    manifest("ch02_k1_repair", [float(r[7]) for r in rows])
    save(fig, "ch02_k1_repair")


def deadband_run(db, setpoints, t_cmd, t_end=80.0, dt=0.1, ramp=2.0):
    tgt, ref = setpoints[0][1], setpoints[0][1]
    out = {"t": [], "cmd": [], "tgt": [], "p": [], "accepted": []}
    idx = 0
    cmd = setpoints[0][1]
    p_hist = [ref] * 9   # 0.8 s 时延 + 0.1 s 步长
    for i in range(int(t_end / dt) + 1):
        t = i * dt
        while idx + 1 < len(setpoints) and t >= setpoints[idx + 1][0] - 1e-9:
            idx += 1
            cmd = setpoints[idx][1]
            ok = accept_target(cmd, tgt, db)
            if ok:
                tgt = cmd
            out["accepted"].append((setpoints[idx][0], cmd, ok))
        ref = ramp_step(ref, tgt, ramp, dt)
        p_hist.append(ref)
        out["t"].append(t)
        out["cmd"].append(cmd)
        out["tgt"].append(tgt)
        out["p"].append(p_hist[-9] + 0.15)
    return {k: (np.array(v) if k != "accepted" else v) for k, v in out.items()}


def fig_deadband():
    sp = [(0, 50.0), (8, 51.0), (16, 52.0), (24, 53.0), (32, 52.6), (40, 53.4), (48, 54.4), (56, 54.0), (64, 55.0)]
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 7.6), sharex="col",
                             gridspec_kw={"height_ratios": [2.2, 1], "width_ratios": [1.5, 1]})
    nums = []
    for db, c, ls in ((0.3, C_OK, "-"), (2.0, C_LIMIT, "-")):
        r = deadband_run(db, sp, None)
        axes[0, 0].step(r["t"], r["tgt"], where="post", color=c, lw=1.6, ls="--", alpha=0.9,
                        label=f"有效目标（死区 {db} MW）")
        axes[0, 0].plot(r["t"], r["p"], color=c, lw=2.2, ls=ls, label=f"并网点出力（死区 {db} MW）")
        dev = np.abs(r["p"] - r["cmd"])
        axes[1, 0].plot(r["t"], dev, color=c, lw=2, label=f"死区 {db} MW")
        ign = sum(1 for _t, _c, ok in r["accepted"] if not ok)
        nums.append(ign)
        for tt, cc, ok in r["accepted"]:
            if not ok:
                axes[0, 0].plot(tt, cc, "x", color=c, ms=9, mew=2)
    axes[0, 0].step([x[0] for x in sp] + [80], [x[1] for x in sp] + [sp[-1][1]], where="post",
                    color=C_GRID, lw=1.2, label="主站设点")
    axes[0, 0].set_ylabel("有功 (MW)")
    axes[0, 0].set_title("小步长设点序列：× 为被死区忽略的设点", fontsize=11)
    axes[0, 0].legend(fontsize=8.2, loc="upper left", ncol=1)
    axes[1, 0].axhline(1.0, color=C_GRID, ls="--")
    axes[1, 0].text(79, 1.03, "Δp_allow = 1.0 MW（K3 = 0）", ha="right", fontsize=8.5, color=C_GRID)
    axes[1, 0].axhline(0.3, color=C_OK, ls=":")
    axes[1, 0].set_ylabel("|出力 - 设点| (MW)")
    axes[1, 0].set_xlabel("时间 (s)")
    axes[1, 0].set_ylim(0, 2.2)
    axes[1, 0].legend(fontsize=8.5, loc="upper left")

    ax = axes[0, 1]
    sp2 = [(0, 70.0), (8, 60.0)]
    ref, dt = 40.0, 1.0
    ts, tgts, refs = [], [], []
    for k in range(0, 21):
        t = k * dt
        tgt = sp2[1][1] if t >= sp2[1][0] else sp2[0][1]
        ts.append(t)
        tgts.append(tgt)
        refs.append(ref)
        ref = ramp_step(ref, tgt, 2.0, dt)
    act = [40.0] + [refs[max(0, i - 1)] + 0.15 for i in range(1, len(refs))]
    ax.step(ts, tgts, where="post", color=C_GRID, ls="--", lw=1.5, label="有效目标（原样保存设点）")
    ax.step(ts, refs, where="post", color=C_OK, lw=2.2, label="轨迹 P_ref：每周期最多移动 v·Δt = 2 MW")
    ax.plot(ts, act, color=C_DIS, lw=1.8, label="并网点出力（滞后约 1 个周期）")
    ax.annotate("8 s 收到新设点 60 MW\n轨迹在 56 MW 处继续上行到 60", xy=(8, 56), xytext=(10.5, 46),
                fontsize=8.5, arrowprops=dict(arrowstyle="->", color=C_GRID))
    ax.set_ylabel("MW")
    ax.set_ylim(36, 74)
    ax.set_title("目标与轨迹：限速只作用于轨迹", fontsize=11)
    ax.legend(fontsize=8, loc="lower right")
    axes[1, 1].axis("off")
    axes[1, 1].text(0.02, 0.9, "死区上限 = min(最小步长/2, 0.3·Δp_allow)\n"
                    "         = min(1.0/2, 0.3×1.0) = 0.3 MW\n\n"
                    "与当前有效目标比较：小步长会累积，\n"
                    "累积到死区即更新，最大未跟踪偏差 ≤ 死区。\n"
                    f"本例：死区 0.3 MW 忽略 {nums[0]} 条，2 MW 忽略 {nums[1]} 条。",
                    transform=axes[1, 1].transAxes, va="top", fontsize=9.5,
                    bbox=dict(fc="#f7f7f9", ec=C_GRID))
    manifest("ch02_deadband", nums)
    save(fig, "ch02_deadband")


def main():
    print("[ch02_k1_ramp]")
    fig_k1_bottleneck()
    fig_k1_repair()
    fig_deadband()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
