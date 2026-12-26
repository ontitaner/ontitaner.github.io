# @AI_GENERATED
"""03 章：A1/A2 的单元能力窗口、三种分配方式与补差。运行：python lab/examples/ch03_allocation.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import Unit, allocate, supplement, unit_limits  # noqa: E402


def units():
    return [Unit("U1", 0.60, 10.0), Unit("U2", 0.55, 10.0),
            Unit("U3", 0.40, 10.0), Unit("U4", 0.15, 10.0)]


print("[手算 3.1] 能力窗口（T_hold = 0.25 h）")
for u in units():
    p_min, p_max = unit_limits(u)
    print(f"  {u.name} SOC {u.soc:.0%}: [{p_min:+.1f}, {p_max:+.1f}] MW，上调空间 {p_max - u.p_mw:.1f} MW")

for mode in ("capacity", "available", "soc"):
    r = allocate(units(), 70.0, mode)
    sp = {k: round(v, 2) for k, v in r["setpoints"].items()}
    print(f"[分配 {mode}] 40→70 MW: {sp}，缺口 {abs(r['shortfall']):.1f} MW")

sp = allocate(units(), 70.0)["setpoints"]
act = dict(sp)
act["U2"] = 15.0
print(f"[手算 3.3] U2 降额到 15 MW，补差后: {supplement(units(), sp, act)}")
print(f"[手算 3.4] 下调到 -20 MW: {allocate(units(), -20.0)['setpoints']}")

u2 = Unit("U2", 0.60, 10.0, q_mvar=15.0, s_mva=25.0, bms_limit_mw=18.0,
          charge_limit_mw=15.0, temp_derate=0.9, soh=0.9)
p_min, p_max = unit_limits(u2)
print(f"[手算 3.1b] P-Q/BMS/温度/SOH 后 U2 窗口: [{p_min:+.1f}, {p_max:+.1f}] MW")
# @AI_GENERATED: end
