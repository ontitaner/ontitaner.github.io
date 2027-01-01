# @AI_GENERATED
"""第 05 章配图：SOC 决定的可行调度域 + 单步 SOC 递推。"""
from __future__ import annotations

import sys

import numpy as np

from _style import C_CHG, C_DIS, C_SOC, C_TARGET, ROOT, callout, plt, save

sys.path.insert(0, str(ROOT))
from lab.ems_lab.feasibility import feasible_p  # noqa: E402
from lab.ems_lab.energy_flow import step_soc  # noqa: E402


def fig_feasible():
    soc_vals = np.linspace(0.10, 0.90, 161)
    pairs = [feasible_p(float(s), 1.0) for s in soc_vals]
    p_dis = np.array([p[0] for p in pairs])
    p_chg = np.array([p[1] for p in pairs])

    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.axvspan(0.0, 0.10, color="#D9D9D9", alpha=0.55, lw=0)
    ax.axvspan(0.90, 1.0, color="#D9D9D9", alpha=0.55, lw=0)
    ax.fill_between(soc_vals, -p_chg, p_dis, color=C_SOC, alpha=0.10,
                    label="可行调度域")
    ax.plot(soc_vals, p_dis, color=C_DIS, lw=1.8, label="放电上限 P_dis,max")
    ax.plot(soc_vals, -p_chg, color=C_CHG, lw=1.8, label="充电上限 -P_chg,max")
    ax.axhline(0, color="#333333", lw=0.8)
    ax.axvline(0.10, color=C_TARGET, ls="--", lw=1.0)
    ax.axvline(0.90, color=C_TARGET, ls="--", lw=1.0)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-62, 68)
    ax.set_xlabel("SOC（电池侧，0~1）")
    ax.set_ylabel("并网侧功率 (MW)")
    ax.set_xticks(np.arange(0, 1.01, 0.1))
    ax.set_yticks(np.arange(-60, 61, 20))
    ax.legend(loc="lower right", fontsize=8.0, framealpha=0.95, ncol=1)

    # 三个关键点
    for soc, marker in [(0.90, "o"), (0.50, "o"), (0.10, "o")]:
        dis, chg = feasible_p(soc, 1.0)
        ax.plot([soc], [dis], marker, color=C_DIS, ms=5, zorder=6)
        ax.plot([soc], [-chg], marker, color=C_CHG, ms=5, zorder=6)

    callout(ax, 1, (0.61, 57.5), "SOC=90%：放 50 MW / 充 0", xy=(0.90, 50.0),
            fontsize=8.3)
    callout(ax, 2, (0.30, 37.0), "SOC=50%：放 38 / 充 42.1 MW", xy=(0.50, 38.0),
            fontsize=8.3)
    callout(ax, 3, (0.03, -57.5), "SOC=10%：放 0 / 充 50", xy=(0.10, -50.0),
            fontsize=8.3)
    callout(ax, 4, (0.035, -33.0), "阴影：-P_chg,max ≤ P ≤ P_dis,max",
            xy=(0.68, 4.0), fontsize=8.3)
    ax.text(0.05, 64.5, "SOC 禁区", ha="center", fontsize=8.0, color="#666666")
    ax.text(0.95, 64.5, "SOC 禁区", ha="center", fontsize=8.0, color="#666666")

    save(fig, "ch05_feasible")


def fig_soc_step():
    cases = [
        ("充电 50 MW\n10% → 57.5%", 0.10, step_soc(0.10, -50.0, 1.0), C_CHG),
        ("放电 50 MW\n90% → 37.37%", 0.90, step_soc(0.90, 50.0, 1.0), C_DIS),
        ("放电 20 MW\n50% → 28.95%", 0.50, step_soc(0.50, 20.0, 1.0), C_DIS),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    ax.axhspan(0.10, 0.90, color=C_SOC, alpha=0.08, lw=0, label="工作区间 10%~90%")
    ax.axhline(0.90, color=C_TARGET, ls="--", lw=1.0)
    ax.axhline(0.10, color=C_TARGET, ls="--", lw=1.0)
    xs = np.arange(3)
    for i, (label, start, end, color) in enumerate(cases):
        ax.plot([i, i], [start, end], color=color, lw=3.2, solid_capstyle="round",
                alpha=0.75, zorder=3)
        ax.plot([i], [start], "o", color="#555555", ms=5, zorder=5)
        ax.plot([i], [end], "o", color=color, ms=6, zorder=5)
        ax.text(i + 0.10, (start + end) / 2,
                f"ΔSOC = {end - start:+.4f}", va="center", ha="left",
                fontsize=8.6, color=color)
    ax.set_xticks(xs)
    ax.set_xticklabels([c[0] for c in cases], fontsize=8.6)
    ax.set_xlim(-0.45, 2.75)
    ax.set_ylim(0, 1.04)
    ax.set_ylabel("SOC（0~1）")
    ax.set_xlabel("单步动作（Δt = 1 h，并网侧功率）")
    ax.legend(loc="upper right", fontsize=8.0)

    callout(ax, 1, (0.86, 0.74), "充电：ΔSOC = |P|η_chgΔt / E_nom",
            xy=(0.02, 0.34), fontsize=8.3)
    callout(ax, 2, (1.52, 0.68), "放电：ΔSOC = -PΔt /(η_dis E_nom)",
            xy=(1.05, 0.64), fontsize=8.3)
    callout(ax, 3, (1.52, 0.16), "同样 1 h：放电比充电掉得更快（效率损耗）",
            xy=(2.02, 0.38), fontsize=8.3)
    save(fig, "ch05_soc_step")


def main():
    fig_feasible()
    fig_soc_step()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
