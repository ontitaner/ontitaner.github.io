# @AI_GENERATED
"""06 章配图（学术风格）。

ch06_apdu    ：IEC 104 APDU/APCI/ASDU 结构总图（I 帧、控制域与 ASDU 字段）。
ch06_frame   ：A1 70 MW C_SE_NC_1 设点帧与激活确认帧的逐字节对照。
ch06_pfr_agc ：A3 频率、一次调频增量、AGC 设点 / 有效基点 / 总目标三层联动。
ch06_states  ：一天的 AGC 状态时间线与累计投运率。
"""
from __future__ import annotations

import numpy as np
from matplotlib.patches import Rectangle

from _style import (A_ACCENT, A_GOOD, A_GRID, A_INK, A_MUTED, A_NEG, A_POS,
                    A_SERIES, A_WARN, academic, manifest, plt, save)
from ems_lab.agc_core import AgcState, AgcStateMachine, PfrAgcCoordinator, build_setpoint_frame


@academic
def fig_apdu():
    fig, ax = plt.subplots(figsize=(13.8, 5.7))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.04)
    ax.set_xlim(0, 20)
    ax.set_ylim(-0.2, 5.1)
    ax.axis("off")
    ax.set_title("IEC 60870-5-104 报文结构：APDU = APCI + ASDU（以 I 帧为例）",
                 fontsize=11.0, color=A_INK)

    def seg(x0, x1, y0, y1, fc, label, sub="", fs=8.2, ec="#333333", alpha=0.30):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=fc, edgecolor=ec,
                               lw=0.7, alpha=alpha, zorder=2))
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="none", edgecolor=ec,
                               lw=0.7, zorder=3))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + (0.10 if sub else 0), label,
                ha="center", va="center", fontsize=fs, color=A_INK, zorder=4)
        if sub:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 - 0.19, sub, ha="center", va="center",
                    fontsize=fs - 1.1, color=A_MUTED, zorder=4)

    # 1) APDU 顶层
    y0, y1 = 3.95, 4.75
    seg(0, 1, y0, y1, A_SERIES[4], "68", "启动")
    seg(1, 2, y0, y1, A_SERIES[4], "长度", "1 B")
    seg(2, 6, y0, y1, A_NEG, "控制域", "4 B")
    seg(6, 20, y0, y1, A_POS, "ASDU", "长度随类型变化")
    ax.plot([0, 6], [4.88, 4.88], color="#333333", lw=0.8)
    ax.plot([0, 0], [4.84, 4.88], color="#333333", lw=0.8)
    ax.plot([6, 6], [4.84, 4.88], color="#333333", lw=0.8)
    ax.text(3, 4.96, "APCI（6 字节）", ha="center", va="bottom", fontsize=8.5, color=A_INK)
    ax.plot([6, 20], [4.88, 4.88], color="#333333", lw=0.8)
    ax.plot([20, 20], [4.84, 4.88], color="#333333", lw=0.8)
    ax.text(13, 4.96, "ASDU（类型 50 时 14 字节，APDU 总长 20 字节）", ha="center", va="bottom",
            fontsize=8.5, color=A_INK)
    ax.text(0.0, 3.70, "长度字段 = 控制域 4 字节 + ASDU 字节数（本例 4 + 14 = 18 = 0x12），最大 253；"
                       "启动字符固定 0x68。", ha="left", va="center", fontsize=8.2, color=A_MUTED)

    # 2) 控制域展开
    yc0, yc1 = 2.10, 2.85
    ax.text(0.0, 3.25, "I 帧控制域（小端）：发送序号 N(S) × 2 占前 2 字节，接收序号 N(R) × 2 占后 2 字节",
            ha="left", va="center", fontsize=8.6, color=A_INK)
    seg(0, 4, yc0, yc1, A_NEG, "N(S) × 2（2 B）", "0A 00 → N(S) = 5", alpha=0.24)
    seg(4, 8, yc0, yc1, A_ACCENT, "N(R) × 2（2 B）", "06 00 → N(R) = 3", alpha=0.24)
    seg(8.6, 20, yc0, yc1, A_SERIES[4], "S 帧：0x01 00 ...（只确认，无 ASDU）；U 帧：0x07/0x0B/0x13/0x23/0x43/0x83 ...",
        "U 帧用于 STARTDT / STOPDT / TESTFR，控制域 4 字节全为功能码", fs=7.8, alpha=0.18)
    ax.text(0.0, 1.82,
            "序号从 STARTDT 建立后的 0 开始，每发一个 I 帧 N(S) 加 1；N(R) = 期望收到的下一个 N(S)，收到对端 N(S) 后置为 N(S)+1。",
            ha="left", va="center", fontsize=8.1, color=A_MUTED)

    # 3) ASDU 展开
    ya0, ya1 = 0.35, 1.12
    ax.text(0.0, 1.45, "ASDU 展开（C_SE_NC_1，短浮点设点）", ha="left", va="center",
            fontsize=8.6, color=A_INK)
    seg(0, 1.2, ya0, ya1, A_POS, "类型", "50 / 0x32", fs=7.8)
    seg(1.2, 2.4, ya0, ya1, A_POS, "VSQ", "1 个对象", fs=7.8)
    seg(2.4, 4.8, ya0, ya1, A_WARN, "传送原因", "2 B；6 激活", fs=7.8)
    seg(4.8, 7.2, ya0, ya1, A_ACCENT, "公共地址", "2 B", fs=7.8)
    seg(7.2, 10.4, ya0, ya1, A_ACCENT, "信息对象地址", "3 B；点号", fs=7.8)
    seg(10.4, 15.6, ya0, ya1, A_GOOD, "设定值", "4 B；IEEE 754 小端", fs=7.8)
    seg(15.6, 20.0, ya0, ya1, A_GRID, "QOS", "1 B；执行/选择", fs=7.8)
    ax.text(0.0, 0.05,
            "ASDU 共 14 字节 = 类型 1 + VSQ 1 + 传送原因 2 + 公共地址 2 + 信息对象地址 3 + 设定值 4 + QOS 1",
            ha="left", va="center", fontsize=8.0, color=A_MUTED)

    manifest("ch06_apdu", [68, 6, 4, 14, 18, 10, 6, 50, 5, 3])
    save(fig, "ch06_apdu", tight=False)


