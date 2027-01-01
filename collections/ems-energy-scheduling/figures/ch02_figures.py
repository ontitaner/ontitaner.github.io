# @AI_GENERATED
"""第 02 章配图：分时电价 24h + 一充一放收益瀑布。"""
from __future__ import annotations

import numpy as np

from _style import (C_CHG, C_COST, C_LOAD, C_PRICE, C_PROFIT, callout, plt,
                    save)

PRICES = [0.35] * 8 + [0.70] * 2 + [1.20] * 2 + [0.70] * 5 + [1.20] * 4 + [0.70] * 2 + [0.35]


def fig_tou():
    hours = np.arange(24)
    prices = np.array(PRICES)
    colors = ["#FBE3B3" if p == 0.35 else ("#F2C14E" if p == 0.70 else "#D98C00")
              for p in prices]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    ax.bar(hours, prices, color=colors, edgecolor="#666666", linewidth=0.4, width=0.82)
    ax.set_xlim(-2.8, 23.7)
    ax.set_ylim(0, 1.95)
    ax.set_xticks(range(0, 24, 2))
    ax.set_yticks([0, 0.35, 0.70, 1.20, 1.60])
    ax.set_xlabel("时刻 (h)")
    ax.set_ylabel("电价 (元/kWh)")
    ax.grid(axis="x", visible=False)

    handles = [plt.Rectangle((0, 0), 1, 1, fc="#FBE3B3", ec="#666666", lw=0.4),
               plt.Rectangle((0, 0), 1, 1, fc="#F2C14E", ec="#666666", lw=0.4),
               plt.Rectangle((0, 0), 1, 1, fc="#D98C00", ec="#666666", lw=0.4)]
    ax.legend(handles, ["谷 0.35", "平 0.70", "峰 1.20"], loc="upper right",
              ncol=3, framealpha=0.95, borderaxespad=0.3)

    # 峰谷价差双箭头
    ax.annotate("", xy=(0.15, 1.20), xytext=(0.15, 0.35),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=0.9))

    callout(ax, 1, (0.55, 0.86), "谷段 23:00–08:00（9 h）",
            xy=(2.5, 0.36), fontsize=8.6, ha="left", va="bottom")
    callout(ax, 2, (6.1, 1.62), "峰段 10–12、17–21（6 h）",
            xy=(10.5, 1.21), fontsize=8.6, ha="left", va="bottom")
    callout(ax, 3, (13.2, 0.30), "平段 08–10、12–17、21–23（9 h）",
            xy=(15.0, 0.71), fontsize=8.6, ha="left", va="top")
    callout(ax, 4, (1.15, 1.72), "峰谷价差 0.85 元/kWh",
            xy=(0.2, 0.78), fontsize=8.6, ha="left", va="bottom")
    save(fig, "ch02_tou")


def fig_arbitrage():
    labels = ["① 放电收入\n76 MWh × 1200", "② 充电成本\n84.21 MWh × 350", "③ 净收益"]
    fig, ax = plt.subplots(figsize=(7.4, 4.1))
    # 瀑布：收入 91200；成本 −29473.68；净收益 61726.32
    ax.bar(0, 91200, width=0.52, color=C_PROFIT, edgecolor="#333333", lw=0.5)
    ax.bar(1, 29473.68, bottom=61726.32, width=0.52, color=C_COST,
           edgecolor="#333333", lw=0.5)
    ax.bar(2, 61726.32, width=0.52, color="#4C9F70", edgecolor="#333333", lw=0.5)
    ax.plot([0.26, 1.0 - 0.26], [91200, 91200], ls="--", lw=0.8, color="#666666")
    ax.plot([1.26, 2.0 - 0.26], [61726.32, 61726.32], ls="--", lw=0.8, color="#666666")
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(labels, fontsize=8.8)
    ax.set_ylim(0, 118000)
    ax.set_ylabel("金额 (元)")
    ax.set_xlim(-0.6, 2.6)
    ax.yaxis.set_major_formatter(lambda x, _: f"{x/10000:.0f}万")
    ax.grid(axis="x", visible=False)
    ax.text(0, 92500, "91,200 元", ha="center", va="bottom", fontsize=9.0)
    ax.text(1, 92500, "−29,473.68 元", ha="center", va="bottom", fontsize=9.0)
    ax.text(2, 63500, "61,726.32 元", ha="center", va="bottom", fontsize=9.0)
    callout(ax, 1, (0.02, 111000), "放电收入 = 76 × 1200", xy=(0.2, 91200),
            fontsize=8.4)
    callout(ax, 2, (0.75, 103000), "充电成本 = 84.21 × 350", xy=(1.0, 85000),
            fontsize=8.4)
    callout(ax, 3, (1.50, 65000), "净收益 = 91,200 − 29,474", xy=(2.0, 61000),
            fontsize=8.4)
    save(fig, "ch02_arbitrage")


def main():
    fig_tou()
    fig_arbitrage()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
