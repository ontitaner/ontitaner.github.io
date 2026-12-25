# @AI_GENERATED
"""04 章：A1 录波分段、K1/K2/K3/Kp、t_resp 时间分解、数据粒度与月度汇总。运行：python lab/examples/ch04_indices.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (  # noqa: E402
    A1_K2_STAGES, MAIN_RULE, analyze_segment, k2_budget, kp_combine,
    kp_weighted_by_depth, moving_average, region_indices, simulate_step,
)

print("[手算 4.1] A1 录波分段（40 → 70 MW，2.0 MW/s，跟踪偏置 +0.15 MW）")
a1 = analyze_segment(simulate_step(40.0, 70.0), 0.0, 40.0, 70.0)
print(f"  t_resp = {a1.t_resp_s:.2f} s，t_leave = {a1.t_leave_s:.2f} s，t_enter = {a1.t_enter_s:.2f} s")
print(f"  v = ({a1.v_mw_s:.2f} MW/s)，Δp = {a1.dp_mw:.2f} MW，P_end = {a1.p_end_mw:.2f} MW，D = {a1.depth_mw:.2f} MW")

k = region_indices(a1, MAIN_RULE)
print("[手算 4.2] A1 指标（规则乙，键 B）")
print(f"  K1 = {k['K1']:.4f}，K2 = {k['K2']:.4f}，K3 = {k['K3']:.4f}")
print(f"  乘积型 Kp = {k['Kp']:.4f}，加权型 Kp = {kp_combine(k['K1'], k['K2'], k['K3'], 'weighted'):.4f}")

print("[未响应段] 40 → 41 MW 出力不变（被死区忽略）")
flat = [(i * 0.1, 40.0) for i in range(600)]
nr = analyze_segment(flat, 0.0, 40.0, 41.0)
print(f"  t_resp = {nr.t_resp_s}，K1 = K3 = 0，Kp = {region_indices(nr)['Kp']}")

print("[手算 4.3] t_resp 时间分解（主站指令周期不计入 K2）")
for name, v in A1_K2_STAGES.items():
    print(f"  {name}: {v:.2f} s")
print(f"  合计 t_resp = {k2_budget(A1_K2_STAGES):.2f} s")

print("[数据粒度] 同一段 A1，秒级瞬时值 vs 60 s 尾随均值")
tr = simulate_step(40.0, 70.0, t_end_s=130.0)
avg = moving_average(tr, 60.0)
s0 = analyze_segment(tr, 0.0, 40.0, 70.0)
s1 = analyze_segment(avg, 0.0, 40.0, 70.0)
k0, k1 = region_indices(s0), region_indices(s1)
print(f"  秒级：t_resp = {s0.t_resp_s:.2f} s，v = {s0.v_mw_s:.2f} MW/s，Δp = {s0.dp_mw:.3f} MW，Kp = {k0['Kp']:.4f}")
print(f"  均值：t_resp = {s1.t_resp_s:.2f} s，v = {s1.v_mw_s:.2f} MW/s，Δp = {s1.dp_mw:.3f} MW，Kp = {k1['Kp']:.4f}")

print("[月度汇总] 式 (4-6) 按调节深度加权")
segs = [(30.15, 0.9758), (30.15, 0.9758)]
print(f"  Kp_月 = Σ(D_i·Kp_i)/ΣD_i = {kp_weighted_by_depth(segs):.4f}（各段 Kp 相同，加权后不变）")
# @AI_GENERATED: end