FIELDS = [(0, 1, "启动", "68", A_GRID), (1, 1, "长度", "18", A_GRID),
          (2, 2, "N(S)×2", "10 → 5", A_NEG), (4, 2, "N(R)×2", "6 → 3", A_NEG),
          (6, 1, "类型", "50", A_POS), (7, 1, "VSQ", "1", A_POS),
          (8, 2, "传送原因", "6 激活", A_WARN), (10, 2, "公共地址", "1", A_ACCENT),
          (12, 3, "信息对象地址", "0x006001", A_ACCENT),
          (15, 4, "设定值 IEEE 754 小端", "70.0 MW", A_GOOD), (19, 1, "QOS", "执行", A_GRID)]


def draw_frame(ax, frame, y, title, highlight=()):
    hexes = frame.hex(" ").upper().split()
    for i, h in enumerate(hexes):
        fc = "#F3E3C3" if i in highlight else "white"
        ax.add_patch(Rectangle((i, y), 1, 0.74, fc=fc, ec="#333333", lw=0.7))
        ax.text(i + 0.5, y + 0.37, h, ha="center", va="center", fontsize=8.6,
                family="monospace", color=A_INK)
        ax.text(i + 0.5, y + 0.89, str(i), ha="center", fontsize=6.4, color=A_MUTED)
    ax.text(-0.3, y + 0.37, title, ha="right", va="center", fontsize=8.8, color=A_INK)


