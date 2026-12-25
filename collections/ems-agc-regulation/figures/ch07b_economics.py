# @AI_GENERATED
"""07b 章配图（学术风格）。

ch07b_month_pnl：M1 月度损益瀑布 (a)、AGC 与峰谷套利的决策图（里程价 × 峰谷价差）(b)、
                 关键参数 ±20% 敏感性 (c)。
ch07b_soc_day  ：M1 一天的功率曲线（前 2 h 放大）(a)、电池 SOC 漂移 (b)、
                 设点段长对日调节深度 D 与月净收益的影响 (c)。
"""
from __future__ import annotations

import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_WARN, academic, manifest, plt, save)
from ems_lab.agc_core import (arbitrage_day, day_segments, day_trace, energy_flow,
                              kp_weighted_by_depth, month_economics, region_indices, soc_trace)

DIVERGE = LinearSegmentedColormap.from_list("agc_arb", ["#3F7FA6", "#F5F3EC", "#B05A5A"])


@academic
def fig_pnl():
    m = month_economics()
    fig, axes = plt.subplots(1, 3, figsize=(17.2, 5.6),
                             gridspec_kw={"width_ratios": [1.0, 1.3, 1.12]})
    fig.subplots_adjust(left=0.055, right=0.985, top=0.86, bottom=0.16, wspace=0.34)

    # (a) 月度损益：瀑布图
    ax = axes[0]
    labels = ["里程收入", "电池折损", "损耗电费", "净收益"]
    vals = [m["revenue"], -m["degradation"], -m["loss_cost"], m["net"]]
    bottoms = [0.0, m["revenue"] - m["degradation"],
               m["revenue"] - m["degradation"] - m["loss_cost"], 0.0]
    heights = [m["revenue"], m["degradation"], m["loss_cost"], m["net"]]
    colors = [A_NEG, A_POS, A_POS, A_ACCENT]
    for i, (b, h, c, v) in enumerate(zip(bottoms, heights, colors, vals)):
        ax.bar(i, h / 1e4, bottom=b / 1e4, color=c, width=0.52, alpha=0.82,
               edgecolor="#333333", lw=0.5)
        ax.text(i, (b + h) / 1e4 + 1.2, f"{v / 1e4:+.1f}" if i else f"{v / 1e4:.1f}",
                ha="center", va="bottom", fontsize=8.4, color=A_INK)
    for x0, y0, x1, y1 in ((0, m["revenue"], 0.5, m["revenue"]),
                           (1, m["revenue"] - m["degradation"], 1.5, m["revenue"] - m["degradation"]),
                           (2, m["revenue"] - m["degradation"] - m["loss_cost"], 2.5,
                            m["revenue"] - m["degradation"] - m["loss_cost"])):
        ax.plot([x0, x1], [y0 / 1e4, y1 / 1e4], color="#777777", lw=0.6, ls=":")
    ax.set_xticks(range(4))
    ax.set_xticklabels(labels)
    ax.set_ylabel("万元/月")
    ax.set_ylim(0, 62)
    ax.set_title("(a) M1 月度损益（6 元/MW）", loc="left", fontsize=10.5)
    ax.text(0.98, 0.97,
            f"D = 86 400 MW，Kp = {m['kp']:.4f}\n"
            f"放电 {m['discharge_day']:.1f} MWh/天，损耗 {m['loss_day']:.2f} MWh/天\n"
            f"盈亏平衡价 {m['breakeven_price']:.2f} 元/MW",
            transform=ax.transAxes, ha="right", va="top", fontsize=7.3, color=A_MUTED,
            linespacing=1.4)
    ax.grid(axis="x", visible=False)

    # (b) 决策图
    ax = axes[1]
    prices = np.linspace(2, 12, 41)
    spreads = np.linspace(50, 450, 41)
    cost = m["degradation"] + m["loss_cost"]
    agc = np.array([m["d_day"] * 30 * m["kp"] * p - cost for p in prices])
    arb = np.array([arbitrage_day(160, 300 + s, 300) * 30 for s in spreads])
    P, S = np.meshgrid(prices, spreads)
    diff = (np.tile(agc, (len(spreads), 1)) - np.tile(arb[:, None], (1, len(prices)))) / 1e4
    cf = ax.contourf(P, S, diff, levels=np.arange(-120, 130, 20), cmap=DIVERGE)
    cs = ax.contour(P, S, diff, levels=[0], colors="#222222", linewidths=1.5)
    ax.clabel(cs, fmt="持平", fontsize=8.2)
    ax.plot(6, 177, "o", color="white", mec="#222222", ms=6.5, mew=0.9, zorder=5)
    ax.annotate("主线 6 元/MW\n价差 177 元/MWh 持平", xy=(6, 177), xytext=(6.4, 250),
                fontsize=7.8, color=A_INK,
                arrowprops=dict(arrowstyle="->", color="#555555", lw=0.6))
    ax.text(9.6, 110, "AGC 更优", fontsize=9.2, color="#8b3a3a", ha="center")
    ax.text(2.5, 420, "峰谷套利更优", fontsize=9.0, color="#2f5f7a", ha="left")
    ax.set_xlabel("里程价格（元/MW）")
    ax.set_ylabel("峰谷价差（元/MWh），谷价 300")
    ax.set_title("(b) AGC 净收益 - 套利净收益（万元/月）", loc="left", fontsize=10.5)
    cb = fig.colorbar(cf, ax=ax, pad=0.012, aspect=24, shrink=0.9)
    cb.set_label("万元/月", fontsize=8.6)

    # (c) 敏感性
    ax = axes[2]
    base = m["net"]
    cases = [("里程价 ±20%", dict(price_yuan_per_mw=4.8), dict(price_yuan_per_mw=7.2)),
             ("循环寿命 ±20%", dict(cycle_life=6400), dict(cycle_life=9600)),
             ("系统投资 ±20%", dict(capex_yuan=1.44e8), dict(capex_yuan=0.96e8)),
             ("往返效率 84% / 92%", dict(rte=0.84), dict(rte=0.92)),
             ("电价 ±20%", dict(energy_price_yuan_per_mwh=360),
              dict(energy_price_yuan_per_mwh=240))]
    rows = []
    for name, lo, hi in cases:
        a = month_economics(**lo)["net"] - base
        b = month_economics(**hi)["net"] - base
        rows.append((name, a, b))
    rows.sort(key=lambda r: abs(r[2] - r[1]))
    for i, (name, a, b) in enumerate(rows):
        ax.barh(i, a / 1e4, height=0.46, color=A_WARN, alpha=0.85, edgecolor="#333333", lw=0.4)
        ax.barh(i, b / 1e4, height=0.46, color=A_GOOD, alpha=0.85, edgecolor="#333333", lw=0.4)
        lo_v, hi_v = min(a, b) / 1e4, max(a, b) / 1e4
        ax.text(lo_v - 0.35, i, f"{lo_v:+.1f}", ha="right", va="center", fontsize=7.5, color=A_INK)
        ax.text(hi_v + 0.35, i, f"{hi_v:+.1f}", ha="left", va="center", fontsize=7.5, color=A_INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=8.2)
    ax.axvline(0, color=A_GRID, lw=0.8)
    ax.set_xlim(-15, 15)
    ax.set_xlabel("净收益变化（万元/月）")
    ax.set_title(f"(c) 敏感性（主线净收益 {base / 1e4:.1f} 万元/月）", loc="left", fontsize=10.5)
    ax.text(0.98, 0.04, "橙：不利方向    绿：有利方向", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7.4, color=A_MUTED)
    ax.grid(axis="y", visible=False)

    manifest("ch07b_month_pnl", [round(x, 0) for x in (m["revenue"], m["degradation"], m["loss_cost"], m["net"])]
             + [round(r[1], 0) for r in rows] + [round(r[2], 0) for r in rows])
    save(fig, "ch07b_month_pnl", tight=False)


