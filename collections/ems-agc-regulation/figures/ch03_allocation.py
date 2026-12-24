# @AI_GENERATED
"""03 / 03b 章配图（学术风格）。

ch03_allocation       ：A2 状态下“平均分为何不可行”，以及三种分配方式给 U1~U3 的增发量。
ch03_soc_circulation  ：M1 第 2 段下，增量分配为何出现“一边放、一边充”，全量分配为何不会。
ch03_soc_balance      ：同一天 M1 设点序列下，三种分配实现的单元 SOC 演化、极差与环流。
"""
from __future__ import annotations

import functools

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path

from _style import manifest, plt, save
from ems_lab.agc_core import (M1_TARGETS, STATION, Unit, allocate, allocate_absolute,
                              circulation_mw, soc_allocation_sim, unit_limits)

# 学术配图配色：降低饱和度，保持印刷和投影下可区分
UCOL = ["#B05A5A", "#C98A3E", "#3F7FA6", "#6D5B95"]
POS_COL = "#B05A5A"
NEG_COL = "#3F7FA6"
INK = "#222222"
MUTED = "#555555"
ETA = 0.88 ** 0.5

ACAD_RC = {
    "font.family": "SimSun",
    "mathtext.fontset": "stix",
    "axes.unicode_minus": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.alpha": 0.35,
    "grid.linestyle": ":",
    "grid.linewidth": 0.6,
    "grid.color": "#999999",
    "axes.axisbelow": True,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "legend.fontsize": 8.2,
    "legend.frameon": False,
    "savefig.facecolor": "white",
}


