# @AI_GENERATED
"""03b 章：M1 序列的 SOC 漂移、增量/全量分配与环流。

运行：python lab/examples/ch03b_soc.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import (M1_TARGETS, Unit, allocate, allocate_absolute,  # noqa: E402
                              circulation_mw, day_segments, day_trace, energy_flow,
                              soc_allocation_sim)

ETA = 0.88 ** 0.5
SOCS = [0.60, 0.55, 0.40, 0.15]
SEQ = list(M1_TARGETS) * 60

print("[手算 3b.1] M1 一天的电池侧能量账")
dis_ideal = (5.0 + 7.0) * 0.1 * 60
chg_ideal = (3.0 + 9.0) * 0.1 * 60
delta_ideal = -dis_ideal / ETA + chg_ideal * ETA
print(f"  理想跟踪：并网放电 {dis_ideal:.1f} MWh，充电 {chg_ideal:.1f} MWh，"
      f"电池侧 {delta_ideal:.2f} MWh/天，全站 SOC {delta_ideal / 200 * 100:.2f} 个百分点/天")
e_actual = energy_flow(day_trace(day_segments()), ETA)
print(f"  07b 实际口径：并网放电 {e_actual['discharge_mwh']:.2f} MWh，"
      f"充电 {e_actual['charge_mwh']:.2f} MWh，电池侧 {e_actual['battery_delta_mwh']:.2f} MWh/天，"
      f"全站 SOC {e_actual['battery_delta_mwh'] / 200 * 100:.2f} 个百分点/天")

print("[手算 3b.2] 第 2 段目标 -3 MW：增量分配 vs 全量重分配")
for scheme in ("incremental", "absolute"):
    units = [Unit(f"U{i + 1}", s, 0.0) for i, s in enumerate(SOCS)]
    for k, p in enumerate((5.0, -3.0), 1):
        r = allocate_absolute(units, p, "soc") if scheme == "absolute" else allocate(units, p, "soc")
        sp = {name: round(v, 2) for name, v in r["setpoints"].items()}
        print(f"  {scheme} 第 {k} 段目标 {p:+.0f} MW：设点 {sp}，"
              f"环流 {circulation_mw(r['setpoints']):.2f} MW")
        for u in units:
            q = r["setpoints"][u.name]
            de = (-q / ETA * 0.1) if q > 0 else (-q * ETA * 0.1)
            u.soc = max(0.0, min(1.0, u.soc + de / u.e_mwh))
            u.p_mw = q

print("[手算 3b.3] M1 一天：三种分配实现")
for scheme, mode, label in (
    ("incremental", "available", "增量 + 按可调空间"),
    ("incremental", "soc", "增量 + 按可用能量"),
    ("absolute", "soc", "全量 + 按可用能量"),
):
    r = soc_allocation_sim(SOCS, SEQ, 0.1, mode, scheme)
    ends = {name: round(h[-1] * 100, 1) for name, h in r["soc"].items()}
    spread = max(h[-1] for h in r["soc"].values()) - min(h[-1] for h in r["soc"].values())
    avg = sum(h[-1] for h in r["soc"].values()) / 4
    circ = sum(r["circulation"]) / len(r["circulation"])
    print(f"  {label}：末端 SOC {ends}，极差 {spread * 100:.1f} 点，"
          f"平均 SOC {avg * 100:.1f}%，平均环流 {circ:.2f} MW")
# @AI_GENERATED: end