@academic
def fig_frame():
    act = build_setpoint_frame(0x6001, 70.0, ca=1, ns=5, nr=3)
    con = build_setpoint_frame(0x6001, 70.0, ca=1, ns=3, nr=6, cot=7)
    diff = [i for i, (a, b) in enumerate(zip(act, con)) if a != b]
    fig, ax = plt.subplots(figsize=(14.8, 5.2))
    fig.subplots_adjust(left=0.11, right=0.985, top=0.88, bottom=0.06)
    draw_frame(ax, act, 2.45, "激活帧（主站→场站）")
    draw_frame(ax, con, 0.55, "确认帧（场站→主站）", highlight=diff)
    y = 1.48
    for start, n, name, val, c in FIELDS:
        ax.add_patch(Rectangle((start + 0.05, y), n - 0.1, 0.70, fc=c, alpha=0.18,
                               ec=c, lw=0.6))
        ax.text(start + n / 2, y + 0.47, name, ha="center", va="center",
                fontsize=7.0, color=A_INK)
        ax.text(start + n / 2, y + 0.19, val, ha="center", va="center",
                fontsize=6.8, color=A_MUTED)
    ax.plot([0, 6], [3.42, 3.42], color="#333333", lw=0.7)
    ax.text(3, 3.48, "APCI（6 字节）", ha="center", va="bottom", fontsize=8.4, color=A_INK)
    ax.plot([6, 20], [3.42, 3.42], color=A_POS, lw=0.7)
    ax.text(13, 3.48, "ASDU（14 字节）", ha="center", va="bottom", fontsize=8.4, color=A_INK)
    ax.text(20.5, 2.78,
            "黄色 = 激活帧与确认帧不同的字节\n"
            "控制域各自序号：0A 00 06 00 → 06 00 0C 00\n"
            "传送原因：06 激活 → 07 激活确认",
            fontsize=7.6, va="center", color=A_INK, linespacing=1.5)
    ax.text(20.5, 1.55,
            "序号解码：0x000A=10 → N(S)=5\n"
            "0x0006=6 → N(R)=3\n"
            "确认帧：N(S)=3，N(R)=6（期望收到 5+1）",
            fontsize=7.6, va="center", color=A_INK, linespacing=1.5)
    ax.text(20.5, 0.55,
            "70.0 = 1.09375 × 2^6\n指数 127+6=133=0x85\n尾数 0.09375=0.00011(2)\n"
            "→ 0x428C0000 → 小端 00 00 8C 42",
            fontsize=7.4, va="center", color=A_INK, linespacing=1.45)
    ax.text(10, -0.12,
            "类型 50 = C_SE_NC_1；VSQ = 1 个信息对象；QOS bit7 S/E = 0 表示直接执行；拒绝时传送原因字节为 0x47",
            ha="center", fontsize=7.4, color=A_MUTED)
    ax.set_xlim(-5.8, 30.5)
    ax.set_ylim(-0.35, 3.85)
    ax.axis("off")
    ax.set_title("A1：70 MW 短浮点设点帧与激活确认帧（16 进制，逐字节）",
                 fontsize=10.8, color=A_INK)
    manifest("ch06_frame", list(act) + list(con))
    save(fig, "ch06_frame", tight=False)


EVENTS = [(0, 70, 0, False), (10, 70, 4, True), (12, 65, 4, True), (16, 75, 4, True),
          (30, 75, 0, False), (32, 72, 0, False), (41, 72, 0, False)]


