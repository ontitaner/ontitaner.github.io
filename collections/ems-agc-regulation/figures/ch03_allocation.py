# @AI_GENERATED
"""03 章配图。

ch03_allocation ：A2 状态下各单元的双向功率窗口、三种分配方式的单元设点、U2 降额后的补差。
ch03_soc_balance：同一天的设点序列下，按可调空间与按可用能量两种分配方式的单元 SOC 演化。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import M1_TARGETS, STATION, Unit, allocate, soc_allocation_sim, supplement, unit_limits

UCOL = [C_DIS, C_ACC, C_CHG, C_PURPLE]


def units():
    return [Unit("U1", 0.60, 10.0), Unit("U2", 0.55, 10.0), Unit("U3", 0.40, 10.0), Unit("U4", 0.15, 10.0)]


def fig_allocation():
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.4), gridspec_kw={"width_ratios": [1.25, 1.2, 1]})
    ax = axes[0]
    us = units()
    for i, u in enumerate(us):
        p_min, p_max = unit_limits(u)
        y = 3 - i
        ax.barh(y, 25, left=-25, color="#eeeeee", height=0.55)
        ax.barh(y, p_max - p_min, left=p_min, color=UCOL[i], alpha=0.35, height=0.55)
        ax.plot([u.p_mw], [y], "kD", ms=6)
        sp = allocate(units(), 70.0)["setpoints"][u.name]
        ax.annotate("", xy=(sp, y), xytext=(u.p_mw, y), arrowprops=dict(arrowstyle="->", color="k", lw=1.6))
        ax.text(26.5, y, f"SOC {u.soc:.0%}\n[{p_min:+.0f}, {p_max:+.0f}] MW", va="center", fontsize=9)
    ax.axvline(0, color=C_GRID, lw=0.8)
    ax.set_yticks([3, 2, 1, 0])
    ax.set_yticklabels([u.name for u in us])
    ax.set_xlim(-27, 40)
    ax.set_xlabel("单元有功 (MW)，放电为正")
    ax.set_title("A2 单元功率窗口（色带）\n◆ 当前 10 MW → 箭头为 A1 分配后的设点", fontsize=10.5)
    ax.text(-26, -0.62, "U4：放电被能量约束 (0.15−0.10)×50/0.25 = 10 MW 截断，充电仍为 −25 MW",
            fontsize=8.5, color=C_GRID)
    ax.set_ylim(-0.9, 3.5)

    ax = axes[1]
    modes = [("capacity", "按容量"), ("available", "按可调空间"), ("soc", "按可用能量")]
    x = np.arange(3)
    bottom = np.zeros(3)
    res = {m: allocate(units(), 70.0, m)["setpoints"] for m, _ in modes}
    for i, name in enumerate(["U1", "U2", "U3", "U4"]):
        vals = np.array([res[m][name] for m, _ in modes])
        ax.bar(x, vals, 0.55, bottom=bottom, color=UCOL[i], label=name)
        for xi, v, b in zip(x, vals, bottom):
            ax.text(xi, b + v / 2, f"{v:.1f}", ha="center", va="center", fontsize=9, color="white", fontweight="bold")
        bottom += vals
    ax.axhline(70, color=C_GRID, ls="--")
    ax.text(2.35, 71, "全站目标 70 MW", ha="right", fontsize=8.5, color=C_GRID)
    ax.set_xticks(x)
    ax.set_xticklabels([n for _, n in modes])
    ax.set_ylim(0, 80)
    ax.set_ylabel("单元设点 (MW)")
    ax.set_title("A1（+30 MW）三种分配方式", fontsize=10.5)
    ax.legend(fontsize=8.5, ncol=4, loc="upper left")

    ax = axes[2]
    sp = allocate(units(), 70.0)["setpoints"]
    act = dict(sp)
    act["U2"] = 15.0
    new = supplement(units(), sp, act)
    names = ["U1", "U2", "U3", "U4"]
    xx = np.arange(4)
    ax.bar(xx - 0.27, [sp[n] for n in names], 0.26, color="#cfd4dc", label="初次分配")
    ax.bar(xx, [act[n] for n in names], 0.26, color=C_LIMIT, alpha=0.75, label="实际（U2 降额）")
    ax.bar(xx + 0.27, [new[n] for n in names], 0.26, color=C_OK, label="补差后设点")
    for i, n in enumerate(names):
        ax.text(i + 0.27, new[n] + 0.4, f"{new[n]:.1f}", ha="center", fontsize=8.5)
    ax.set_xticks(xx)
    ax.set_xticklabels(names)
    ax.set_ylim(0, 30)
    ax.set_title(f"补差：缺口 {sum(sp[n] - act[n] for n in names):.0f} MW 转给 U1、U3\n合计 {sum(new.values()):.0f} MW",
                 fontsize=10.5)
    ax.legend(fontsize=8.5, loc="upper right")
    manifest("ch03_allocation", [round(v, 2) for m in res.values() for v in m.values()] + list(new.values()))
    save(fig, "ch03_allocation")


def fig_soc_balance():
    seq = list(M1_TARGETS) * 60       # 每段 0.1 h，共 24 h
    hours = np.arange(len(seq) + 1) * 0.1
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), sharey=True)
    nums = []
    cases = (("incremental", "available", "增量分配 · 按可调空间"),
             ("incremental", "soc", "增量分配 · 按可用能量"),
             ("absolute", "soc", "全量重分配 · 按可用能量"))
    for ax, (scheme, mode, title) in zip(axes, cases):
        r = soc_allocation_sim([0.60, 0.55, 0.40, 0.15], seq, 0.1, mode, scheme)
        circ = float(np.mean(r["circulation"]))
        nums.append(round(circ, 2))
        for i, (name, hist) in enumerate(r["soc"].items()):
            ax.plot(hours, np.array(hist) * 100, color=UCOL[i], lw=2, label=f"{name}：{hist[0]:.0%} → {hist[-1]:.1%}")
            nums.append(round(hist[-1], 4))
        spread0 = 60 - 15
        spread1 = (max(h[-1] for h in r["soc"].values()) - min(h[-1] for h in r["soc"].values())) * 100
        ax.axhspan(0, STATION.soc_min * 100, color=C_LIMIT, alpha=0.08)
        ax.axhline(STATION.soc_min * 100, color=C_LIMIT, ls=":", lw=1)
        ax.text(23.8, 11, "SOC 下限 10%", ha="right", fontsize=8.5, color=C_LIMIT)
        ax.set_title(f"{title}\nSOC 极差 {spread0:.0f} → {spread1:.1f} 个百分点，平均环流 {circ:.1f} MW",
                     fontsize=10.5)
        ax.set_xlabel("时间 (h)")
        ax.set_xlim(0, 24)
        ax.legend(fontsize=8, loc="upper right")
    axes[0].set_ylabel("单元 SOC (%)")
    axes[0].set_ylim(0, 70)
    fig.suptitle("M1 设点序列（+5/−3/+7/−9 MW 循环，每段 6 min），往返效率 88%：全站 SOC 每天下降约 6.4 个百分点",
                 fontsize=11)
    manifest("ch03_soc_balance", nums)
    save(fig, "ch03_soc_balance")


def main():
    print("[ch03_allocation]")
    fig_allocation()
    fig_soc_balance()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
