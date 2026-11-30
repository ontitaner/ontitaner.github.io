# @AI_GENERATED
"""04 ~ 09 章配图。"""
from __future__ import annotations

import math

import numpy as np

from _style import (C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PCS, C_PURPLE, C_SVG, C_U, band,
                    manifest, plt, save)
from ems_lab.avc_core import (AVC_REGIONS, AvcState, AvcStateMachine, PIController, assessment_penalty,
                              block_average, bus35_voltage, calibrate_us, capacity_compensation, comm_loss_scenario,
                              dual_integrator_sim, limit_cycle_sim, loop_sim, multi_resource_sim, pass_coef,
                              pass_rate, pcc_voltage, pcs_oversize_annual_cost, pcs_reactive_loss,
                              q_droop, q_to_target, sensitivity, svg_annual_cost)

US0 = calibrate_us(40, 0, 1.010)
US1 = calibrate_us(40, 0, 1.025)
S = sensitivity(40, 0, US1)[1]


def fig_qualification():
    vals = [1.010, 1.016, 1.004, 1.012, 1.015, 1.005, 1.010, 1.010, 1.016, 1.004, 1.010, 1.010]
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8), gridspec_kw={"width_ratios": [1, 1.3]})
    ax = axes[0]
    band(ax)
    k = np.arange(len(vals))
    ok = [1.006 <= v <= 1.014 for v in vals]
    ax.scatter(k, vals, c=[C_OK if o else C_LIMIT for o in ok], s=50, zorder=3, label="逐点（红 = 不合格）")
    avg = block_average(vals, 3)
    ax.step(np.arange(0, 13, 3), avg + [avg[-1]], where="post", color=C_PURPLE, lw=2, label="3 点平均")
    ax.set_title(f"手算 4.1：逐点 {pass_rate(vals, 1.006, 1.014):.0%}，3 点平均 {pass_rate(avg, 1.006, 1.014):.0%}",
                 fontsize=11)
    ax.set_xlabel("分钟")
    ax.set_ylabel("并网点电压 (pu)")
    ax.set_ylim(1.003, 1.019)
    ax.legend(fontsize=8.5, loc="upper right")
    ax = axes[1]
    rng = np.random.default_rng(5)
    t = np.arange(3600)
    u = 1.010 + 0.0045 * np.sin(2 * np.pi * t / 90) + rng.normal(0, 0.0008, t.size)
    rates = {}
    for win, c in ((1, C_DIS), (60, C_CHG), (300, C_PURPLE)):
        series = u if win == 1 else np.array(block_average(list(u), win)).repeat(win)[:t.size]
        rates[win] = pass_rate(list(u[::60]) if win == 1 else block_average(list(u), win), 1.006, 1.014)
        ax.plot(t / 60, series, color=c, lw=1 if win == 1 else 2,
                label=f"{'每分钟瞬时值' if win == 1 else f'{win} s 均值'}：合格率 {rates[win]:.0%}")
    band(ax, label=False)
    ax.set_xlim(0, 20)
    ax.set_xlabel("时间 (min)")
    ax.set_title("90 s 周期振荡（PI 增益过高或模式冲突）被均值掩盖", fontsize=11)
    ax.legend(fontsize=8.5, loc="lower right")
    manifest("ch04_qualification_compare", list(rates.values()))
    save(fig, "ch04_qualification_compare")


