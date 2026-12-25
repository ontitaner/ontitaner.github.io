# @AI_GENERATED
"""09 章：四个故障的定量复现。运行：python lab/examples/ch09_diagnostics.py"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (  # noqa: E402
    Unit, accept_target, allocate, analyze_segment, availability, region_indices, simulate_step,
)

print("[故障一] 指令死区 2 MW，主站下发 1 MW 步长")
tgt, ignored = 50.0, 0
for p in (51.0, 52.0, 53.0, 54.0):
    if accept_target(p, tgt, 2.0):
        tgt = p
    else:
        ignored += 1
print(f"  4 条指令中忽略 {ignored} 条；被忽略段未响应（K2=0，该段 Kp=0）；"
      f"设点与有效目标差 1 MW = 允许偏差")

a = availability(43200, 600 + 240 + 30)
print(f"[故障二] 光纤中断 10 h + PCS 闭锁 4 h + 30 次重连各 1 min → 投运率 {a:.4%}（要求 98%）")

units = [Unit(f"U{i}", 0.88, 10.0) for i in range(1, 5)]
r = allocate(units, -60.0)
print(f"[故障三] SOC 88% 时下调到 −60 MW：缺口 {r['shortfall']:.1f} MW")

raw_scaled = 700
print(f"[故障五] 标度化设点 {raw_scaled}（系数 0.1 MW）被当作 MW → 目标 {raw_scaled} MW，被物理极限拒绝")
print(f"  正确解析 = {raw_scaled * 0.1:.1f} MW；短浮点 70.0 的字节 = {struct.pack('<f', 70.0).hex(' ').upper()}")
print(f"  错法 B：主站按工程值发 raw=70，EMS 再乘 0.1 → {70 * 0.1:.1f} MW，会被执行（不报错）")

ok = region_indices(analyze_segment(simulate_step(40.0, 70.0), 0.0, 40.0, 70.0))["Kp"]
slow = region_indices(analyze_segment(simulate_step(40.0, 70.0, ramp_mw_s=0.8), 0.0, 40.0, 70.0))["Kp"]
print(f"[限速瓶颈] 有效速率 0.8 MW/s 时 Kp={slow:.4f}，修复到 2.0 MW/s 后 Kp={ok:.4f}")
# @AI_GENERATED: end