def _academic(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with plt.rc_context(ACAD_RC):
            return fn(*args, **kwargs)
    return wrapper


def units():
    return [Unit("U1", 0.60, 10.0), Unit("U2", 0.55, 10.0),
            Unit("U3", 0.40, 10.0), Unit("U4", 0.15, 10.0)]


def _first_two_steps(scheme):
    """按 M1 前两段（+5、-3 MW）推进，返回两段的设点和环流。"""
    us = [Unit("U1", 0.60, 0.0), Unit("U2", 0.55, 0.0),
          Unit("U3", 0.40, 0.0), Unit("U4", 0.15, 0.0)]
    rows = []
    for p in (5.0, -3.0):
        r = allocate_absolute(us, p, "soc") if scheme == "absolute" else allocate(us, p, "soc")
        rows.append({"target": p, "setpoints": dict(r["setpoints"]),
                     "circ": circulation_mw(r["setpoints"])})
        for u in us:
            q = r["setpoints"][u.name]
            de = (-q / ETA * 0.1) if q > 0 else (-q * ETA * 0.1)
            u.soc = max(0.0, min(1.0, u.soc + de / u.e_mwh))
            u.p_mw = q
    return rows


@_academic
def fig_allocation():
    avg_target = 17.5
    us = units()
    modes = [("capacity", "按容量"), ("available", "按可调空间"), ("soc", "按可用能量")]
    res = {m: allocate(units(), 70.0, m)["increments"] for m, _ in modes}
    names = ["U1", "U2", "U3"]

    fig, axes = plt.subplots(1, 2, figsize=(13.4, 5.6),
                             gridspec_kw={"width_ratios": [1.12, 1.0]})
    fig.subplots_adjust(left=0.11, right=0.98, top=0.88, bottom=0.18, wspace=0.20)

    # ---------------- (a) 单元放电窗口与平均分目标 ----------------
    ax = axes[0]
    ypos = [3, 2, 1, 0]
    for i, (u, y) in enumerate(zip(us, ypos)):
        _p_min, p_max = unit_limits(u)
        ax.barh(y, 10, left=0, height=0.40, color="#E6E9ED",
                edgecolor="#8A8F98", lw=0.6, zorder=2)
        if p_max > 10.0:
            ax.barh(y, p_max - 10.0, left=10, height=0.40, color=UCOL[i],
                    alpha=0.78, edgecolor="#333333", lw=0.6, zorder=3)
            ax.text((10.0 + p_max) / 2, y, f"上调空间 +{p_max - 10:.0f}",
                    ha="center", va="center", fontsize=7.7, color="white", zorder=4)
        else:
            ax.barh(y, avg_target - 10.0, left=10, height=0.40, facecolor="none",
                    edgecolor="#A94442", hatch="////", lw=0.7, zorder=4)
            ax.text((10.0 + avg_target) / 2, y + 0.29, "差 7.5 MW",
                    ha="center", va="bottom", fontsize=7.6, color="#8B2E2E", zorder=5)
        ax.plot([10.0], [y], marker="D", color="black", ms=5, zorder=6)
        if p_max > 10.0:
            ax.text(p_max + 0.45, y, f"上限 {p_max:.0f}", ha="left", va="center",
                    fontsize=8.0, color=INK)
        else:
            ax.text(10.5, y - 0.31, f"上限 {p_max:.0f}", ha="left", va="center",
                    fontsize=8.0, color=INK)

    ax.axvline(avg_target, color="#A94442", ls="--", lw=1.0, zorder=1)
    ax.text(avg_target + 0.25, 3.55, "平均分目标 17.5 MW", ha="left", va="center",
            fontsize=8.0, color="#8B2E2E")
    ax.set_yticks(ypos)
    ax.set_yticklabels([f"{u.name}（SOC {u.soc:.0%}）" for u in us])
    ax.set_xlim(0, 29.2)
    ax.set_ylim(-0.55, 3.75)
    ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.set_xlabel("单元放电侧有功（MW，放电为正）")
    ax.grid(axis="x", ls=":", color="#999999", alpha=0.45)
    ax.grid(axis="y", visible=False)
    ax.set_title("(a) 单元放电窗口与平均分目标", loc="left", fontsize=10.5)

    handles = [
        Patch(facecolor="#E6E9ED", edgecolor="#8A8F98", lw=0.6, label="当前出力（◆ = 10 MW）"),
        Patch(facecolor=UCOL[0], alpha=0.78, edgecolor="#333333", lw=0.6, label="10 MW 以上的上调空间"),
        Line2D([0], [0], color="#A94442", ls="--", lw=1.0, label="4 台平均分目标 17.5 MW"),
        Patch(facecolor="none", edgecolor="#A94442", hatch="////", label="U4 超出上限的 7.5 MW"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, -0.16),
              ncol=2, frameon=False, fontsize=7.7, handlelength=1.6,
              columnspacing=1.2, handletextpad=0.5)

    # ---------------- (b) +30 MW 增量在 U1~U3 之间的分流 ----------------
    ax = axes[1]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(b) 可行分配：+30 MW 只分给 U1~U3", loc="left", fontsize=10.5)

    rows = [
        ("按容量 / 按可调空间（本场景结果相同）",
         [(n, res["capacity"][n]) for n in names], 0.68),
        ("按可用能量",
         [(n, res["soc"][n]) for n in names], 0.31),
    ]
    x0, x1 = 0.16, 0.57
    scale = 0.235 / 30.0
    gap = 0.008
    for title, parts, yc in rows:
        total_h = sum(v for _, v in parts) * scale
        in_top = yc + total_h / 2
        in_spans = []
        for _, v in parts:
            h = v * scale
            in_spans.append((in_top - h, in_top))
            in_top -= h
        out_top = yc + (total_h + gap * (len(parts) - 1)) / 2
        out_spans = []
        for _, v in parts:
            h = v * scale
            out_spans.append((out_top - h, out_top))
            out_top -= h + gap

        ax.text(x0, yc + total_h / 2 + 0.045, title, ha="left", va="bottom",
                fontsize=8.7, color=INK, fontweight="bold")
        ax.plot([x0, x0], [yc - total_h / 2, yc + total_h / 2],
                color="#333333", lw=1.8, solid_capstyle="butt", zorder=4)
        ax.text(x0 - 0.025, yc, "30 MW", ha="right", va="center",
                fontsize=8.8, color=INK, fontweight="bold")

        for i, ((name, v), (in_lo, in_hi), (out_lo, out_hi)) in enumerate(
                zip(parts, in_spans, out_spans)):
            xm1, xm2 = x0 + 0.42 * (x1 - x0), x1 - 0.42 * (x1 - x0)
            verts = [
                (x0, in_lo),
                (xm1, in_lo), (xm2, out_lo), (x1, out_lo),
                (x1, out_hi),
                (xm2, out_hi), (xm1, in_hi), (x0, in_hi),
                (x0, in_lo),
            ]
            codes = [
                Path.MOVETO,
                Path.CURVE4, Path.CURVE4, Path.CURVE4,
                Path.LINETO,
                Path.CURVE4, Path.CURVE4, Path.CURVE4,
                Path.CLOSEPOLY,
            ]
            ax.add_patch(PathPatch(Path(verts, codes), facecolor=UCOL[i],
                                   edgecolor=UCOL[i], lw=0.3, alpha=0.62, zorder=2))
            ymid = (out_lo + out_hi) / 2
            ax.plot([x1 + 0.015, x1 + 0.040], [ymid, ymid], color=UCOL[i], lw=2.0)
            ax.text(x1 + 0.055, ymid, f"{name}  +{v:g} → {10 + v:g} MW",
                    ha="left", va="center", fontsize=8.6, color=INK)

    ax.text(x0, 0.045,
            "U4 上调空间为 0，三种分配下增发量均为 0；\n"
            "增发量加回当前 10 MW 即为最终设点。",
            ha="left", va="bottom", fontsize=8.0, color=MUTED, linespacing=1.45)

    manifest("ch03_allocation", [avg_target, 30.0]
             + [round(v, 2) for r in res.values() for v in r.values()])
    save(fig, "ch03_allocation", tight=False)


@_academic
def fig_soc_circulation():
    inc_rows = _first_two_steps("incremental")
    abs_rows = _first_two_steps("absolute")
    inc = inc_rows[1]
    ab = abs_rows[1]
    prev = inc_rows[0]["setpoints"]
    names = ["U1", "U2", "U3", "U4"]
    x = np.arange(4)

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.0), sharey=True)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.86, bottom=0.22, wspace=0.12)
    fig.suptitle("M1 第 2 段（并网目标 -3 MW）两种分配实现下的单元设点",
                 y=0.975, fontsize=11.0, color=INK)

    def draw(ax, sp, title, prev_sp=None, note=""):
        vals = np.array([sp[n] for n in names])
        pos = vals >= 0
        if pos.any():
            ax.bar(x[pos], vals[pos], width=0.46, color=POS_COL, alpha=0.72,
                   edgecolor="#333333", lw=0.6, zorder=3,
                   label="放电（正设点）" if prev_sp is not None else None)
        if (~pos).any():
            ax.bar(x[~pos], vals[~pos], width=0.46, color=NEG_COL, alpha=0.72,
                   edgecolor="#333333", lw=0.6, zorder=3,
                   label="充电（负设点）" if prev_sp is not None else None)
        if prev_sp is not None:
            pv = np.array([prev_sp[n] for n in names])
            ax.scatter(x, pv, marker="o", s=28, facecolors="white",
                       edgecolors="#222222", linewidths=0.9, zorder=5,
                       label="上一拍设点")
        else:
            ax.scatter(x, [1.92, 1.73, 1.15, 0.19], marker="o", s=0, zorder=5)
        ax.axhline(0, color=INK, lw=0.8, zorder=2)
        for xi, v in zip(x, vals):
            if v >= 0:
                ax.text(xi, v + 0.09, f"{v:+.2f}", ha="center", va="bottom", fontsize=8.4)
            else:
                ax.text(xi, v - 0.09, f"{v:+.2f}", ha="center", va="top", fontsize=8.4)
        ax.set_xticks(x)
        ax.set_xticklabels(names)
        ax.set_xlim(-0.55, 3.55)
        ax.set_ylim(-4.05, 2.15)
        ax.set_xlabel("储能单元")
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.grid(axis="y", ls=":", color="#999999", alpha=0.45)
        ax.grid(axis="x", visible=False)
        ax.text(0.985, 0.035, note, transform=ax.transAxes,
                ha="right", va="bottom", fontsize=8.0, color=INK, linespacing=1.4)

    draw(axes[0], inc["setpoints"], "(a) 增量分配：只分 ΔP = -8 MW",
         prev_sp=prev,
         note=f"站内环流 = {inc['circ']:.2f} MW\n"
              f"(0.65+0.25+0.95+2.95-3.00) ÷ 2 = {inc['circ']:.2f} MW")
    axes[0].set_ylabel("单元设点（MW）")
    axes[0].legend(loc="upper right", fontsize=8.0, frameon=True,
                   facecolor="white", edgecolor="#BBBBBB", framealpha=1.0,
                   borderpad=0.45, handletextpad=0.5)

    draw(axes[1], ab["setpoints"], "(b) 全量重分配：按 -3 MW 重排",
         note=f"站内环流 = {ab['circ']:.2f} MW\n四台同向充电，不继承上一拍设点")

    manifest("ch03_soc_circulation", [inc["circ"], ab["circ"]]
             + [round(v, 3) for v in inc["setpoints"].values()]
             + [round(v, 3) for v in ab["setpoints"].values()])
    save(fig, "ch03_soc_circulation", tight=False)


