# @AI_GENERATED
"""05 章配图：三区规则下 Kp 随调节速率 v 与稳态偏差 Δp 变化的等值图，标出 A1 在 2.0 与 3.0 MW/s 的位置。"""
from __future__ import annotations

import numpy as np

from _style import C_DIS, C_GRID, C_OK, manifest, plt, save
from ems_lab.agc_core import REGIONS, k1_index, k2_index, k3_index, kp_combine


def t_resp(v):
    return 0.8 + 1.0 / v


def main():
    print("[ch05_regional]")
    v = np.linspace(0.5, 6.0, 111)
    dp = np.linspace(0.0, 1.0, 101)
    V, DP = np.meshgrid(v, dp)
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), sharey=True)
    nums = []
    levels = np.linspace(0, 3.6, 19)
    for ax, (key, rule) in zip(axes, REGIONS.items()):
        Z = np.vectorize(lambda a, b: kp_combine(k1_index(a, rule), k2_index(t_resp(a), rule),
                                                 k3_index(b, rule), rule.kp_mode))(V, DP)
        cf = ax.contourf(V, DP, Z, levels=levels, cmap="YlGnBu")
        cs = ax.contour(V, DP, Z, levels=[0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0], colors="k", linewidths=0.7)
        ax.clabel(cs, fmt="%.1f", fontsize=8)
        vn = rule.v_n_pn_per_min * 100 / 60
        ax.axvline(vn, color=C_DIS, ls="--", lw=1.2)
        ax.text(vn + 0.05, 0.95, f"v_N = {vn:.2f}", color=C_DIS, fontsize=8.5, va="top")
        for vv, mk in ((2.0, "o"), (3.0, "s")):
            kp = kp_combine(k1_index(vv, rule), k2_index(t_resp(vv), rule), k3_index(0.15, rule), rule.kp_mode)
            nums.append(round(kp, 4))
            ax.plot(vv, 0.15, mk, color="white", mec="k", ms=8)
            ax.text(vv + 0.12, 0.17, f"{kp:.2f}", fontsize=9, fontweight="bold")
        ax.set_title(f"{rule.name}：v_N {rule.v_n_pn_per_min} Pn/min，t_N {rule.t_n_s:.0f} s，"
                     f"Δp_allow {rule.dp_allow_pct}% Pn\nK1 上限 {rule.k1_cap:.0f}，{'乘积' if rule.kp_mode == 'product' else '加权'}型 Kp",
                     fontsize=10)
        ax.set_xlabel("调节速率 v (MW/s)")
    axes[0].set_ylabel("稳态偏差 Δp (MW)")
    cb = fig.colorbar(cf, ax=axes, shrink=0.85, pad=0.01)
    cb.set_label("Kp")
    fig.text(0.42, 0.005, "○ A1 在 2.0 MW/s　□ A1 在 3.0 MW/s（Δp = 0.15 MW，t_resp = 0.8 + 1/v）",
             ha="center", fontsize=9.5, color=C_GRID)
    manifest("ch05_region_kp", nums)
    fig.savefig(__import__("_style").IMG_DIR / "ch05_region_kp.png", bbox_inches="tight")
    plt.close(fig)
    print("  saved ch05_region_kp.png")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
