# @AI_GENERATED
"""07b、09 章：年吞吐电量与成本、典型故障的数值特征。运行：python lab/examples/ch07b_ch09_econ_faults.py"""
from dataclasses import replace

import _common  # noqa: F401
from ems_lab.pfr_core import MAIN, REGIONS, annual_throughput_mwh, cycle_cost_yuan, loss_cost_yuan, pfr_target

for name, rule in (("B 区", MAIN), ("死区 0.05", replace(MAIN, deadband_hz=0.05)),
                   ("截断型", replace(MAIN, mode="cut")), ("A 区", REGIONS["A"]), ("C 区", REGIONS["C"])):
    th = annual_throughput_mwh(0.02, rule)
    print(f"[07b] {name}: 年吞吐 {th:.0f} MWh，成本 {(cycle_cost_yuan(th) + loss_cost_yuan(th)) / 1e4:.2f} 万元")
cut = replace(MAIN, mode="cut")
print(f"[09 故障一] 49.96 Hz：细则 {pfr_target(49.96):.1f}，截断型 {pfr_target(49.96, cut):.1f} MW")
print(f"[09 故障四] 扩容 120 MW：正确 {pfr_target(49.90, pn_mw=120):.1f}，未重算 {pfr_target(49.90):.1f} MW")
# @AI_GENERATED: end
