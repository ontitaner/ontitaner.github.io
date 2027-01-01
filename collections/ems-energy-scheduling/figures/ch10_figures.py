# @AI_GENERATED
"""第 10 章配图：现货市场时序 + 报价曲线。"""
from __future__ import annotations

import sys

import numpy as np

from _style import (C_CHG, C_COST, C_DIS, C_NEUTRAL, C_PRICE, C_PROFIT, ROOT,
                    badge, callout, card, plt, save)

sys.path.insert(0, str(ROOT))
from lab.ems_lab.spot import bid_price, discharge_cost  # noqa: E402


def fig_timeline():
    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    ax.set_axis_off()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.8)

    # 顶部偏差结算说明条
    card(ax, 0.25, 6.32, 11.5, 0.56, fill="#FFF5EE", edge=C_DIS, lw=0.8, accent=C_DIS)
    ax.text(0.55, 6.32,
            "偏差结算：实际用电 / 发电与日前计划之间的差额按实时价结算",
            ha="left", va="center", fontsize=9.4, color=C_DIS, fontweight="bold")

    # 四个阶段卡片（统一尺寸与水平带）
    stages = [
        (0.25, 1, "日前申报", "D−1 日 12:00 前", "报量报价：次日 24 个整点", "#EDF5FB", C_CHG),
        (3.20, 2, "日前出清", "D−1 日", "按报价排序出清，形成日前 LMP", "#EDF8F3", C_PROFIT),
        (6.15, 3, "实时运行", "D 日每 15 min", "实际偏差按实时 LMP 结算", "#FFF7E8", C_PRICE),
        (9.10, 4, "结算", "D+ 日", "日前全量 + 实时偏差差价", "#FDF0E9", C_DIS),
    ]
    for x, n, title, when, desc, fill, edge in stages:
        card(ax, x, 4.05, 2.65, 1.90, fill=fill, edge=edge, lw=0.9, accent=edge)
        badge(ax, x + 0.32, 4.70, n, edge=edge, size=9.0)
        ax.text(x + 0.62, 4.70, title, ha="left", va="center", fontsize=10.0,
                fontweight="bold", color="#222222")
        ax.text(x + 0.22, 4.15, when, ha="left", va="center", fontsize=9.0, color=edge,
                fontweight="bold")
        ax.text(x + 0.22, 3.55, desc, ha="left", va="center", fontsize=8.2, color="#333333")

    for x0 in (2.90, 5.85, 8.80):
        ax.annotate("", xy=(x0 + 0.30, 4.05), xytext=(x0, 4.05),
                    arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.0,
                                    mutation_scale=9))

    # 底部四个要点条（编号内嵌，无斜引线）
    notes = [
        (0.25, 1, "日前市场：提前一天锁定量价，出清形成日前 LMP", C_CHG),
        (6.15, 2, "实时市场：15 min 出清，偏差按实时 LMP 结算", C_PRICE),
        (0.25, 3, "LMP = 能量 + 阻塞 + 损耗", C_PROFIT),
        (6.15, 4, "储能报价：成本地板以上才报，目标是中标并覆盖机会成本", C_DIS),
    ]
    for x, n, text, edge in notes:
        y = 1.55 if n in (1, 2) else 0.65
        card(ax, x, y, 5.45, 0.62, fill="#FAFAFA", edge=edge, lw=0.7, accent=edge)
        badge(ax, x + 0.30, y, n, edge=edge, size=8.8)
        ax.text(x + 0.58, y, text, ha="left", va="center", fontsize=8.4, color="#222222")

    save(fig, "ch10_market_timeline")


def fig_bid_curve():
    lmp = np.linspace(0, 1000, 300)
    cost = discharge_cost(350.0)
    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    ax.axhline(cost, color=C_COST, ls="--", lw=1.4,
               label=f"放电成本地板 {cost:.0f} 元/MWh")
    for margin, color, label in [(0.0, C_CHG, "margin = 0：贴近边际成本"),
                                 (0.10, C_DIS, "margin = 10%：预测误差缓冲"),
                                 (0.30, C_NEUTRAL, "margin = 30%：高价难中标")]:
        bid = np.maximum(cost, lmp * (1.0 + margin))
        ax.plot(lmp, bid, color=color, lw=1.6, label=label)
    ax.plot([600.0], [bid_price(cost, 600.0, 0.10)], "o", color=C_DIS, ms=6, zorder=6)
    ax.plot([600.0], [cost], "o", color=C_COST, ms=5, zorder=6)

    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 1100)
    ax.set_xlabel("预测节点电价 LMP (元/MWh)")
    ax.set_ylabel("报价 (元/MWh)")
    ax.legend(loc="upper left", fontsize=7.8, framealpha=0.95)

    callout(ax, 1, (10, 520), "成本地板 450 = 350/0.95 + 65.79 + 15.79",
            xy=(280, 450), fontsize=8.2)
    callout(ax, 2, (995, 640), "margin=10% 是预测误差缓冲，不是利润加成",
            xy=(600, 660), fontsize=8.2, ha="right")
    callout(ax, 3, (70, 160), "预测 LMP 400 < 450：不放电，报价规则被决策否决",
            xy=(400, 450), fontsize=8.2)
    callout(ax, 4, (560, 900), "价格接受者：报得越高，中标概率越低",
            xy=(820, 1000), fontsize=8.2)
    save(fig, "ch10_bid_curve")


def main():
    fig_timeline()
    fig_bid_curve()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
