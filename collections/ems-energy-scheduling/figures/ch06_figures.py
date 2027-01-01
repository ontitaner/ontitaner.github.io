# @AI_GENERATED
"""第 06 章配图：贪心反例（退化成本改变边际收益）+ 线性规划可行域顶点。"""
from __future__ import annotations

import numpy as np

from _style import C_CHG, C_COST, C_DIS, C_PRICE, C_PROFIT, C_TARGET, callout, note, plt, save

E_GRID = 80.0 / 0.95   # 84.2105 MWh 并网侧充电
E_OUT = 76.0
VALLEY = 350.0
FLAT = 700.0
PEAK = 1200.0


def fig_greedy_fail():
    gross_two = E_OUT * PEAK - E_GRID * VALLEY + E_OUT * PEAK - E_GRID * FLAT
    deg_two = 2 * 40000.0
    net_two = gross_two - deg_two
    gross_one = E_OUT * PEAK - E_GRID * VALLEY
    deg_one = 40000.0
    net_one = gross_one - deg_one

    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    xs = [0, 1]
    ax.bar(xs, [gross_two, gross_one], width=0.5, color=C_PROFIT, alpha=0.75,
           edgecolor="#333333", lw=0.5, label="毛收益")
    ax.bar(xs, [deg_two, deg_one], bottom=[net_two, net_one], width=0.5,
           color=C_COST, alpha=0.85, edgecolor="#333333", lw=0.5,
           label="退化成本（40,000 元/循环）")
    for x, gross, net in [(0, gross_two, net_two), (1, gross_one, net_one)]:
        ax.plot([x - 0.25, x + 0.25], [net, net], color="#111111", lw=1.4, ls="--")
        ax.text(x, gross + 2200, f"毛收益 {gross:,.0f}", ha="center", fontsize=8.6)
        ax.text(x + 0.27, net, f"净 {net:,.0f}", ha="left", va="center",
                fontsize=8.8, fontweight="bold", color="#111111")
    ax.text(0, (gross_two + net_two) / 2, f"−{deg_two:,.0f}", ha="center",
            va="center", color="white", fontsize=8.8, fontweight="bold")
    ax.text(1, (gross_one + net_one) / 2, f"−{deg_one:,.0f}", ha="center",
            va="center", color="white", fontsize=8.8, fontweight="bold")
    ax.set_xticks(xs)
    ax.set_xticklabels(["贪心：两充两放", "计入退化后最优：一充一放"])
    ax.set_ylim(0, 108000)
    ax.set_xlim(-0.55, 1.75)
    ax.set_ylabel("金额 (元)")
    ax.legend(loc="upper right", fontsize=8.2)
    ax.grid(axis="x", visible=False)

    callout(ax, 1, (-0.45, 101000), "贪心只看价差：两段毛收益 93,979 元",
            xy=(0.0, 93979), fontsize=8.3)
    callout(ax, 2, (-0.45, 76000), "两次循环退化 2×40,000 → 净 13,979 元",
            xy=(0.0, 13979), fontsize=8.3)
    callout(ax, 3, (0.78, 88000), "只做谷充峰放：毛收益 61,726 元",
            xy=(1.0, 61726), fontsize=8.3)
    callout(ax, 4, (0.80, 45000), "净 21,726 元，比贪心多 7,747 元",
            xy=(1.0, 21726), fontsize=8.3)
    save(fig, "ch06_greedy_fail")


def fig_lp_geometry():
    e_max = 80.0 / 0.95     # 84.2105 MWh 并网侧，满充上限
    x_cap = 60.0 / 0.95     # 63.1579 MWh 并网侧（谷段并网容量受限，电池侧 60 MWh）
    # 每 MWh 并网侧充电最终卖到峰段 1200 的净贡献：
    # 收入 = 0.95*0.95*1200 = 1083；成本 = 350 或 700
    c_valley = 0.95 * 0.95 * PEAK - VALLEY   # 733
    c_flat = 0.95 * 0.95 * PEAK - FLAT       # 383

    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    poly_x = [0.0, x_cap, x_cap, 0.0]
    poly_y = [0.0, 0.0, e_max - x_cap, e_max]
    ax.fill(poly_x, poly_y, color=C_PRICE, alpha=0.16, ec="none",
            label="可行域：x+y ≤ 84.21，x ≤ 63.16")
    ax.plot([0, x_cap, x_cap, 0, 0], [0, 0, e_max - x_cap, e_max, 0],
            color="#333333", lw=1.1)
    ax.plot([0, e_max], [e_max, 0], color=C_TARGET, ls="--", lw=1.0)
    ax.axvline(x_cap, color=C_DIS, ls="--", lw=1.0)

    # 等利润线 c_valley*x + c_flat*y = C
    for C, label in [(30000, "C=30,000"), (45000, "C=45,000"), (60000, "C=60,000")]:
        x_line = np.linspace(0, min(e_max, C / c_valley), 100)
        y_line = (C - c_valley * x_line) / c_flat
        mask = y_line <= 95
        ax.plot(x_line[mask], y_line[mask], color="#555555", lw=0.9, ls=":")
        ax.text(x_line[mask][0] + 1.0, y_line[mask][0] + 1.2, label,
                fontsize=7.6, color="#555555")

    x_opt, y_opt = x_cap, e_max - x_cap
    ax.plot([x_opt], [y_opt], "o", color=C_TARGET, ms=7, zorder=7)
    ax.text(13.0, 5.0,
            f"最优顶点 ({x_opt:.2f}, {y_opt:.2f})，利润 = {c_valley * x_opt + c_flat * y_opt:,.0f} 元",
            fontsize=8.2, color="#111111", va="bottom", ha="left")

    ax.set_xlim(0, 95)
    ax.set_ylim(0, 95)
    ax.set_xlabel("x：谷段充电量（并网侧，MWh）")
    ax.set_ylabel("y：平段充电量（并网侧，MWh）")
    ax.legend(loc="upper right", fontsize=8.0)

    callout(ax, 1, (8.0, 70.0), "等利润线斜率 = −733/383 ≈ −1.91",
            xy=(18.0, 33.0), fontsize=8.3)
    callout(ax, 2, (8.0, 50.0), "x + y = 84.21：存满 80 MWh 电池侧",
            xy=(38.0, 46.2), fontsize=8.3)
    callout(ax, 3, (66.0, 48.0), "x = 63.16：谷段并网上限",
            xy=(63.16, 30.0), fontsize=8.3)
    callout(ax, 4, (44.0, 74.0), "最优点在可行域顶点：先顶满谷段，再用平段补足",
            xy=(63.16, 21.05), fontsize=8.3)
    save(fig, "ch06_lp_geometry")


def main():
    fig_greedy_fail()
    fig_lp_geometry()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
