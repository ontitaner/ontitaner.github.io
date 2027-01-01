# @AI_GENERATED
"""第 03 章配图：需量削峰 + 削峰能力边界。"""
from __future__ import annotations

import numpy as np

from _style import C_CHG, C_DIS, C_LOAD, C_TARGET, callout, plt, save


def fig_shaving():
    labels = ["t0", "t1", "t2", "t3"]
    load = np.array([3.0, 5.0, 7.0, 6.0])
    bess = np.array([0.0, 0.0, 2.0, 1.0])
    after = load - bess
    x = np.arange(4)
    fig, ax = plt.subplots(figsize=(7.4, 4.1))
    ax.bar(x, after, width=0.52, color=C_LOAD, edgecolor="#333333", lw=0.5,
           label="削峰后并网负荷")
    ax.bar(x, bess, bottom=after, width=0.52, color=C_CHG, edgecolor="#333333",
           lw=0.5, label="BESS 放电削峰")
    ax.axhline(5.0, color=C_TARGET, ls="--", lw=1.1, label="目标需量 5.0 MW")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 9.2)
    ax.set_xlim(-0.6, 3.6)
    ax.set_xlabel("15 min 平均功率采样点")
    ax.set_ylabel("功率 (MW)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=1, framealpha=0.95)

    ax.text(0, after[0] + 0.15, "3.0", ha="center", va="bottom", fontsize=8.6)
    ax.text(1, after[1] + 0.15, "5.0", ha="center", va="bottom", fontsize=8.6)
    ax.text(2, after[2] + 0.15, "5.0", ha="center", va="bottom", fontsize=8.6)
    ax.text(3, after[3] + 0.15, "5.0", ha="center", va="bottom", fontsize=8.6)
    ax.text(2, 7.25, "7.0", ha="center", va="bottom", fontsize=8.6)
    ax.text(3, 6.25, "6.0", ha="center", va="bottom", fontsize=8.6)

    callout(ax, 1, (1.35, 8.35), "t2 原负荷 7.0 MW，超出目标 2.0 MW",
            xy=(2.0, 7.05), fontsize=8.4)
    callout(ax, 2, (2.32, 6.0), "放电 2.0 MW", xy=(2.35, 5.75), fontsize=8.4)
    callout(ax, 3, (2.62, 8.55), "目标需量 5.0 MW", xy=(3.0, 5.05), fontsize=8.4)
    callout(ax, 4, (0.65, 1.15), "削峰后最大需量 = 5.0 MW", xy=(2.0, 4.6),
            fontsize=8.4)
    save(fig, "ch03_shaving")


def fig_capability():
    t = np.linspace(0.5, 8.0, 400)
    p_max = np.minimum(50.0, 76.0 / t)
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    ax.plot(t, p_max, color=C_DIS, lw=1.8, label="可持续削峰功率上限")
    ax.fill_between(t, 0, p_max, color=C_DIS, alpha=0.10)
    ax.axhline(50.0, color=C_TARGET, ls="--", lw=1.0, label="额定功率 50 MW")
    ax.set_xlim(0.5, 8.0)
    ax.set_ylim(0, 62)
    ax.set_xlabel("持续削峰时长 (h)")
    ax.set_ylabel("最大削峰功率 (MW，并网侧)")
    ax.legend(loc="upper right", framealpha=0.95)

    # 关键点
    ax.plot([2.0], [38.0], "o", color=C_DIS, ms=5, zorder=5)
    ax.plot([4.0], [19.0], "o", color=C_DIS, ms=5, zorder=5)
    ax.plot([1.52], [50.0], "o", color=C_TARGET, ms=4, zorder=5)
    callout(ax, 1, (4.35, 55.5), "功率上限 50 MW", xy=(4.8, 50.0), fontsize=8.5)
    callout(ax, 2, (2.35, 45.0), "2 h：P ≤ 76/2 = 38 MW", xy=(2.05, 38.2),
            fontsize=8.5)
    callout(ax, 3, (3.05, 26.0), "4 h：P ≤ 76/4 = 19 MW", xy=(4.05, 19.2),
            fontsize=8.5)
    callout(ax, 4, (1.10, 12.0), "阴影内可行：P×t ≤ 76 MWh（并网侧，SOC 90%→10%）",
            xy=(3.2, 8.0), fontsize=8.5)
    save(fig, "ch03_capability")


def main():
    fig_shaving()
    fig_capability()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
