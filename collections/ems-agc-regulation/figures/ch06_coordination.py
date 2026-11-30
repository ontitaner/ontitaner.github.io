# @AI_GENERATED
"""06 章配图。

ch06_frame   ：A1 70 MW C_SE_NC_1 设点帧与激活确认帧的逐字节字段图。
ch06_pfr_agc ：A3 频率、一次调频增量、AGC 设点 / 有效基点 / 总目标三层联动。
ch06_states  ：一天的 AGC 状态时间线与投运率统计。
"""
from __future__ import annotations

import numpy as np
from matplotlib.patches import Rectangle

from _style import C_ACC, C_CHG, C_DIS, C_GRID, C_LIMIT, C_OK, C_PURPLE, manifest, plt, save
from ems_lab.agc_core import AgcState, AgcStateMachine, PfrAgcCoordinator, build_setpoint_frame

FIELDS = [(0, 1, "启动", "68", C_GRID), (1, 1, "长度", "18", C_GRID),
          (2, 2, "N(S)×2", "5", C_CHG), (4, 2, "N(R)×2", "3", C_CHG),
          (6, 1, "类型", "50", C_DIS), (7, 1, "VSQ", "1", C_DIS),
          (8, 2, "传送原因", "6 激活 | 源 0", C_ACC), (10, 2, "公共地址", "1", C_PURPLE),
          (12, 3, "信息对象地址", "0x006001", C_PURPLE), (15, 4, "设定值 IEEE754 小端", "70.0 MW", C_OK),
          (19, 1, "QOS", "执行", C_LIMIT)]


def draw_frame(ax, frame, y, title, highlight=()):
    hexes = frame.hex(" ").upper().split()
    for i, h in enumerate(hexes):
        fc = "#ffe9b3" if i in highlight else "white"
        ax.add_patch(Rectangle((i, y), 1, 0.8, fc=fc, ec="k", lw=0.8))
        ax.text(i + 0.5, y + 0.4, h, ha="center", va="center", fontsize=10, family="monospace")
        ax.text(i + 0.5, y + 0.95, str(i), ha="center", fontsize=7, color=C_GRID)
    ax.text(-0.3, y + 0.4, title, ha="right", va="center", fontsize=10)


