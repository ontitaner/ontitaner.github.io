# @AI_GENERATED
"""07 章配图：B 区月里程补偿对调节速率 v、稳态偏差 Δp、响应时间 t_resp 的敏感性（M1 月 D = 86 400 MW，6 元/MW）。"""
from __future__ import annotations

import numpy as np

from _style import C_DIS, C_GRID, C_K1, C_K2, C_K3, manifest, plt, save
from ems_lab.agc_core import k1_index, k2_index, k3_index, kp_combine

D_MONTH, PRICE = 86400.0, 6.0
BASE = dict(v=2.0, dp=0.15, t=1.3)


def rev(v, dp, t):
    return kp_combine(k1_index(v), k2_index(t), k3_index(dp)) * D_MONTH * PRICE / 1e4


def main():
    print("[ch07_scoring]")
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
