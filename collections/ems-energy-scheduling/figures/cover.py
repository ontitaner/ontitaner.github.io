# @AI_GENERATED
"""课程封面：学术风 15 讲课程海报（1600×2400 px @ 300 dpi）。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_CHG, C_DIS, C_PRICE, C_SOC, C_TARGET, ROOT, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.schedule import optimize_dispatch  # noqa: E402
from lab.ems_lab.tariff import PRICES  # noqa: E402

NAVY = "#1F3A5F"


def main():
    prices = [p * 1000.0 for p in PRICES]
    d = optimize_dispatch(prices, initial_soc=0.10, terminal_soc=0.10)
    p = np.array(d["p_mw"])
    soc = np.array(d["soc"]) * 100.0
    hours = np.arange(24)

    fig = plt.figure(figsize=(5.33, 8.0))
    fig.patch.set_facecolor("white")

    # 顶部细线与栏目名
    fig.add_artist(plt.Line2D([0.10, 0.90], [0.955, 0.955], transform=fig.transFigure,
                              color=NAVY, lw=1.2))
    fig.text(0.10, 0.930, "储能 EMS 工程教程 · 15 讲", fontsize=9.2, color=NAVY,
             ha="left", va="center")
    fig.text(0.90, 0.930, "50 MW / 100 MWh", fontsize=9.2, color=NAVY,
             ha="right", va="center")

    # 主标题与副标题
    fig.text(0.10, 0.835, "储能能量管理", fontsize=27, color=NAVY,
             ha="left", va="center", fontweight="bold")
    fig.text(0.10, 0.770, "与经济调度", fontsize=27, color=NAVY,
             ha="left", va="center", fontweight="bold")
    fig.text(0.10, 0.700, "从分时电价到日前排程的决策闭环 · 15讲", fontsize=12.5,
             color="#333333", ha="left", va="center")
    fig.add_artist(plt.Line2D([0.10, 0.90], [0.665, 0.665], transform=fig.transFigure,
                              color="#BBBBBB", lw=0.7))

    # 示意图：24h 电价 + MILP 排程 SOC
    ax = fig.add_axes([0.11, 0.355, 0.78, 0.255])
    ax.bar(hours, prices, width=0.62, color=C_PRICE, alpha=0.55,
           edgecolor="#9A7B2E", lw=0.3)
    ax.set_xlim(-0.7, 23.7)
    ax.set_ylim(0, 1500)
    ax.set_xticks([0, 6, 12, 18, 23])
    ax.set_yticks([0, 700, 1200])
    ax.tick_params(labelsize=7.0, colors="#555555")
    ax.set_xlabel("时刻 (h)", fontsize=7.6, color="#555555")
    ax.set_ylabel("电价 (元/MWh)", fontsize=7.6, color="#555555")
    ax.grid(alpha=0.2)
    ax2 = ax.twinx()
    ax2.step(np.arange(25), soc, where="post", color=C_SOC, lw=1.4)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("SOC (%)", fontsize=7.6, color=C_SOC)
    ax2.tick_params(labelsize=7.0, colors=C_SOC)
    ax2.grid(False)
    fig.text(0.11, 0.622, "核心算例：分时电价下的 24 h MILP 排程（毛收益 93,978.95 元）",
             fontsize=8.2, color="#444444", ha="left", va="center")

    # 课程结构
    fig.text(0.10, 0.300, "课程结构", fontsize=10.5, color=NAVY, ha="left",
             va="center", fontweight="bold")
    fig.add_artist(plt.Line2D([0.10, 0.90], [0.283, 0.283], transform=fig.transFigure,
                              color="#BBBBBB", lw=0.6))
    modules = [
        ("模块 0 · 导读与预备", "00 课程导读    01 基础预备"),
        ("模块 1 · 收益来源", "02 峰谷套利    03 需量管理    04 光储协同"),
        ("模块 2 · 能力与优化", "05 可行调度域    06 优化建模入门    07 日前优化排程"),
        ("模块 3 · 不确定性", "08 预测与误差    09 日内滚动修正"),
        ("模块 4 · 市场与闭环", "10 电力现货    11 辅助服务    12 经济性    13 收益后评估    14 综合实战"),
    ]
    y = 0.250
    for title, items in modules:
        fig.text(0.10, y, title, fontsize=8.2, color=NAVY, ha="left", va="center",
                 fontweight="bold")
        fig.text(0.36, y, items, fontsize=7.9, color="#333333", ha="left", va="center")
        y -= 0.036

    # 底部色带
    fig.add_artist(plt.Rectangle((0.0, 0.0), 1.0, 0.065, transform=fig.transFigure,
                                 color=NAVY, ec="none"))
    fig.text(0.5, 0.032, "口径统一 · 手算对照 · 代码实验 · 工程边界", fontsize=8.8,
             color="white", ha="center", va="center")

    save(fig, "cover")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