def fig_frame():
    act = build_setpoint_frame(0x6001, 70.0, ca=1, ns=5, nr=3)
    con = build_setpoint_frame(0x6001, 70.0, ca=1, ns=3, nr=6, cot=7)
    diff = [i for i, (a, b) in enumerate(zip(act, con)) if a != b]
    fig, ax = plt.subplots(figsize=(15, 5.4))
    draw_frame(ax, act, 2.6, "激活（主站→场站）")
    draw_frame(ax, con, 0.4, "激活确认（场站→主站）", highlight=diff)
    for start, n, name, val, c in FIELDS:
        ax.add_patch(Rectangle((start + 0.05, 1.55), n - 0.1, 0.85, fc=c, alpha=0.25, ec=c))
        ax.text(start + n / 2, 2.12, name, ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax.text(start + n / 2, 1.78, val, ha="center", va="center", fontsize=7.8)
    ax.annotate("APCI（6 字节）", xy=(3, 3.75), ha="center", fontsize=9.5)
    ax.annotate("ASDU（14 字节）", xy=(13, 3.75), ha="center", fontsize=9.5)
    ax.plot([0, 6], [3.65, 3.65], color=C_GRID)
    ax.plot([6, 20], [3.65, 3.65], color=C_DIS)
    ax.text(20.3, 1.0, "黄色：确认帧与激活帧不同的字节\n控制域（双方各自的序号）+ 传送原因 06→07\n否定确认时传送原因为 0x47",
            fontsize=9, va="center")
    ax.text(20.3, 3.0, "70.0 = 1.09375 × 2^6\n指数 127+6 = 0x85，尾数 0.00011(二进制)\n→ 0x428C0000 → 小端 00 00 8C 42",
            fontsize=9, va="center")
    ax.text(10, 0.05, "类型 50 = C_SE_NC_1 短浮点设点；VSQ = 1 个信息对象；QOS bit7 S/E = 0 表示直接执行",
            ha="center", fontsize=8.5, color=C_GRID)
    ax.set_xlim(-6.5, 27)
    ax.set_ylim(-0.1, 4.1)
    ax.axis("off")
    ax.set_title("A1：70 MW 短浮点设点（类型 50）的报文结构", fontsize=11.5)
    manifest("ch06_frame", list(act) + list(con))
    save(fig, "ch06_frame")


EVENTS = [(0, 70, 0, False), (10, 70, 4, True), (12, 65, 4, True), (16, 75, 4, True),
          (30, 75, 0, False), (32, 72, 0, False), (41, 72, 0, False)]


def fig_pfr_agc():
    c = PfrAgcCoordinator(unlock_delay_s=10.0)
    ts, cmd, base, total, blocked, dps = [], [], [], [], [], []
    for t, p, dp, act in EVENTS:
        r = c.update(t, p, dp, act, -100, 100)
        ts.append(t); cmd.append(p); base.append(r["p_agc_eff"]); total.append(r["p_total"])
        blocked.append(r["blocked"]); dps.append(dp)
    te = ts + [50]
    fig, axes = plt.subplots(3, 1, figsize=(12, 8.6), sharex=True, gridspec_kw={"height_ratios": [1, 0.8, 2.2]})
    tf = np.linspace(0, 50, 501)
    f = 50 - 0.07 * (tf > 9.5) * np.clip((tf - 9.5) / 0.5, 0, 1) + 0.045 * np.clip((tf - 20) / 10, 0, 1) * (tf > 20)
    f = np.where(tf > 30, 50 - 0.025 + 0.015 * np.clip((tf - 30) / 15, 0, 1), f)
    ax = axes[0]
    ax.plot(tf, f, color=C_CHG, lw=2)
    ax.axhspan(50 - 0.033, 50 + 0.033, color=C_OK, alpha=0.12)
    ax.text(49, 50.02, "一次调频死区 ±0.033 Hz `[示意]`".replace("`", ""), ha="right", fontsize=8.5, color=C_OK)
    ax.set_ylabel("频率 (Hz)")
    ax.set_ylim(49.9, 50.05)
    ax.set_title("A3：一次调频动作期间的 AGC 设点处理（反向闭锁、同向叠加、延时解锁）", fontsize=11.5)
    ax = axes[1]
    ax.step(te, dps + [dps[-1]], where="post", color=C_DIS, lw=2)
    ax.set_ylabel("ΔP_pfr (MW)")
    ax.set_ylim(-1, 6)
    ax = axes[2]
    ax.step(te, cmd + [cmd[-1]], where="post", color=C_GRID, ls="--", label="主站 AGC 设点")
    ax.step(te, base + [base[-1]], where="post", color=C_ACC, lw=2, label="有效 AGC 基点 P_agc_eff")
    ax.step(te, total + [total[-1]], where="post", color=C_DIS, lw=2.4, label="总目标 = 基点 + ΔP_pfr")
    for t, b, v, cm in zip(ts, blocked, total, cmd):
        if b:
            ax.annotate(f"设点 {cm} 与 ΔP_pfr 反向 → 闭锁", xy=(t, cm), xytext=(t + 1, cm - 2.8), fontsize=8.5,
                        color=C_LIMIT, arrowprops=dict(arrowstyle="->", color=C_LIMIT))
    ax.annotate("同向设点 75 → 正常更新，总目标 79", xy=(16, 79), xytext=(18, 81.5), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color=C_GRID))
    ax.annotate("延时结束，接受 72", xy=(41, 72), xytext=(42.5, 69), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color=C_GRID))
    ax.set_ylabel("有功 (MW)")
    ax.set_ylim(60, 84)
    ax.set_xlabel("时间 (s)")
    ax.legend(loc="upper right", fontsize=9)
    for a in axes:
        a.axvspan(10, 30, color=C_DIS, alpha=0.06)
        a.axvspan(30, 40, color=C_ACC, alpha=0.10)
    axes[2].text(20, 60.8, "一次调频动作", ha="center", fontsize=9, color=C_DIS)
    axes[2].text(35, 60.8, "解锁延时 10 s", ha="center", fontsize=9, color=C_ACC)
    axes[2].set_xlim(0, 50)
    manifest("ch06_pfr_agc", cmd + base + total)
    save(fig, "ch06_pfr_agc")


