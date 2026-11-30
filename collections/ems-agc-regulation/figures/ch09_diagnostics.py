# @AI_GENERATED
"""09 章配图。

ch09_availability：故障二当月 30 天 × 24 h 的不可用时段分布，以及时长构成与 98% 门槛。
ch09_faults      ：故障一、三、四、五的特征波形（2×2）。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import Unit, accept_target, allocate, availability, unit_limits

TOTAL = 43200


def fig_availability():
    rng = np.random.default_rng(7)
    grid = np.zeros((30, 24 * 60))
    grid[11, 8 * 60:18 * 60] = 1           # 第 12 天光缆中断 10 h
    grid[20, 13 * 60:17 * 60] = 2          # 第 21 天 PCS 闭锁 4 h
    for d, m in zip(rng.integers(0, 30, 30), rng.integers(0, 1440, 30)):
        grid[d, m] = 3                     # 30 次短时重连
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.6, 1]})
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(["#e8f5f1", C_DIS, C_ACC, C_CHG])
    ax.imshow(np.repeat(grid, 1, axis=0), aspect="auto", cmap=cmap, interpolation="nearest",
              extent=[0, 24, 30.5, 0.5], vmin=0, vmax=3)
    ys, xs = np.where(grid == 3)
    ax.scatter(xs / 60, ys + 1, s=18, color=C_CHG, marker="|")
    ax.set_xlabel("时刻 (h)")
    ax.set_ylabel("日")
    ax.set_title("当月 AGC 不可用时段分布", fontsize=11)
    ax.text(13, 10.9, "第 12 天 08:00–18:00 单通道光缆中断 600 min", fontsize=8.8, ha="center", color=C_DIS)
    ax.text(15, 19.9, "第 21 天 13:00–17:00 PCS 闭锁 240 min", fontsize=8.8, ha="center", color="#a05a1c")
    ax.text(0.2, 30.2, "| 短时重连 30 次 × 1 min", fontsize=8.5, color=C_CHG)

    items = [("光缆中断", 600, C_DIS), ("PCS 闭锁", 240, C_ACC), ("短时重连", 30, C_CHG)]
    left = 0
    for name, v, c in items:
        ax2.barh(1, v, left=left, color=c, height=0.45)
        if v > 100:
            ax2.text(left + v / 2, 1, f"{name}\n{v}", ha="center", va="center", fontsize=8.5, color="white")
        else:
            ax2.annotate(f"{name} {v}", xy=(left + v / 2, 1.22), xytext=(left - 120, 1.5), fontsize=8.5,
                         arrowprops=dict(arrowstyle="->", color=C_CHG), color=C_CHG)
        left += v
    ax2.barh(0, 30 + 240, color=[C_OK], height=0.45)
    ax2.text(10, 0, "双通道后：闭锁 240 + 重连 30", ha="left", va="center", fontsize=8.5, color="white")
    lim = TOTAL * 0.02
    ax2.axvline(lim, color=C_LIMIT, ls="--", lw=2)
    ax2.text(lim + 8, 0.45, f"98% 门槛\n{lim:.0f} min", color=C_LIMIT, fontsize=9)
    ax2.text(left + 10, 1, f"{availability(TOTAL, left):.2%}", va="center", fontsize=10, color=C_LIMIT)
    ax2.text(280, 0, f"{availability(TOTAL, 270):.2%}", va="center", fontsize=10, color=C_OK)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["整改后", "故障月"])
    ax2.set_xlim(0, 1100)
    ax2.set_ylim(-0.5, 1.7)
    ax2.set_xlabel("月不可用时长 (min)")
    ax2.set_title("不可用时长构成与投运率", fontsize=11)
    manifest("ch09_availability", [600, 240, 30, 870, lim, round(availability(TOTAL, 870), 6),
                                   round(availability(TOTAL, 270), 6)])
    save(fig, "ch09_availability")


def fig_faults():
    fig, axes = plt.subplots(2, 2, figsize=(14, 8.4))
    # 故障一
    ax = axes[0, 0]
    sp = [(0, 50), (10, 51), (20, 52), (30, 53), (40, 54), (50, 54)]
    tgt, eff = 50.0, []
    for t, c in sp:
        if accept_target(c, tgt, 2.0):
            tgt = c
        eff.append(tgt)
    ts = [x[0] for x in sp]
    ax.step(ts, [x[1] for x in sp], where="post", color=C_GRID, lw=1.6, label="主站设点（1 MW 步长）")
    ax.step(ts, eff, where="post", color=C_LIMIT, lw=2.2, label="死区 2 MW 的有效目标")
    ax.fill_between(ts, [x[1] for x in sp], eff, step="post", color=C_LIMIT, alpha=0.15)
    ax.text(12, 52.6, "被忽略段：出力不动\nK2 = 0，偏差 1 MW → K3 = 0", fontsize=8.8, color=C_LIMIT)
    ax.set_title("故障一：指令死区过大", fontsize=10.5)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("MW")
    ax.legend(fontsize=8.5, loc="lower right")
    # 故障三
    ax = axes[0, 1]
    socs = np.linspace(0.70, 0.90, 41)
    lows = [sum(unit_limits(Unit(f"U{i}", s, 0.0))[0] for i in range(4)) for s in socs]
    ax.plot(socs * 100, lows, color=C_CHG, lw=2.2, label="全站可调下限（4 单元合计）")
    ax.axhline(-100, color=C_GRID, ls=":")
    r = allocate([Unit(f"U{i}", 0.88, 10.0) for i in range(4)], -60.0)
    ax.plot(88, -16, "o", color=C_LIMIT, ms=8)
    ax.annotate(f"SOC 88%：下限 −16 MW\n下调到 −60 MW 缺口 {r['shortfall']:.0f} MW", xy=(88, -16), xytext=(80.5, -6),
                fontsize=8.8, color=C_LIMIT, arrowprops=dict(arrowstyle="->", color=C_LIMIT))
    ax.set_xlabel("单元 SOC (%)")
    ax.set_ylabel("MW")
    ax.set_title("故障三：SOC 偏高时充电能力快速收缩", fontsize=10.5)
    ax.legend(fontsize=8.5, loc="lower right")
    # 故障四
    ax = axes[1, 0]
    t = np.arange(0, 60, 0.5)
    agc = np.where(t < 20, 70, 72)
    pfr = np.where((t >= 10) & (t < 45), 4, 0)
    ax.step(t, agc + pfr, where="post", color=C_OK, lw=2.2, label="正确：基点 + ΔP_pfr")
    ax.step(t, np.where(t >= 20, 72, agc + pfr), where="post", color=C_LIMIT, lw=2, ls="--",
            label="错误：P_total = AGC 设点")
    ax.axvspan(10, 45, color=C_DIS, alpha=0.06)
    ax.text(32, 77, "20 s 新设点到达，一次调频 +4 MW 被清零", fontsize=8.8, ha="center", color=C_LIMIT)
    ax.set_ylim(66, 79)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("MW")
    ax.set_title("故障四：AGC 设点覆盖一次调频增量", fontsize=10.5)
    ax.legend(fontsize=8.5, loc="lower right")
    # 故障五
    ax = axes[1, 1]
    cmds = np.array([40, 55, 70, 85])
    ax.bar(np.arange(4) - 0.2, cmds, 0.38, color=C_OK, label="主站本意（MW）")
    ax.bar(np.arange(4) + 0.2, cmds * 10, 0.38, color=C_LIMIT, alpha=0.7, label="按工程值解析标度化原始值")
    ax.axhline(100, color=C_GRID, ls="--")
    ax.text(3.45, 110, "物理极限 100 MW → 否定确认", ha="right", fontsize=8.8, color=C_GRID)
    ax.set_yscale("log")
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"设点 {c}" for c in cmds])
    ax.set_ylabel("MW（对数）")
    ax.set_title("故障五：C_SE_NB_1（系数 0.1 MW）被当作工程值", fontsize=10.5)
    ax.legend(fontsize=8.5, loc="upper left")
    manifest("ch09_faults", [r["shortfall"]])
    save(fig, "ch09_faults")


def main():
    print("[ch09_diagnostics]")
    fig_availability()
    fig_faults()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
