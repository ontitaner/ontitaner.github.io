# @AI_GENERATED
"""第 12 章配图：LCOS 构成瀑布 + 循环数与峰价敏感性。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_CHG, C_COST, C_DIS, C_PRICE, C_PROFIT, C_SOC, ROOT, callout, panel_label, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.economics import lcos_components, payback_period  # noqa: E402


def fig_lcos():
    c = lcos_components()
    parts = [("初投资摊销", c["capex"], C_CHG),
             ("固定运维", c["om"], C_SOC),
             ("退化成本", c["degradation"], C_COST),
             ("充电电费", c["charging"], C_PRICE)]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    bottom = 0.0
    for i, (name, value, color) in enumerate(parts):
        ax.bar(i, value, bottom=bottom, width=0.55, color=color, alpha=0.85,
               edgecolor="#333333", lw=0.5)
        ax.text(i, bottom + value / 2, f"{value:.2f}", ha="center", va="center",
                fontsize=8.8, fontweight="bold",
                color="white" if color in (C_CHG, C_COST) else "#222222")
        bottom += value
    ax.bar(4, c["total"], width=0.55, color=C_PROFIT, alpha=0.85,
           edgecolor="#333333", lw=0.5)
    ax.text(4, c["total"] / 2, f"{c['total']:.2f}", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color="white")
    ax.axhline(c["total"], color="#666666", ls=":", lw=0.8)
    ax.set_xticks(range(5))
    ax.set_xticklabels([p[0] for p in parts] + ["全口径 LCOS"], fontsize=8.4)
    ax.set_ylim(0, 920)
    ax.set_ylabel("元 / MWh 并网放电量")
    ax.text(4.0, c["total"] + 32, f"合计 {c['total']:.2f}", ha="center", fontsize=8.4)

    # 不含充电电费的参考线
    no_charge = c["capex"] + c["om"] + c["degradation"]
    ax.axhline(no_charge, color=C_DIS, ls="--", lw=1.0)
    ax.text(0.05, no_charge + 16, f"不含充电电费：{no_charge:.2f} 元/MWh",
            fontsize=8.0, color=C_DIS)

    callout(ax, 1, (0.25, 470), "初投资 9,000 万元 / 造能 37.62 万 MWh",
            xy=(0.0, c["capex"] / 2), fontsize=8.0)
    callout(ax, 2, (1.25, 620), "年运维 225 万元，15 年摊薄",
            xy=(1.0, c["capex"] + c["om"] / 2), fontsize=8.0)
    callout(ax, 3, (2.45, 730), "5,000 元/循环 ÷ 76 MWh = 65.79",
            xy=(2.0, c["capex"] + c["om"] + c["degradation"] / 2), fontsize=8.0)
    callout(ax, 4, (2.75, 480), "350 / 0.9025 = 387.81（最大单项）",
            xy=(3.0, c["capex"] + c["om"] + c["degradation"] + c["charging"] / 2),
            fontsize=8.0)
    save(fig, "ch12_lcos")


def fig_sensitivity():
    cycles = np.linspace(0.5, 2.0, 31)
    capex = np.array([lcos_components(cycles_per_day=float(n))["capex"] for n in cycles])
    om = np.array([lcos_components(cycles_per_day=float(n))["om"] for n in cycles])
    deg = np.array([lcos_components(cycles_per_day=float(n))["degradation"] for n in cycles])
    chg = np.array([lcos_components(cycles_per_day=float(n))["charging"] for n in cycles])

    peaks = np.linspace(450.0, 1500.0, 120)
    paybacks = []
    for p in peaks:
        daily_net = 76.0 * p - 80.0 / 0.95 * 350.0 - 5000.0
        annual_net = daily_net * 330.0 - 2_250_000.0
        paybacks.append(payback_period(90_000_000.0, annual_net) if annual_net > 0 else np.nan)
    paybacks = np.array(paybacks)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.3))
    ax1.stackplot(cycles, capex, om, deg, chg,
                  colors=[C_CHG, C_SOC, C_COST, C_PRICE], alpha=0.75,
                  labels=["初投资摊销", "固定运维", "退化成本", "充电电费"])
    ax1.set_xlim(0.5, 2.0)
    ax1.set_ylim(0, 1600)
    ax1.set_xlabel("每天完整等效循环数")
    ax1.set_ylabel("LCOS (元/MWh)")
    ax1.legend(loc="upper right", fontsize=7.6, framealpha=0.95)
    ax1.axvline(1.0, color="#333333", ls=":", lw=0.9)
    ax1.plot([1.0], [782.55], "o", color="#111111", ms=5, zorder=6)
    ax1.text(1.05, 900, "1 循环/天\n782.55", fontsize=8.0)
    panel_label(ax1, "(a)")
    ax1.set_title("LCOS 随日循环数变化", fontsize=9.2)

    ax2.plot(peaks, paybacks, color=C_PROFIT, lw=1.8)
    ax2.axhline(15.0, color="#888888", ls="--", lw=0.8)
    ax2.text(1460, 15.4, "15 年寿命上限", fontsize=7.8, ha="right", color="#666666")
    ax2.set_xlim(450, 1500)
    ax2.set_ylim(0, 16)
    ax2.set_xlabel("峰段电价（谷价 350，元/MWh）")
    ax2.set_ylabel("静态投资回收期 (年)")
    ax2.plot([1200.0], [5.4646], "o", color=C_DIS, ms=6, zorder=6)
    ax2.annotate("峰价 1200 → 5.46 年", xy=(1200.0, 5.4646),
                 xytext=(1230.0, 3.2), fontsize=8.2, color=C_DIS,
                 arrowprops=dict(arrowstyle="-|>", color=C_DIS, lw=0.8))
    ax2.axvline(543.3, color=C_COST, ls=":", lw=1.0)
    ax2.text(555, 12.5, "保本峰价 543\n（年净收益 = 0）", fontsize=8.0, color=C_COST)
    panel_label(ax2, "(b)")
    ax2.set_title("静态回收期随峰价变化", fontsize=9.2)

    callout(ax1, 1, (0.56, 1480), "循环越多，初投资与运维每 MWh 摊得越薄",
            xy=(1.8, 240), fontsize=7.8)
    callout(ax1, 2, (0.56, 760), "退化与充电电费按 MWh 计，不随循环摊薄",
            xy=(1.4, 850), fontsize=7.8)
    callout(ax2, 3, (560, 5.7), "5.46 年 = 9,000 万 ÷ 年净收益 1,647 万",
            xy=(1200, 5.46), fontsize=7.8)
    callout(ax2, 4, (930, 12.5), "峰价低于 543 时，扣运维与退化后年净收益为负",
            xy=(543.3, 15.5), fontsize=7.8)
    save(fig, "ch12_sensitivity")


def main():
    fig_lcos()
    fig_sensitivity()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