DAY = [(0.0, "remote_on"), (0.02, "reached"), (3.2, "comm_lost"), (3.21, "cmd_valid"), (3.215, "reached"),
       (9.0, "fault"), (9.33, "reset"), (9.335, "cmd_valid"), (9.34, "reached"),
       (14.0, "comm_lost"), (14.083, "long_loss"), (14.3, "remote_on"), (14.32, "reached"),
       (18.5, "comm_lost"), (18.51, "cmd_valid"), (18.515, "reached")]
SCOL = {AgcState.ON: C_OK, AgcState.RECOVER: C_ACC, AgcState.SUSPEND: C_CHG,
        AgcState.BLOCK: C_LIMIT, AgcState.OFF: C_GRID}


def fig_states():
    sm = AgcStateMachine()
    spans, t_prev, st_prev = [], 0.0, sm.state
    for t, e in DAY:
        spans.append((t_prev, t, st_prev))
        sm.fire(e)
        t_prev, st_prev = t, sm.state
    spans.append((t_prev, 24.0, st_prev))
    dur = {s: 0.0 for s in AgcState}
    for a, b, s in spans:
        dur[s] += b - a
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 3.8), gridspec_kw={"width_ratios": [3, 1]})
    for a, b, s in spans:
        ax.barh(0, max(b - a, 0.02), left=a, color=SCOL[s], height=0.6)
    for t, lab in ((3.2, "短时断链 36 s"), (9.0, "PCS 故障闭锁 20 min"), (14.0, "通道中断 > 300 s\n→ 退出"),
                   (18.5, "冗余切换 36 s")):
        ax.annotate(lab, xy=(t, 0.3), xytext=(t, 0.75), ha="center", fontsize=8.5,
                    arrowprops=dict(arrowstyle="->", color=C_GRID))
    ax.set_xlim(0, 24)
    ax.set_ylim(-0.6, 1.25)
    ax.set_yticks([])
    ax.set_xlabel("时间 (h)")
    ax.set_title("一天的 AGC 状态时间线（教学示例）", fontsize=11)
    for s in AgcState:
        ax.barh(-10, 0, color=SCOL[s], label=s.value)
    ax.legend(ncol=5, fontsize=8.5, loc="lower center", bbox_to_anchor=(0.5, -0.02))
    mins = [dur[s] * 60 for s in AgcState]
    avail = (dur[AgcState.ON] + dur[AgcState.RECOVER]) / 24
    others = [s for s in AgcState if s != AgcState.ON]
    ax2.barh([s.value for s in others], [dur[s] * 60 for s in others], color=[SCOL[s] for s in others])
    for i, s in enumerate(others):
        ax2.text(dur[s] * 60 + 0.4, i, f"{dur[s] * 60:.1f} min", va="center", fontsize=9)
    ax2.set_xlim(0, 26)
    ax2.set_xlabel("min")
    ax2.set_title(f"投入 {dur[AgcState.ON] * 60:.0f} min，其余状态如下\n"
                  f"当日投运率 = (投入 + 恢复过渡) / 24 h = {avail:.2%}", fontsize=10)
    manifest("ch06_states", [round(m, 2) for m in mins] + [round(avail, 6)])
    save(fig, "ch06_states")


def main():
    print("[ch06_coordination]")
    fig_frame()
    fig_pfr_agc()
    fig_states()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
