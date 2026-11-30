# @AI_GENERATED
"""01 章配图：两区域动态仿真。

ch01_two_area：本区故障 / 邻区故障两种情况下 Δf、ΔP_tie、ACE、AGC 出力的时域过程。
ch01_modes   ：邻区故障时本区分别采用 FFC / FTC / TBC 的 AGC 行为，以及准稳态 ACE 对比。
AGC 在 t = 40 s 投入，前 40 s 只有一次调频，准稳态值取 30 ~ 40 s 平均（与手算 1.1、1.2 一致）。
"""
from __future__ import annotations

import numpy as np

from _style import C_CHG, C_DIS, C_GRID, C_OK, C_PURPLE, C_ACC, manifest, plt, save
from ems_lab.agc_core import A0_AREA_OTHER, A0_AREA_SELF, AreaModel, mode_signal, two_area_sim, two_area_event

T_AGC = 40.0
T_END = 300.0


def run(fault: bool, mode: str = "TBC"):
    a1 = AreaModel(**A0_AREA_SELF, mode=mode)
    a2 = AreaModel(**A0_AREA_OTHER)
    r = two_area_sim(a1, a2, 600.0, fault, t_end_s=T_END, t_agc_start_s=T_AGC)
    return {k: np.array(v) for k, v in r.items()}


def at(r, t):
    return int(round(t / (r["t"][1] - r["t"][0])))


def fig_two_area():
    fig, axes = plt.subplots(3, 2, figsize=(13, 9.2), sharex=True)
    nums = []
    for col, (fault, title) in enumerate(((True, "A0-1 本区机组跳闸 600 MW"), (False, "A0-2 邻区机组跳闸 600 MW"))):
        r = run(fault)
        t = r["t"]
        w = (t >= 30) & (t < 40)
        qs = {k: float(r[k][w].mean()) for k in ("df1", "tie", "ace1")}
        ax = axes[0, col]
        ax.plot(t, r["df1"], color=C_DIS, lw=2, label="Δf（两区几乎相同）")
        ax.axhline(-0.10, color=C_GRID, ls=":", lw=1)
        ax.annotate(f"准稳态 Δf = {qs['df1']:+.3f} Hz\n= −600 / (1000 + 5000)", xy=(35, qs["df1"]),
                    xytext=(70, -0.22), fontsize=9, arrowprops=dict(arrowstyle="->", color=C_GRID))
        ax.annotate(f"最低点 {r['df1'].min():+.3f} Hz", xy=(t[r["df1"].argmin()], r["df1"].min()),
                    xytext=(40, -0.27), fontsize=8.5, color=C_DIS, arrowprops=dict(arrowstyle="->", color=C_DIS))
        ax.set_title(title, fontsize=11.5)
        ax.set_ylabel("Δf (Hz)")
        ax.set_ylim(-0.30, 0.05)

        ax = axes[1, col]
        bdf = 1000.0 * r["df1"]
        ax.plot(t, r["tie"], color=C_CHG, lw=2, label="ΔP_tie（送出为正）")
        ax.plot(t, bdf, color=C_PURPLE, lw=1.5, ls="--", label="B·Δf")
        ax.plot(t, r["ace1"], color=C_DIS, lw=2.4, label="ACE = ΔP_tie + B·Δf")
        ax.axhline(0, color=C_GRID, lw=0.8)
        for y, name, c, dy in ((qs["tie"], "ΔP_tie", C_CHG, 90), (qs["ace1"], "ACE", C_DIS, -90)):
            ax.annotate(f"准稳态 {name} ≈ {round(y) + 0:+d} MW", xy=(35, y), xytext=(90, y + dy),
                        fontsize=9, color=c, arrowprops=dict(arrowstyle="->", color=c))
        nums += [round(qs["tie"], 0), round(qs["ace1"], 0)]
        ax.set_ylabel("MW")
        ax.set_ylim(-760, 260)
        ax.legend(fontsize=8.5, loc="lower right")

        ax = axes[2, col]
        ax.plot(t, r["agc1"], color=C_DIS, lw=2.2, label="本区 AGC 调节量")
        ax.plot(t, r["agc2"], color=C_OK, lw=2.2, label="邻区 AGC 调节量")
        ax.axhline(600, color=C_GRID, ls=":", lw=1)
        ax.text(T_END - 5, 610, "功率缺额 600 MW", ha="right", va="bottom", fontsize=8.5, color=C_GRID)
        ax.set_ylabel("MW")
        ax.set_xlabel("时间 (s)")
        ax.set_ylim(-80, 700)
        ax.legend(fontsize=8.5, loc="center right")
        for a in axes[:, col]:
            a.axvspan(0, T_AGC, color=C_ACC, alpha=0.08)
        axes[0, col].text(T_AGC / 2, 0.03, "仅一次调频", ha="center", fontsize=8.5, color=C_ACC)
    fig.suptitle("两区域动态仿真：β_本区 = 1000、β_邻区 = 5000 MW/Hz，B = β，AGC 于 40 s 投入（TBC）", fontsize=11.5)
    manifest("ch01_two_area", nums)
    save(fig, "ch01_two_area")


