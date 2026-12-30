"""第 09 章端到端示例：微网日前经济调度（边际成本排序 + 储能优先排程）手算复现。

运行：python examples/ch09_dispatch.py
预期输出与章节 09.2 / 09.3 / 09.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.dispatch import (  # noqa: E402
    DispatchConfig,
    dg_fuel_cost_per_mwh,
    dispatch_cost,
    dispatch_energy,
    ess_cycle_cost_per_mwh,
    save_vs_all_dg,
)


def main():
    print("微网日前经济调度  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = DispatchConfig()
    cost_dg = dg_fuel_cost_per_mwh(cfg.fuel_rate_l_per_kwh, cfg.fuel_price_yuan_per_l)
    cost_ess = ess_cycle_cost_per_mwh(
        cfg.ess_capex_yuan_per_kwh, cfg.ess_cycle_life, cfg.ess_dod, cfg.ess_efficiency
    )

    print(f"[09.2] 边际成本排序:")
    print(f"  光伏 0 元/MWh < 储能 {cost_ess:.0f} 元/MWh < 柴发 {cost_dg:.0f} 元/MWh")
    print()

    # ---- 09.3 储能优先排程（7 MWh 净负荷） ----
    energy = 7.0  # MWh
    ess_50, dg_50 = dispatch_energy(energy, 12.0)
    ess_30, dg_30 = dispatch_energy(energy, 4.0)
    cost_50 = dispatch_cost(energy, 12.0, cost_ess, cost_dg)
    cost_30 = dispatch_cost(energy, 4.0, cost_ess, cost_dg)

    print(f"[09.3] 储能优先排程（净负荷 7 MWh）:")
    print(f"  E_avail=12 MWh -> 储能 {ess_50:.1f} MWh, 柴发 {dg_50:.1f} MWh, 成本 {cost_50:.0f} 元")
    print(f"  E_avail=4 MWh  -> 储能 {ess_30:.1f} MWh, 柴发 {dg_30:.1f} MWh, 成本 {cost_30:.0f} 元")
    print()

    # ---- 09.4 节省对比 ----
    save_50 = save_vs_all_dg(energy, 12.0, cost_ess, cost_dg)
    save_30 = save_vs_all_dg(energy, 4.0, cost_ess, cost_dg)
    all_dg = energy * cost_dg

    print(f"[09.4] 节省对比（相对全柴发 {all_dg:.0f} 元）:")
    print(f"  SOC=50% -> 节省 {save_50:.0f} 元")
    print(f"  SOC=30% -> 节省 {save_30:.0f} 元")
    print()

    ok = (
        abs(cost_dg - 2100.0) < 1e-9
        and abs(cost_ess - 500.0) < 1e-9
        and abs(ess_50 - 7.0) < 1e-9
        and abs(dg_50 - 0.0) < 1e-9
        and abs(ess_30 - 4.0) < 1e-9
        and abs(dg_30 - 3.0) < 1e-9
        and abs(cost_50 - 3500.0) < 1e-9
        and abs(cost_30 - 8300.0) < 1e-9
        and abs(save_50 - 11200.0) < 1e-9
        and abs(save_30 - 6400.0) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
