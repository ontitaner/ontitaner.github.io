# @AI_GENERATED
"""07b 章配图。

ch07b_month_pnl：M1 月度损益瀑布、AGC 与峰谷套利的决策图（里程价 × 峰谷价差）、关键参数 ±20% 敏感性。
ch07b_soc_day  ：M1 一天的功率曲线（前 2 h 放大）、电池 SOC 漂移、累计调节深度与累计放电量。
"""
from __future__ import annotations

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import (arbitrage_day, day_segments, day_trace, energy_flow, kp_weighted_by_depth,
                              month_economics, region_indices, soc_trace)


def fig_pnl():
    m = month_economics()
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.4), gridspec_kw={"width_ratios": [1, 1.25, 1.1]})
    ax = axes[0]
    labels = ["里程收入", "电池折损", "损耗电费", "净收益"]
    bottoms = [0, m["revenue"] - m["degradation"], m["revenue"] - m["degradation"] - m["loss_cost"], 0]
    heights = [m["revenue"], m["degradation"], m["loss_cost"], m["net"]]
    vals = [m["revenue"], -m["degradation"], -m["loss_cost"], m["net"]]
    for i, (b, h, c, v) in enumerate(zip(bottoms, heights, [C_OK, C_LIMIT, C_LIMIT, C_DIS], vals)):
        ax.bar(i, h / 1e4, bottom=b / 1e4, color=c, width=0.55)
        ax.text(i, (b + h) / 1e4 + 1, f"{v / 1e4:+.1f}", ha="center", fontsize=10)
    ax.set_xticks(range(4))
    ax.set_xticklabels(labels)
    ax.set_ylabel("万元/月")
    ax.set_ylim(0, 80)
    ax.set_title("M1 月度损益（6 元/MW）", fontsize=11)
    ax.text(0.03, 0.97, f"D = 86 400 MW，Kp = {m['kp']:.4f}；放电 {m['discharge_day']:.1f} MWh/天，"
            f"EFC {m['efc_day']:.3f}/天\n损耗 {m['loss_day']:.2f} MWh/天；盈亏平衡价 {m['breakeven_price']:.2f} 元/MW",
            transform=ax.transAxes, va="top", fontsize=8.5, bbox=dict(fc="white", ec=C_GRID))

    ax = axes[1]
    prices = np.linspace(2, 12, 41)
    spreads = np.linspace(50, 450, 41)
    cost = m["degradation"] + m["loss_cost"]
    agc = np.array([m["d_day"] * 30 * m["kp"] * p - cost for p in prices])
    arb = np.array([arbitrage_day(160, 300 + s, 300) * 30 for s in spreads])
    P, S = np.meshgrid(prices, spreads)
    diff = (np.tile(agc, (len(spreads), 1)) - np.tile(arb[:, None], (1, len(prices)))) / 1e4
    cf = ax.contourf(P, S, diff, levels=np.arange(-120, 130, 20), cmap="RdBu_r")
    cs = ax.contour(P, S, diff, levels=[0], colors="k", linewidths=2)
    ax.clabel(cs, fmt="持平", fontsize=9)
    ax.plot(6, 177, "o", color="white", mec="k", ms=9)
    ax.text(6.2, 190, "主线 6 元/MW\n价差 177 元/MWh 持平", fontsize=8.5)
    ax.text(10, 100, "AGC 更优", fontsize=11, color="#8b1d1d", ha="center")
    ax.text(2.2, 432, "峰谷套利更优", fontsize=10, color="white", ha="left", fontweight="bold")
    ax.set_xlabel("里程价格 (元/MW)")
    ax.set_ylabel("峰谷价差 (元/MWh)，谷价 300")
    ax.set_title("决策图：AGC 净收益 − 套利净收益（万元/月）", fontsize=11)
    fig.colorbar(cf, ax=ax, pad=0.01)

    ax = axes[2]
    base = m["net"]
    cases = [("里程价 ±20%", dict(price_yuan_per_mw=4.8), dict(price_yuan_per_mw=7.2)),
             ("循环寿命 ±20%", dict(cycle_life=6400), dict(cycle_life=9600)),
             ("系统投资 ±20%", dict(capex_yuan=1.44e8), dict(capex_yuan=0.96e8)),
             ("往返效率 88% → 84% / 92%", dict(rte=0.84), dict(rte=0.92)),
             ("电价 ±20%", dict(energy_price_yuan_per_mwh=360), dict(energy_price_yuan_per_mwh=240))]
    rows = []
    for i, (name, lo, hi) in enumerate(cases):
        a = month_economics(**lo)["net"] - base
        b = month_economics(**hi)["net"] - base
        rows.append((name, a, b))
    rows.sort(key=lambda r: abs(r[2] - r[1]))
    for i, (name, a, b) in enumerate(rows):
        ax.barh(i, a / 1e4, color=C_LIMIT, height=0.55)
        ax.barh(i, b / 1e4, color=C_OK, height=0.55)
        ax.text(min(a, b) / 1e4 - 0.5, i, f"{min(a, b) / 1e4:+.1f}", ha="right", va="center", fontsize=8.5)
        ax.text(max(a, b) / 1e4 + 0.5, i, f"{max(a, b) / 1e4:+.1f}", ha="left", va="center", fontsize=8.5)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    ax.axvline(0, color=C_GRID)
    ax.set_xlim(-14, 14)
    ax.set_xlabel("净收益变化（万元/月）")
    ax.set_title(f"敏感性（主线净收益 {base / 1e4:.1f} 万元/月）\n红：不利方向  绿：有利方向", fontsize=10.5)
    manifest("ch07b_month_pnl", [round(x, 0) for x in (m["revenue"], m["degradation"], m["loss_cost"], m["net"])]
             + [round(r[1], 0) for r in rows] + [round(r[2], 0) for r in rows])
    save(fig, "ch07b_month_pnl")


