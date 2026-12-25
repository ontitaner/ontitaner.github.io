# @AI_GENERATED
"""07 章：投运率、里程补偿、M1 月度补偿、指标敏感性与容量补偿。运行：python lab/examples/ch07_settlement.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (  # noqa: E402
    REGIONS, analyze_segment, availability, capacity_revenue, day_segments,
    k3_index, kp_combine, kp_weighted_by_depth, mileage_revenue, region_indices,
    simulate_step,
)

print("[手算 7.1] 故障月投运率（30 天 = 43 200 min）")
a = availability(43200, 600 + 240 + 30)
lim = 43200 * 0.02
print(f"  T_不可用 = 光缆中断 600 + PCS 闭锁 240 + 短时重连 30 = 870 min")
print(f"  投运率 = (43200 − 870) / 43200 = {a:.4%}（要求 98%）")
print(f"  98% 门槛允许不可用 {lim:.0f} min，超出 {870 - lim:.0f} min")

a1 = analyze_segment(simulate_step(40.0, 70.0), 0.0, 40.0, 70.0)
kp = region_indices(a1)["Kp"]

print("[手算 7.2] A1 单段里程补偿（规则乙，键 B，价格 6 元/MW）")
r = mileage_revenue(a1.depth_mw, kp, 6.0)
print(f"  R = D × Kp × 价格 = {a1.depth_mw:.2f} × {kp:.4f} × 6 = {r:.2f} 元")

print("[手算 7.3] M1 月度里程补偿")
segs = day_segments()
d_day = sum(x["res"].depth_mw for x in segs)
kp_m = kp_weighted_by_depth([(x["res"].depth_mw, region_indices(x["res"])["Kp"]) for x in segs])
r_m = mileage_revenue(d_day * 30, kp_m, 6.0)
print(f"  每天 {len(segs)} 段，D_day = {d_day:.0f} MW，月 D = {d_day * 30:.0f} MW")
print(f"  月度 Kp = {kp_m:.4f}，月补偿 = {r_m:,.0f} 元")

print("[手算 7.4] K3 下降的代价（跟踪偏置 0.15 → 0.50 MW）")
k1, k2 = 1.2, 1 - 1.3 / 30
k3a, k3b = k3_index(0.15), k3_index(0.50)
kpa, kpb = kp_combine(k1, k2, k3a), kp_combine(k1, k2, k3b)
ra, rb = mileage_revenue(86400, kpa, 6.0), mileage_revenue(86400, kpb, 6.0)
print(f"  K3: {k3a:.2f} → {k3b:.2f}；Kp: {kpa:.4f} → {kpb:.4f}")
print(f"  月补偿: {ra:,.0f} → {rb:,.0f} 元（−{1 - rb / ra:.0%}）")

print("[手算 7.5] 规则甲容量补偿（键 A，价格 1.0 元/(MW·h)，Kp 门槛 0.8）")
ca = capacity_revenue(100, 720 * 0.99, 1.0, 1.0696, 0.8)
cb = capacity_revenue(100, 720, 1.0, 0.75, 0.8)
print(f"  R = 100 × 712.8 × 1.0 = {ca:,.0f} 元（Kp = 1.0696 ≥ 0.8 门槛）")
print(f"  Kp = 0.75 < 0.8 门槛 → R = {cb:,.0f} 元")
# @AI_GENERATED: end