# @AI_GENERATED
"""03 章：能量预留、能力窗口、AGC 合成、多簇分配。运行：python lab/examples/ch03_soc_compose.py"""
import _common  # noqa: F401
from ems_lab.pfr_core import allocate_by_soc, compose_setpoint, energy_reserve_mwh, pfr_room, pfr_soc_band

print(f"[手算 3.1] 放电侧预留 {energy_reserve_mwh(10, 900):.3f} MWh，充电侧 {energy_reserve_mwh(10, 900, discharge=False):.3f} MWh")
print("  SOC 运行区间（15 min）:", [round(x, 4) for x in pfr_soc_band()])
for soc in (0.5, 0.11, 0.105, 0.10):
    print(f"  SOC {soc:.1%}: up/down = {[round(x, 2) for x in pfr_room(soc)]}")
print("[手算 3.2]", compose_setpoint(95, 7.0, 0.5))
print("[手算 3.3] 放电", [round(x, 2) for x in allocate_by_soc(7, [0.3, 0.5, 0.6, 0.8], 25)],
      "充电", [round(x, 2) for x in allocate_by_soc(-7, [0.3, 0.5, 0.6, 0.8], 25)])
# @AI_GENERATED: end
