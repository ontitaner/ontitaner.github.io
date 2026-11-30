# @AI_GENERATED
"""03 章配图：V1 时间分层（ch03_multi_resource）、V2 电抗器（ch03_reactor）、V3 分接头（ch03_oltc）。"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_DIS, C_GRID, C_LIMIT, C_OK, C_PCS, C_REAC, C_SVG, C_U, band, manifest, plt, save
from ems_lab.avc_core import MultiResourceConfig, calibrate_us, multi_resource_sim

US0 = calibrate_us(40, 0, 1.010)
DT = 0.01


def ix(x):
    return int(round(x / DT))


def stack(ax, o, reac=False):
    t = np.array(o["t"])
    ax.plot(t, o["q_svg"], color=C_SVG, lw=2, label="SVG")
    ax.plot(t, o["q_pcs"], color=C_PCS, lw=2, label="PCS")
    if reac:
        ax.step(t, o["q_reac"], where="post", color=C_REAC, lw=2, label="电抗器")
    ax.plot(t, o["q_total"], color="k", lw=1.4, ls="--", label="全站合计")
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_ylabel("无功 (Mvar)")
    ax.legend(fontsize=8.5, loc="lower right", ncol=2)


def fig_v1():
    o = multi_resource_sim(calibrate_us(40, 0, 1.025), US0, t_end=40)
    t = np.array(o["t"])
    fig = plt.figure(figsize=(15, 7.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.2, 1], height_ratios=[1, 1.2])
    ax = fig.add_subplot(gs[0, 0])
    band(ax)
    ax.plot(t, o["u"], color=C_U, lw=2.2, label="并网点电压")
    ax.axhline(1.012, color=C_SVG, ls=":", lw=1)
    ax.text(39.5, 1.0125, "SVG 死区上沿 1.012", ha="right", fontsize=8.5, color=C_SVG)
    ax.annotate("SVG 平衡点 1.0186\n（下垂有差）", xy=(2.2, 1.0186), xytext=(6, 1.022), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color=C_SVG))
    ax.set_ylabel("电压 (pu)")
    ax.set_title("V1：SVG 毫秒级先顶住，PCS 秒级接替，SVG 回零恢复动态储备", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper right")
    ax.set_xlim(0, 40)
    ax = fig.add_subplot(gs[1, 0])
    stack(ax, o)
    ax.set_xlim(0, 40)
    ax.set_xlabel("时间 (s)")
    for x, lab, y in ((2.0, "扰动 t = 2 s", -4.0), (2.4, "PCS 首个指令到达 2.4 s", -6.0), (6.0, "SVG 回到死区内 6 s", -8.0)):
        ax.axvline(x, color=C_GRID, ls=":", lw=0.8)
        ax.annotate(lab, xy=(x, y), xytext=(14, y), fontsize=8.5, va="center",
                    arrowprops=dict(arrowstyle="->", color=C_GRID, lw=0.8))
    ax = fig.add_subplot(gs[:, 1])
    ts = [2.1, 2.5, 3, 4, 6, 10, 15]
    sv = [o["q_svg"][ix(x)] for x in ts]
    pc = [o["q_pcs"][ix(x)] for x in ts]
    y = np.arange(len(ts))[::-1]
    ax.barh(y, sv, color=C_SVG, height=0.6, label="SVG")
    ax.barh(y, pc, left=sv, color=C_PCS, height=0.6, label="PCS")
    for yi, a, b, tt in zip(y, sv, pc, ts):
        ax.text(a + b - 0.3, yi, f"{a + b:.1f}", va="center", ha="right", color="white", fontsize=8.5)
        ax.text(1.0, yi, f"U = {o['u'][ix(tt)]:.4f}", va="center", fontsize=8.5)
    ax.set_yticks(y)
    ax.set_yticklabels([f"t = {x:g} s" for x in ts])
    ax.set_xlim(-17, 9)
    ax.set_xlabel("无功 (Mvar)")
    ax.set_title("各时刻的出力构成", fontsize=10.5)
    ax.legend(fontsize=8.5, loc="lower left")
    manifest("ch03_multi_resource", sv + pc)
    save(fig, "ch03_multi_resource")


def fig_v2():
    cfg = MultiResourceConfig(p_mw=50, n_reactor=2, oltc=True)
    o = multi_resource_sim(calibrate_us(50, 0, 1.040), calibrate_us(50, 0, 1.010), cfg, t_end=70)
    t = np.array(o["t"])
    j = next(i for i, v in enumerate(o["q_reac"]) if v < 0)
    b = next(i for i, v in enumerate(o["tap"]) if v != 0)
    fig, axes = plt.subplots(3, 1, figsize=(13, 9.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.25, 0.8]})
    band(axes[0])
    axes[0].plot(t, o["u"], color=C_U, lw=2.2)
    axes[0].annotate(f"PCS 饱和，电压停在 {o['u'][j - 1]:.4f}（越出合格带）", xy=(10, o["u"][j - 1]),
                     xytext=(18, 1.030), fontsize=8.5, arrowprops=dict(arrowstyle="->", color=C_GRID))
    k = int(np.argmin(o["u"][j:])) + j
    axes[0].annotate(f"投切冲击：无 SVG 时约 10 × 0.00101 ≈ 0.010\n瞬时最低 {o['u'][k]:.4f}", xy=(t[k], o["u"][k]),
                     xytext=(t[k] + 6, 1.001), fontsize=8.5, arrowprops=dict(arrowstyle="->", color=C_LIMIT),
                     color=C_LIMIT)
    axes[0].set_ylabel("并网点 (pu)")
    axes[0].set_ylim(0.999, 1.043)
    axes[0].set_title("V2：满发 50 MW 需吸收 30.4 Mvar，PCS 只有 22.9；饱和 10 s 后投电抗器，PCS 释放，母线越限后分接头降档",
                      fontsize=11)
    axes[0].legend(fontsize=8.5, loc="upper right")
    stack(axes[1], o, reac=True)
    axes[1].axhline(-22.91, color=C_PCS, ls=":", lw=1)
    axes[1].text(7, -21.9, "PCS 限值 −22.91", fontsize=8.5, color=C_PCS)
    axes[1].axvline(t[j], color=C_REAC, ls=":")
    axes[1].text(t[j] + 0.3, 3, f"电抗器投入 t = {t[j]:.1f} s", fontsize=8.5, color=C_REAC)
    axes[1].set_ylim(-38, 6)
    axes[2].plot(t, o["u35"], color=C_ACC, lw=2, label="35 kV 母线")
    axes[2].axhline(0.97, color=C_LIMIT, ls=":", label="运行下限 0.97")
    axes[2].axvline(t[b], color=C_DIS, ls=":")
    axes[2].text(t[b] + 0.3, 0.985, f"分接头降 1 档 t = {t[b]:.0f} s", fontsize=8.5, color=C_DIS)
    axes[2].set_ylabel("35 kV (pu)")
    axes[2].set_xlabel("时间 (s)")
    axes[2].legend(fontsize=8.5, loc="upper right")
    manifest("ch03_reactor", [t[j], o["u"][j - 1], o["u"][k], min(o["q_pcs"]), o["q_pcs"][-1], t[b], o["u35"][-1]])
    save(fig, "ch03_reactor")


def fig_v3():
    cfg = MultiResourceConfig(p_mw=40, oltc=True)
    o = multi_resource_sim(calibrate_us(40, 0, 1.040), US0, cfg, t_end=90)
    t = np.array(o["t"])
    b = next(i for i, v in enumerate(o["tap"]) if v != 0)
    fig, axes = plt.subplots(3, 1, figsize=(12.5, 8.4), sharex=True, gridspec_kw={"height_ratios": [1, 1, 0.6]})
    band(axes[0])
    axes[0].plot(t, o["u"], color=C_U, lw=2.2, label="110 kV 并网点")
    axes[0].set_ylabel("并网点 (pu)")
    axes[0].legend(fontsize=8.5, loc="upper right")
    axes[0].set_title("V3：吸收 30.4 Mvar 后并网点合格，但 35 kV 母线低于 0.97；分接头延时 30 s 降一档", fontsize=11)
    axes[1].plot(t, o["u35"], color=C_ACC, lw=2.2, label="35 kV 母线")
    axes[1].axhspan(0.97, 1.07, color=C_OK, alpha=0.1, label="母线运行范围 0.97 ~ 1.07")
    axes[1].axhline(0.97, color=C_LIMIT, ls=":")
    axes[1].annotate(f"{o['u35'][b - 1]:.3f}", xy=(t[b - 1], o["u35"][b - 1]), xytext=(t[b - 1] - 10, 0.955),
                     fontsize=9, arrowprops=dict(arrowstyle="->"))
    axes[1].annotate(f"{o['u35'][b + 1]:.3f}", xy=(t[b + 1], o["u35"][b + 1]), xytext=(t[b + 1] + 5, 0.985),
                     fontsize=9, arrowprops=dict(arrowstyle="->"))
    axes[1].set_ylabel("35 kV 母线 (pu)")
    axes[1].legend(fontsize=8.5, loc="upper right")
    axes[2].step(t, o["tap"], where="post", color=C_DIS, lw=2)
    axes[2].set_ylabel("分接头档位")
    axes[2].set_yticks([-1, 0])
    axes[2].set_xlabel("时间 (s)")
    ax2 = axes[2].twinx()
    ax2.plot(t, o["q_pcs"], color=C_PCS, lw=1.2, ls="--")
    ax2.set_ylabel("Q_pcs (Mvar)", color=C_PCS)
    manifest("ch03_oltc", [t[b], o["u35"][b - 1], o["u35"][b + 1]])
    save(fig, "ch03_oltc")


def main():
    print("[ch03_resources]")
    fig_v1()
    fig_v2()
    fig_v3()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
