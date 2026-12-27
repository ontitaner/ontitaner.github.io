# @AI_GENERATED
"""05、06 章：稳态分配、时间分层、主变无功折算、电抗器置换、分接头。运行：python lab/examples/ch03_multi_resource.py"""
from _common import US0, US1
from ems_lab.avc_core import (MultiResourceConfig, allocate_q, bus35_voltage, calibrate_us,
                              multi_resource_sim, q_device_side, q_to_target, settle_value)

DT = 0.01

print("[05] −15.2 Mvar 按剩余容量:", allocate_q(-15.2, {"SVG": (-15, 15), "PCS": (-37.75, 37.75)}))
print("[手算 5.1] V1 时间分层（Kp = Ki = 500）")
o = multi_resource_sim(US1, US0)
for tt in (2.1, 2.5, 3, 4, 6, 10, 15):
    i = int(round(tt / DT))
    print(f"  t={tt:5.1f}s U={o['u'][i]:.4f} Q_svg={o['q_svg'][i]:+.2f} Q_pcs={o['q_pcs'][i]:+.2f}")


for name, p, q in (("V1", 40, -15.2), ("V3", 40, -30.4),
                   ("V2", 50, q_to_target(50, calibrate_us(50, 0, 1.040), 1.010))):
    print(f"[06 折算] {name}: 并网点 {q:.2f} → 35 kV 侧 {q_device_side(p, q):.2f} Mvar")
cfg = MultiResourceConfig(p_mw=50, n_reactor=2, oltc=True)
o = multi_resource_sim(calibrate_us(50, 0, 1.040), calibrate_us(50, 0, 1.010), cfg, t_end=90)
t_on = next(o["t"][i] for i, v in enumerate(o["q_reac"]) if v < 0)
t_tap = next(o["t"][i] for i, v in enumerate(o["tap"]) if v != 0)
print(f"[手算 6.1] V2：电抗器 {t_on:.2f} s 投入，PCS 稳态 {settle_value(o['q_pcs'], o['t'], 60):.2f}，"
      f"分接头 {t_tap:.0f} s 动作，35 kV 母线 {o['u35'][-1]:.4f}")
for q in (0, -15.2, -30.4):
    print(f"[手算 6.2] Q={q:+.1f}: U35 = {bus35_voltage(1.010, 40, q):.4f}，降 1 档后 {bus35_voltage(1.010, 40, q, -1):.4f}")
# @AI_GENERATED: end
