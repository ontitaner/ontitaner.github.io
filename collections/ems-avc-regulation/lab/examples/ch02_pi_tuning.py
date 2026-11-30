# @AI_GENERATED
"""02 章：死区、PI 逐拍、稳定性、抗饱和、P-Q 优先级。运行：python lab/examples/ch02_pi_tuning.py"""
from _common import S, US0, US1
from ems_lab.avc_core import (PIController, deadband_cut, deadband_shift, loop_sim, pcc_voltage,
                              pi_loop_eig, pq_priority, q_capability)

print("[手算 2.1] 死区 0.002 pu")
for e in (0.0015, 0.003, 0.006):
    print(f"  e = {e:.4f}: 截断型 {deadband_cut(e, 0.002):.4f}，平移型 {deadband_shift(e, 0.002):.4f}")
print("[手算 2.2] PI 逐拍（Kp=500, Ki=500, Ts=1 s）")
r = loop_sim(PIController(500, 500, 1.0, -37.7, 37.7), [lambda q: pcc_voltage(40, q, US1)] * 8, S)
for x in r:
    print(f"  k={x['k']}: U={x['u']:.5f} e={x['e']:+.5f} P={x['p']:+.2f} I={x['i']:+.2f} Q_cmd={x['q_cmd']:+.2f}")
print(f"[手算 2.3] 特征根模：Kp=500,Ki=500 → {pi_loop_eig(500, 500, S):.3f}；Kp=1500 → {pi_loop_eig(1500, 500, S):.3f}")
uo = [pcc_voltage(40, 0, US1)] * 20 + [pcc_voltage(40, 0, US0)] * 25
for name, kw in (("无抗饱和", {}), ("反算 Kb=1", {"kb": 1.0}), ("条件积分", {"freeze_on_sat": True})):
    r = loop_sim(PIController(500, 500, 1.0, -10, 10, **kw), uo, S)
    print(f"[手算 2.4] {name}: 扰动消失后 U < 1.006 的拍数 = {sum(1 for x in r[20:] if x['u'] < 1.006)}")
print(f"[手算 2.5] Q 能力：P=40 → {q_capability(40, 55):.2f}，P=50 → {q_capability(50, 55):.2f} Mvar")
for m in ("p", "q", "prop"):
    p, q = pq_priority(50, -30, 55, m)
    print(f"  {m} 优先：P={p:.2f}, Q={q:.2f}")
# @AI_GENERATED: end
