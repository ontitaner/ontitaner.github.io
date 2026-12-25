# @AI_GENERATED
"""07 章配图（学术风格）。

ch07_availability   ：手算 7.1 故障月不可用时长构成与 98% 投运率门槛。
ch07_kp_sensitivity ：主线规则乙的月里程补偿对调节速率 v、稳态偏差 Δp、响应时间 t_resp 的敏感性
                      （M1 月 D = 86 400 MW，6 元/MW）。
"""
from __future__ import annotations

import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_SERIES, A_WARN, academic, manifest, plt, save)
from ems_lab.agc_core import availability, k1_index, k2_index, k3_index, kp_combine

D_MONTH, PRICE = 86400.0, 6.0
BASE = dict(v=2.0, dp=0.15, t=1.3)
TOTAL = 43200


@academic
def fig_availability():
    rng = np.random.default_rng(7)
    grid = np.zeros((30, 24 * 60))
    grid[11, 8 * 60:18 * 60] = 1           # 第 12 天光缆中断 10 h
    grid[20, 13 * 60:17 * 60] = 2          # 第 21 天 PCS 闭锁 4 h
    for d, m in zip(rng.integers(0, 30, 30), rng.integers(0, 1440, 30)):
        grid[d, m] = 3                     # 30 次短时重连
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.4),
                                  gridspec_kw={"width_ratios": [1.65, 1.0]})
    fig.subplots_adjust(left=0.06, right=0.985, top=0.88, bottom=0.14, wspace=0.22)
    cmap = ListedColormap(["#F4F1EA", A_POS, A_ACCENT, A_NEG])
    ax.imshow(grid, aspect="auto", cmap=cmap, interpolation="nearest",
              extent=[0, 24, 30.5, 0.5], vmin=0, vmax=3)
    ys, xs = np.where(grid == 3)
    ax.scatter(xs / 60, ys + 1, s=16, color=A_NEG, marker="|")
    ax.set_xlabel("时刻（h）")
    ax.set_ylabel("日")
    ax.set_xticks([0, 4, 8, 12, 16, 20, 24])
    ax.set_yticks([1, 5, 10, 15, 20, 25, 30])
    ax.set_title("(a) 当月 AGC 不可用时段分布", loc="left", fontsize=10.5)
    ax.annotate("第 12 天 08:00–18:00\n单通道光缆中断 600 min",
                xy=(13, 12), xytext=(13, 5.2), ha="center", fontsize=8.0, color=A_POS,
                arrowprops=dict(arrowstyle="->", color=A_POS, lw=0.7))
    ax.annotate("第 21 天 13:00–17:00\nPCS 闭锁 240 min",
                xy=(15, 21), xytext=(15, 26.5), ha="center", fontsize=8.0, color=A_ACCENT,
                arrowprops=dict(arrowstyle="->", color=A_ACCENT, lw=0.7))
    ax.legend(handles=[Patch(fc=A_POS, ec="none", label="光缆中断"),
                       Patch(fc=A_ACCENT, ec="none", label="PCS 闭锁"),
                       Patch(fc=A_NEG, ec="none", label="短时重连 30 次 × 1 min")],
              loc="lower center", bbox_to_anchor=(0.5, -0.31), ncol=3, fontsize=7.8,
              handlelength=1.2, columnspacing=1.2)
    ax.grid(False)

    items = [("光缆中断", 600, A_POS), ("PCS 闭锁", 240, A_ACCENT), ("短时重连", 30, A_NEG)]
    left = 0
    for name, v, c in items:
        ax2.barh(1, v, left=left, color=c, height=0.42, edgecolor="white", lw=0.6)
        if v > 100:
            ax2.text(left + v / 2, 1, f"{name}\n{v}", ha="center", va="center",
                     fontsize=8.0, color="white")
        left += v
    lim = TOTAL * 0.02
    ax2.axvline(lim, color=A_POS, ls="--", lw=1.2)
    ax2.text(lim + 12, 0.66, f"98% 门槛\n{lim:.0f} min", color=A_POS, fontsize=8.2,
             va="top", ha="left")
    ax2.annotate("短时重连 30", xy=(855, 1.2), xytext=(760, 1.52), fontsize=8.0, color=A_NEG,
                 arrowprops=dict(arrowstyle="->", color=A_NEG, lw=0.7))
    ax2.text(0, 1.36, f"合计 870 min，投运率 {availability(TOTAL, 870):.2%}",
             ha="left", va="bottom", fontsize=8.6, color=A_INK)
    ax2.set_yticks([1])
    ax2.set_yticklabels(["故障月"])
    ax2.set_xlim(0, 1080)
    ax2.set_ylim(0.3, 1.8)
    ax2.set_xlabel("月不可用时长（min）")
    ax2.set_title("(b) 不可用时长构成与投运率", loc="left", fontsize=10.5)
    ax2.grid(axis="y", visible=False)
    ax2.text(0.99, 0.06, "要求 98%，允许不可用 864 min；本例超出 6 min",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=7.6, color=A_MUTED)
    manifest("ch07_availability", [600, 240, 30, 870, lim, round(availability(TOTAL, 870), 6)])
    save(fig, "ch07_availability", tight=False)


