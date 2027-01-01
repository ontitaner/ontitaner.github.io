# @AI_GENERATED
"""第 07 章配图：两充两放手算模板（电池侧 40 MW）+ MILP 实际输出排程。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_CHG, C_DIS, C_PRICE, C_SOC, C_TARGET, ROOT, callout, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.schedule import optimize_dispatch  # noqa: E402
from lab.ems_lab.tariff import PRICES  # noqa: E402

PRICES_MWH = [p * 1000.0 for p in PRICES]


def _price_shading(ax):
    for h, p in enumerate(PRICES):
        if p == 0.35:
            ax.axvspan(h - 0.5, h + 0.5, color=C_CHG, alpha=0.07, lw=0)
        elif p == 1.20:
            ax.axvspan(h - 0.5, h + 0.5, color=C_DIS, alpha=0.07, lw=0)


def fig_template():
    hours = np.arange(24)
    price = np.array(PRICES_MWH)
    soc = np.array([
        0.10, 0.10, 0.10, 0.50, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90,
        0.50, 0.10, 0.10, 0.10, 0.50, 0.90, 0.90, 0.90, 0.50, 0.10,
        0.10, 0.10, 0.10, 0.10,
    ])
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    _price_shading(ax)
    ax.bar(hours, price, width=0.58, color=C_PRICE, alpha=0.55,
           edgecolor="#8A6A1A", lw=0.4, label="分时电价")
    ax.set_xlim(-0.7, 23.7)
    ax.set_ylim(0, 1500)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("时刻 (h)")
    ax.set_ylabel("电价 (元/MWh)")
    ax.grid(axis="x", visible=False)
    ax.set_xticklabels([str(h) for h in range(0, 24, 2)])

    ax2 = ax.twinx()
    ax2.step(np.arange(25), soc * 100, where="post", color=C_SOC, lw=1.7,
             label="SOC (电池侧)")
    ax2.plot(np.arange(25), soc * 100, "o", color=C_SOC, ms=2.6)
    ax2.set_ylabel("SOC (%)", color=C_SOC)
    ax2.set_ylim(0, 100)
    ax2.grid(False)
    ax2.tick_params(axis="y", colors=C_SOC)

    for a, b, c in [(2, 4, C_CHG), (10, 12, C_DIS), (14, 16, C_CHG), (18, 20, C_DIS)]:
        ax.add_patch(plt.Rectangle((a - 0.5, 0), b - a, 1500, fc=c, alpha=0.10,
                                   ec=c, lw=0.9, ls="--", zorder=0))

    callout(ax, 1, (3.1, 1320), "2–4 时谷充（电池侧 40 MW×2 h）", xy=(2.6, 0.50 * 1500),
            fontsize=8.2)
    callout(ax, 2, (6.2, 1120), "10–12 时峰放（并网 76 MWh）", xy=(10.5, 0.90 * 1500),
            fontsize=8.2)
    callout(ax, 3, (8.8, 640), "14–16 时平充（电池侧 40 MW×2 h）", xy=(14.8, 0.90 * 1500),
            fontsize=8.2)
    callout(ax, 4, (15.8, 360), "18–20 时峰放（并网 76 MWh）", xy=(18.8, 0.90 * 1500),
            fontsize=8.2)
    ax.text(0.2, 1440, "手算模板：两充两放，毛收益 93,978.95 元（电池侧 40 MW，SOC 10%↔90%）",
            fontsize=8.3, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#8A8A8A", lw=0.6))
    save(fig, "ch07_template")


def fig_schedule():
    d = optimize_dispatch(PRICES_MWH, initial_soc=0.10, terminal_soc=0.10)
    p = np.array(d["p_mw"])
    soc = np.array(d["soc"]) * 100.0
    hours = np.arange(24)

    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    _price_shading(ax)
    colors = [C_DIS if v > 0 else (C_CHG if v < 0 else "none") for v in p]
    ax.bar(hours, p, width=0.58, color=colors, edgecolor="#333333", lw=0.5,
           label="并网侧功率 P（放电为正）")
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_xlim(-0.7, 23.7)
    ax.set_ylim(-76, 84)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("时刻 (h)")
    ax.set_ylabel("并网侧功率 P (MW)")
    ax.grid(axis="x", visible=False)

    ax2 = ax.twinx()
    ax2.step(np.arange(25), soc, where="post", color=C_SOC, lw=1.8,
             label="SOC (%)")
    ax2.plot(np.arange(25), soc, "o", color=C_SOC, ms=2.8)
    ax2.set_ylabel("SOC (%)", color=C_SOC)
    ax2.set_ylim(0, 100)
    ax2.grid(False)
    ax2.tick_params(axis="y", colors=C_SOC)
    ax2.axhline(90, color=C_SOC, ls=":", lw=0.8)
    ax2.axhline(10, color=C_SOC, ls=":", lw=0.8)

    for h in range(24):
        if abs(p[h]) > 1e-6:
            va = "bottom" if p[h] >= 0 else "top"
            ax.text(h, p[h] + (2.5 if p[h] >= 0 else -2.5), f"{p[h]:.1f}",
                    ha="center", va=va, fontsize=7.0, color="#333333")

    callout(ax, 1, (1.2, -68), "0 时谷段满充 -50 MW（1 h）", xy=(0.25, -50.0),
            fontsize=7.8)
    callout(ax, 2, (6.8, -68), "7 时补充 -34.21 MW，SOC 首次到 90%",
            xy=(7.0, -34.21), fontsize=7.8)
    callout(ax, 3, (3.0, 64), "10–11 时峰段放 26 / 50 MW", xy=(10.4, 52.0),
            fontsize=7.8)
    callout(ax, 4, (12.6, 52), "15–16 时平充，18–19 时再峰放",
            xy=(19.0, 61.0), fontsize=7.8)

    ax.text(0.2, 81, "MILP 实际输出（多最优解之一）：毛收益 93,978.95 元，"
                     "充 168.42 MWh / 放 152 MWh",
            fontsize=7.8, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.26", fc="white", ec="#8A8A8A", lw=0.6))
    handles = [
        plt.Rectangle((0, 0), 1, 1, fc=C_DIS, ec="#333333", lw=0.4),
        plt.Rectangle((0, 0), 1, 1, fc=C_CHG, ec="#333333", lw=0.4),
        plt.Line2D([0], [0], color=C_SOC, lw=1.8, marker="o", ms=3),
    ]
    ax.legend(handles, ["放电 P>0", "充电 P<0", "SOC"], loc="lower right",
              fontsize=7.6, framealpha=0.95, ncol=1)
    save(fig, "ch07_schedule")


def main():
    fig_template()
    fig_schedule()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
