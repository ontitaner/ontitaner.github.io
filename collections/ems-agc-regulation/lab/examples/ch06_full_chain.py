# @AI_GENERATED
"""06 章：104 设点帧、目标校验、一次调频协调（A3）、状态机、投运率。

运行：python lab/examples/ch06_full_chain.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (  # noqa: E402
    AgcStateMachine, PfrAgcCoordinator, availability, build_setpoint_frame, check_104_params,
    parse_i_frame, pfr_delta_mw, reserve_adjusted_range, u_frame, validate_target,
)

f = build_setpoint_frame(0x6001, 70.0, ca=1, ns=5, nr=3)
print("[手算 6.1] C_SE_NC_1 设点 70.0 MW")
print("  " + f.hex(" ").upper())
print("  解析:", parse_i_frame(f))
con = build_setpoint_frame(0x6001, 70.0, ca=1, ns=3, nr=6, cot=7)
print("  激活确认:", con.hex(" ").upper())
print("  STARTDT_ACT:", u_frame("STARTDT_ACT").hex(" ").upper(), " TESTFR_ACT:", u_frame("TESTFR_ACT").hex(" ").upper())
print("  参数检查 t0=30 t1=15 t2=10 t3=20 k=12 w=8:", check_104_params(30, 15, 10, 20, 12, 8) or "通过")

print("[目标校验] 物理极限 ±100 MW，当前可调范围 [-100, 75] MW")
for p in (70.0, 80.0, 130.0):
    print(f"  {p:6.1f} → {validate_target(p, -100, 100, -100, 75)}")

print("[手算 6.1b] A3 一次调频增量与备用预留")
print(f"  Δf=-0.070 Hz → ΔP_pfr = {pfr_delta_mw(-0.070, 100.0, 1.85, 0.033, 10.0, 10.0):+.2f} MW")
pref = reserve_adjusted_range(-100.0, 100.0, 4.0, 4.0)
print(f"  预留 ±4 MW 后上送 AGC 范围: [{pref['p_min']:+.0f}, {pref['p_max']:+.0f}] MW")

print("[手算 6.2] A3：一次调频 +4 MW 期间收到反向 AGC 指令")
c = PfrAgcCoordinator(unlock_delay_s=10.0)
for t, cmd, dp, active in ((0, 70, 0, False), (10, 70, 4, True), (12, 65, 4, True), (16, 75, 4, True),
                           (30, 75, 0, False), (32, 72, 0, False), (41, 72, 0, False)):
    r = c.update(t, cmd, dp, active, -100, 100)
    print(f"  t={t:3d}s AGC指令={cmd:5.1f} ΔP_pfr={dp:+.1f} → 有效基点={r['p_agc_eff']:5.1f} "
          f"总目标={r['p_total']:5.1f} {'闭锁' if r['blocked'] else ''}")

print("[状态机]")
sm = AgcStateMachine()
for e in ("remote_on", "reached", "comm_lost", "cmd_valid", "reached", "fault", "reset", "cmd_valid", "reached"):
    sm.fire(e)
for old, e, new in sm.log:
    print(f"  {old} --{e}--> {new}")

print(f"[手算 6.3] 每天断链 5 次 × 30 s，月投运率 = {availability(43200, 5 * 30 * 30 / 60):.4%}")
# @AI_GENERATED: end