def fig_response():
    o = multi_resource_sim(US1, US0, t_end=30)
    t = np.array(o["t"])
    q = np.array(o["q_total"])
    i90 = int(np.argmax(q <= -0.9 * 15.2))
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    band(axes[0])
    axes[0].plot(t, o["u"], color=C_U, lw=2)
    axes[0].set_ylabel("电压 (pu)")
    axes[0].set_title(f"V1 的无功响应时序：t_90 = {t[i90] - 2:.1f} s（B 区限值 20 s）", fontsize=11)
    axes[0].legend(fontsize=8.5)
    ax = axes[1]
    ax.plot(t, o["q_svg"], color=C_SVG, lw=1.6, label="SVG")
    ax.plot(t, o["q_pcs"], color=C_PCS, lw=1.6, label="PCS")
    ax.plot(t, q, color="k", lw=2.2, label="全站无功")
    ax.axhline(-0.9 * 15.2, color=C_LIMIT, ls="--")
    ax.text(29.5, -13.2, "90% 阈值 −13.68", ha="right", fontsize=9, color=C_LIMIT)
    for x, lab in ((2.0, "T_cmd（扰动）"), (2.0 + 0.05, ""), (t[i90], f"T_90 = {t[i90]:.2f} s")):
        if lab:
            ax.axvline(x, color=C_GRID, ls=":")
            ax.text(x + 0.2, 0.2, lab, fontsize=9)
    ax.annotate("", xy=(t[i90], -15.5), xytext=(2.0, -15.5), arrowprops=dict(arrowstyle="<->"))
    ax.text((2 + t[i90]) / 2, -16.6, f"t_90 = {t[i90] - 2:.1f} s", ha="center", fontsize=10)
    ax.set_ylim(-17.5, 1)
    ax.set_ylabel("无功 (Mvar)")
    ax.set_xlabel("时间 (s)")
    ax.legend(fontsize=8.5, loc="center right")
    manifest("ch04_response_timing", [t[i90] - 2])
    save(fig, "ch04_response_timing")


def fig_measure():
    fig, ax = plt.subplots(figsize=(10.5, 5))
    q = np.linspace(-35, 25, 121)
    for p, c in ((0, C_CHG), (40, C_DIS), (50, C_PURPLE)):
        ax.plot(q, [bus35_voltage(1.010, p, x) for x in q], color=c, lw=2, label=f"35 kV 母线，P = {p} MW")
    ax.axhline(1.010, color=C_U, lw=2, ls="--", label="110 kV 并网点（控制目标 1.010）")
    ax.axhspan(0.97, 1.07, color=C_OK, alpha=0.07)
    ax.axhline(0.97, color=C_LIMIT, ls=":")
    for x, lab in ((-15.2, "V1"), (-30.4, "V3")):
        y = bus35_voltage(1.010, 40, x)
        ax.plot(x, y, "o", color=C_DIS, mec="k")
        ax.annotate(f"{lab}：{y:.4f}（差 {y - 1.010:+.4f}）", xy=(x, y), xytext=(x + 3, y - 0.018), fontsize=9,
                    arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("全站无功 Q (Mvar)")
    ax.set_ylabel("电压 (pu)")
    ax.set_title("并网点保持 1.010 pu 时，35 kV 母线电压随无功变化（X_T = 0.1667 pu）", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper left")
    manifest("ch04_measure_point", [bus35_voltage(1.010, 40, -15.2), bus35_voltage(1.010, 40, -30.4)])
    save(fig, "ch04_measure_point")


def fig_regional():
    rng = np.random.default_rng(11)
    n = 43080
    base = np.abs(rng.normal(0, 0.0011, n))
    base = np.minimum(base, 0.0029)
    k = int(0.012 * n)
    base[:k] = 0.0045 + rng.normal(0, 0.0001, k)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [1.6, 1]})
    ax.hist(base, bins=120, color=C_GRID, alpha=0.75)
    ax.set_yscale("log")
    rates = []
    for key, c in (("A", C_CHG), ("B", C_DIS), ("C", C_OK)):
        r = AVC_REGIONS[key]
        rate = float(np.mean(base <= r.track_band_pu))
        rates.append(rate)
        ax.axvline(r.track_band_pu, color=c, lw=2, label=f"{r.name} 合格带 {r.track_band_pu}：合格率 {rate:.2%}")
    ax.set_xlabel("|U − U_target| (pu)")
    ax.set_ylabel("点数（对数）")
    ax.set_title("同一个月的偏差分布：1.2% 的时段偏差约 0.0045 pu", fontsize=11)
    ax.set_ylim(top=ax.get_ylim()[1] * 30)
    ax.legend(fontsize=8.5, loc="upper right")
    names = [AVC_REGIONS[k].name for k in "ABC"]
    mins = [AVC_REGIONS[k].pass_min for k in "ABC"]
    x = np.arange(3)
    ax2.bar(x - 0.18, np.array(rates) * 100, 0.34, color=C_OK, label="调节合格率")
    ax2.bar(x + 0.18, np.array(mins) * 100, 0.34, color=C_GRID, alpha=0.6, label="门槛")
    for xi, r, m in zip(x, rates, mins):
        ax2.text(xi - 0.18, r * 100 + 0.05, f"{r:.1%}", ha="center", fontsize=9)
        ax2.text(xi + 0.18, m * 100 + 0.05, f"{m:.0%}", ha="center", fontsize=9)
    ax2.set_xticks(x)
    ax2.set_xticklabels(names)
    ax2.set_ylim(96, 101.2)
    ax2.set_ylabel("%")
    ax2.set_title("只有 B 区不达标", fontsize=11)
    ax2.legend(fontsize=8.5, loc="upper center", ncol=2)
    manifest("ch05_regional_compare", rates)
    save(fig, "ch05_regional_compare")