def fig_modes():
    fig = plt.figure(figsize=(13, 7.4))
    gs = fig.add_gridspec(3, 3, width_ratios=[2.2, 2.2, 1.6])
    colors = {"TBC": C_DIS, "FFC": C_PURPLE, "FTC": C_CHG}
    runs = {m: run(False, m) for m in ("TBC", "FFC", "FTC")}
    rows = [("agc1", "本区 AGC 调节量 (MW)", (-70, 90)), ("tie", "ΔP_tie (MW)", (-20, 190)),
            ("df1", "Δf (Hz)", (-0.18, 0.02))]
    nums = []
    for i, (key, label, ylim) in enumerate(rows):
        ax = fig.add_subplot(gs[i, 0:2])
        for m, r in runs.items():
            ax.plot(r["t"], r[key], color=colors[m], lw=2, label=m)
        ax.axvspan(0, T_AGC, color=C_ACC, alpha=0.08)
        ax.axhline(0, color=C_GRID, lw=0.8)
        ax.set_ylabel(label)
        ax.set_ylim(*ylim)
        ax.set_xlim(0, 240)
        if i == 0:
            ax.set_title("A0-2 邻区故障：本区采用不同控制模式（邻区固定为 TBC）", fontsize=11)
            ax.legend(ncol=3, fontsize=9, loc="upper right")
            for m, r in runs.items():
                k = int(np.argmax(np.abs(r["agc1"])))
                ax.annotate(f"{m} 峰值 {r['agc1'][k]:+.0f}", xy=(r["t"][k], r["agc1"][k]),
                            xytext=(r["t"][k] + 25, r["agc1"][k] * 0.7 + (10 if r["agc1"][k] > 0 else -10)),
                            fontsize=8.5, color=colors[m], arrowprops=dict(arrowstyle="->", color=colors[m]))
                nums.append(round(r["agc1"][k], 0))
        if i == 2:
            ax.set_xlabel("时间 (s)")
    axb = fig.add_subplot(gs[:, 2])
    modes = ["FFC", "FTC", "TBC"]
    x = np.arange(3)
    for j, (fault, name, c) in enumerate(((True, "本区故障", C_DIS), (False, "邻区故障", C_CHG))):
        df, tie = two_area_event(1000, 5000, 600, fault)
        vals = [mode_signal(m, tie, 1000, df) for m in modes]
        nums += vals
        bars = axb.bar(x + (j - 0.5) * 0.38, vals, 0.36, color=c, label=name)
        for b, v in zip(bars, vals):
            axb.text(b.get_x() + b.get_width() / 2, v + (15 if v >= 0 else -15), f"{v:+.0f}",
                     ha="center", va="bottom" if v >= 0 else "top", fontsize=9)
    axb.axhline(0, color=C_GRID, lw=0.8)
    axb.axhline(-600, color=C_GRID, ls=":", lw=1)
    axb.set_xticks(x)
    axb.set_xticklabels(modes)
    axb.set_ylim(-720, 220)
    axb.set_ylabel("准稳态调节需求 (MW)，负值 = 增出力")
    axb.set_title("准稳态（AGC 投入前）\n各模式的调节需求", fontsize=10.5)
    axb.legend(fontsize=8.5, loc="lower left")
    manifest("ch01_modes", nums)
    save(fig, "ch01_modes")


def main():
    print("[ch01_ace]")
    fig_two_area()
    fig_modes()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