def rev(v, dp, t):
    return kp_combine(k1_index(v), k2_index(t), k3_index(dp)) * D_MONTH * PRICE / 1e4


@academic
def fig_sensitivity():
    fig, axes = plt.subplots(1, 2, figsize=(14.6, 5.4),
                             gridspec_kw={"width_ratios": [1.3, 1.0]})
    fig.subplots_adjust(left=0.065, right=0.985, top=0.88, bottom=0.15, wspace=0.26)
    ax = axes[0]
    v = np.linspace(0.5, 9.0, 120)
    dp = np.linspace(0, 1.0, 101)
    V, DP = np.meshgrid(v, dp)
    Z = np.vectorize(lambda a, b: rev(a, b, 0.8 + 1.0 / a))(V, DP)
    cf = ax.contourf(V, DP, Z, levels=np.arange(0, 260, 20), cmap="YlOrBr")
    cs = ax.contour(V, DP, Z, levels=[25, 50, 100, 150, 200], colors="#333333", linewidths=0.65)
    ax.clabel(cs, fmt="%d 万", fontsize=7.6)
    pts = [(0.8, 0.15, "现场配置", (1.0, 0.33)),
           (2.0, 0.15, "主线", (2.4, 0.30)),
           (2.0, 0.50, "偏置 0.50 MW", (2.55, 0.62)),
           (3.0, 0.15, "3 MW/s", (3.55, 0.25))]
    nums = []
    for a, b, lab, xy in pts:
        r = rev(a, b, 0.8 + 1.0 / a)
        nums.append(round(r, 2))
        ax.plot(a, b, "o", color="white", mec="#222222", ms=6.0, mew=0.8, zorder=5)
        ax.annotate(f"{lab}\n{r:.1f} 万元", xy=(a, b), xytext=xy, fontsize=7.6, color=A_INK,
                    arrowprops=dict(arrowstyle="-", color="#555555", lw=0.5))
    ax.axvline(100 / 60 * 5, color=A_GRID, ls="--", lw=1.0)
    ax.text(100 / 60 * 5 - 0.12, 0.62, "K1 上限 5\nv = 8.33 MW/s", fontsize=7.6,
            color=A_MUTED, ha="right", va="center")
    ax.set_xlabel("调节速率 v（MW/s）")
    ax.set_ylabel("稳态偏差 Δp（MW）")
    ax.set_title("(a) 月里程补偿等值图（t_resp = 0.8 + 1/v）", loc="left", fontsize=10.5)
    cb = fig.colorbar(cf, ax=ax, pad=0.012, aspect=24, shrink=0.9)
    cb.set_label("万元/月", fontsize=8.6)

    ax = axes[1]
    base = rev(**BASE)
    x = np.linspace(-0.5, 0.5, 101)
    ax.plot(x * 100, [rev(BASE["v"] * (1 + s), BASE["dp"], BASE["t"]) / base * 100 - 100 for s in x],
            color=A_POS, lw=1.8, label="v 变化（K1）")
    ax.plot(x * 100, [rev(BASE["v"], BASE["dp"] * (1 + s), BASE["t"]) / base * 100 - 100 for s in x],
            color=A_NEG, lw=1.8, label="Δp 变化（K3）")
    ax.plot(x * 100, [rev(BASE["v"], BASE["dp"], BASE["t"] * (1 + s)) / base * 100 - 100 for s in x],
            color=A_WARN, lw=1.8, label="t_resp 变化（K2）")
    ax.axhline(0, color=A_GRID, lw=0.8)
    ax.axvline(0, color=A_GRID, lw=0.8)
    ax.set_xlabel("参数相对主线的变化（%）")
    ax.set_ylabel("月补偿相对变化（%）")
    ax.set_title(f"(b) 单参数敏感性（主线 {base:.1f} 万元/月）", loc="left", fontsize=10.5)
    ax.legend(fontsize=7.8, loc="upper left")
    ax.text(8, -47, "v ±50% → 补偿 ±50%\nΔp +50% → K3 0.85→0.775，-8.8%\n"
                    "t_resp +50% → -2.3%",
            fontsize=7.8, color=A_INK, linespacing=1.45)
    manifest("ch07_kp_sensitivity", nums + [round(base, 2)])
    save(fig, "ch07_kp_sensitivity", tight=False)


def main():
    print("[ch07_scoring]")
    fig_availability()
    fig_sensitivity()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
