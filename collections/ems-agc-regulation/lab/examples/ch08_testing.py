# @AI_GENERATED
"""08 章：A1 阶跃试验的四时刻证据与过零试验。运行：python lab/examples/ch08_testing.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import A1_K2_STAGES, analyze_segment, region_indices, simulate_step  # noqa: E402

s = analyze_segment(simulate_step(40.0, 70.0), 0.0, 40.0, 70.0)
k = region_indices(s)
t = 0.0
print("[A1 四时刻记录，T_cmd = 14:30:00.000]")
for name, dt in A1_K2_STAGES.items():
    t += dt
    print(f"  +{t:6.3f} s  {name}")
print(f"  +{s.t_enter_s:6.3f} s  进入目标带 69~71 MW")
print(f"  K1={k['K1']:.2f} K2={k['K2']:.4f} K3={k['K3']:.2f} Kp={k['Kp']:.4f}")

z = analyze_segment(simulate_step(10.0, -10.0), 0.0, 10.0, -10.0)
print(f"[过零试验 +10→−10 MW] t_resp={z.t_resp_s:.2f} s v={z.v_mw_s:.2f} MW/s Δp={z.dp_mw:.2f} MW")
zd = analyze_segment(simulate_step(10.0, -10.0, zero_pause_s=2.0), 0.0, 10.0, -10.0)
kd = region_indices(zd)
print(f"[过零停顿 2 s] t_resp={zd.t_resp_s:.2f} s v={zd.v_mw_s:.3f} MW/s K1={kd['K1']:.3f} Kp={kd['Kp']:.4f}")
# @AI_GENERATED: end
