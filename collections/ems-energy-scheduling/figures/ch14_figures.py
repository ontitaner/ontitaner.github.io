# @AI_GENERATED
"""第 14 章配图：24 h 综合实战仪表盘（预测 vs 实际 + 累计收益）。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_DIS, C_NEUTRAL, C_PRICE, C_PROFIT, C_TARGET, ROOT, callout, panel_label, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.rolling import rolling_simulate  # noqa: E402
from lab.ems_lab.schedule import optimize_dispatch  # noqa: E402

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def fig_dashboard():
    forecast = np.array(PRICES)
    actual = np.where(forecast == 1200.0, 600.0, forecast)
    r = rolling_simulate(list(forecast), list(actual), initial_soc=0.10,
                         terminal_soc=0.10)
    ideal = optimize_dispatch(list(actual), 0.10, terminal_soc=0.10)

    fixed_cum = np.concatenate([[0.0], np.cumsum(
        np.array(r["day_ahead_plan"]["p_mw"]) * actual)])
    rolling_cum = np.concatenate([[0.0], np.cumsum(
        np.array(r["rolling_p_mw"]) * actual)])
    ideal_cum = np.concatenate([[0.0], np.cumsum(
        np.array(ideal["p_mw"]) * actual)])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.0, 6.0))
    ax1.step(np.arange(25), list(forecast) + [forecast[-1]], where="post",
             color=C_PRICE, lw=1.5, label="日前预测电价")
    ax1.step(np.arange(25), list(actual) + [actual[-1]], where="post",
             color=C_TARGET, lw=1.5, ls="--", label="实际电价")
    ax1.set_xlim(0, 24)
    ax1.set_ylim(0, 1450)
    ax1.set_xticks(range(0, 25, 2))
    ax1.set_ylabel("电价 (元/MWh)")
    ax1.legend(loc="upper left", fontsize=7.8, ncol=2, framealpha=0.95)
    panel_label(ax1, "(a)")
    callout(ax1, 1, (8.2, 1280), "预测：峰价 1200", xy=(18.5, 1200), fontsize=7.9)
    callout(ax1, 2, (12.6, 420), "实际：峰价 600（低于平段 700）",
            xy=(18.5, 600), fontsize=7.9)

    boundary = np.arange(25)
    ax2.plot(boundary, fixed_cum, color=C_NEUTRAL, lw=1.4, ls="--",
             label=f"固定计划 {r['fixed_profit']:,.0f}")
    ax2.plot(boundary, rolling_cum, color="#3B7EA1", lw=1.7,
             label=f"日内滚动 {r['rolling_profit']:,.0f}")
    ax2.plot(boundary, ideal_cum, color=C_PROFIT, lw=1.7,
             label=f"事后理想 {r['ideal_profit']:,.0f}")
    ymin = min(fixed_cum.min(), rolling_cum.min(), ideal_cum.min()) - 4000
    ymax = max(fixed_cum.max(), rolling_cum.max(), ideal_cum.max()) + 6000
    ax2.set_xlim(0, 24)
    ax2.set_ylim(ymin, ymax)
    ax2.set_xticks(range(0, 25, 2))
    ax2.set_xlabel("时刻 (h)")
    ax2.set_ylabel("累计现金流 (元)")
    ax2.legend(loc="upper left", fontsize=7.6, framealpha=0.95)
    panel_label(ax2, "(b)")
    ax2.annotate("", xy=(23.9, rolling_cum[-1]), xytext=(23.9, fixed_cum[-1]),
                 arrowprops=dict(arrowstyle="<->", color="#3B7EA1", lw=1.0))
    ax2.text(23.75, (rolling_cum[-1] + fixed_cum[-1]) / 2 - 3500,
             f"+{r['improvement']:,.0f}", ha="right", va="center",
             fontsize=7.8, color="#3B7EA1",
             bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    ax2.annotate("", xy=(23.9, ideal_cum[-1]), xytext=(23.9, rolling_cum[-1]),
                 arrowprops=dict(arrowstyle="<->", color=C_DIS, lw=1.0))
    ax2.text(23.75, ideal_cum[-1] + 3000, f"regret {r['regret']:,.0f}",
             ha="right", va="center", fontsize=7.8, color=C_DIS,
             bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    callout(ax2, 3, (3.0, 13000), "滚动修正把固定计划的 2,779 拉高到 23,726",
            xy=(21.5, 19000), fontsize=7.9)
    callout(ax2, 4, (5.5, 28000), "仍比事后理想少 5,347：预测偏差无法完全追回",
            xy=(22.8, 27500), fontsize=7.9)
    save(fig, "ch14_dashboard")


def main():
    fig_dashboard()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
