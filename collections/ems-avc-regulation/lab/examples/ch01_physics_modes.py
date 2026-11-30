# @AI_GENERATED
"""01 章：电压-无功灵敏度与四种控制模式。运行：python lab/examples/ch01_physics_modes.py"""
from _common import S, US1
from ems_lab.avc_core import GRID, du_approx, pcc_voltage, q_droop, q_pf, q_to_target

print(f"[参数] R = {GRID.r_pu:.5f} pu，X = {GRID.x_pu:.5f} pu（基准 100 MVA）")
print(f"[手算 1.1] dU/dQ = {S:.6f} pu/Mvar（约 1/{1 / S:.0f}），近似式 ΔU(ΔQ=−15) = {du_approx(0, -15):+.5f} pu")
print(f"[手算 1.2] 精确潮流：V1 需要 Q = {q_to_target(40, US1, 1.010):.2f} Mvar")
print(f"[手算 1.3] P 0→50 MW：ΔU = {pcc_voltage(50, 0, US1) - pcc_voltage(0, 0, US1):+.4f} pu")
print("[手算 1.4] 四种模式在 V1 下的稳态")
print(f"  定 Q −10 Mvar: U = {pcc_voltage(40, -10, US1):.4f}")
q = q_pf(40, 0.98, True)
print(f"  定 PF 0.98(吸收): Q = {q:.2f}, U = {pcc_voltage(40, q, US1):.4f}")
q = 0.0
for _ in range(200):
    q = 0.5 * q + 0.5 * q_droop(pcc_voltage(40, q, US1), 1.010, 1000.0)
print(f"  Q-U 下垂 K=1000: Q = {q:.2f}, U = {pcc_voltage(40, q, US1):.4f}")
q = q_to_target(40, US1, 1.010)
print(f"  定电压 PI: Q = {q:.2f}, U = {pcc_voltage(40, q, US1):.4f}")
# @AI_GENERATED: end
