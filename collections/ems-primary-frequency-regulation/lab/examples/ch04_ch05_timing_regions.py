# @AI_GENERATED
"""04-05 章：三种执行方案的时间指标、三区规则下的同一事件。运行：python lab/examples/ch04_ch05_timing_regions.py"""
import _common  # noqa: F401
from ems_lab.pfr_core import (CHAIN_EMS, CHAIN_LOCAL, CHAIN_SLOW, REGIONS, freq_event_f1, freq_step, limit_points,
                              pfr_target, run_event, simulate_chain, step_metrics)

t, f = freq_event_f1()
for key, rule in REGIONS.items():
    r = run_event(t, f, CHAIN_LOCAL, rule=rule)
    print(f"[05] {rule.name}: 限幅点 {limit_points(rule)}，S1 {pfr_target(49.90, rule):.2f} MW，"
          f"F1 完成率 {r['assess']['ratio']:.1%}")
    for chain in (CHAIN_LOCAL, CHAIN_EMS, CHAIN_SLOW):
        ts, fs = freq_step(49.90)
        m = step_metrics(ts, simulate_chain([pfr_target(x, rule) for x in fs], 0.01, chain), 1.0,
                         pfr_target(49.90, rule), rule.settle_band * 100)
        print(f"   [04] {chain.name}: " + "，".join(f"{k} = {v:.2f} s" for k, v in m.items()))
# @AI_GENERATED: end
