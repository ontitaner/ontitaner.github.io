# @AI_GENERATED
"""09b 章：十个工程判断偏差案例的定量复现。

运行：python lab/examples/ch09b_deviation_cases.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (  # noqa: E402
    A0_AREA_OTHER, A0_AREA_SELF, PfrAgcCoordinator, Unit, accept_target, ace,
    allocate, allocate_absolute, analyze_segment, availability, circulation_mw,
    kp_combine, month_economics, moving_average, region_indices, simulate_step,
    soc_allocation_sim, two_area_event,
)

ETA = 0.88 ** 0.5

print("[案例一] 区域控制偏差的构成")
beta_self = A0_AREA_SELF["d_mw_per_hz"] + A0_AREA_SELF["k_droop_mw_per_hz"]
beta_other = A0_AREA_OTHER["d_mw_per_hz"] + A0_AREA_OTHER["k_droop_mw_per_hz"]
for label in ("本区故障", "邻区故障"):
    df, tie = two_area_event(beta_self, beta_other, 600, label == "本区故障")
    ace_mw = ace(tie, beta_self, df)
    print(f"  {label}：Δf={df:.2f} Hz，ΔP_tie={tie:+.1f} MW，ACE={round(ace_mw, 6):g} MW")

print("[案例二] K1 的收益边界")
a1 = region_indices(analyze_segment(simulate_step(40.0, 70.0), 0.0, 40.0, 70.0))
print(f"  K1=1.0 时 Kp={kp_combine(1.0, a1['K2'], a1['K3']):.4f}；"
      f"K1={a1['K1']:.1f} 时 Kp={a1['Kp']:.4f}")

print("[案例三] 死区过大导致设点被忽略")
tgt, ignored = 50.0, 0
for p in (51.0, 52.0, 53.0, 54.0):
    if accept_target(p, tgt, 2.0):
        tgt = p
    else:
        ignored += 1
print(f"  4 条 1 MW 步长设点中忽略 {ignored} 条；有效目标 50→52→54 MW；"
      f"被忽略段未响应，Kp=0")

print("[案例四] 一次调频与 AGC 协调（A3）")
coord = PfrAgcCoordinator(unlock_delay_s=10.0)
events = [(0, 70, 0, False), (10, 70, 4, True), (12, 65, 4, True), (16, 75, 4, True),
          (30, 75, 0, False), (32, 72, 0, False), (41, 72, 0, False)]
for t, cmd, pfr, active in events:
    r = coord.update(t, cmd, pfr, active, -100, 100)
    tag = "闭锁" if r["blocked"] else "接受"
    print(f"  t={t:2d}s 设点 {cmd} MW，ΔP_pfr={pfr:+d} MW → {tag}，总目标 {r['p_total']:.0f} MW")
print("  若 t=12s 直接相加：65 + 4 = 69 MW，低于动作前 70 MW")

print("[案例五] SOC 偏高时的下调能力")
r5 = allocate([Unit(f"U{i}", 0.88, 10.0) for i in range(1, 5)], -60.0)
print(f"  SOC 88%、当前 +40 MW、主站 −60 MW：可下调 56 MW，缺口 {r5['shortfall']:.0f} MW")

print("[案例六] SOC 均衡与环流")
socs0 = [0.60, 0.55, 0.40, 0.15]
for scheme in ("incremental", "absolute"):
    us = [Unit(f"U{i + 1}", s, 0.0) for i, s in enumerate(socs0)]
    for p in (5.0, -3.0):
        r6 = allocate_absolute(us, p, "soc") if scheme == "absolute" else allocate(us, p, "soc")
        for u in us:
            q = r6["setpoints"][u.name]
            de = (-q / ETA * 0.1) if q > 0 else (-q * ETA * 0.1)
            u.soc = max(0.0, min(1.0, u.soc + de / u.e_mwh))
            u.p_mw = q
    print(f"  第 2 段 −3 MW（{scheme}）：环流 {circulation_mw(r6['setpoints']):.2f} MW")
print("  M1 三种实现：")
for scheme, mode, label in (("incremental", "available", "增量+可调空间"),
                            ("incremental", "soc", "增量+可用能量"),
                            ("absolute", "soc", "全量+可用能量")):
    r6 = soc_allocation_sim([0.60, 0.55, 0.40, 0.15], [5.0, -3.0, 7.0, -9.0] * 60,
                            0.1, mode, scheme)
    spread = (max(h[-1] for h in r6["soc"].values()) - min(h[-1] for h in r6["soc"].values())) * 100
    circ = sum(r6["circulation"]) / len(r6["circulation"])
    print(f"    {label}：末端极差 {spread:.1f} 点，平均环流 {circ:.2f} MW")

print("[案例七] 链路状态与投运率")
print(f"  故障月 870 min 不可用：投运率 {availability(43200, 870):.2%}，"
      f"要求 98%；整改后 270 min：{availability(43200, 270):.2%}")

print("[案例八] 复算口径与数据粒度")
tr = simulate_step(40.0, 70.0, t_end_s=130.0)
avg = moving_average(tr, 60.0)
s0 = analyze_segment(tr, 0.0, 40.0, 70.0)
s1 = analyze_segment(avg, 0.0, 40.0, 70.0)
k0, k1 = region_indices(s0), region_indices(s1)
print(f"  秒级：K1={k0['K1']:.3f}，Kp={k0['Kp']:.4f}；"
      f"60 s 均值：K1={k1['K1']:.3f}，Kp={k1['Kp']:.4f}")

print("[案例九] M1 月度损益")
m = month_economics()
print(f"  月 D={m['d_day']*30:.0f} MW，Kp={m['kp']:.4f}，里程补偿 {m['revenue']:.0f} 元/月")
print(f"  折损 {m['degradation']:.0f} 元/月，损耗电费 {m['loss_cost']:.0f} 元/月，"
      f"净收益 {m['net']:.0f} 元/月，盈亏平衡价 {m['breakeven_price']:.2f} 元/MW")

print("[案例十] 过零停顿对 K1 的影响")
for pause in (0.0, 1.0, 2.0):
    t10 = simulate_step(10.0, -10.0, t_end_s=40.0, zero_pause_s=pause)
    k10 = region_indices(analyze_segment(t10, 0.0, 10.0, -10.0))
    print(f"  停顿 {pause:.0f} s：K1={k10['K1']:.2f}，Kp={k10['Kp']:.4f}")
# @AI_GENERATED: end
