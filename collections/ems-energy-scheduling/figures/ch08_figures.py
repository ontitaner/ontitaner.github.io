# @AI_GENERATED
"""第 08 章配图：预测误差度量与固定计划收益对实际峰价的敏感性。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_DIS, C_PRICE, C_PROFIT, C_TARGET, ROOT, callout, panel_label, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.schedule import optimize_dispatch  # noqa: E402
from lab.ems_lab.rolling import mae, mape, rmse  # noqa: E402

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def fig_forecast():
    hours = np.arange(24)
    forecast = np.array(PRICES)
    actual = np.where(forecast == 1200.0, 600.0, forecast)
    fixed_plan = optimize_dispatch(list(forecast), 0.10, terminal_soc=0.10)
    p = np.array(fixed_plan["p_mw"])
    fixed_profit = float(sum(p * actual))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.0, 5.9),
                                   gridspec_kw={"height_ratios": [1.0, 1.0]})
    # (a) 预测 vs 实际
    ax1.step(np.arange(25), list(forecast) + [forecast[-1]], where="post",
             color=C_PRICE, lw=1.6, label="日前预测电价")
    ax1.step(np.arange(25), list(actual) + [actual[-1]], where="post",
             color=C_TARGET, lw=1.6, ls="--", label="实际电价")
    ax1.set_xlim(0, 24)
    ax1.set_ylim(0, 1400)
    ax1.set_xticks(range(0, 25, 2))
    ax1.set_ylabel("电价 (元/MWh)")
    ax1.legend(loc="upper left", fontsize=8.0, ncol=2, framealpha=0.95)
    panel_label(ax1, "(a)")
    # 峰段落差箭头
    ax1.annotate("", xy=(10.5, 600), xytext=(10.5, 1200),
                 arrowprops=dict(arrowstyle="<->", color=C_DIS, lw=1.0))
    ax1.text(10.7, 900, "−600", fontsize=8.3, color=C_DIS, va="center")
    callout(ax1, 1, (0.7, 980), "日前预测：6 个峰段均为 1200", xy=(10.2, 1200),
            fontsize=8.2)
    callout(ax1, 2, (12.4, 430), "实际峰段跌到 600（低于平段 700）",
            xy=(18.0, 600), fontsize=8.2)
    callout(ax1, 3, (13.0, 1050), "MAPE 25% · MAE 150 · RMSE 300",
            xy=(10.5, 1200), fontsize=8.2)

    # (b) 固定计划收益随实际峰价变化
    peak_grid = np.linspace(350.0, 1200.0, 60)
    fixed_curve = []
    ideal_curve = []
    for peak in peak_grid:
        act = [peak if price == 1200.0 else price for price in PRICES]
        fixed_curve.append(float(sum(p * a for p, a in zip(p, act))))
        ideal_curve.append(optimize_dispatch(list(act), 0.10, terminal_soc=0.10)["profit"])
    ax2.plot(peak_grid, fixed_curve, color=C_TARGET, lw=1.6, ls="--",
             label="固定计划（按日前排程结算）")
    ax2.plot(peak_grid, ideal_curve, color=C_PROFIT, lw=1.8,
             label="事后理想排程（预知实际价）")
    ax2.fill_between(peak_grid, fixed_curve, ideal_curve, color=C_DIS, alpha=0.10,
                     label="预测误差造成的收益缺口")
    ax2.axvline(600.0, color=C_DIS, ls=":", lw=1.0)
    ax2.axvline(1200.0, color=C_PRICE, ls=":", lw=1.0)
    ax2.plot([600.0], [fixed_profit], "o", color=C_TARGET, ms=5, zorder=6)
    ax2.plot([600.0], [optimize_dispatch(list(actual), 0.10, terminal_soc=0.10)["profit"]],
             "o", color=C_PROFIT, ms=5, zorder=6)
    ax2.set_xlim(350, 1200)
    ax2.set_ylim(-20000, 105000)
    ax2.set_xlabel("实际峰段电价 (元/MWh)")
    ax2.set_ylabel("日收益 (元)")
    ax2.legend(loc="upper left", fontsize=8.0, framealpha=0.95)
    panel_label(ax2, "(b)")
    ax2.text(610, fixed_profit - 6500, "固定 2,779", fontsize=8.2, color=C_TARGET)
    ax2.text(610, 29073.68 + 3500, "理想 29,074", fontsize=8.2, color=C_PROFIT)
    ax2.axhline(0, color="#888888", lw=0.7)
    ax2.text(1160, 1500, "盈亏平衡 581.7", fontsize=8.0, color=C_DIS, ha="right")
    callout(ax2, 4, (760, 78000), "预测误差越大，固定计划与理想排程缺口越大",
            xy=(820, (np.interp(820, peak_grid, fixed_curve)
                      + np.interp(820, peak_grid, ideal_curve)) / 2), fontsize=8.2)
    save(fig, "ch08_forecast")


def main():
    fig_forecast()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
