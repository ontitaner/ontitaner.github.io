# @AI_GENERATED
"""第 11 章配图：P-Q 能力圆 + 容量叠加与 PFR SOC 能量裕度。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_CHG, C_DIS, C_PRICE, C_SOC, C_TARGET, ROOT, callout, panel_label, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.stack import (  # noqa: E402
    arbitrage_active_limit, pfr_energy_margin, pmax_for_q,
)


def fig_pq_circle():
    s_nom = 50.0
    q_res = 5.0
    pfr = 10.0
    p_max = pmax_for_q(s_nom, q_res)
    arb = arbitrage_active_limit(s_nom, q_res, pfr)

    theta = np.linspace(0, 2 * np.pi, 400)
    fig, ax = plt.subplots(figsize=(6.8, 5.6))
    ax.fill(s_nom * np.cos(theta), s_nom * np.sin(theta), color=C_CHG, alpha=0.08)
    ax.plot(s_nom * np.cos(theta), s_nom * np.sin(theta), color="#333333", lw=1.5)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.axvline(0, color="#333333", lw=0.8)

    # Q = 5 Mvar 水平线
    ax.axhline(q_res, color=C_PRICE, ls="--", lw=1.1)
    ax.plot([p_max], [q_res], "o", color=C_DIS, ms=6, zorder=6)
    ax.plot([p_max, p_max], [0, q_res], color=C_DIS, ls=":", lw=0.9)
    ax.plot([0, p_max], [q_res, q_res], color=C_PRICE, ls=":", lw=0.8)

    # P 轴上的容量分配
    ax.annotate("", xy=(arb, -4), xytext=(0, -4),
                arrowprops=dict(arrowstyle="<->", color=C_CHG, lw=1.6))
    ax.text(arb / 2, -9.5, f"套利 {arb:.2f} MW", ha="center", va="top",
            fontsize=8.4, color=C_CHG)
    ax.annotate("", xy=(p_max, 4), xytext=(arb, 4),
                arrowprops=dict(arrowstyle="<->", color=C_DIS, lw=1.2))
    ax.text((arb + p_max) / 2, 8.0, "PFR 10", ha="center", va="bottom",
            fontsize=8.2, color=C_DIS)

    # 标量教学预算点
    ax.plot([35.0], [0], marker="D", mfc="white", mec=C_TARGET, ms=6, zorder=6)
    ax.text(35.0, 14.0, "标量预算 35", ha="center", fontsize=8.0, color="#555555")

    ax.set_xlim(-8, 58)
    ax.set_ylim(-55, 55)
    ax.set_aspect("equal")
    ax.set_xlabel("有功功率 P (MW)")
    ax.set_ylabel("无功功率 Q (Mvar)")
    ax.grid(alpha=0.2)

    callout(ax, 1, (-6, 47), "能力圆：P² + Q² ≤ 50² (MVA)", xy=(29.0, 41.0),
            fontsize=8.3)
    callout(ax, 2, (8, 34), "Q = 5 Mvar → P_max = 49.75 MW",
            xy=(p_max, q_res), fontsize=8.3)
    callout(ax, 3, (20, -30), "再扣 PFR 10 MW → 套利 39.75 MW",
            xy=(arb, -4), fontsize=8.3)
    callout(ax, 4, (6, -45), "50 − 10 − 5 = 35：仅教学标量预算，不是物理校核",
            xy=(35.0, -1.5), fontsize=8.3)
    save(fig, "ch11_pq_circle")


def fig_stack():
    s_nom, q_res, pfr = 50.0, 5.0, 10.0
    p_max = pmax_for_q(s_nom, q_res)
    arb = arbitrage_active_limit(s_nom, q_res, pfr)
    margin = pfr_energy_margin(pfr, 0.25)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.2),
                                   gridspec_kw={"width_ratios": [1.2, 1.0]})
    # (a) 容量叠加
    scenarios = ["仅套利\n(Q=0)", "套利+PFR\n(Q=0)", "套利+PFR\n(Q=5 Mvar)", "标量预算\n(教学)"]
    arb_vals = [50.0, 40.0, arb, 35.0]
    pfr_vals = [0.0, 10.0, 10.0, 10.0]
    volt_vals = [0.0, 0.0, 0.0, 5.0]
    xs = np.arange(len(scenarios))
    ax1.bar(xs, arb_vals, width=0.52, color=C_CHG, edgecolor="#333333", lw=0.5,
            label="套利有功")
    ax1.bar(xs, pfr_vals, bottom=arb_vals, width=0.52, color=C_DIS,
            edgecolor="#333333", lw=0.5, label="PFR 有功")
    ax1.bar(xs, volt_vals, bottom=[a + b for a, b in zip(arb_vals, pfr_vals)],
            width=0.52, color=C_PRICE, edgecolor="#333333", lw=0.5, hatch="//",
            label="调压 Q 等效（教学）")
    ax1.axhline(50.0, color="#333333", ls="--", lw=0.9)
    ax1.text(0.15, 54.0, "额定容量 50 MVA", fontsize=7.8, ha="left", va="bottom")
    for i, (a, p, v) in enumerate(zip(arb_vals, pfr_vals, volt_vals)):
        ax1.text(i, a / 2, f"{a:.2f}" if i == 2 else f"{a:.0f}", ha="center",
                 va="center", color="white", fontsize=8.0, fontweight="bold")
        ax1.text(i, a + p + v + 1.2, f"{a + p + v:.2f}" if i == 2 else f"{a + p + v:.0f}",
                 ha="center", fontsize=7.9)
    ax1.set_xticks(xs)
    ax1.set_xticklabels(scenarios, fontsize=7.8)
    ax1.set_ylim(0, 62)
    ax1.set_ylabel("容量 (MW 或 MVA)")
    ax1.legend(loc="upper right", fontsize=7.4, ncol=1)
    ax1.set_title("容量叠加：能力圆口径 vs 标量预算", fontsize=9.2)
    panel_label(ax1, "(a)")

    # (b) PFR SOC 能量裕度
    ax2.axhspan(10, 90, color=C_SOC, alpha=0.12)
    ax2.axhline(90, color=C_TARGET, ls="--", lw=1.0)
    ax2.axhline(10, color=C_TARGET, ls="--", lw=1.0)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 100)
    ax2.set_xticks([])
    ax2.set_ylabel("SOC (%)")
    up_pct = margin["up_mwh_battery"] / 100.0 * 100.0
    down_pct = margin["down_mwh_battery"] / 100.0 * 100.0
    ax2.annotate("", xy=(0.42, 90), xytext=(0.42, 90 - up_pct),
                 arrowprops=dict(arrowstyle="<->", color=C_DIS, lw=1.0))
    ax2.text(0.48, 84.0, f"向上响应（放电）裕度\n{up_pct:.2f}% = 2.63 MWh",
             fontsize=7.8, va="top", color=C_DIS)
    ax2.annotate("", xy=(0.42, 10), xytext=(0.42, 10 + down_pct),
                 arrowprops=dict(arrowstyle="<->", color=C_CHG, lw=1.0))
    ax2.text(0.48, 16.0, f"向下响应（充电）裕度\n{down_pct:.2f}% = 2.38 MWh",
             fontsize=7.8, va="bottom", color=C_CHG)
    ax2.text(0.05, 50, "可用 80 MWh", fontsize=8.2, va="center", color="#555555")
    ax2.set_title("PFR 10 MW 备用需要的 SOC 能量裕度", fontsize=9.2)
    panel_label(ax2, "(b)")

    callout(ax2, 3, (0.04, 76), "10 MW × 0.25 h / 0.95 = 2.63 MWh",
            xy=(0.42, 87), fontsize=7.6)
    callout(ax2, 4, (0.04, 24), "10 MW × 0.25 h × 0.95 = 2.38 MWh",
            xy=(0.42, 12), fontsize=7.6)
    save(fig, "ch11_stack")


def main():
    fig_pq_circle()
    fig_stack()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
