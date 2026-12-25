# @AI_GENERATED
"""09 章配图（学术风格）。

ch09_availability：故障二当月 30 天 × 24 h 的不可用时段分布，以及时长构成与 98% 门槛。
ch09_faults      ：故障一、三、四、五的特征波形（2×2）。
"""
from __future__ import annotations

import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_WARN, academic, manifest, plt, save)
from ems_lab.agc_core import Unit, accept_target, allocate, availability, unit_limits

TOTAL = 43200


@academic
def fig_availability():
    rng = np.random.default_rng(7)
    grid = np.zeros((30, 24 * 60))
    grid[11, 8 * 60:18 * 60] = 1           # 第 12 天光缆中断 10 h
    grid[20, 13 * 60:17 * 60] = 2          # 第 21 天 PCS 闭锁 4 h
    for d, m in zip(rng.integers(0, 30, 30), rng.integers(0, 1440, 30)):
        grid[d, m] = 3                     # 30 次短时重连
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.4),
                                  gridspec_kw={"width_ratios": [1.65, 1.0]})
    fig.subplots_adjust(left=0.06, right=0.985, top=0.88, bottom=0.15, wspace=0.22)
    cmap = ListedColormap(["#F4F1EA", A_POS, A_ACCENT, A_NEG])
    ax.imshow(grid, aspect="auto", cmap=cmap, interpolation="nearest",
              extent=[0, 24, 30.5, 0.5], vmin=0, vmax=3)
    ys, xs = np.where(grid == 3)
    ax.scatter(xs / 60, ys + 1, s=18, color=A_NEG, marker="|")
    ax.set_xlabel("时刻（h）")
    ax.set_ylabel("日")
    ax.set_xticks([0, 4, 8, 12, 16, 20, 24])
    ax.set_yticks([1, 5, 10, 15, 20, 25, 30])
    ax.set_title("(a) 当月 AGC 不可用时段分布（教学示例）", loc="left", fontsize=10.5)
    ax.annotate("第 12 天 08:00-18:00\n单通道光缆中断 600 min",
                xy=(13, 12), xytext=(13, 5.0), ha="center", fontsize=8.0, color=A_POS,
                arrowprops=dict(arrowstyle="->", color=A_POS, lw=0.7))
    ax.annotate("第 21 天 13:00-17:00\nPCS 闭锁 240 min",
                xy=(15, 21), xytext=(15, 26.5), ha="center", fontsize=8.0, color=A_ACCENT,
                arrowprops=dict(arrowstyle="->", color=A_ACCENT, lw=0.7))
    ax.legend(handles=[Patch(fc=A_POS, ec="none", label="光缆中断"),
                       Patch(fc=A_ACCENT, ec="none", label="PCS 闭锁"),
                       Patch(fc=A_NEG, ec="none", label="短时重连 30 次 × 1 min")],
              loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=3, fontsize=7.8,
              handlelength=1.2, columnspacing=1.2)
    ax.grid(False)

    rows = [(1, "故障月", [("光缆中断", 600, A_POS), ("PCS 闭锁", 240, A_ACCENT),
                          ("短时重连", 30, A_NEG)], 870),
            (0, "整改后", [("PCS 闭锁", 240, A_ACCENT), ("短时重连", 30, A_NEG)], 270)]
    for y, name, segs, total in rows:
        left = 0.0
        for label, v, c in segs:
            ax2.barh(y, v, left=left, color=c, height=0.42, edgecolor="white", lw=0.6)
            if v >= 150:
                ax2.text(left + v / 2, y, f"{label}\n{v}", ha="center", va="center",
                         fontsize=8.0, color="white")
            else:
                ax2.annotate(f"{label} {v}",
                             xy=(left + v / 2, y - 0.21),
                             xytext=(left + v / 2 + 45, y - 0.58),
                             ha="left", va="center", fontsize=7.4, color=A_NEG,
                             arrowprops=dict(arrowstyle="->", color=A_NEG, lw=0.6))
            left += v
        ax2.text(10, y + 0.31,
                 f"{name}合计 {total} min → 投运率 {availability(TOTAL, total):.2%}",
                 va="bottom", ha="left", fontsize=7.6, color=A_INK)

    lim = TOTAL * 0.02
    ax2.axvline(lim, color=A_POS, ls="--", lw=1.2)
    ax2.text(lim + 12, 1.90, f"98% 门槛 {lim:.0f} min", color=A_POS, fontsize=8.0,
             va="center", ha="left")
    ax2.text(10, 1.90, "要求 98%，允许不可用 864 min", color=A_MUTED, fontsize=7.4,
             va="center", ha="left")
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["整改后", "故障月"])
    ax2.set_xlim(0, 1120)
    ax2.set_ylim(-0.72, 2.08)
    ax2.set_xlabel("月不可用时长（min）")
    ax2.set_title("(b) 不可用时长构成与整改对比", loc="left", fontsize=10.5)
    ax2.grid(axis="y", visible=False)
    manifest("ch09_availability", [600, 240, 30, 870, lim,
                                   round(availability(TOTAL, 870), 6),
                                   round(availability(TOTAL, 270), 6)])
    save(fig, "ch09_availability", tight=False)


