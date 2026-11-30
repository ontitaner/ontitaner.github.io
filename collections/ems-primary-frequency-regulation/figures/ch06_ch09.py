# @AI_GENERATED
"""06 ~ 09 章配图：测频冻结、积分电量、阶跃试验、故障特征。"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from _style import C_ACC, C_CHG, C_DIS, C_ES, C_F, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.pfr_core import (CHAIN_EMS, CHAIN_LOCAL, MAIN, FN, PfrState, assess, freq_event_f1, freq_step,
                              frozen_scenario, integral_mwh, pfr_target, run_event, simulate_chain, step_metrics)


def fig_frozen():
    o = frozen_scenario()
    t = np.array(o["t"])
    fig, axes = plt.subplots(3, 1, figsize=(13, 8), sharex=True, gridspec_kw={"height_ratios": [1, 1.2, 0.45]})
    ax = axes[0]
    ax.plot(t, o["f_real"], color=C_F, lw=2, label="真实频率")
    ax.plot(t, o["f_seen"], color=C_LIMIT, lw=1.6, ls="--", label="EMS 看到的频率（5 ~ 60 s 未刷新）")
    ax.axhspan(49.97, 50.03, color=C_GRID, alpha=0.1, label="死区")
    ax.set_ylabel("Hz")
    ax.set_ylim(49.90, 50.02)
    ax.legend(loc="center right", fontsize=8.5)
    ax.set_title("手算 6.1：测频通道停止刷新", fontsize=11)
    ax = axes[1]
    ax.plot(t, o["naive"], color=C_LIMIT, lw=2, label="按最后值计算")
    ax.plot(t, o["sm"], color=C_OK, lw=2.2, label="状态机：0.5 s 未刷新即闭锁，2 s 斜坡退完满限幅")
    m = (t >= 10) & (t < 60)
    ax.fill_between(t[m], 0, np.array(o["naive"])[m], color=C_LIMIT, alpha=0.15)
    ax.text(35, 2.5, "真实频率已在死区内仍放电 5 MW\n误放电 0.069 MWh", ha="center", fontsize=9.5, color=C_LIMIT)
    ax.set_ylabel("调频增量 (MW)")
    ax.set_ylim(-0.5, 6.5)
    ax.legend(loc="upper right", fontsize=8.5)
    ax = axes[2]
    colors = {PfrState.ARMED: C_GRID, PfrState.ACTIVE: C_OK, PfrState.BLOCKED: C_LIMIT, PfrState.OFF: "#cccccc"}
    st = o["state"]
    s0 = 0
    for i in range(1, len(st) + 1):
        if i == len(st) or st[i] != st[s0]:
            ax.barh(0, t[i - 1] - t[s0] + 0.1, left=t[s0], color=colors[st[s0]], height=0.6)
            ax.text((t[s0] + t[i - 1]) / 2, 0, st[s0].value, ha="center", va="center", color="white", fontsize=9)
            s0 = i
    ax.set_yticks([])
    ax.set_xlabel("时间 (s)")
    manifest("ch06_frozen", [o["sm"][55], o["naive"][300]])
    save(fig, "ch06_frozen")


def fig_integral():
    t, f = freq_event_f1()
    base = run_event(t, f, CHAIN_LOCAL)
    e1 = run_event(t, f, CHAIN_LOCAL, soc0=0.105)
    t = np.array(t)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5.4), gridspec_kw={"width_ratios": [1.6, 1]})
    w0, w1 = base["window"]
    ax.axvspan(w0, w1, color=C_GRID, alpha=0.06, label=f"积分窗口 {w0:.1f} ~ {w1:.1f} s")
    ax.plot(t, base["theory"], color=C_GRID, lw=2, ls="--", label="理论增量")
    ax.plot(t, base["actual"], color=C_OK, lw=2, label="实际（SOC 50%）")
    ax.plot(t, e1["actual"], color=C_ACC, lw=2, label="E1 实际（SOC 10.5%，上调空间 3.8 MW）")
    ax.plot(t, -np.array(base["actual"]), color=C_LIMIT, lw=1.4, ls=":", label="方向错误")
    axf = ax.twinx()
    axf.plot(t, f, color=C_F, lw=1, alpha=0.5)
    axf.set_ylabel("频率 (Hz)", color=C_F)
    axf.set_ylim(49.70, 50.30)
    axf.grid(False)
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xlim(0, 120)
    ax.set_ylim(-12, 12)
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("调频增量 (MW)")
    ax.set_title("F1 的理论与实际调频增量", fontsize=11)
    ax.legend(loc="lower right", fontsize=8.5)
    names = ["正常", "E1", "方向错误"]
    wa = [base["w_actual"], e1["w_actual"], -base["w_actual"]]
    res = [base["assess"], e1["assess"], assess(base["w_theory"], -base["w_actual"])]
    x = np.arange(3)
    ax2.bar(x, wa, 0.5, color=[C_OK, C_ACC, C_LIMIT])
    ax2.axhline(base["w_theory"], color=C_GRID, ls="--")
    ax2.axhline(0.6 * base["w_theory"], color=C_GRID, ls=":")
    ax2.text(2.45, base["w_theory"] + 0.004, f"理论 {base['w_theory']:.4f}", ha="right", fontsize=9)
    ax2.text(2.45, 0.6 * base["w_theory"] + 0.004, "60% 门槛", ha="right", fontsize=9)
    for xi, w, r in zip(x, wa, res):
        txt = f"{w:+.4f} MWh\n{r['ratio']:.1%}\n" + (f"补偿 {r['comp']:.1f} 元" if r["passed"] else f"考核 {r['penalty']:.1f} 元")
        ax2.text(xi + (0.3 if 0 < w < 0.1 else 0), (0.02 if 0 < w < 0.1 else w + 0.01) if w > 0 else w - 0.045, txt,
                 ha="left" if 0 < w < 0.1 else "center", fontsize=9)
    ax2.axhline(0, color=C_GRID, lw=0.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(names)
    ax2.set_ylim(-0.21, 0.21)
    ax2.set_ylabel("实际积分电量 (MWh)")
    ax2.set_title("两级判定", fontsize=11)
    manifest("ch07_integral", [base["w_theory"]] + wa)
    save(fig, "ch07_integral")


def fig_steps():
    fl = [49.975, 49.96, 49.90, 49.85, 49.80, 50.04, 50.10, 50.20]
    cut = replace(MAIN, mode="cut")
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 5), gridspec_kw={"width_ratios": [1.2, 1]})
    x = np.arange(len(fl))
    ps = [pfr_target(v) for v in fl]
    pc = [pfr_target(v, cut) for v in fl]
    ax.bar(x - 0.2, ps, 0.4, color=C_DIS, label="预期（平移型）")
    ax.bar(x + 0.2, pc, 0.4, color=C_CHG, alpha=0.6, label="若误用截断型")
    for xi, a in zip(x, ps):
        ax.text(xi - 0.2, a + (0.4 if a >= 0 else -1.0), "0" if a == 0 else f"{a:+.1f}", ha="center", fontsize=8.5)
    ax.axhline(0, color=C_GRID, lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{v:g}" for v in fl])
    ax.set_xlabel("注入频率 (Hz)")
    ax.set_ylabel("预期增量 (MW)")
    ax.set_title("手算 8.1：49.96 Hz 一档最能区分死区类型", fontsize=11)
    ax.legend(fontsize=8.5)
    ts, fs = freq_step(49.90, t_end=4.0)
    a = simulate_chain([pfr_target(v) for v in fs], 0.01, CHAIN_LOCAL)
    m = step_metrics(ts, a, 1.0, 7.0, 1.0)
    ax2.plot(ts, a, color=C_OK, lw=2.2, label="并网点录波（方案①）")
    ax2.axhspan(6.0, 8.0, color=C_OK, alpha=0.08)
    for key, frac, c in (("t_lag", 0.1, C_CHG), ("t_rise", 0.9, C_DIS)):
        ax2.axvline(1.0 + m[key], color=c, ls=":")
        ax2.text(1.0 + m[key] + 0.03, 7.0 * frac + 0.3, f"{key} = {m[key]:.2f} s", fontsize=9, color=c)
    ax2.axvline(1.0, color=C_LIMIT, ls=":")
    ax2.set_xlim(0.5, 2.5)
    ax2.set_xlabel("时间 (s)")
    ax2.set_ylabel("MW")
    ax2.set_title(f"手算 8.2：t_set = {m['t_settle']:.2f} s", fontsize=11)
    ax2.legend(fontsize=8.5, loc="lower right")
    manifest("ch08_step_tests", ps + list(m.values()))
    save(fig, "ch08_step_tests")


def fig_faults():
    fig, axes = plt.subplots(2, 3, figsize=(17, 9))
    f = np.linspace(49.80, 50.0, 401)
    ax = axes[0, 0]
    ax.plot(f, [pfr_target(v) for v in f], color=C_DIS, lw=2, label="细则：平移型")
    ax.plot(f, [pfr_target(v, replace(MAIN, mode="cut")) for v in f], color=C_CHG, lw=2, ls="--", label="EMS：截断型")
    ax.set_title("故障一：死区类型错用，偏差恒为 3 MW", fontsize=10.5)
    ax.set_xlabel("Hz")
    ax.set_ylabel("MW")
    ax.legend(fontsize=8)
    ax = axes[0, 1]
    o = frozen_scenario()
    ax.plot(o["t"], o["naive"], color=C_LIMIT, lw=2, label="按最后值")
    ax.plot(o["t"], o["sm"], color=C_OK, lw=2, label="状态机")
    ax.set_title("故障二：测频不刷新，误放电 0.069 MWh", fontsize=10.5)
    ax.set_xlabel("s")
    ax.legend(fontsize=8)
    t, fe = freq_event_f1()
    base = run_event(t, fe, CHAIN_LOCAL)
    ax = axes[0, 2]
    act = np.array(base["actual"])
    ax.plot(t, act, color=C_OK, lw=2, label="20 台方向正确")
    ax.plot(t, act * 16 / 20, color=C_ACC, lw=2, label="2 台反向：全站 80%")
    ax.plot(t, -act, color=C_LIMIT, lw=1.6, ls=":", label="全部反向：完成率 −99.6%")
    ax.set_xlim(0, 120)
    ax.set_title("故障三：充放电方向相反", fontsize=10.5)
    ax.set_xlabel("s")
    ax.legend(fontsize=8)
    ax = axes[1, 0]
    ax.plot(f, [pfr_target(v, pn_mw=120) for v in f], color=C_DIS, lw=2, label="正确：K = 120，限幅 12 MW")
    ax.plot(f, [pfr_target(v) for v in f], color=C_CHG, lw=2, ls="--", label="未重算：K = 100，限幅 10 MW")
    ax.set_title("故障四：扩容后 K 未重算，偏差成比例（17%）", fontsize=10.5)
    ax.set_xlabel("Hz")
    ax.legend(fontsize=8)
    ax = axes[1, 1]
    dt = 0.01
    tt = np.arange(0, 4, dt)
    tgt = np.where(tt >= 0.5, 7.0, 0.0)
    over = np.array([0.0 if (x >= 0.5 and (x % 1.0) < 0.1) else v for x, v in zip(tt, tgt)])
    y, ys = 0.0, []
    for u in over:
        y += (u - y) * (1 - math.exp(-dt / 0.1))
        ys.append(y)
    ax.plot(tt, tgt, color=C_GRID, ls="--", label="应执行")
    ax.plot(tt, ys, color=C_PURPLE, lw=2, label="AGC 每秒覆盖一次设定值")
    ax.set_title("故障六：AGC 与调频轮流写同一设定值", fontsize=10.5)
    ax.set_xlabel("s")
    ax.legend(fontsize=8, loc="lower right")
    ax = axes[1, 2]
    rows = [["一 死区类型", "参数", "偏差恒为 K·db，到限幅后消失"],
            ["二 测频不刷新", "测量", "频率曲线水平，出力与真实频率无关"],
            ["三 方向相反", "测量", "积分为负或全站增量偏小"],
            ["四 K 未重算", "参数", "偏差与频差成比例"],
            ["五 SOC 未预留", "能量", "不合格集中在 SOC 边界时段"],
            ["六 设定值覆盖", "合成", "功率随 AGC 周期出现缺口"],
            ["七 EMS 下发", "执行", "积分合格，滞后时间不合格"]]
    ax.axis("off")
    tb = ax.table(cellText=rows, colLabels=["故障", "层", "数据特征"], loc="center", cellLoc="left",
                  colWidths=[0.27, 0.11, 0.62], bbox=[0.0, 0.05, 1.0, 0.9])
    tb.auto_set_font_size(False)
    tb.set_fontsize(8.5)
    ax.set_title("特征速查", fontsize=10.5)
    manifest("ch09_faults", [base["w_actual"], min(ys[60:150])])
    save(fig, "ch09_faults")


def main():
    print("[ch06_ch09]")
    fig_frozen()
    fig_integral()
    fig_steps()
    fig_faults()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