def fig_state():
    o = comm_loss_scenario(US1, calibrate_us(40, 0, 1.030))
    ts, qs, us, st = o["t"], o["q"], o["u"], o["state"]
    fig, axes = plt.subplots(3, 1, figsize=(12.5, 7.8), sharex=True, gridspec_kw={"height_ratios": [0.5, 1, 1]})
    colors = {AvcState.REMOTE: C_OK, AvcState.FREEZE: C_CHG, AvcState.LOCAL: C_ACC, AvcState.OFF: C_GRID,
              AvcState.BLOCK: C_LIMIT}
    start = 0
    for i in range(1, len(st) + 1):
        if i == len(st) or st[i] != st[start]:
            axes[0].barh(0, ts[i - 1] - ts[start] + 1, left=ts[start], color=colors[st[start]], height=0.6)
            axes[0].text((ts[start] + ts[i - 1]) / 2, 0, st[start].value, ha="center", va="center",
                         color="white", fontsize=10)
            start = i
    axes[0].set_yticks([])
    axes[0].set_title("V1 稳态下 100 s 通信中断，300 s 电网电压再升 0.005 pu，400 s 通信恢复", fontsize=11)
    band(axes[1])
    axes[1].plot(ts, us, color=C_U, lw=2)
    u_frozen = pcc_voltage(40, qs[299], calibrate_us(40, 0, 1.030))
    axes[1].hlines(u_frozen, 300, 400, color=C_LIMIT, ls=":", label=f"若一直冻结：{u_frozen:.4f}")
    axes[1].set_ylim(1.004, 1.027)
    axes[1].set_ylabel("电压 (pu)")
    axes[1].legend(fontsize=8.5, loc="upper right")
    axes[2].plot(ts, qs, color=C_PCS, lw=2)
    axes[2].set_ylim(-23, 1)
    axes[2].annotate("冻结：保持 −15.2", xy=(160, -15.2), xytext=(125, -8), fontsize=9,
                     arrowprops=dict(arrowstyle="->"))
    axes[2].annotate("220 s 切本地自治：绕冻结点下垂，无扰", xy=(225, qs[225]), xytext=(150, -21.5), fontsize=9,
                     arrowprops=dict(arrowstyle="->"))
    axes[2].annotate(f"下垂响应：{qs[350]:.2f}，电压 {us[350]:.4f}", xy=(350, qs[350]), xytext=(270, -6),
                     fontsize=9, arrowprops=dict(arrowstyle="->"))
    axes[2].annotate(f"无扰切回，PI 调到 {qs[-1]:.2f}", xy=(410, qs[410]), xytext=(380, -10), fontsize=9,
                     arrowprops=dict(arrowstyle="->"))
    axes[2].set_ylabel("全站无功 (Mvar)")
    axes[2].set_xlabel("时间 (s)")
    manifest("ch06_state_machine", [qs[150], qs[350], us[350], u_frozen, qs[-1]])
    save(fig, "ch06_state_machine")