def fig_soc_day():
    segs = day_segments()
    tr = day_trace(segs)
    t = np.array([x[0] for x in tr])
    p = np.array([x[1] for x in tr])
    soc = np.array([x[1] for x in soc_trace(tr[::10], 0.50, 200.0, 0.88 ** 0.5)])
    ts = t[::10][:len(soc)]
    fig = plt.figure(figsize=(15, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1], hspace=0.35)
    ax = fig.add_subplot(gs[0, :])
    m = t <= 7200
    ax.plot(t[m] / 60, p[m], color=C_DIS, lw=1.4)
    ax.fill_between(t[m] / 60, p[m], 0, where=p[m] > 0, color=C_DIS, alpha=0.2, label="放电")
    ax.fill_between(t[m] / 60, p[m], 0, where=p[m] < 0, color=C_CHG, alpha=0.2, label="充电")
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xlim(0, 120)
    ax.set_xlabel("时间 (min)")
    ax.set_ylabel("并网点有功 (MW)")
    ax.set_title("M1 前 2 小时：+5 / −3 / +7 / −9 MW 循环，每段 6 min，每段都过零", fontsize=11)
    ax.legend(fontsize=9, loc="upper right", ncol=2)

    ax = fig.add_subplot(gs[1, 0])
    ax.plot(ts / 3600, soc * 100, color=C_PURPLE, lw=2)
    ax.plot([0, 24], [50, 50 + (soc[-1] - 0.5) * 100], color=C_GRID, ls=":", lw=1.2)
    ax.set_xlim(0, 24)
    ax.set_xlabel("时间 (h)")
    ax.set_ylabel("全站 SOC (%)")
    ax.set_title(f"不做恢复时 SOC 漂移：50% → {soc[-1] * 100:.1f}%（−{(0.5 - soc[-1]) * 100:.1f} 个百分点/天）",
                 fontsize=10.5)
    ax.text(1, soc[-1] * 100 + 0.6, "约 6 天后全站 SOC 接近 10% 下限，可调上限下降", fontsize=8.8, color=C_GRID)

    ax = fig.add_subplot(gs[1, 1])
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
        d_list.append(d)
        e_list.append(e["discharge_mwh"])
        net_list.append(net / 1e4)
    x = np.arange(len(seg_min))
    ax.bar(x - 0.2, d_list, 0.38, color=C_OK, label="日调节深度 D (MW)")
    ax2 = ax.twinx()
    ax2.bar(x + 0.2, e_list, 0.38, color=C_LIMIT, alpha=0.7, label="日放电量 (MWh)")
    for xi, n in zip(x, net_list):
        ax.text(xi, max(d_list) * 1.04, f"净 {n:+.1f} 万", ha="center", fontsize=8.8,
                color=C_DIS if n > 0 else C_LIMIT)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{s} min" for s in seg_min])
    ax.set_xlabel("设点段长（同一组 +5/−3/+7/−9 MW 幅值）")
    ax.set_ylabel("MW", color=C_OK)
    ax2.set_ylabel("MWh", color=C_LIMIT)
    ax.set_ylim(0, max(d_list) * 1.42)
    ax2.set_ylim(0, max(e_list) * 1.9)
    ax.set_title("收入跟 D 走、成本跟电量走：段长越短，D 越大，电量基本不变", fontsize=10.5)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=8.5, loc="upper center", ncol=2)
    manifest("ch07b_soc_day", [round(soc[-1], 4)] + [round(v, 1) for v in d_list] + [round(v, 2) for v in e_list]
             + [round(v, 2) for v in net_list])
    save(fig, "ch07b_soc_day")


def main():
    print("[ch07b_economics]")
    fig_pnl()
    fig_soc_day()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