@academic
def fig_faults():
    fig, axes = plt.subplots(2, 2, figsize=(14.6, 9.0))
    fig.subplots_adjust(left=0.065, right=0.985, top=0.94, bottom=0.085, wspace=0.22, hspace=0.34)

    # (a) 故障一：指令死区过大
    ax = axes[0, 0]
    sp = [(0, 50), (10, 51), (20, 52), (30, 53), (40, 54), (50, 54)]
    tgt, eff = 50.0, []
    for _t, c in sp:
        if accept_target(c, tgt, 2.0):
            tgt = c
        eff.append(tgt)
    ts = [x[0] for x in sp]
    vals = [x[1] for x in sp]
    ax.step(ts, vals, where="post", color=A_MUTED, ls="--", lw=1.4, label="主站设点（1 MW 步长）")
    ax.step(ts, eff, where="post", color=A_POS, lw=1.8, ls="-", label="死区 2 MW 的有效目标")
    ax.fill_between(ts, vals, eff, step="post", color=A_POS, alpha=0.14)
    for x0, x1 in ((10, 20), (30, 40)):
        ax.axvspan(x0, x1, color=A_WARN, alpha=0.10)
    ax.annotate("阴影：设点被死区忽略\n未响应 → K2 = 0，该段 Kp = 0\n设点与有效目标差 1 MW = 允许偏差",
                xy=(15, 50.45), xytext=(21.5, 49.55), fontsize=7.4, color=A_INK,
                arrowprops=dict(arrowstyle="->", color=A_MUTED, lw=0.6))
    ax.set_xlim(-1, 55)
    ax.set_ylim(49.3, 55.3)
    ax.set_xlabel("时间（s）")
    ax.set_ylabel("目标出力（MW）")
    ax.set_title("(a) 故障一：指令死区 2 MW 过大（教学示例）", loc="left", fontsize=10.2)
    ax.legend(fontsize=7.6, loc="upper left")

    # (b) 故障三：SOC 偏高时下调能力不足
    ax = axes[0, 1]
    socs = np.linspace(0.70, 0.90, 81)
    lows = [sum(unit_limits(Unit(f"U{i}", s, 0.0))[0] for i in range(4)) for s in socs]
    ax.plot(socs * 100, lows, color=A_NEG, lw=1.8, label="全站可调下限（4 单元合计）")
    r = allocate([Unit(f"U{i}", 0.88, 10.0) for i in range(1, 5)], -60.0)
    ax.axhline(40, color=A_MUTED, ls=":", lw=0.9)
    ax.axhline(-60, color=A_POS, ls="--", lw=1.0)
    ax.text(70.3, 42.0, "当前出力 +40 MW", fontsize=7.4, color=A_MUTED)
    ax.text(70.3, -57.0, "主站设点 -60 MW", fontsize=7.4, color=A_POS)
    ax.plot(88, -16, "o", color=A_POS, ms=5.5, mec="white", mew=0.5, zorder=5)
    ax.axvline(88, color=A_GRID, ls=":", lw=0.8)
    ax.annotate(f"SOC 88%：全站可调下限 -16 MW\n当前 +40 MW → 可下调 56 MW\n"
                f"主站设点 -60 MW → 缺口 {r['shortfall']:.0f} MW",
                xy=(88, -16), xytext=(70.4, -31), fontsize=7.3, color=A_INK,
                arrowprops=dict(arrowstyle="->", color=A_POS, lw=0.6))
    ax.set_xlim(69.5, 91)
    ax.set_ylim(-108, 58)
    ax.set_xticks([70, 75, 80, 85, 90])
    ax.set_xlabel("单元 SOC（%）")
    ax.set_ylabel("全站功率（MW）")
    ax.set_title("(b) 故障三：SOC 88% 时下调能力不足", loc="left", fontsize=10.2)
    ax.legend(fontsize=7.4, loc="upper right")

    # (c) 故障四：新设点覆盖一次调频增量
    ax = axes[1, 0]
    t = np.arange(0, 60, 0.5)
    agc = np.where(t < 20, 70.0, 72.0)
    pfr = np.where((t >= 10) & (t < 45), 4.0, 0.0)
    ax.axvspan(10, 45, color=A_GRID, alpha=0.10)
    ax.step(t, agc + pfr, where="post", color=A_GOOD, lw=1.8,
            label="正确：P_base_eff + ΔP_pfr")
    ax.step(t, np.where(t >= 20, 72.0, agc + pfr), where="post", color=A_POS, lw=1.6, ls="--",
            label="错误：新设点分支写 P_total = 设点")
    ax.annotate("t = 20 s 新设点 72 到达：\n正确叠加 PFR → 76 MW\n错误覆盖 → 72 MW（丢 4 MW）",
                xy=(20, 75.0), xytext=(23.5, 80.8), fontsize=7.4, color=A_INK,
                va="top", arrowprops=dict(arrowstyle="->", color=A_POS, lw=0.6))
    ax.text(11, 71.1, "ΔP_pfr = +4 MW（10 ~ 45 s）", fontsize=7.4, color=A_MUTED)
    ax.set_xlim(0, 60)
    ax.set_ylim(66, 82.5)
    ax.set_xticks([0, 10, 20, 30, 40, 50, 60])
    ax.set_xlabel("时间（s）")
    ax.set_ylabel("总目标 / 有功（MW）")
    ax.set_title("(c) 故障四：新设点覆盖一次调频增量", loc="left", fontsize=10.2)
    ax.legend(fontsize=7.2, loc="lower left", bbox_to_anchor=(0.005, 0.01))

    # (d) 故障五：标度化系数误解
    ax = axes[1, 1]
    cmds = np.array([40.0, 55.0, 70.0, 85.0])
    raw = cmds * 10.0
    x = np.arange(4)
    ax.axhspan(100, 2000, color=A_POS, alpha=0.06)
    ax.axhline(100, color=A_MUTED, ls="--", lw=1.0)
    ax.text(3.42, 112, "物理极限 100 MW → 否定确认", ha="right", va="bottom",
            fontsize=7.4, color=A_MUTED)
    ax.vlines(x, cmds, raw, color=A_GRID, ls=":", lw=0.9)
    ax.plot(x, cmds, "o", color=A_GOOD, ms=5.5, mec="white", mew=0.5, label="主站本意（MW）")
    ax.plot(x, raw, "D", color=A_POS, ms=5.0, mec="white", mew=0.5,
            label="错误直读 raw（MW）")
    for xi, rv in zip(x, raw):
        ax.text(xi, rv * 1.16, f"{int(rv)}", ha="center", va="bottom", fontsize=7.2, color=A_POS)
    ax.set_yscale("log")
    ax.set_ylim(25, 1800)
    ax.set_yticks([30, 100, 300, 1000])
    ax.set_yticklabels(["30", "100", "300", "1000"])
    ax.set_xlim(-0.5, 3.5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"本意 {int(c)} MW" for c in cmds])
    ax.set_xlabel("主站设点")
    ax.set_ylabel("数值（MW，对数刻度）")
    ax.set_title("(d) 故障五：系数 0.1 MW 被当作工程值", loc="left", fontsize=10.2)
    ax.legend(fontsize=7.2, loc="upper right")
    ax.text(0.985, 0.035, "raw = 本意 × 10；正确解析应为 raw × 0.1 = 本意",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=7.2, color=A_MUTED)

    manifest("ch09_faults", [r["shortfall"], 600, 240, 30, 870, 270, 4.0, 17.0, 56.0, 72.0, 76.0])
    save(fig, "ch09_faults", tight=False)


def main():
    print("[ch09_diagnostics]")
    fig_availability()
    fig_faults()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