@academic
def fig_pfr_agc():
    c = PfrAgcCoordinator(unlock_delay_s=10.0)
    ts, cmd, base, total, blocked, dps = [], [], [], [], [], []
    for t, p, dp, act in EVENTS:
        r = c.update(t, p, dp, act, -100, 100)
        ts.append(t); cmd.append(p); base.append(r["p_agc_eff"]); total.append(r["p_total"])
        blocked.append(r["blocked"]); dps.append(dp)
    te = ts + [50]
    fig, axes = plt.subplots(3, 1, figsize=(11.2, 7.8), sharex=True,
                             gridspec_kw={"height_ratios": [1.0, 0.72, 2.1]})
    fig.subplots_adjust(left=0.09, right=0.97, top=0.90, bottom=0.09, hspace=0.14)
    tf = np.linspace(0, 50, 501)
    f = 50 - 0.07 * (tf > 9.5) * np.clip((tf - 9.5) / 0.5, 0, 1) \
        + 0.045 * np.clip((tf - 20) / 10, 0, 1) * (tf > 20)
    f = np.where(tf > 30, 50 - 0.025 + 0.015 * np.clip((tf - 30) / 15, 0, 1), f)
    ax = axes[0]
    ax.plot(tf, f, color=A_NEG, lw=1.7)
    ax.axhspan(50 - 0.033, 50 + 0.033, color=A_GOOD, alpha=0.10)
    ax.text(49, 50.012, "一次调频死区 ±0.033 Hz（示意）", ha="right", fontsize=7.8, color=A_GOOD)
    ax.set_ylabel("频率（Hz）")
    ax.set_ylim(49.90, 50.045)
    ax.set_title("(a) 频率越出死区，触发一次调频动作", loc="left", fontsize=9.8)

    ax = axes[1]
    ax.step(te, dps + [dps[-1]], where="post", color=A_POS, lw=1.7)
    ax.set_ylabel("ΔP_pfr（MW）")
    ax.set_ylim(-1, 6)
    ax.set_title("(b) 一次调频增量 ΔP_pfr", loc="left", fontsize=9.8)

    ax = axes[2]
    ax.step(te, cmd + [cmd[-1]], where="post", color=A_GRID, ls="--", lw=1.2,
            label="主站 AGC 设点")
    ax.step(te, base + [base[-1]], where="post", color=A_WARN, lw=1.7,
            label="有效 AGC 基点 P_agc_eff")
    ax.step(te, total + [total[-1]], where="post", color=A_POS, lw=1.9,
            label="总目标 = 基点 + ΔP_pfr")
    for t, b, v, cm in zip(ts, blocked, total, cmd):
        if b:
            ax.annotate(f"设点 {cm} 反向 → 闭锁", xy=(t, cm),
                        xytext=(t + 1.5, cm - 2.6), fontsize=7.4, color=A_POS,
                        arrowprops=dict(arrowstyle="->", color=A_POS, lw=0.7),
                        bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.8))
    ax.annotate("同向设点 75 → 更新，总目标 79", xy=(16, 79), xytext=(18.0, 81.4),
                fontsize=7.4, color=A_INK,
                arrowprops=dict(arrowstyle="->", color=A_INK, lw=0.7))
    ax.annotate("延时满 10 s，接受 72", xy=(41, 72), xytext=(41.5, 67.4),
                fontsize=7.4, color=A_INK,
                arrowprops=dict(arrowstyle="->", color=A_INK, lw=0.7))
    ax.set_ylabel("有功（MW）")
    ax.set_ylim(60.5, 84)
    ax.set_xlabel("时间（s）")
    ax.set_title("(c) 主站设点、有效基点与总目标", loc="left", fontsize=9.8)
    ax.legend(loc="upper right", fontsize=7.8)
    for a in axes:
        a.axvspan(10, 30, color=A_POS, alpha=0.05)
        a.axvspan(30, 40, color=A_WARN, alpha=0.08)
    axes[2].text(20, 61.8, "一次调频动作", ha="center", fontsize=7.5, color=A_POS)
    axes[2].text(35, 61.8, "解锁延时 10 s", ha="center", fontsize=7.5, color=A_WARN)
    axes[2].set_xlim(0, 50)
    manifest("ch06_pfr_agc", cmd + base + total)
    save(fig, "ch06_pfr_agc", tight=False)


DAY = [(0.0, "remote_on"), (0.02, "reached"), (3.2, "comm_lost"), (3.21, "cmd_valid"),
       (3.215, "reached"), (9.0, "fault"), (9.33, "reset"), (9.335, "cmd_valid"),
       (9.34, "reached"), (14.0, "comm_lost"), (14.083, "long_loss"), (14.3, "remote_on"),
       (14.32, "reached"), (18.5, "comm_lost"), (18.51, "cmd_valid"), (18.515, "reached")]
SCOL = {AgcState.ON: A_GOOD, AgcState.RECOVER: A_WARN, AgcState.SUSPEND: A_NEG,
        AgcState.BLOCK: A_POS, AgcState.OFF: "#999999"}


