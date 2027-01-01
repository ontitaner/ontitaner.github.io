# @AI_GENERATED
"""第 01 章配图：并网侧/电池侧能量流与效率口径（无长引线，编号内嵌）。"""
from __future__ import annotations

from _style import C_CHG, C_DIS, C_SOC, badge, card, plt, save

NAVY = "#1F3A5F"


def main():
    fig, ax = plt.subplots(figsize=(9.0, 5.2))
    ax.set_axis_off()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.8)

    # 顶部口径说明条（编号内嵌，无引线）
    card(ax, 0.30, 6.35, 5.55, 0.56, fill="#F7FAFD", edge=C_CHG, lw=0.8, accent=C_CHG)
    badge(ax, 0.58, 6.35, 1, edge=C_CHG, size=9.0)
    ax.text(0.86, 6.35, "并网侧口径：E^G、P^G（P^G>0 放电，P^G<0 充电）",
            ha="left", va="center", fontsize=8.7, color="#222222")

    card(ax, 6.15, 6.35, 5.55, 0.56, fill="#FBF4F8", edge=C_SOC, lw=0.8, accent=C_SOC)
    badge(ax, 6.43, 6.35, 4, edge=C_SOC, size=9.0)
    ax.text(6.71, 6.35, "电池侧口径：E^B、SOC（10%→90% 可用 80 MWh）",
            ha="left", va="center", fontsize=8.7, color="#222222")

    # 三个设备卡片（同一水平带）
    cy = 3.70
    card(ax, 0.30, cy, 2.40, 1.35, fill="#F7F7F7", edge="#555555", lw=1.0)
    ax.text(1.50, cy + 0.22, "电网 / 负荷", ha="center", va="center",
            fontsize=10.0, fontweight="bold")
    ax.text(1.50, cy - 0.26, "并网点 PCC", ha="center", va="center",
            fontsize=9.0, color="#555555")

    card(ax, 4.80, cy, 2.40, 1.35, fill="#EDF5FB", edge=C_CHG, lw=1.0)
    ax.text(6.00, cy + 0.28, "PCS 变流器", ha="center", va="center",
            fontsize=10.0, fontweight="bold")
    ax.text(6.00, cy - 0.22, "η_chg = 0.95   η_dis = 0.95", ha="center", va="center",
            fontsize=8.8, color="#333333")

    card(ax, 9.30, cy, 2.40, 1.35, fill="#F9EDF4", edge=C_SOC, lw=1.0)
    ax.text(10.50, cy + 0.28, "电池簇", ha="center", va="center",
            fontsize=10.0, fontweight="bold")
    ax.text(10.50, cy - 0.22, "E_nom = 100 MWh\nSOC 10%~90%", ha="center", va="center",
            fontsize=8.6, color="#333333")

    # 上方：充电流（电网 → 电池）
    ax.annotate("", xy=(9.20, 5.25), xytext=(2.80, 5.25),
                arrowprops=dict(arrowstyle="-|>", color=C_CHG, lw=1.8, mutation_scale=12))
    ax.text(6.00, 5.50, "充电  E^G 84.21 MWh  × η_chg  →  E^B 80 MWh",
            ha="center", va="bottom", fontsize=9.5, color=C_CHG, fontweight="bold")

    # 下方：放电流（电池 → 电网）
    ax.annotate("", xy=(2.80, 2.15), xytext=(9.20, 2.15),
                arrowprops=dict(arrowstyle="-|>", color=C_DIS, lw=1.8, mutation_scale=12))
    ax.text(6.00, 1.90, "放电  E^B 80 MWh  × η_dis  →  E^G 76 MWh",
            ha="center", va="top", fontsize=9.5, color=C_DIS, fontweight="bold")

    # 底部两条换算说明 + 往返效率（编号内嵌）
    card(ax, 0.30, 0.82, 7.40, 0.62, fill="#F2F8FD", edge=C_CHG, lw=0.7, accent=C_CHG)
    badge(ax, 0.58, 0.82, 2, edge=C_CHG, size=8.8)
    ax.text(0.86, 0.82, "充电多花 η_chg：存 80 MWh 电池侧需从电网取 84.21 MWh",
            ha="left", va="center", fontsize=8.6, color="#222222")

    card(ax, 0.30, 0.10, 7.40, 0.62, fill="#FFF5EE", edge=C_DIS, lw=0.7, accent=C_DIS)
    badge(ax, 0.58, 0.10, 3, edge=C_DIS, size=8.8)
    ax.text(0.86, 0.10, "放电有折损：电池侧 80 MWh 只送出 76 MWh 并网",
            ha="left", va="center", fontsize=8.6, color="#222222")

    card(ax, 8.00, 0.47, 3.70, 0.92, fill="#F7F7F7", edge=NAVY, lw=0.8)
    ax.text(9.85, 0.47, "往返效率 η_rt\n= 0.95 × 0.95 = 0.9025",
            ha="center", va="center", fontsize=9.0, fontweight="bold", color=NAVY)

    save(fig, "ch01_energy_flow")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
