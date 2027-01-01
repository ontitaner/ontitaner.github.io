# @AI_GENERATED
"""第 04 章配图：光伏功率平滑 + 计划跟踪误差。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_CHG, C_DIS, C_GRID, C_PV, C_TARGET, ROOT, callout, panel_label, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.solar import bess_for_smoothing, moving_average, pv_curve  # noqa: E402


def fig_smoothing():
    hours = np.arange(6, 19, 1.0)
    noise = np.array([0, -1.2, 1.5, -0.8, 1.3, -1.4, 0.9, -1.1, 1.4, -1.0, 0.8, -1.3, 0])
    raw = np.array([pv_curve(t) for t in hours]) + noise
    raw[0] = 0.0
    raw[-1] = 0.0
    smooth = np.array(moving_average(raw.tolist(), 3))
    bess = np.array(bess_for_smoothing(raw.tolist(), 3))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.6, 5.6), sharex=True,
                                   gridspec_kw={"height_ratios": [2.2, 1.15]})
    ax1.plot(hours, raw, "-o", color=C_PV, ms=3.2, lw=1.1, alpha=0.85,
             label="原始光伏出力")
    ax1.plot(hours, smooth, "-s", color=C_DIS, ms=3.2, lw=1.6,
             label="平滑计划（窗口 3）")
    ax1.set_ylabel("功率 (MW)")
    ax1.set_ylim(0, 38)
    ax1.legend(loc="upper left", framealpha=0.95)
    panel_label(ax1, "(a)")
    callout(ax1, 1, (12.4, 34.2), "原始光伏：半正弦 + 云层扰动", xy=(9.0, 21.2),
            fontsize=8.4)
    callout(ax1, 2, (12.6, 20.4), "平滑计划抹掉高频分量", xy=(12.0, 28.9),
            fontsize=8.4)

    ax2.bar(hours, bess, width=0.62, color=[C_DIS if v >= 0 else C_CHG for v in bess],
            edgecolor="#333333", lw=0.4)
    ax2.axhline(0, color="#333333", lw=0.7)
    ax2.set_xlabel("时刻 (h)")
    ax2.set_ylabel("补偿功率 (MW)")
    ax2.set_ylim(-4.2, 4.2)
    ax2.set_xticks(range(6, 19, 2))
    panel_label(ax2, "(b)")
    callout(ax2, 3, (6.4, 2.85), "bess = 平滑 − 原始", xy=(7.0, 1.1),
            fontsize=8.4)
    callout(ax2, 4, (11.0, -2.9), "正值放电补偿 / 负值充电吸收", xy=(13.0, -1.15),
            fontsize=8.4)
    save(fig, "ch04_smoothing")


def fig_tracking():
    hours = np.arange(0, 13, 1.0)
    plan = np.full_like(hours, 20.0)
    actual = np.array([20, 18, 14, 8, 12, 20, 26, 24, 20, 19, 22, 21, 20], dtype=float)
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    ax.plot(hours, plan, "--", color=C_TARGET, lw=1.3, label="申报计划 20 MW")
    ax.plot(hours, actual, "-o", color=C_PV, ms=3.5, lw=1.4, label="实际出力")
    ax.fill_between(hours, plan, actual, where=actual < plan, color=C_DIS, alpha=0.15,
                    label="欠发（需放电补偿）")
    ax.fill_between(hours, plan, actual, where=actual >= plan, color=C_CHG, alpha=0.15,
                    label="超发（需充电吸收）")
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 33)
    ax.set_xticks(range(0, 13, 2))
    ax.set_xlabel("时刻 (h)")
    ax.set_ylabel("功率 (MW)")
    ax.legend(loc="upper left", ncol=2, framealpha=0.95, fontsize=8.0)

    ax.annotate("", xy=(3.0, 8.0), xytext=(3.0, 20.0),
                arrowprops=dict(arrowstyle="<->", color=C_DIS, lw=1.0))
    ax.text(3.15, 13.0, "最大欠发\n−12 MW", fontsize=8.4, color=C_DIS, va="center")
    callout(ax, 1, (6.4, 25.5), "跟踪误差 = 实际 − 计划", xy=(6.0, 26.0),
            fontsize=8.4)
    callout(ax, 2, (8.4, 12.0), "误差为负 → 储能放电补上", xy=(3.4, 10.0),
            fontsize=8.4)
    callout(ax, 3, (0.35, 4.4), "误差为正 → 储能充电吸收", xy=(6.0, 25.2),
            fontsize=8.4)
    save(fig, "ch04_tracking")


def main():
    fig_smoothing()
    fig_tracking()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