def fig_scoring():
    base = capacity_compensation(37.9, 712.8, 3.0, 1.0)
    rate = np.linspace(0.90, 1.0, 201)
    net = [base * pass_coef(r) - assessment_penalty(r) for r in rate]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 4.8))
    ax.plot(rate * 100, np.array(net) / 1e4, color=C_DIS, lw=2.2)
    ax.axvline(99, color=C_GRID, ls=":")
    ax.axhline(0, color=C_GRID, lw=0.8)
    for r, tx, ty in ((0.988, 99.15, 6.9), (0.985, 99.15, 5.9), (0.97, 97.5, 4.4)):
        v = base * pass_coef(r) - assessment_penalty(r)
        ax.plot(r * 100, v / 1e4, "o", color="k")
        ax.annotate(f"{r:.1%}：{v:,.0f} 元", xy=(r * 100, v / 1e4), xytext=(tx, ty),
                    ha="left", fontsize=8.5, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(89.5, 101.6)
    ax.set_xlabel("调节合格率 (%)")
    ax.set_ylabel("月度净额（万元）")
    ax.set_title("B 区：门槛 99% 以下每 0.1 个百分点约损失 1 110 元", fontsize=11)
    avail = np.linspace(0.95, 1.0, 51)
    ax2.plot(avail * 100, [capacity_compensation(37.9, 720 * a, 3.0, 1.0) / 1e4 for a in avail], color=C_CHG, lw=2.2,
             label="投运率影响（合格率达标）")
    ax2.set_xlabel("投运率 (%)")
    ax2.set_ylabel("容量补偿（万元）")
    ax2.set_title("投运率每降 1 个百分点约少 819 元，影响小于合格率", fontsize=11)
    ax2.legend(fontsize=8.5)
    manifest("ch07_scoring", [base, net[-1]])
    save(fig, "ch07_scoring")


def fig_econ():
    svg = svg_annual_cost(15)
    pcs = pcs_oversize_annual_cost(5)
    loss = pcs_reactive_loss(15, 2000)
    opt = 225456.0
    opts = ["① PCS 50", "② PCS 55", "③ PCS 50 + SVG", "④ PCS 55 + SVG"]
    parts = {
        "PCS 多配年化": [0, pcs["total"], 0, pcs["total"]],
        "SVG 年化投资+运维": [0, 0, svg["annual_capex"] + svg["om"], svg["annual_capex"] + svg["om"]],
        "SVG 待机损耗": [0, 0, svg["loss_cost"], svg["loss_cost"]],
        "PCS 无功损耗": [loss, loss, 0, 0],
        "机会成本": [opt, 0, 0, 0],
    }
    cols = [C_OK, C_CHG, C_PURPLE, C_ACC, C_LIMIT]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.5, 1]})
    bottom = np.zeros(4)
    for (name, v), c in zip(parts.items(), cols):
        ax.bar(opts, np.array(v) / 1e4, bottom=bottom, color=c, label=name, width=0.55)
        bottom += np.array(v) / 1e4
    qcap = [0, 22.9, 15, 37.9]
    for i, (b, qc) in enumerate(zip(bottom, qcap)):
        ax.text(i, b + 1, f"{b:.1f} 万元\n满发无功 {qc} Mvar", ha="center", fontsize=9)
    ax.set_ylabel("年成本（万元）")
    ax.set_ylim(0, 75)
    ax.set_title("四种配置的年成本构成", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper left")
    lr = np.linspace(0.002, 0.012, 41)
    ax2.plot(lr * 100, [svg_annual_cost(15, loss_ratio=x)["total"] / 1e4 for x in lr], color=C_PURPLE, lw=2.2,
             label="SVG ±15 Mvar 年成本")
    ax2.axhline((pcs["total"] + loss) / 1e4, color=C_CHG, ls="--", label="方案② PCS 多配（含无功损耗）")
    ax2.axvline(0.8, color=C_GRID, ls=":")
    ax2.set_xlabel("SVG 待机损耗（额定容量的 %）")
    ax2.set_ylabel("万元/年")
    ax2.set_title("SVG 成本主要由待机损耗决定", fontsize=11)
    ax2.legend(fontsize=8.5)
    manifest("ch07b_svg_vs_storage", list(bottom))
    save(fig, "ch07b_svg_vs_storage")


def fig_commissioning():
    pi = PIController(500, 500, 1.0, -37.7, 37.7)
    q, ks, us, qs, tg = 0.0, [], [], [], []
    for k in range(40):
        tgt = 1.006 if k < 20 else 1.014
        u = pcc_voltage(40, q, US0)
        r = pi.step(tgt - u)
        ks.append(k); us.append(u); qs.append(q); tg.append(tgt)
        q = r["q"]
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].step(ks, tg, where="post", color=C_GRID, ls="--", label="主站目标")
    axes[0].plot(ks, us, "o-", ms=3.5, color=C_U, lw=2, label="并网点电压")
    for t0, tt in ((0, 1.006), (20, 1.014)):
        axes[0].axhspan(tt - 0.002, tt + 0.002, xmin=(t0 + 0.5) / 40.5, xmax=(t0 + 20.5) / 40.5, color=C_OK, alpha=0.15)
    axes[0].set_ylabel("电压 (pu)")
    axes[0].legend(fontsize=8.5)
    axes[0].set_title("目标阶跃试验：1.010 → 1.006 → 1.014 pu（绿带为合格带一半 ±0.002）", fontsize=11)
    axes[1].plot(ks, qs, "o-", ms=3.5, color=C_PCS, lw=2, label="PCS 实际无功")
    for t0, q1 in ((0, q_to_target(40, US0, 1.006)), (20, q_to_target(40, US0, 1.014))):
        q0 = 0 if t0 == 0 else q_to_target(40, US0, 1.006)
        thr = q0 + 0.9 * (q1 - q0)
        axes[1].hlines(thr, t0, t0 + 20, color=C_LIMIT, ls=":")
        k90 = next(k for k in range(t0, t0 + 20) if (qs[k] - thr) * (1 if q1 > q0 else -1) >= 0)
        axes[1].annotate(f"t_90 ≈ {k90 - t0} s", xy=(k90, qs[k90]), xytext=(k90 + 2, qs[k90] + (1.5 if q1 > q0 else -1.5)),
                         fontsize=9, arrowprops=dict(arrowstyle="->"))
    axes[1].set_ylabel("无功 (Mvar)")
    axes[1].set_xlabel("时间 (s)")
    axes[1].legend(fontsize=8.5)
    manifest("ch08_commissioning_steps", qs[:6])
    save(fig, "ch08_commissioning_steps")