@academic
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
    avail = (dur[AgcState.ON] + dur[AgcState.RECOVER]) / 24
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12.8, 5.4), sharex=True,
                                  gridspec_kw={"height_ratios": [0.85, 1.35]})
    fig.subplots_adjust(left=0.07, right=0.98, top=0.90, bottom=0.15, hspace=0.10)
    for a, b, s in spans:
        ax.barh(0, max(b - a, 0.02), left=a, color=SCOL[s], height=0.36, edgecolor="none")
    ax.set_xlim(0, 24)
    ax.set_ylim(-1.65, 0.88)
    ax.set_yticks([])
    ax.set_title("(a) 一天的 AGC 状态时间线（教学示例）", loc="left", fontsize=10.2)
    ann = [(3.2, "03:12 短时断链\n36 s", 0.50, 0.35, "up"),
           (9.0, "09:00 PCS 故障闭锁\n约 20 min", 0.50, 0.35, "up"),
           (14.0, "14:00 通道中断\n5 min 后退出，13 min 后重投", -0.42, 0.0, "down"),
           (18.5, "18:30 冗余切换\n36 s", 0.50, 0.35, "up")]
    for x, lab, yy, tx, va in ann:
        ax.annotate(lab, xy=(x, 0.18 if va == "up" else -0.18),
                    xytext=(x + tx, yy), ha="center",
                    va="bottom" if va == "up" else "top",
                    fontsize=7.3, color=A_INK,
                    arrowprops=dict(arrowstyle="->", color="#555555", lw=0.6))
    for s in AgcState:
        ax.barh(-10, 0, color=SCOL[s], label=s.value)
    ax.legend(ncol=5, fontsize=7.8, loc="lower center", bbox_to_anchor=(0.5, -0.06),
              handlelength=1.4, columnspacing=1.4)
    ax.grid(axis="y", visible=False)

    ts = np.array([0.0] + [x for a, b, s in spans for x in (a, b) if a > 0])
    ts = np.unique(np.r_[0.0, [b for _, b, _ in spans]])
    run = []
    av = 0.0
    for i, (a, b, s) in enumerate(spans):
        if s in (AgcState.ON, AgcState.RECOVER):
            av += (b - a)
        run.append(av)
    xs, ys = [0.0], [0.0]
    for (a, b, s) in spans:
        if b <= a:
            continue
        acc = sum(dur_ for a0, b0, s0 in spans[:spans.index((a, b, s))]
                  for dur_ in [(b0 - a0) if s0 in (AgcState.ON, AgcState.RECOVER) else 0.0])
        xs.append(b)
        ys.append((acc + ((b - a) if s in (AgcState.ON, AgcState.RECOVER) else 0.0)) / b * 100)
    ax2.step(xs, ys, where="post", color=A_GOOD, lw=1.6)
    ax2.axhline(98, color=A_POS, ls="--", lw=0.9)
    ax2.text(23.8, 98.15, "月度门槛 98%", ha="right", va="bottom", fontsize=7.4, color=A_POS)
    ax2.scatter([24.0], [avail * 100], s=22, color=A_GOOD, zorder=5)
    ax2.text(23.8, 100.6,
             f"当日投运率 = {avail:.2%}（不可用约 {round((1 - avail) * 1440)} min）",
             ha="right", va="top", fontsize=7.8, color=A_INK)
    ax2.set_xlim(0, 24)
    ax2.set_ylim(76, 102)
    ax2.set_xticks([0, 4, 8, 12, 16, 20, 24])
    ax2.set_xlabel("时间（h）")
    ax2.set_ylabel("累计投运率（%）")
    ax2.set_title("(b) 累计投运率：只有暂停、闭锁、退出会拉低曲线", loc="left", fontsize=10.2)
    ax2.text(0.4, 77.2,
             f"各状态时长：投入 {dur[AgcState.ON] * 60:.1f} min，恢复过渡 {dur[AgcState.RECOVER] * 60:.1f} min，"
             f"暂停 {dur[AgcState.SUSPEND] * 60:.1f} min，闭锁 {dur[AgcState.BLOCK] * 60:.1f} min，"
             f"退出 {dur[AgcState.OFF] * 60:.1f} min",
             fontsize=7.3, color=A_MUTED)
    manifest("ch06_states", [round(dur[s] * 60, 2) for s in AgcState] + [round(avail, 6)])
    save(fig, "ch06_states", tight=False)


def main():
    print("[ch06_coordination]")
    fig_apdu()
    fig_frame()
    fig_pfr_agc()
    fig_states()


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