@academic
def fig_soc_day():
    segs = day_segments()
    tr = day_trace(segs)
    t = np.array([x[0] for x in tr])
    p = np.array([x[1] for x in tr])
    soc = np.array([x[1] for x in soc_trace(tr[::10], 0.50, 200.0, 0.88 ** 0.5)])
    ts = t[::10][:len(soc)]
    fig = plt.figure(figsize=(14.6, 8.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.4], hspace=0.34, wspace=0.25)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.94, bottom=0.09)
    ax = fig.add_subplot(gs[0, :])
    m = t <= 7200
    ax.plot(t[m] / 60, p[m], color=A_INK, lw=1.2)
    ax.fill_between(t[m] / 60, p[m], 0, where=p[m] > 0, color=A_POS, alpha=0.22, label="放电")
    ax.fill_between(t[m] / 60, p[m], 0, where=p[m] < 0, color=A_NEG, alpha=0.22, label="充电")
    ax.axhline(0, color=A_GRID, lw=0.7)
    ax.set_xlim(0, 120)
    ax.set_ylim(-10.2, 9.4)
    ax.set_xlabel("时间（min）")
    ax.set_ylabel("并网点有功（MW）")
    ax.set_title("(a) M1 前 2 小时：+5 / -3 / +7 / -9 MW 循环，每段 6 min", loc="left", fontsize=10.5)
    ax.legend(fontsize=7.8, loc="upper right", ncol=2)
    ax.text(1.0, 8.3, "每段设点都与前一段反号，实际出力带 +0.15 MW 偏置并过零",
            fontsize=7.5, color=A_MUTED)

    ax = fig.add_subplot(gs[1, 0])
    ax.plot(ts / 3600, soc * 100, color=A_ACCENT, lw=1.6)
    ax.plot([0, 24], [50, 50 + (soc[-1] - 0.5) * 100], color=A_GRID, ls=":", lw=0.9)
    ax.set_xlim(0, 24)
    ax.set_xlabel("时间（h）")
    ax.set_ylabel("全站 SOC（%）")
    ax.set_title(f"(b) 不做恢复时 SOC 漂移：50% → {soc[-1] * 100:.1f}%"
                 f"（-{(0.5 - soc[-1]) * 100:.1f} 个百分点/天）", loc="left", fontsize=9.8)
    ax.text(0.8, soc[-1] * 100 + 0.8, "约 6 天后全站 SOC 接近 10% 下限",
            fontsize=7.6, color=A_MUTED)

    sub = gs[1, 1].subgridspec(2, 1, hspace=0.16)
    axc = fig.add_subplot(sub[0])
    axd = fig.add_subplot(sub[1], sharex=axc)
    seg_min = [2, 3, 6, 12, 30]
    d_list, e_list, net_list = [], [], []
    eta = 0.88 ** 0.5
    for sm_ in seg_min:
        ss = day_segments(seg_s=sm_ * 60.0)
        e = energy_flow(day_trace(ss, sm_ * 60.0), eta)
        d = sum(x["res"].depth_mw for x in ss)
        kp = kp_weighted_by_depth([(x["res"].depth_mw, region_indices(x["res"])["Kp"]) for x in ss])
        rec = -e["battery_delta_mwh"] / eta
        loss = e["charge_mwh"] + rec - e["discharge_mwh"]
        net = d * 30 * kp * 6 - e["discharge_mwh"] * 30 / 200 * 15000 - loss * 30 * 300
        d_list.append(d); e_list.append(e["discharge_mwh"]); net_list.append(net / 1e4)
    x = np.arange(len(seg_min))
    axc.plot(x, d_list, "o-", color=A_NEG, lw=1.5, ms=5.0)
    axc.set_ylabel("日调节深度 D（MW）", color=A_NEG)
    axc.set_ylim(0, max(d_list) * 1.18)
    axc.set_title("(c) 段长越短，D 越大，净收益越高", loc="left", fontsize=9.8)
    for xi, d in zip(x, d_list):
        axc.annotate(f"{d:.0f}", xy=(xi, d), xytext=(0, 6), textcoords="offset points",
                     ha="center", fontsize=6.8, color=A_NEG)
    axd.plot(x, net_list, "s-", color=A_POS, lw=1.5, ms=5.0)
    axd.axhline(0, color=A_GRID, lw=0.7, ls=":")
    axd.set_ylabel("月净收益（万元）", color=A_POS)
    axd.set_ylim(-30, 160)
    for xi, n in zip(x, net_list):
        axd.annotate(f"{n:+.1f}", xy=(xi, n), xytext=(0, 7 if n > 0 else -12),
                     textcoords="offset points", ha="center", fontsize=6.8,
                     color=A_POS if n > 0 else "#8b3a3a")
    axd.set_xticks(x)
    axd.set_xticklabels([f"{s} min" for s in seg_min])
    axd.set_xlabel("设点段长（同一组 +5/-3/+7/-9 MW 幅值）")
    axd.text(0.98, 0.94, "日放电量 72.2 ~ 73.7 MWh，几乎不变",
             transform=axd.transAxes, ha="right", va="top", fontsize=7.0, color=A_MUTED)
    manifest("ch07b_soc_day", [round(soc[-1], 4)] + [round(v, 1) for v in d_list]
             + [round(v, 2) for v in e_list] + [round(v, 2) for v in net_list])
    save(fig, "ch07b_soc_day", tight=False)


def main():
    print("[ch07b_economics]")
    fig_pnl()
    fig_soc_day()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
