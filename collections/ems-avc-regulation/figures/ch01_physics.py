# @AI_GENERATED
"""01 章配图 ch01_modes_compare：

左：并网点电压随 Q 变化（电网特性线）与四种模式的控制特性线，交点即稳态工作点；
中：灵敏度 dU/dQ 随短路容量变化，以及 X/R 对有功影响的比较；
右：四种模式的稳态电压与合格带。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_OK, C_PURPLE, C_U, band, manifest, plt, save
from ems_lab.avc_core import calibrate_us, pcc_voltage, q_pf, q_to_target

US1 = calibrate_us(40, 0, 1.025)


def main():
    print("[ch01_physics]")
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), gridspec_kw={"width_ratios": [1.35, 1, 1]})
    ax = axes[0]
    q = np.linspace(-25, 5, 121)
    u_grid = [pcc_voltage(40, x, US1) for x in q]
    ax.plot(q, u_grid, color=C_U, lw=2.4, label="电网特性 U(Q)，斜率 ≈ 0.000972 pu/Mvar")
    u = np.linspace(1.000, 1.030, 61)
    ax.plot(1000 * (1.010 - u), u, color=C_PURPLE, lw=1.8, ls="--", label="Q-U 下垂 K = 1000")
    ax.axvline(-10, color=C_ACC, lw=1.8, ls="--", label="定 Q = −10")
    qpf = q_pf(40, 0.98, True)
    ax.axvline(qpf, color=C_CHG, lw=1.8, ls="--", label=f"定 PF 0.98 → Q = {qpf:.2f}")
    ax.axhline(1.010, color=C_OK, lw=1.8, ls="--", label="定电压 PI：U = 1.010")
    pts = [(-10, pcc_voltage(40, -10, US1), C_ACC), (qpf, pcc_voltage(40, qpf, US1), C_CHG)]
    qd = 0.0
    for _ in range(200):
        qd = 0.5 * qd + 0.5 * 1000 * (1.010 - pcc_voltage(40, qd, US1))
    pts.append((qd, pcc_voltage(40, qd, US1), C_PURPLE))
    qpi = q_to_target(40, US1, 1.010)
    pts.append((qpi, 1.010, C_OK))
    offs = [(-8.5, -0.0005), (-9.5, 0.0012), (0.6, 0.0012), (0.6, -0.0012)]
    for (x, y, c), (dx, dy) in zip(pts, offs):
        ax.plot(x, y, "o", color=c, ms=8, mec="k")
        ax.text(x + dx, y + dy, f"({x:.1f}, {y:.4f})", fontsize=8.5, color=c)
    ax.plot(0, 1.025, "s", color=C_U, ms=7)
    ax.text(0.4, 1.0255, "Q = 0：1.025", fontsize=8.5)
    ax.set_xlim(-25, 5)
    ax.set_ylim(1.000, 1.030)
    ax.set_xlabel("场站无功 Q (Mvar)，负值 = 吸收")
    ax.set_ylabel("并网点电压 (pu)")
    ax.set_title("V1：电网特性与控制特性的交点即稳态工作点", fontsize=11)
    ax.legend(fontsize=8, loc="lower right")

    ax = axes[1]
    ssc = np.linspace(200, 5000, 200)
    z = 100.0 / ssc

    def rx(ratio):
        r = z / np.sqrt(1 + ratio ** 2)
        return r, r * ratio

    r10, x10 = rx(10.0)
    r2, x2 = rx(2.0)
    ax.plot(ssc, x10 / 100 * 1000, color=C_U, lw=2.2, label="1 Mvar 无功（X/R = 10）≈ 1/S_sc")
    ax.plot(ssc, 10 / 100 * r10 * 1000, color=C_DIS, lw=1.8, ls="--", label="10 MW 有功（X/R = 10）")
    ax.plot(ssc, 10 / 100 * r2 * 1000, color=C_ACC, lw=1.8, ls=":", label="10 MW 有功（X/R = 2）")
    ax.axvline(1000, color=C_GRID, ls=":")
    ax.text(1050, 4.3, "主线 1000 MVA：\n1 Mvar ≈ 0.001 pu", fontsize=8.5)
    ax.text(2600, 1.9, "X/R = 10 时 10 MW 有功\n与 1 Mvar 无功影响相当", fontsize=8.5, color=C_DIS)
    ax.set_xlabel("短路容量 S_sc (MVA)")
    ax.set_ylabel("电压变化 (0.001 pu)")
    ax.set_ylim(0, 5.2)
    ax.set_title("灵敏度随电网强度变化", fontsize=11)
    ax.legend(fontsize=8)

    ax = axes[2]
    names = ["定 Q", "定 PF", "下垂", "定电压 PI"]
    vals = [pts[0][1], pts[1][1], pts[2][1], 1.010]
    cols = [C_ACC, C_CHG, C_PURPLE, C_OK]
    band(ax)
    ax.bar(names, np.array(vals) - 1.0, bottom=1.0, color=cols, width=0.55)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.0004, f"{v:.4f}", ha="center", fontsize=9)
    ax.set_ylim(1.000, 1.022)
    ax.set_ylabel("稳态并网点电压 (pu)")
    ax.set_title("稳态电压：只有 PI 落在合格带内", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper right")
    manifest("ch01_modes_compare", [p[0] for p in pts] + vals)
    save(fig, "ch01_modes_compare")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
