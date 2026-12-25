# @AI_GENERATED
"""05 章配图（学术风格）：三套教学规则（规则甲/乙/丙）下 Kp 随调节速率 v 与稳态偏差 Δp 变化的等值图。"""
from __future__ import annotations

import numpy as np

from _style import (A_ACCENT, A_GRID, A_INK, A_MUTED, A_POS, A_WARN, academic,
                    manifest, plt, save)
from ems_lab.agc_core import REGIONS, k1_index, k2_index, k3_index, kp_combine

RULE_LABEL = {"A": "规则甲（键 A：加权型 + 容量补偿）",
              "B": "规则乙（键 B：乘积型 + 里程补偿，主线）",
              "C": "规则丙（键 C：乘积型 + 市场出清）"}


def t_resp(v):
    return 0.8 + 1.0 / v


@academic
def main():
    print("[ch05_regional]")
    v = np.linspace(0.5, 6.0, 111)
    dp = np.linspace(0.0, 1.0, 101)
    V, DP = np.meshgrid(v, dp)
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.9), sharey=True)
    fig.subplots_adjust(left=0.055, right=0.93, top=0.85, bottom=0.17, wspace=0.10)
    nums = []
    levels = np.linspace(0, 3.6, 19)
    for idx, (ax, (key, rule)) in enumerate(zip(axes, REGIONS.items())):
        Z = np.vectorize(lambda a, b: kp_combine(k1_index(a, rule), k2_index(t_resp(a), rule),
                                                 k3_index(b, rule), rule.kp_mode))(V, DP)
        cf = ax.contourf(V, DP, Z, levels=levels, cmap="YlGnBu")
        cs = ax.contour(V, DP, Z, levels=[0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0],
                        colors="#333333", linewidths=0.6)
        ax.clabel(cs, fmt="%.1f", fontsize=7.2, inline=True)
        vn = rule.v_n_pn_per_min * 100 / 60
        ax.axvline(vn, color=A_POS, ls="--", lw=0.9)
        ax.text(vn + 0.08, 0.96, f"v_N = {vn:.2f}", color=A_POS, fontsize=7.8,
                va="top", ha="left")
        for vv, mk in ((2.0, "o"), (3.0, "s")):
            kp = kp_combine(k1_index(vv, rule), k2_index(t_resp(vv), rule),
                            k3_index(0.15, rule), rule.kp_mode)
            nums.append(round(kp, 4))
            ax.plot(vv, 0.15, mk, color="white", mec="#222222", mew=0.9, ms=6.2, zorder=5)
            ax.annotate(f"{kp:.2f}", xy=(vv, 0.15),
                        xytext=(vv + (0.20 if vv < 2.5 else -0.55), 0.23 if vv < 2.5 else 0.06),
                        fontsize=7.6, color=A_INK,
                        arrowprops=dict(arrowstyle="-", color="#555555", lw=0.5))
        ax.set_xlim(0.5, 6.0)
        ax.set_ylim(0, 1.0)
        ax.set_xlabel("调节速率 v（MW/s）")
        ax.set_title(f"({chr(97 + idx)}) {RULE_LABEL[key]}\n"
                     f"v_N {rule.v_n_pn_per_min:g} Pn/min，t_N {rule.t_n_s:g} s，"
                     f"Δp_allow {rule.dp_allow_pct:g}% Pn，K1 上限 {rule.k1_cap:g}",
                     loc="left", fontsize=8.6)
        ax.grid(True, ls=":", lw=0.5, color="#999999", alpha=0.35)
    axes[0].set_ylabel("稳态偏差 Δp（MW）")
    cb = fig.colorbar(cf, ax=axes, shrink=0.86, pad=0.012, aspect=24)
    cb.set_label("Kp", fontsize=9)
    fig.suptitle("三套教学规则下综合性能指标 Kp 的等值分布（t_resp = 0.8 + 1/v）",
                 y=0.975, fontsize=11.0, color=A_INK)
    fig.text(0.48, 0.022,
             "○ A1 @ 2.0 MW/s     □ A1 @ 3.0 MW/s（Δp = 0.15 MW，t_resp = 0.8 + 1/v）；"
             "竖直虚线为各规则的标准速率 v_N",
             ha="center", fontsize=8.2, color=A_MUTED)
    manifest("ch05_region_kp", nums)
    save(fig, "ch05_region_kp", tight=False)


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
