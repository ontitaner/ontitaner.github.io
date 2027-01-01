# @AI_GENERATED
"""第 00 章配图：15 讲课程地图（卡片式布局，编号内嵌，无斜向长引线）。"""
from __future__ import annotations

from _style import C_CHG, C_DIS, C_PV, C_SOC, C_PRICE, badge, card, plt, save

NAVY = "#1F3A5F"


def main():
    fig, ax = plt.subplots(figsize=(9.4, 5.5))
    ax.set_axis_off()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.0)

    card(ax, 0.25, 6.55, 11.5, 0.62, fill="#F3F6FA", edge=NAVY, lw=0.9, accent=NAVY)
    ax.text(0.55, 6.55, "能力（能干什么）  →  决策（今天该干什么）  →  评估反馈（偏差反哺下一轮）",
            ha="left", va="center", fontsize=10.2, fontweight="bold", color=NAVY)

    rows = [
        (5.45, 1, "模块 0 · 导读与预备", "00 课程导读 · 01 基础预备",
         "统一决策闭环与两侧口径", "#EDF5FB", C_CHG),
        (4.25, 2, "模块 1 · 收益来源", "02 峰谷套利 · 03 需量管理 · 04 光储协同",
         "算清套利、需量、光储三笔账", "#EDF8F3", C_PV),
        (3.05, 3, "模块 2 · 能力与优化", "05 可行调度域 · 06 优化建模入门 · 07 日前优化排程",
         "可行域 → LP / MILP 排程", "#FFF7E8", C_PRICE),
        (1.85, 4, "模块 3 · 不确定性", "08 预测与误差 · 09 日内滚动修正",
         "量化偏差，滚动重排追回", "#F9EFF5", C_SOC),
        (0.65, 5, "模块 4 · 市场·经济·闭环", "10 现货市场 · 11 辅助服务叠加 · 12 经济性评价\n13 收益后评估 · 14 综合实战",
         "市场、经济性与复盘闭环", "#FDF0E9", C_DIS),
    ]

    x0, w_name, x_chap, w_chap = 0.25, 2.45, 2.90, 5.95
    for y, n, name, chapters, desc, fill, edge in rows:
        h = 0.98 if "\n" in chapters else 0.88
        card(ax, x0, y, w_name, h, fill=fill, edge=edge, lw=0.9, accent=edge)
        badge(ax, x0 + 0.30, y, n, edge=edge, size=9.0)
        ax.text(x0 + 0.58, y, name, ha="left", va="center", fontsize=9.4,
                fontweight="bold", color="#222222")

        card(ax, x_chap, y, w_chap, h, fill="#FFFFFF", edge=edge, lw=0.7)
        ax.text(x_chap + 0.16, y, chapters, ha="left", va="center", fontsize=9.2, color="#222222")

        card(ax, 9.05, y, 2.55, h, fill="#FAFAFA", edge="#CCCCCC", lw=0.6)
        ax.text(9.19, y, desc, ha="left", va="center", fontsize=8.1, color="#555555")

    for y0, y1 in [(5.01, 4.69), (3.81, 3.49), (2.61, 2.29), (1.41, 1.09)]:
        ax.annotate("", xy=(5.88, y1), xytext=(5.88, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#666666", lw=0.9,
                                    mutation_scale=8))

    ax.annotate("", xy=(11.88, 3.05), xytext=(11.88, 0.65),
                arrowprops=dict(arrowstyle="-|>", color=C_DIS, lw=1.1, mutation_scale=9))
    ax.text(11.72, 1.85, "复盘反馈\n修正排程", ha="right", va="center",
            fontsize=8.2, color=C_DIS)

    save(fig, "ch00_map")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