@_academic
def fig_soc_balance():
    seq = list(M1_TARGETS) * 60
    hours = np.arange(len(seq) + 1) * 0.1
    cases = [
        ("incremental", "available", "增量分配，按可调空间"),
        ("incremental", "soc", "增量分配，按可用能量"),
        ("absolute", "soc", "全量重分配，按可用能量"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 5.6), sharey=True)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.80, bottom=0.31, wspace=0.13)
    fig.suptitle("M1 一天（240 段）三种分配实现的单元 SOC 演化",
                 y=0.985, fontsize=11.2, color=INK)

    nums = []
    for idx, (ax, (scheme, mode, title)) in enumerate(zip(axes, cases)):
        r = soc_allocation_sim([0.60, 0.55, 0.40, 0.15], seq, 0.1, mode, scheme)
        circ = float(np.mean(r["circulation"]))
        spread1 = (max(h[-1] for h in r["soc"].values())
                   - min(h[-1] for h in r["soc"].values())) * 100
        avg1 = sum(h[-1] for h in r["soc"].values()) / 4 * 100
        ends = [r["soc"][n][-1] * 100 for n in ("U1", "U2", "U3", "U4")]
        nums.append(round(circ, 2))
        nums += [round(v / 100, 4) for v in ends]

        ax.axhspan(0, STATION.soc_min * 100, color="#A94442", alpha=0.07, zorder=0)
        ax.axhline(STATION.soc_min * 100, color="#A94442", ls=":", lw=0.9, zorder=1)
        for i, (name, hist) in enumerate(r["soc"].items()):
            ax.plot(hours, np.array(hist) * 100, color=UCOL[i], lw=1.55,
                    label=name, zorder=3)

        ax.set_xlim(0, 24)
        ax.set_ylim(0, 72)
        ax.set_xticks([0, 6, 12, 18, 24])
        ax.set_yticks([0, 20, 40, 60])
        ax.set_xlabel("时间（h）")
        ax.set_title(f"({chr(97 + idx)}) {title}", loc="left", fontsize=10.5)
        ax.grid(axis="y", ls=":", color="#999999", alpha=0.45)
        ax.grid(axis="x", visible=False)
        metrics = (f"极差 45 → {spread1:.1f} 点；平均环流 {circ:.2f} MW\n"
                   f"末端 SOC：{ends[0]:.1f} / {ends[1]:.1f} / {ends[2]:.1f} / {ends[3]:.1f}%\n"
                   f"平均 SOC：{avg1:.1f}%")
        ax.text(0.5, -0.255, metrics, transform=ax.transAxes,
                ha="center", va="top", fontsize=7.9, color=INK, linespacing=1.45)
        if idx == 0:
            ax.set_ylabel("单元 SOC（%）")
            ax.text(23.6, 11.2, "SOC 下限 10%", ha="right", va="bottom",
                    fontsize=7.4, color="#8B2E2E")
            ax.text(23.5, 58.5, "U1~U3 间距保持约 15 点", ha="right", va="center",
                    fontsize=7.4, color=MUTED)
        if idx == 1:
            ax.text(23.5, 68.0, "U4 摆幅 11.0%~67.6%", ha="right", va="center",
                    fontsize=7.4, color=UCOL[3])

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.945),
               ncol=4, frameon=False, fontsize=9.2, handlelength=2.2,
               columnspacing=2.4)

    manifest("ch03_soc_balance", nums)
    save(fig, "ch03_soc_balance", tight=False)


def main():
    print("[ch03_allocation]")
    fig_allocation()
    fig_soc_circulation()
    fig_soc_balance()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