def fig_faults():
    fig, axes = plt.subplots(2, 3, figsize=(17, 9))
    ax = axes[0, 0]
    usA = calibrate_us(40, 0, 1.030)
    q, tr, me = 0.0, [], []
    pi = PIController(500, 500, 1.0, -37.7, 37.7)
    for k in range(15):
        u = pcc_voltage(40, q, usA)
        um = u * 1000 / 1100
        tr.append(u); me.append(um)
        q = pi.step(1.010 - um)["q"]
    ax.plot(tr, "o-", color=C_LIMIT, label="实际电压")
    ax.plot(me, "s-", color=C_CHG, label="EMS 读数（变比 1100 按 1000 换算）")
    band(ax, label=False)
    ax.set_title("故障一：PT 变比错误，PI 饱和，电压升到 1.065", fontsize=10.5)
    ax.set_xlabel("拍")
    ax.legend(fontsize=8)
    ax = axes[0, 1]
    uo = [pcc_voltage(40, 0, US1)] * 20 + [pcc_voltage(40, 0, US0)] * 25
    for kw, c, name in (({}, C_LIMIT, "无抗饱和"), ({"kb": 1.0}, C_OK, "反算")):
        r = loop_sim(PIController(500, 500, 1.0, -10, 10, **kw), uo, S)
        ax.plot([x["u"] for x in r], color=c, lw=2, label=name)
    band(ax, label=False)
    ax.set_title("故障二：积分饱和，恢复后低电压 12 拍", fontsize=10.5)
    ax.set_xlabel("拍")
    ax.legend(fontsize=8)
    ax = axes[0, 2]
    for m, h, c, name in (("cut", 0.0, C_LIMIT, "截断型"), ("cut", 0.002, C_ACC, "截断 + 滞回 0.002"),
                          ("shift", 0.0, C_OK, "平移型")):
        r = limit_cycle_sim(0.003, m, h)
        ax.step(range(len(r["q"])), r["q"], where="post", color=c, lw=1.6, label=f"{name}：投退 {r['toggles']} 次")
    ax.set_title("故障三：截断型死区的极限环", fontsize=10.5)
    ax.set_xlabel("拍")
    ax.set_ylabel("无功 (Mvar)")
    ax.set_ylim(-0.05, 3.1)
    ax.legend(fontsize=8, loc="upper right")
    ax = axes[1, 0]
    ql = 40 * math.tan(math.acos(0.95))
    r = loop_sim(PIController(500, 500, 1.0, -37.7, 37.7), [lambda q: pcc_voltage(40, q, US1)] * 60, S,
                 q_lim_actual=(-ql, ql))
    ax.plot([x["q_cmd"] for x in r], color=C_GRID, lw=2, label="EMS 指令（26 s 后贴自身限值）")
    ax.plot([x["q_act"] for x in r], color=C_PCS, lw=2, label=f"PCS 实际（内部限幅 ±{ql:.2f}）")
    ax.plot([x["i"] for x in r], color=C_LIMIT, lw=1.6, ls="--", label="积分项（未抗饱和，持续增长）")
    ax.set_title("故障四：PCS 内部限幅 EMS 不知道", fontsize=10.5)
    ax.set_xlabel("拍")
    ax.set_ylabel("Mvar")
    ax.legend(fontsize=8)
    ax = axes[1, 1]
    h = dual_integrator_sim(US1, steps=260)
    ax.plot([x[2] for x in h], color=C_PCS, lw=2, label="EMS → PCS")
    ax.plot([x[3] for x in h], color=C_SVG, lw=2, label="SVG（无差定电压，目标偏 0.002）")
    ax.plot([x[2] + x[3] for x in h], color="k", lw=1.4, ls="--", label="合计")
    ax.set_title("故障五：两个积分器反向漂移到 SVG 饱和", fontsize=10.5)
    ax.set_xlabel("拍")
    ax.set_ylabel("Mvar")
    ax.legend(fontsize=8)
    ax = axes[1, 2]
    ax.axis("off")
    rows = [["一 PT 变比", "测量", "PT 读数与母线反推值不符"],
            ["二 积分饱和", "控制", "输出贴限值、电压已越过目标"],
            ["三 极限环", "控制", "无功在 0 与固定值间跳"],
            ["四 内部限幅", "执行", "指令与回读之差持续存在"],
            ["五 积分冲突", "控制", "合计正确、各设备反向增大"]]
    tb = ax.table(cellText=rows, colLabels=["故障", "层", "数据特征"], loc="center", cellLoc="left",
                  colWidths=[0.26, 0.12, 0.62], bbox=[0.0, 0.1, 1.0, 0.8])
    tb.auto_set_font_size(False)
    tb.set_fontsize(9)
    tb.scale(1, 1.8)
    ax.set_title("特征速查", fontsize=10.5)
    manifest("ch09_diagnostic_faults", [tr[-1], me[0]])
    save(fig, "ch09_diagnostic_faults")


def main():
    print("[ch04_ch09]")
    fig_qualification()
    fig_response()
    fig_measure()
    fig_regional()
    fig_state()
    fig_scoring()
    fig_econ()
    fig_commissioning()
    fig_faults()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
