# @AI_GENERATED
"""第 09 章配图：3 时段 regret 上界 + 24h 滚动仿真。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_DIS, C_NEUTRAL, C_PROFIT, C_SOC, ROOT, callout, panel_label, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.rolling import arbitrage_profit, fixed_plan_profit, rolling_simulate  # noqa: E402

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def fig_rolling():
    forecast3 = [350.0, 700.0, 1200.0]
    actual3 = [350.0, 1300.0, 1200.0]
    fixed3 = fixed_plan_profit(forecast3, actual3)
    ideal3 = arbitrage_profit(actual3)

    actual24 = [600.0 if p == 1200.0 else p for p in PRICES]
    r = rolling_simulate(PRICES, actual24, initial_soc=0.10, terminal_soc=0.10)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.3),
                                   gridspec_kw={"width_ratios": [0.85, 1.35]})
    # (a) 3 时段
    xs = np.arange(2)
    vals = [fixed3, ideal3]
    ax1.bar(xs, vals, width=0.52, color=[C_NEUTRAL, C_SOC], edgecolor="#333333", lw=0.5)
    for x, v in zip(xs, vals):
        ax1.text(x, v + 1200, f"{v:,.0f}", ha="center", fontsize=8.4)
    ax1.set_xticks(xs)
    ax1.set_xticklabels(["固定计划\n谷充→峰放", "理想重排\n谷充→平放"], fontsize=8.2)
    ax1.set_ylim(0, 80000)
    ax1.set_xlim(-0.5, 1.75)
    ax1.set_ylabel("收益 (元)")
    panel_label(ax1, "(a)")
    ax1.text(0.50, 64000, "差 7,600\nregret\n上界", fontsize=7.6,
             color=C_DIS, ha="center", va="center")
    callout(ax1, 1, (-0.42, 73500), "3 时段：固定 61,726", xy=(-0.2, fixed3),
            fontsize=8.0)
    callout(ax1, 2, (-0.42, 51500), "理想 69,326；7,600 只是事后上界",
            xy=(0.75, ideal3), fontsize=8.0)

    # (b) 24h 滚动
    labels = ["固定计划\n(日前排程)", "日内滚动\n(逐步重排)", "事后理想\n(预知实际)"]
    vals = [r["fixed_profit"], r["rolling_profit"], r["ideal_profit"]]
    ax2.bar(range(3), vals, width=0.55,
            color=[C_NEUTRAL, "#3B7EA1", C_PROFIT], edgecolor="#333333", lw=0.5)
    for x, v in zip(range(3), vals):
        ax2.text(x, v + 900, f"{v:,.0f}", ha="center", fontsize=8.6)
    ax2.set_xticks(range(3))
    ax2.set_xticklabels(labels, fontsize=8.2)
    ax2.set_xlim(-0.55, 3.05)
    ax2.set_ylim(0, 42000)
    ax2.set_ylabel("24 h 收益 (元)")
    panel_label(ax2, "(b)")
    ax2.annotate("", xy=(1, r["rolling_profit"]), xytext=(1, r["fixed_profit"]),
                 arrowprops=dict(arrowstyle="<->", color=C_PROFIT, lw=1.0))
    ax2.text(1.33, (r["fixed_profit"] + r["rolling_profit"]) / 2,
             f"改善\n{r['improvement']:,.0f}", fontsize=8.1, color=C_PROFIT,
             va="center")
    ax2.annotate("", xy=(2, r["ideal_profit"]), xytext=(2, r["rolling_profit"]),
                 arrowprops=dict(arrowstyle="<->", color=C_DIS, lw=1.0))
    ax2.text(2.12, (r["rolling_profit"] + r["ideal_profit"]) / 2 - 600,
             f"regret\n{r['regret']:,.0f}", fontsize=8.1, color=C_DIS,
             ha="left", va="center")
    callout(ax2, 3, (-0.45, 38800), "实际峰价 600：固定计划只赚 2,779",
            xy=(0.0, r["fixed_profit"]), fontsize=7.9)
    callout(ax2, 4, (0.55, 34500), "滚动追回 20,947，仍留 regret 5,347",
            xy=(1.0, r["rolling_profit"]), fontsize=7.9)
    save(fig, "ch09_rolling")


def main():
    fig_rolling()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
