# @AI_GENERATED
"""第 13 章配图：桥式收益归因（含非零残差，无斜引线，标签不重叠）。"""
from __future__ import annotations

import sys

from _style import C_DIS, C_NEUTRAL, C_PROFIT, ROOT, badge, card, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.backtest import bridge_attribution  # noqa: E402


def fig_bridge():
    plan = {"e_dis_mwh": 76.0, "price_dis": 1200.0,
            "e_chg_mwh": 80.0 / 0.95, "price_chg": 350.0,
            "degradation": 5000.0, "other": 0.0}
    actual = {"e_dis_mwh": 70.0, "price_dis": 1100.0,
              "e_chg_mwh": 78.0, "price_chg": 360.0,
              "degradation": 5000.0, "other": 1200.0}
    r = bridge_attribution(plan, actual, actual_profit=42420.0)

    plan_net = r["plan_net"]
    steps = [
        ("计划净收益", plan_net, plan_net, C_NEUTRAL),
        ("电价效应", r["price_effect"], plan_net + r["price_effect"], C_DIS),
        ("电量效应", r["energy_effect"], plan_net + r["price_effect"] + r["energy_effect"], C_DIS),
        ("交叉项", r["cross_effect"],
         plan_net + r["price_effect"] + r["energy_effect"] + r["cross_effect"], C_PROFIT),
        ("其他扣项", r["other_effect"],
         plan_net + r["price_effect"] + r["energy_effect"] + r["cross_effect"] + r["other_effect"],
         C_DIS),
        ("残差", r["residual"],
         plan_net + r["price_effect"] + r["energy_effect"] + r["cross_effect"]
         + r["other_effect"] + r["residual"], C_DIS),
        ("结算实际", r["actual_net"], r["actual_net"], "#3B7EA1"),
    ]

    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    for i, (name, value, top, color) in enumerate(steps):
        bottom = 0.0 if i in (0, len(steps) - 1) else top - value
        height = abs(value) if 0 < i < len(steps) - 1 else value
        ax.bar(i, height, bottom=bottom, width=0.54, color=color, alpha=0.88,
               edgecolor="#333333", lw=0.55)
        if i in (0, len(steps) - 1):
            ax.text(i, top + 900, f"{value:,.0f}", ha="center", va="bottom",
                    fontsize=9.0, fontweight="bold")
        else:
            sign = "+" if value >= 0 else "−"
            ax.text(i, max(top, bottom) + 700, f"{sign}{abs(value):,.0f}",
                    ha="center", va="bottom", fontsize=8.2, color=color)
            ax.plot([i - 0.27, i + 0.27], [top, top], color="#888888", lw=0.65, ls=":")

    ax.set_xticks(range(len(steps)))
    ax.set_xticklabels([s[0] for s in steps], fontsize=8.4)
    ax.set_ylim(0, 86000)
    ax.set_ylabel("净收益 (元)")
    ax.grid(axis="x", visible=False)

    # 编号要点分为两行，均在柱体上方，彼此留足水平距离
    labels_top = [
        (0.00, 1, "计划净 = 毛 61,726 − 退化 5,000"),
        (2.55, 2, "电价 −8,442 + 电量 −5,026"),
        (5.10, 3, "交叉项 +662 修正价跌×量减"),
    ]
    for x, n, text in labels_top:
        badge(ax, x + 0.18, 82400, n, edge="#333333", size=8.3)
        ax.text(x + 0.42, 82400, text, ha="left", va="center", fontsize=8.2)

    card(ax, 0.10, 76800, 6.85, 2700, fill="#FAFAFA", edge="#999999", lw=0.6)
    badge(ax, 0.34, 76800, 4, edge="#333333", size=8.3)
    ax.text(0.58, 76800, "其他 −1,200、残差 −300 → 结算 42,420（比量价重算 42,720 少 300）",
            ha="left", va="center", fontsize=8.2, color="#333333")

    save(fig, "ch13_bridge")


def main():
    fig_bridge()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
