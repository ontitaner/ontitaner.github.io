# @AI_GENERATED
"""07 章配图。

ch07_availability   ：手算 7.1 故障月不可用时长构成与 98% 投运率门槛。
ch07_kp_sensitivity ：B 区月里程补偿对调节速率 v、稳态偏差 Δp、响应时间 t_resp 的敏感性（M1 月 D = 86 400 MW，6 元/MW）。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_K1, C_K2, C_K3, C_LIMIT, manifest, plt, save
from ems_lab.agc_core import availability, k1_index, k2_index, k3_index, kp_combine

D_MONTH, PRICE = 86400.0, 6.0
BASE = dict(v=2.0, dp=0.15, t=1.3)
TOTAL = 43200


def fig_availability():
    rng = np.random.default_rng(7)
    grid = np.zeros((30, 24 * 60))
    grid[11, 8 * 60:18 * 60] = 1           # 第 12 天光缆中断 10 h
    grid[20, 13 * 60:17 * 60] = 2          # 第 21 天 PCS 闭锁 4 h
    for d, m in zip(rng.integers(0, 30, 30), rng.integers(0, 1440, 30)):
        grid[d, m] = 3                     # 30 次短时重连
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.6, 1]})
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(["#e8f5f1", C_DIS, C_ACC, C_CHG])
    ax.imshow(np.repeat(grid, 1, axis=0), aspect="auto", cmap=cmap, interpolation="nearest",
              extent=[0, 24, 30.5, 0.5], vmin=0, vmax=3)
    ys, xs = np.where(grid == 3)
    ax.scatter(xs / 60, ys + 1, s=18, color=C_CHG, marker="|")
    ax.set_xlabel("时刻 (h)")
    ax.set_ylabel("日")
    ax.set_title("当月 AGC 不可用时段分布", fontsize=11)
    ax.text(13, 10.9, "第 12 天 08:00–18:00 单通道光缆中断 600 min", fontsize=8.8, ha="center", color=C_DIS)
    ax.text(15, 19.9, "第 21 天 13:00–17:00 PCS 闭锁 240 min", fontsize=8.8, ha="center", color="#a05a1c")
    ax.text(0.2, 30.2, "| 短时重连 30 次 × 1 min", fontsize=8.5, color=C_CHG)

    items = [("光缆中断", 600, C_DIS), ("PCS 闭锁", 240, C_ACC), ("短时重连", 30, C_CHG)]
    left = 0
    for name, v, c in items:
        ax2.barh(1, v, left=left, color=c, height=0.45)
        if v > 100:
            ax2.text(left + v / 2, 1, f"{name}\n{v}", ha="center", va="center", fontsize=8.5, color="white")
        else:
            ax2.annotate(f"{name} {v}", xy=(left + v / 2, 1.22), xytext=(left - 120, 1.5), fontsize=8.5,
                         arrowprops=dict(arrowstyle="->", color=C_CHG), color=C_CHG)
        left += v
    lim = TOTAL * 0.02
    ax2.axvline(lim, color=C_LIMIT, ls="--", lw=2)
    ax2.text(lim + 8, 0.45, f"98% 门槛\n{lim:.0f} min", color=C_LIMIT, fontsize=9)
    ax2.text(left + 10, 1, f"{availability(TOTAL, left):.2%}", va="center", fontsize=10, color=C_LIMIT)
    ax2.set_yticks([1])
    ax2.set_yticklabels(["故障月"])
    ax2.set_xlim(0, 1100)
    ax2.set_ylim(0.3, 1.7)
    ax2.set_xlabel("月不可用时长 (min)")
    ax2.set_title("不可用时长构成与投运率（98% 门槛）", fontsize=11)
    manifest("ch07_availability", [600, 240, 30, 870, lim, round(availability(TOTAL, 870), 6)])
    save(fig, "ch07_availability")


def rev(v, dp, t):
    return kp_combine(k1_index(v), k2_index(t), k3_index(dp)) * D_MONTH * PRICE / 1e4


def main():
    print("[ch07_scoring]")
    fig_availability()
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.4), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    v = np.linspace(0.5, 9.0, 120)
    dp = np.linspace(0, 1.0, 101)
    V, DP = np.meshgrid(v, dp)
    Z = np.vectorize(lambda a, b: rev(a, b, 0.8 + 1.0 / a))(V, DP)
    cf = ax.contourf(V, DP, Z, levels=np.arange(0, 260, 20), cmap="YlOrRd")
    cs = ax.contour(V, DP, Z, levels=[25, 50, 100, 150, 200], colors="k", linewidths=0.7)
    ax.clabel(cs, fmt="%d 万", fontsize=8)
    pts = [(0.8, 0.15, "现场配置"), (2.0, 0.15, "主线"), (2.0, 0.50, "偏置 0.5 MW"), (3.0, 0.15, "3 MW/s")]
    nums = []
    for a, b, lab in pts:
        r = rev(a, b, 0.8 + 1.0 / a)
        nums.append(round(r, 2))
        ax.plot(a, b, "o", color="white", mec="k", ms=8)
        ax.text(a + 0.15, b + 0.03, f"{lab}\n{r:.1f} 万元", fontsize=8.5)
    ax.axvline(100 / 60 * 5, color=C_GRID, ls=":", lw=1.2)
    ax.text(100 / 60 * 5 - 0.1, 0.95, "K1 上限 5 →", fontsize=8.5, color=C_GRID, ha="right")
    ax.set_xlabel("调节速率 v (MW/s)")
    ax.set_ylabel("稳态偏差 Δp (MW)")
    ax.set_title("月里程补偿（万元）等值图，t_resp = 0.8 + 1/v", fontsize=11)
    fig.colorbar(cf, ax=ax, pad=0.01).set_label("万元/月")

    ax = axes[1]
    base = rev(**{"v": BASE["v"], "dp": BASE["dp"], "t": BASE["t"]})
    x = np.linspace(-0.5, 0.5, 101)
    ax.plot(x * 100, [rev(BASE["v"] * (1 + s), BASE["dp"], BASE["t"]) / base * 100 - 100 for s in x],
            color=C_K1, lw=2.2, label="v 变化（K1）")
    ax.plot(x * 100, [rev(BASE["v"], BASE["dp"] * (1 + s), BASE["t"]) / base * 100 - 100 for s in x],
            color=C_K3, lw=2.2, label="Δp 变化（K3）")
    ax.plot(x * 100, [rev(BASE["v"], BASE["dp"], BASE["t"] * (1 + s)) / base * 100 - 100 for s in x],
            color=C_K2, lw=2.2, label="t_resp 变化（K2）")
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.axvline(0, color=C_GRID, lw=0.8)
    ax.set_xlabel("参数相对主线的变化 (%)")
    ax.set_ylabel("月补偿相对变化 (%)")
    ax.set_title(f"单参数敏感性（主线 {base:.1f} 万元/月）", fontsize=11)
    ax.legend(fontsize=9)
    ax.text(-48, -45, "v ±50% → 补偿 ±50%\nΔp +50% → K3 0.85→0.775，−8.8%\nt_resp +50% → −2.3%", fontsize=9,
            bbox=dict(fc="white", ec=C_GRID))
    manifest("ch07_kp_sensitivity", nums + [round(base, 2)])
    save(fig, "ch07_kp_sensitivity")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end