# @AI_GENERATED
"""01-02 章：F1 频率动态、死区与下垂。运行：python lab/examples/ch01_ch02_basics.py"""
from dataclasses import replace

import _common  # noqa: F401
from ems_lab.pfr_core import MAIN, k_droop, limit_points, pfr_target, rocof_initial, simulate_grid

print(f"[手算 1.1] 初始 RoCoF = {rocof_initial(100):.3f} Hz/s")
for name, kw in (("不含储能", {}), ("含储能", {"es_k": 100.0, "es_limit_mw": 10.0})):
    g = simulate_grid(100.0, **kw)
    fmin = min(g["f"])
    print(f"  {name}: 最低点 {fmin:.3f} Hz（t = {g['t'][g['f'].index(fmin)]:.2f} s），60 s 时 {g['f'][-1]:.3f} Hz")
print(f"[02] K = {k_droop(100, MAIN.droop):.1f} MW/Hz，限幅点 {limit_points()}")
cut = replace(MAIN, mode="cut")
for f in (49.98, 49.96, 49.90, 49.87, 50.10):
    print(f"  f = {f:.2f} Hz：平移型 {pfr_target(f):+.2f} MW，截断型 {pfr_target(f, cut):+.2f} MW")
# @AI_GENERATED: end
