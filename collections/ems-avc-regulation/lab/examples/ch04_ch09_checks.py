# @AI_GENERATED
"""04~09 章：统计口径、响应时间、104 帧、状态机、结算、经济性、故障复现。

运行：python lab/examples/ch04_ch09_checks.py
"""
from _common import US0, US1
from ems_lab.avc_core import (AvcStateMachine, block_average, build_setpoint_frame, calibrate_us,
                              capacity_compensation, comm_loss_scenario,
                              is_spike, limit_cycle_sim, multi_resource_sim, opportunity_cost, pass_coef,
                              pass_rate, pcs_oversize_annual_cost, pt_ratio_reading, response_time_90,
                              svg_annual_cost)

vals = [1.010, 1.016, 1.004, 1.012, 1.015, 1.005, 1.010, 1.010, 1.016, 1.004, 1.010, 1.010]
print(f"[04] 逐点合格率 {pass_rate(vals, 1.006, 1.014):.0%}，3 点平均后 {pass_rate(block_average(vals, 3), 1.006, 1.014):.0%}")
o = multi_resource_sim(US1, US0)
print(f"[04] 全站无功 90% 响应时间 {response_time_90(o['t'], o['q_total'], 2.0, 0, -15.2):.2f} s")
print(f"[04] 尖峰判据 1.002/1.080/1.003 → {is_spike(1.002, 1.080, 1.003)}")
print("[06] 111.1 kV 设点帧:", build_setpoint_frame(0x6101, 111.1, ns=7, nr=4).hex(" ").upper())
sc = comm_loss_scenario(US1, calibrate_us(40, 0, 1.030))
print(f"[06] 通信中断场景：冻结 {sc['q'][150]:.2f}，本地自治下垂 {sc['q'][350]:.2f}（U = {sc['u'][350]:.4f}），"
      f"恢复后 {sc['q'][-1]:.2f} Mvar")
sm = AvcStateMachine()
sm.on(0); sm.meas_invalid(100, -15.2); sm.tick(220)
print("[06] 测量无效超时:", sm.log[-1])
print(f"[07] 容量补偿 {capacity_compensation(37.9, 712.8, 3.0, 1.0):,.0f} 元，合格率 98.5% 系数 {pass_coef(0.985):.2f}")
print(f"[07b] SVG ±15 Mvar 年成本 {svg_annual_cost(15)['total']:,.0f} 元，PCS 多配 5 MVA 年成本 {pcs_oversize_annual_cost(5)['total']:,.0f} 元")
print(f"[07b] 50 MVA 机会成本 {opportunity_cost(50, 15, [(50, 300), (48, 200)], 300)['cost']:,.0f} 元/年")
print(f"[09] PT 变比 1100 误配 1000：113.3 kV 读成 {pt_ratio_reading(113.3, 1100, 1000):.1f} kV")
for m, h in (("cut", 0.0), ("cut", 0.002), ("shift", 0.0)):
    print(f"[09] 死区 {m} 滞回 {h}: 60 拍内投退 {limit_cycle_sim(0.003, m, h)['toggles']} 次")
# @AI_GENERATED: end
