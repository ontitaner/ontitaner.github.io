# @AI_GENERATED
"""02 章配图。

ch02_pi_convergence ：V1 逐拍（电压、P 项 / I 项 / Q_cmd）+ (g_p, g_i) 稳定域与最大根模等值线 + 不同短路容量的响应。
ch02_anti_windup    ：积分饱和三种方案（电压、无功、积分项）。
ch02_control_loop   ：定电压 PI 控制框图（测量、死区、PI、限幅与抗饱和、P-Q 能力、设备与电网）。
ch02_pq_capability  ：P-Q 能力圆（50/55 MVA）与三种优先策略。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, C_U, band, manifest, plt, save
from ems_lab.avc_core import (PIController, calibrate_us, loop_sim, pcc_voltage, pi_loop_eig,
                              pq_priority, q_capability, sensitivity)

US0 = calibrate_us(40, 0, 1.010)
US1 = calibrate_us(40, 0, 1.025)
S = sensitivity(40, 0, US1)[1]


def fig_pi():
    fig = plt.figure(figsize=(16, 9))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.3, 1, 1])
    r = loop_sim(PIController(500, 500, 1.0, -37.7, 37.7), [lambda q: pcc_voltage(40, q, US1)] * 12, S)
    k = [x["k"] for x in r]
    ax = fig.add_subplot(gs[0, 0])
    band(ax)
    ax.plot(k, [x["u"] for x in r], "o-", color=C_U, lw=2)
    for x in r[:5]:
        ax.text(x["k"] + 0.15, x["u"] + 0.0005, f"{x['u']:.5f}", fontsize=8.5)
    ax.set_ylabel("并网点电压 (pu)")
    ax.set_title("V1 逐拍：Kp = Ki = 500，Ts = 1 s", fontsize=11)
    ax.legend(fontsize=8.5)
    ax = fig.add_subplot(gs[1, 0])
    ax.bar(np.array(k) - 0.2, [x["p"] for x in r], 0.4, color=C_ACC, label="P 项 Kp·e")
    ax.bar(np.array(k) + 0.2, [x["i"] for x in r], 0.4, color=C_CHG, label="I 项")
    ax.plot(k, [x["q_cmd"] for x in r], "o-", color=C_DIS, lw=2, label="Q_cmd")
    ax.axhline(-15.20, color=C_GRID, ls=":")
    ax.text(11, -14.6, "终值 −15.20", ha="right", fontsize=8.5, color=C_GRID)
    ax.set_xlabel("拍 k")
    ax.set_ylabel("Mvar")
    ax.legend(fontsize=8.5, loc="center right")

    ax = fig.add_subplot(gs[:, 1])
    gp = np.linspace(0.01, 2.0, 200)
    gi = np.linspace(0.01, 2.2, 220)
    GP, GI = np.meshgrid(gp, gi)
    Z = np.vectorize(lambda a, b: pi_loop_eig(a / S, b / S, S))(GP, GI)
    cf = ax.contourf(GP, GI, np.minimum(Z, 1.5), levels=np.linspace(0, 1.5, 16), cmap="RdYlGn_r")
    ax.contour(GP, GI, Z, levels=[1.0], colors="k", linewidths=2)
    cs = ax.contour(GP, GI, Z, levels=[0.3, 0.5, 0.7, 0.9], colors="k", linewidths=0.6)
    ax.clabel(cs, fmt="%.1f", fontsize=8)
    ax.plot(gp, gp, color="white", ls="--", lw=1)
    for ssc, mk in ((2000, "v"), (1000, "o"), (500, "s"), (250, "D")):
        g = 500 * (1.0 / ssc if ssc != 1000 else S)
        ax.plot(g, g, mk, color="white", mec="k", ms=8)
        ax.text(g + 0.04, g - 0.07, f"{ssc} MVA", fontsize=8.5)
    ax.set_xlabel("g_p = Kp·s")
    ax.set_ylabel("g_i = Ki·Ts·s")
    ax.set_title("最大根模等值线，黑粗线为稳定边界\n白点：主线参数在不同短路容量下的位置", fontsize=10.5)
    fig.colorbar(cf, ax=ax, pad=0.01)

    ax = fig.add_subplot(gs[:, 2])
    nums = []
    for ssc, c in ((2000, C_CHG), (1000, C_OK), (500, C_ACC), (300, C_PURPLE), (240, C_LIMIT)):
        s = 1.0 / ssc
        r2 = loop_sim(PIController(500, 500, 1.0, -200, 200), [1.025] * 16, s)
        ax.plot([x["k"] for x in r2], [x["u"] for x in r2], "o-", ms=3.5, color=c, lw=1.6,
                label=f"S_sc {ssc} MVA，根模 {pi_loop_eig(500, 500, s):.2f}")
        nums.append(round(pi_loop_eig(500, 500, s), 3))
    band(ax, label=False)
    ax.set_ylim(0.995, 1.030)
    ax.set_xlabel("拍 k")
    ax.set_ylabel("并网点电压 (pu)，线性模型")
    ax.set_title("同一组 PI 参数，电网越弱响应越快，过弱则发散", fontsize=10.5)
    ax.legend(fontsize=8, loc="upper right")
    manifest("ch02_pi_convergence", [x["q_cmd"] for x in r[:6]] + nums)
    save(fig, "ch02_pi_convergence")


def fig_windup():
    uo = [pcc_voltage(40, 0, US1)] * 20 + [pcc_voltage(40, 0, US0)] * 25
    runs = [("无抗饱和", {}, C_LIMIT), ("反算 Kb = 1/s", {"kb": 1.0}, C_OK), ("条件积分", {"freeze_on_sat": True}, C_CHG)]
    fig, axes = plt.subplots(3, 1, figsize=(12, 8.6), sharex=True)
    nums = []
    for name, kw, c in runs:
        r = loop_sim(PIController(500, 500, 1.0, -10, 10, **kw), uo, S)
        k = [x["k"] for x in r]
        low = sum(1 for x in r[20:] if x["u"] < 1.006)
        nums.append(low)
        axes[0].plot(k, [x["u"] for x in r], color=c, lw=2, label=f"{name}：恢复后低于合格带 {low} 拍")
        axes[1].plot(k, [x["q_cmd"] for x in r], color=c, lw=2)
        axes[2].plot(k, [x["i"] for x in r], color=c, lw=2)
    band(axes[0], label=False)
    axes[0].set_ylabel("电压 (pu)")
    axes[0].legend(fontsize=8.5, loc="upper right")
    axes[0].set_title("PCS 只有 ±10 Mvar 可用：V1 持续 20 s 后电网电压恢复", fontsize=11)
    axes[1].axhline(-10, color=C_GRID, ls=":")
    axes[1].set_ylabel("Q_cmd (Mvar)")
    axes[2].axhline(-10, color=C_GRID, ls=":")
    axes[2].annotate("第 19 拍积分项 −56.2", xy=(19, -56.2), xytext=(23, -50), fontsize=9,
                     arrowprops=dict(arrowstyle="->", color=C_LIMIT), color=C_LIMIT)
    axes[2].set_ylabel("积分项 I (Mvar)")
    axes[2].set_xlabel("拍 k（Ts = 1 s）")
    for a in axes:
        a.axvspan(0, 20, color=C_DIS, alpha=0.05)
    manifest("ch02_anti_windup", nums)
    save(fig, "ch02_anti_windup")


def fig_control_loop():
    from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(14.5, 6.2))
    ax.set_xlim(0, 14.5)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#eef4fa", ec=C_U, fs=9.5):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                           linewidth=1.4, edgecolor=ec, facecolor=fc)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#1b263b")

    def arrow(x1, y1, x2, y2, text="", color=C_U, ls="-", rad=0.0, fs=8.5, tx=0, ty=0):
        a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13,
                            linewidth=1.4, color=color, linestyle=ls,
                            connectionstyle=f"arc3,rad={rad}")
        ax.add_patch(a)
        if text:
            mx, my = (x1 + x2) / 2 + tx, (y1 + y2) / 2 + ty
            ax.text(mx, my, text, ha="center", va="center", fontsize=fs, color=color,
                    bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.92))

    ax.text(7.25, 6.0, "定电压 PI 闭环：从电压偏差到设备无功，再到并网点电压", ha="center", va="center",
            fontsize=13, color="#1b263b", fontweight="bold")

    # 主回路
    box(0.3, 3.95, 1.45, 0.95, "主站目标\n$U_{target}$", fc="#fff4e6", ec=C_ACC)
    ax.add_patch(Circle((2.35, 4.425), 0.28, facecolor="white", edgecolor=C_U, lw=1.4))
    ax.text(2.35, 4.425, "−", fontsize=16, ha="center", va="center")
    ax.text(2.35, 5.08, "e = U_target − U_meas", fontsize=8.5, ha="center", color=C_U,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
    box(3.05, 3.95, 1.35, 0.95, "死区 f(e)\n平移型", fc="#eef4fa")
    box(4.85, 3.95, 1.95, 0.95, "PI 控制器\n$K_p e + \\int K_i e\\,dt$", fc="#e8f5ee", ec=C_OK)
    box(7.25, 3.95, 1.9, 0.95, "限幅\n$[Q_{min}, Q_{max}]$", fc="#e8f5ee", ec=C_OK)
    box(9.6, 3.95, 1.95, 0.95, "分配与下发\nSVG / PCS / 电抗器 / 分接头", fc="#f3e8ff", ec=C_PURPLE, fs=8.8)
    box(12.0, 3.95, 2.05, 0.95, "电网与并网点\nΔU ≈ s·ΔQ，s ≈ 1/S_sc", fc="#eef4fa")

    arrow(1.75, 4.425, 2.07, 4.425)
    arrow(2.63, 4.425, 3.05, 4.425)
    arrow(4.4, 4.425, 4.85, 4.425)
    arrow(6.8, 4.425, 7.25, 4.425)
    arrow(9.15, 4.425, 9.6, 4.425)
    arrow(11.55, 4.425, 12.0, 4.425)

    # 反馈与扰动
    arrow(13.0, 3.95, 13.0, 1.35, "并网点电压", color=C_DIS, tx=0.85, ty=0.0)
    arrow(13.0, 1.35, 2.35, 1.35, "电压测量 U_meas（含 PT、滤波与一拍延时）", color=C_DIS, ty=0.25)
    arrow(2.35, 1.35, 2.35, 4.14, "", color=C_DIS)
    ax.annotate("电网电压波动 / 有功变化", xy=(12.35, 3.9), xytext=(12.35, 2.55),
                ha="center", va="center", fontsize=8.3, color=C_GRID,
                arrowprops=dict(arrowstyle="->", color=C_GRID, ls="--", lw=1.2))

    # 抗饱和支路
    box(4.95, 2.45, 2.45, 0.7, "抗饱和：Kb·(Q_cmd − Q_raw)\n把积分项拉回限值附近", fc="#fff5f5", ec=C_LIMIT, fs=8.1)
    arrow(7.45, 3.9, 7.05, 3.15, "", color=C_LIMIT, ls=":")
    arrow(5.45, 3.15, 5.8, 3.9, "", color=C_LIMIT, ls=":")

    # 限值来源
    box(7.75, 2.45, 2.55, 0.7, "实时 P-Q 能力\n$Q_{max} = \\sqrt{S^2 - P^2}$", fc="#fff8db", ec=C_ACC, fs=8.4)
    arrow(9.0, 3.15, 9.0, 3.9, "", color=C_ACC, ls="--")

    # 说明
    ax.text(0.35, 0.45, "读图：先看上方主回路，再看下方反馈支路；死区决定“多小不动”，PI 决定“怎么追”，"
                      "限幅与抗饱和决定“追不到时怎么办”。", fontsize=9, color="#495057", ha="left", va="center")
    manifest("ch02_control_loop", [0.0])
    save(fig, "ch02_control_loop")


def fig_pq():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 5.8), gridspec_kw={"width_ratios": [1.1, 1]})
    th = np.linspace(0, 2 * np.pi, 400)
    for s_, c, ls in ((55, C_OK, "-"), (50, C_GRID, "--")):
        ax.plot(s_ * np.cos(th), s_ * np.sin(th), color=c, ls=ls, lw=2, label=f"S = {s_} MVA")
    ax.axvline(50, color=C_DIS, lw=1, ls=":")
    ax.text(50.5, 30, "P = 50 MW\n额定有功", fontsize=8.5, color=C_DIS)
    req = (50, -30)
    ax.plot(*req, "x", color="k", ms=10, mew=2, label="请求 (50, −30)")
    for m, c, name in (("p", C_DIS, "有功优先"), ("q", C_CHG, "无功优先"), ("prop", C_PURPLE, "等比例")):
        p, q = pq_priority(*req, 55, m)
        ax.plot(p, q, "o", color=c, ms=8, mec="k", label=f"{name} ({p:.1f}, {q:.1f})")
    ax.set_aspect("equal")
    ax.set_xlim(-5, 62)
    ax.set_ylim(-62, 62)
    ax.set_xlabel("P (MW)")
    ax.set_ylabel("Q (Mvar)")
    ax.set_title("PCS 能力圆与越限时的三种处理", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper left")
    p = np.linspace(0, 50, 101)
    ax2.plot(p, [q_capability(x, 55) for x in p], color=C_OK, lw=2.2, label="PCS 55 MVA")
    ax2.plot(p, [q_capability(x, 50) for x in p], color=C_GRID, lw=2, ls="--", label="PCS 50 MVA")
    ax2.plot(p, [q_capability(x, 55) + 15 for x in p], color=C_CHG, lw=2, label="PCS 55 MVA + SVG 15")
    for x in (40, 50):
        ax2.plot(x, q_capability(x, 55), "o", color=C_OK)
        ax2.text(x - 0.8, q_capability(x, 55) + 2, f"{q_capability(x, 55):.1f}", fontsize=9.5, ha="right",
                 color=C_OK, fontweight="bold")
    ax2.axhline(15.2, color=C_DIS, ls=":")
    ax2.text(1, 16.5, "V1 需要 15.2 Mvar", fontsize=8.5, color=C_DIS)
    ax2.set_xlabel("有功 P (MW)")
    ax2.set_ylabel("无功能力 (Mvar)")
    ax2.set_title("无功能力随有功下降：满发时 55 MVA 剩 22.9，50 MVA 为 0", fontsize=10.5)
    ax2.legend(fontsize=8.5)
    manifest("ch02_pq_capability", [q_capability(40, 55), q_capability(50, 55)])
    save(fig, "ch02_pq_capability")


def main():
    print("[ch02_pi]")
    fig_pi()
    fig_windup()
    fig_control_loop()
    fig_pq()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
