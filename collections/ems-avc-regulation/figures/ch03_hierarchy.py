# @AI_GENERATED
"""03 章配图：四类资源的响应时间尺度与 V1 动作时序（ch03_time_hierarchy）。"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_DIS, C_GRID, C_LIMIT, C_OK, C_PCS, C_PURPLE, C_REAC, C_SVG, C_U, manifest, plt, save


def main():
    print("[ch03_hierarchy]")
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(13.5, 8.0), gridspec_kw={"height_ratios": [1.2, 1]})

    # 上：典型响应时间范围（对数横轴）
    labels = ["SVG", "PCS", "电抗器", "有载分接头"]
    ranges = [(0.01, 0.05, C_SVG), (0.3, 0.8, C_PCS), (1.0, 10.0, C_REAC), (5.0, 120.0, C_ACC)]
    notes = ["10~50 ms，本地连续", "指令 0.2~0.5 s + 功率环 0.1~0.3 s（EMS 周期另计）",
             "断路器 0.1 s 级；控制逻辑秒级，主线饱和持续 10 s", "机构 5~10 s；控制延时 30~120 s"]
    y = np.arange(len(labels))[::-1]
    for yi, (lo, hi, c), note in zip(y, ranges, notes):
        ax.plot([lo, hi], [yi, yi], color=c, lw=8, solid_capstyle="round", alpha=0.85)
        ax.text(hi * 1.12, yi + 0.12, note, va="bottom", ha="left", fontsize=8.5, color="#495057")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xscale("log")
    ax.set_xlim(0.008, 900)
    ax.set_xlabel("响应时间（s，对数坐标）")
    ax.set_title("四类无功手段的响应时间尺度：快设备先顶住，慢设备随后接替", fontsize=12)
    ax.grid(axis="x", which="both", alpha=0.25, ls="--")
    ax.set_ylim(-0.6, len(labels) - 0.2)

    # 下：V1 动作时序（相对电压阶跃时刻 t = 2 s）
    events = [(0.1, "SVG 平衡点\n1.0186 pu", C_SVG),
              (0.4, "PCS 首个指令\n到达", C_PCS),
              (1.7, "进入合格带", C_OK),
              (4.0, "SVG 回零\n恢复储备", C_PURPLE),
              (4.5, "t_90 = 4.5 s\n（90% 无功）", C_DIS),
              (13.0, "PI 稳态\n−15.2 Mvar", C_U)]
    ax2.set_xlim(-0.8, 14.2)
    ax2.set_ylim(-1.5, 1.5)
    ax2.axhline(0, color=C_GRID, lw=1.2)
    ax2.set_yticks([])
    ax2.set_xlabel("相对电压阶跃时刻的时间（s；绝对时刻 t = 2.0 s 发生阶跃）")
    ax2.set_title("主线 V1 的动作时序：从事件后 0.1 s 到 13 s", fontsize=12)
    offsets = [(0, 0.62), (0, -0.82), (0, 0.62), (0, 0.62), (0, -0.82), (0, -0.82)]
    for (t, text, c), (dx, dy) in zip(events, offsets):
        ax2.axvline(t, color=c, ls=":", lw=1.1, alpha=0.8)
        ax2.plot([t], [0], "o", color=c, ms=7, zorder=4)
        ax2.annotate(text, xy=(t, 0), xytext=(t + dx, dy), ha="center", va="center",
                     fontsize=8.2, color=c,
                     arrowprops=dict(arrowstyle="->", color=c, lw=0.9))
    ax2.grid(axis="x", alpha=0.2, ls="--")

    manifest("ch03_time_hierarchy", [0.1, 0.4, 1.7, 4.0, 4.5, 13.0])
    save(fig, "ch03_time_hierarchy")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
