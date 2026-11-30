# @AI_GENERATED
"""05 章：同一台设备在 A/B/C 三区规则下的指标。运行：python lab/examples/ch05_regional.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import REGIONS, analyze_segment, deadband_upper_limit, region_indices, simulate_step  # noqa: E402

for ramp in (2.0, 3.0):
    s = analyze_segment(simulate_step(40.0, 70.0, ramp_mw_s=ramp), 0.0, 40.0, 70.0)
    print(f"[A1 响应，限速 {ramp} MW/s] t_resp={s.t_resp_s:.2f} s v={s.v_mw_s:.2f} MW/s Δp={s.dp_mw:.2f} MW")
    for key, rule in REGIONS.items():
        k = region_indices(s, rule)
        print(f"  {rule.name}({rule.kp_mode:8s}) K1={k['K1']:.3f} K2={k['K2']:.4f} K3={k['K3']:.3f} Kp={k['Kp']:.4f}")

print("[死区上限] min(最小步长/2, 0.3×允许偏差)")
for key, rule in REGIONS.items():
    allow = rule.dp_allow_pct
    print(f"  {rule.name}: 最小步长 1.0 MW，允许偏差 {allow:.1f} MW → {deadband_upper_limit(1.0, allow):.2f} MW")
# @AI_GENERATED: end
