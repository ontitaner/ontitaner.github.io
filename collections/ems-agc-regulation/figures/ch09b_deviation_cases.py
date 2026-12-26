# @AI_GENERATED
"""09b 章配图（学术风格）。

ch09b_case_contrast：四个定量对照。
(a) K1 与乘积型 Kp 的收益边界；
(b) M1 三种分配实现的末端 SOC 极差与平均环流；
(c) 秒级与 60 s 均值两种复算口径；
(d) M1 月度损益。
"""
from __future__ import annotations

import numpy as np

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_WARN, academic, manifest, plt, save)


@academic
def fig_case_contrast():
    fig, axes = plt.subplots(2, 2, figsize=(14.6, 9.0))
    fig.subplots_adjust(left=0.065, right=0.985, top=0.935, bottom=0.09,
                        wspace=0.22, hspace=0.36)

    # (a) K1 与 Kp
    ax = axes[0, 0]
    k1 = np.linspace(0.0, 5.0, 201)
    kp = k1 * 0.9567 * 0.85
    ax.plot(k1, kp, color=A_GOOD, lw=1.8, label="Kp = K1·K2·K3（K2=0.9567，K3=0.85）")
    for x, y, color, label, dx, dy in (
        (1.0, 1.0 * 0.9567 * 0.85, A_MUTED, "K1=1.0 → Kp=0.8132", 0.35, -0.42),
        (1.2, 1.2 * 0.9567 * 0.85, A_POS, "K1=1.2 → Kp=0.9758", 0.35, 0.18),
    ):
        ax.plot(x, y, "o", color=color, ms=5.5, mec="white", mew=0.6, zorder=5)
        ax.annotate(label, xy=(x, y), xytext=(x + dx, y + dy), fontsize=7.4, color=color,
                    arrowprops=dict(arrowstyle="->", color=color, lw=0.6))
    ax.axvline(5.0, color=A_GRID, ls="--", lw=0.9)
    ax.text(4.85, 3.95, "规则乙 K1 上限 5", ha="right", va="top", fontsize=7.2, color=A_MUTED)
    ax.set_xlim(0, 5.15)
    ax.set_ylim(0, 4.3)
    ax.set_xlabel("K1（调节速率指标）")
    ax.set_ylabel("乘积型 Kp")
    ax.set_title("(a) 案例二：K1 在规则上限内与 Kp 成正比", loc="left", fontsize=10.2)
    ax.legend(fontsize=7.4, loc="upper left")

    # (b) M1 三种分配实现：极差与环流
    ax = axes[0, 1]
    pts = {
        "A": (28.9, 0.05, A_WARN, "A 增量+可调空间\n极差 28.9 点，环流 0.05 MW", (22.3, 2.1)),
        "B": (16.8, 8.71, A_POS, "B 增量+可用能量\n极差 16.8 点，环流 8.71 MW（最大 17.2）", (16.0, 9.55)),
        "C": (6.4, 0.00, A_GOOD, "C 全量+可用能量\n极差 6.4 点，环流 0 MW", (1.2, 1.9)),
    }
    for name, (x, y, color, label, xytext) in pts.items():
        ax.plot(x, y, "o", color=color, ms=8, mec="white", mew=0.8, zorder=5)
        ax.annotate(label, xy=(x, y), xytext=xytext, fontsize=7.1, color=color,
                    ha="left" if name != "A" else "center",
                    arrowprops=dict(arrowstyle="->", color=color, lw=0.6))
    ax.set_xlim(0, 33)
    ax.set_ylim(-0.6, 11.2)
    ax.set_xlabel("末端 SOC 极差（百分点）")
    ax.set_ylabel("全天平均环流（MW）")
    ax.set_title("(b) 案例六：M1 三种分配实现的均衡与环流", loc="left", fontsize=10.2)

    # (c) 复算口径：秒级 vs 60 s 均值
    ax = axes[1, 0]
    labels = ["K1", "K2", "K3", "Kp"]
    sec = [1.200, 0.9567, 0.850, 0.9758]
    avg = [0.258, 0.9233, 0.856, 0.2037]
    x = np.arange(len(labels))
    w = 0.36
    b1 = ax.bar(x - w / 2, sec, w, color=A_NEG, label="秒级瞬时值")
    b2 = ax.bar(x + w / 2, avg, w, color=A_WARN, label="60 s 尾随均值")
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02,
                    f"{b.get_height():.3f}".rstrip("0").rstrip("."),
                    ha="center", va="bottom", fontsize=7.0, color=A_INK)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.38)
    ax.set_ylabel("指标值")
    ax.set_title("(c) 案例八：同一段 A1 两种复算口径", loc="left", fontsize=10.2)
    ax.legend(fontsize=7.4, loc="upper right")

    # (d) M1 月度损益瀑布
    ax = axes[1, 1]
    items = [("里程补偿", 505855, 0, 505855, A_GOOD),
             ("循环折损", -164814, 341041, 505855, A_POS),
             ("损耗电费", -89898, 251143, 341041, A_WARN),
             ("净收益", 251143, 0, 251143, A_ACCENT)]
    for i, (name, val, bottom, top, color) in enumerate(items):
        ax.bar(i, top - bottom, bottom=bottom, width=0.58, color=color,
               edgecolor="white", lw=0.7)
        if val < 0:
            text = f"-{abs(val) / 10000:.1f} 万元"
        else:
            text = f"{val / 10000:.1f} 万元"
        ax.text(i, top + 9000, text, ha="center", va="bottom", fontsize=7.6,
                color=A_INK)
    ax.set_xticks(range(4))
    ax.set_xticklabels([x[0] for x in items])
    ax.set_ylim(0, 570000)
    ax.set_yticks([0, 100000, 200000, 300000, 400000, 500000])
    ax.set_yticklabels(["0", "10", "20", "30", "40", "50"])
    ax.set_ylabel("金额（万元）")
    ax.set_title("(d) 案例九：M1 月度损益（同价口径）", loc="left", fontsize=10.2)
    ax.text(0.985, 0.94, "净收益率 49.6%", transform=ax.transAxes, ha="right", va="top",
            fontsize=7.4, color=A_MUTED)

    manifest("ch09b_case_contrast", [
        0.8132, 0.9758, 1.0, 1.2, 5.0, 0.9567, 0.85,
        28.9, 0.05, 16.8, 8.71, 6.4, 0.0, 1.2, 0.258, 0.9233, 0.856, 0.2037,
        505855, 164814, 89898, 251143, 8.71, 17.2,
    ])
    save(fig, "ch09b_case_contrast", tight=False)


def main():
    print("[ch09b_deviation_cases]")
    fig_case_contrast()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
