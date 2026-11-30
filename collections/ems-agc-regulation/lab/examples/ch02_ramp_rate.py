# @AI_GENERATED
"""02 章：限速链瓶颈、A1 爬坡时间、指令死区。运行：python lab/examples/ch02_ramp_rate.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (  # noqa: E402
    accept_target, deadband_upper_limit, pn_per_min_to_mw_s, ramp_chain, ramp_time_s,
)

v_n = pn_per_min_to_mw_s(1.0)
print(f"[手算 2.1] v_N = 1.0 Pn/min = {v_n:.3f} MW/s，留 20% 余量的目标 = {v_n * 1.2:.2f} MW/s")
steps = [
    ("现场配置", {"PCS 斜率参数": 0.8, "EMS 安全限速": 1.0, "分配模块": 1.2}),
    ("修 PCS 后", {"PCS 斜率参数": 2.0, "EMS 安全限速": 1.0, "分配模块": 1.2}),
    ("修 EMS 后", {"PCS 斜率参数": 2.0, "EMS 安全限速": 2.0, "分配模块": 1.2}),
    ("三层均修", {"PCS 斜率参数": 2.0, "EMS 安全限速": 2.0, "分配模块": 2.0}),
]
for name, layers in steps:
    r = ramp_chain(layers, v_n)
    print(f"  {name}: 有效速率 {r['effective_mw_s']:.1f} MW/s，瓶颈 {r['bottleneck']}，达标 {r['pass']}")

print(f"[手算 2.2] A1 40→70 MW，2.0 MW/s 爬坡时间 = {ramp_time_s(30, 2.0):.1f} s")

print("[手算 2.3] 死区 0.3 MW，与当前有效目标比较")
tgt = 100.0
for p in (100.2, 100.4, 100.2, 100.7):
    ok = accept_target(p, tgt, 0.3)
    if ok:
        tgt = p
    print(f"  新指令 {p:6.1f} → {'更新' if ok else '忽略'}，有效目标 {tgt:.1f}")
print(f"  死区上限 = min(1.0/2, 0.3×1.0) = {deadband_upper_limit(1.0, 1.0):.2f} MW")
# @AI_GENERATED: end
