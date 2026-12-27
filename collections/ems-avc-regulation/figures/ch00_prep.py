# @AI_GENERATED
"""00A 预备知识配图：主线电站一次接线与 AVC 信息流（ch00_system_overview）。"""
from __future__ import annotations

from _style import C_ACC, C_CHG, C_DIS, C_OK, C_PCS, C_PURPLE, C_REAC, C_SVG, C_U, manifest, plt, save


def _box(ax, x, y, w, h, text, fc="#eef4fa", ec=C_U, fs=9.5):
    from matplotlib.patches import FancyBboxPatch

    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                           linewidth=1.4, edgecolor=ec, facecolor=fc)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#1b263b")


def _arrow(ax, x1, y1, x2, y2, text="", color=C_U, ls="-", rad=0.0, fs=8.5, tx=0.0, ty=0.0):
    from matplotlib.patches import FancyArrowPatch

    patch = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13,
                            linewidth=1.4, color=color, linestyle=ls,
                            connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(patch)
    if text:
        ax.text((x1 + x2) / 2 + tx, (y1 + y2) / 2 + ty, text, ha="center", va="center",
                fontsize=fs, color=color,
                bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.92))


def main():
    print("[ch00_prep]")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 7.2), gridspec_kw={"width_ratios": [1.15, 1]})

    for ax in (ax1, ax2):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7.2)
        ax.axis("off")

    ax1.text(5.0, 6.85, "一次接线与测点位置（主线电站）", ha="center", va="center",
             fontsize=12, color="#1b263b", fontweight="bold")
    _box(ax1, 0.25, 4.8, 2.05, 1.35, "110 kV 电网\n短路容量 1000 MVA\nX/R = 10", fc="#eef4fa")
    _box(ax1, 3.0, 4.6, 2.15, 1.75, "主变 110/35 kV\n63 MVA，u_k = 10.5%\n有载调压 ±8×1.25%", fc="#fff4e6", ec=C_ACC, fs=8.8)
    _arrow(ax1, 2.3, 5.47, 3.0, 5.47, "并网点 PCC", fs=8.2, ty=0.3)
    ax1.plot([2.65], [5.47], "o", color=C_DIS, ms=9, zorder=5)
    ax1.text(2.65, 4.35, "考核电压/无功测点", ha="center", fontsize=8.5, color=C_DIS)
    ax1.annotate("", xy=(2.65, 4.72), xytext=(2.65, 5.32),
                 arrowprops=dict(arrowstyle="->", color=C_DIS, lw=1.1))

    # 35 kV 母线
    bus_x = 6.25
    ax1.plot([bus_x, bus_x], [1.85, 6.35], color=C_U, lw=3)
    ax1.text(bus_x + 0.18, 6.45, "35 kV 母线", ha="left", fontsize=9.5, color=C_U)
    _arrow(ax1, 5.15, 5.0, bus_x, 5.0, "", color=C_U)
    ax1.text(5.35, 4.65, "主变低压侧\n（设备端）", ha="center", fontsize=8.2, color=C_U)

    _box(ax1, 7.0, 5.15, 2.65, 1.25, "PCS 10×5.5 MVA\n（储能变流器）\n+ 电池 100 MWh", fc="#fff1eb", ec=C_PCS, fs=8.8)
    _box(ax1, 7.0, 3.55, 2.65, 1.05, "SVG ±15 Mvar\n（静止无功发生器）", fc="#e8f3f8", ec=C_SVG, fs=8.8)
    _box(ax1, 7.0, 2.05, 2.65, 1.05, "电抗器 2×10 Mvar\n（只吸收无功）", fc="#f3e8ff", ec=C_REAC, fs=8.8)
    for y in (5.77, 4.08, 2.58):
        _arrow(ax1, bus_x, y, 7.0, y, "")

    ax1.text(0.25, 1.15, "主线设备：PCS 与 SVG 连续可调；电抗器只能吸收；\n"
                          "主变分接头改变站内母线电压，不直接调并网点电压。",
             fontsize=8.6, color="#495057", ha="left", va="center",
             bbox=dict(boxstyle="round,pad=0.35", fc="#f8f9fa", ec="#ced4da"))
    ax1.text(0.25, 2.15, "方向约定\nQ > 0：发出无功，抬高电压\nQ < 0：吸收无功，降低电压",
             fontsize=8.8, color=C_U, ha="left", va="center",
             bbox=dict(boxstyle="round,pad=0.35", fc="#eef4fa", ec=C_U, lw=1))

    # 右图：角色与信息流
    ax2.text(5.0, 6.85, "AVC 的角色与信息流", ha="center", va="center",
             fontsize=12, color="#1b263b", fontweight="bold")
    _box(ax2, 3.2, 5.45, 3.6, 1.0, "AVC 主站（调度侧）\n三级/二级电压控制", fc="#fff4e6", ec=C_ACC)
    _box(ax2, 3.2, 3.3, 3.6, 1.1, "场站 EMS = AVC 子站\n接收目标→校验→PI→分配→上送", fc="#e8f5ee", ec=C_OK, fs=8.8)
    _box(ax2, 0.35, 3.35, 2.1, 1.0, "并网点 110 kV\n电压 / 全站无功", fc="#eef4fa")
    _box(ax2, 7.45, 3.35, 2.25, 1.0, "SVG / PCS /\n电抗器 / 分接头", fc="#f3e8ff", ec=C_PURPLE, fs=8.7)
    _box(ax2, 3.2, 0.85, 3.6, 0.95, "一次设备与电网\n电压、功率变化", fc="#eef4fa")

    _arrow(ax2, 5.0, 5.45, 5.0, 4.4, "IEC 104：电压目标 / 设点", color=C_ACC, tx=1.2, ty=0.0, fs=8.2)
    _arrow(ax2, 5.3, 4.4, 6.8, 5.95, "状态 / 可调上下限 / 遥测", color=C_OK, rad=-0.15, tx=0.9, ty=0.15, fs=8.0)
    _arrow(ax2, 6.8, 3.85, 7.45, 3.85, "无功指令", fs=8.2, ty=0.25)
    _arrow(ax2, 7.9, 3.35, 7.9, 1.8, "", color=C_PURPLE)
    _arrow(ax2, 6.8, 1.3, 7.4, 1.3, "执行", color=C_PURPLE, fs=8.2, ty=0.25)
    _arrow(ax2, 3.2, 1.3, 2.45, 3.3, "", color=C_U)
    _arrow(ax2, 2.45, 3.35, 3.2, 3.85, "测量 U、Q", fs=8.2, ty=0.25, color=C_DIS)
    _arrow(ax2, 3.95, 3.35, 3.95, 1.8, "", color=C_DIS, ls=":")
    ax2.plot([3.95, 7.6], [1.8, 1.8], color=C_DIS, lw=1.0, ls=":")

    ax2.text(0.35, 2.25, "读图顺序：主站给目标 → EMS 算全站无功 → 设备执行 →\n"
                          "并网点电压变化 → 测量回传 EMS 和主站。",
             fontsize=8.8, color="#495057", ha="left", va="center",
             bbox=dict(boxstyle="round,pad=0.35", fc="#f8f9fa", ec="#ced4da"))

    manifest("ch00_system_overview", [1000.0, 63.0, 15.0, 20.0])
    save(fig, "ch00_system_overview")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
