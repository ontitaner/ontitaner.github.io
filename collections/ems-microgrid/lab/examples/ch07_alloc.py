"""第 07 章端到端示例：多电源有功功率分配（储能优先 / 柴发兜底 / 最小出力收口 / 缺口校验）手算复现。

运行：python examples/ch07_alloc.py
预期输出与章节 07.3 / 07.4 / 07.5 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.alloc import (  # noqa: E402
    AllocConfig,
    allocate,
    dg_backup_raw,
    dg_min_power_clamp,
    net_load,
    pv_curtailment,
    supply_shortfall,
)
from ems_lab.soc import available_energy, sop_discharge  # noqa: E402


def main():
    print("多电源有功功率分配  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = AllocConfig()
    p_load, p_pv = cfg.p_load_mw, cfg.p_pv_mw
    p_net = net_load(p_load, p_pv)

    # ---- 07.3 储能优先（SOC=50% → SOP=12 MW） ----
    sop_50 = sop_discharge(0.5, 0.2, 40.0, 20.0, 1.0)
    ess_50, dg_50 = allocate(p_net, sop_50, cfg.p_dg_min_mw, cfg.p_dg_max_mw)

    print(f"[07.3] 储能优先（SOC=50%, SOP={sop_50:.0f} MW）:")
    print(f"  净负荷 P_net = {p_load:.0f} - {p_pv:.0f} = {p_net:.0f} MW")
    print(f"  P_net={p_net:.0f} MW <= SOP={sop_50:.0f} MW -> 储能 {ess_50:.3f} MW, 柴发 {dg_50:.3f} MW")
    print()

    # ---- 07.4 柴发兜底（SOC=30% → SOP=4 MW） ----
    sop_30 = sop_discharge(0.3, 0.2, 40.0, 20.0, 1.0)
    ess_30, dg_30 = allocate(p_net, sop_30, cfg.p_dg_min_mw, cfg.p_dg_max_mw)

    print(f"[07.4] 柴发兜底（SOC=30%, SOP={sop_30:.0f} MW）:")
    print(f"  净负荷 P_net = {p_net:.0f} MW > SOP={sop_30:.0f} MW -> 储能 {ess_30:.3f} MW, 柴发 {dg_30:.3f} MW")
    print()

    # ---- 07.5 最小出力收口（主手算：光伏 8 MW、负荷 12.4 MW → P_net=4.4 MW） ----
    p_net_44 = net_load(12.4, 8.0)
    raw_44 = dg_backup_raw(p_net_44, sop_30)
    ess_44, dg_44 = allocate(p_net_44, sop_30, cfg.p_dg_min_mw, cfg.p_dg_max_mw)
    give_back = dg_44 - raw_44
    # 通用 clamp 示例：raw = 0.273 MW 落禁区 → 抬到 0.6、让出 0.327 MW
    raw_273 = dg_min_power_clamp(0.273, cfg.p_dg_min_mw)

    print(f"[07.5] 最小出力收口（兜底量 < P_min={cfg.p_dg_min_mw:.1f} MW）:")
    print(
        f"  净负荷 {p_net_44:.1f} MW（12.4 - 8）> SOP={sop_30:.0f} MW -> "
        f"兜底 {raw_44:.3f} MW -> 柴发 {dg_44:.3f} MW, 储能 {ess_44:.3f} MW（让出 {give_back:.3f} MW）"
    )
    print(f"  通用收口示例: 兜底 0.273 MW -> 抬到 {raw_273:.3f} MW（储能让出 {raw_273 - 0.273:.3f} MW）")
    print()

    # ---- 07.4 超限校验：储能 + 柴发也顶不住时的缺口 ----
    ess_10, dg_10 = allocate(10.0, sop_30, cfg.p_dg_min_mw, cfg.p_dg_max_mw)
    gap = supply_shortfall(10.0, sop_30, cfg.p_dg_max_mw)

    print(f"[07.4-超限] 缺口校验（P_net=10 MW, SOP={sop_30:.0f} MW, DG_max={cfg.p_dg_max_mw:.0f} MW）:")
    print(
        f"  储能 {ess_10:.3f} MW, 柴发 {dg_10:.3f} MW, 缺口 {gap:.3f} MW"
        f"（孤岛低频减载 / 并网由主网补足）"
    )
    print()

    ok = (
        abs(p_net - 7.0) < 1e-9
        and abs(sop_50 - 12.0) < 1e-9
        and abs(ess_50 - 7.0) < 1e-9
        and abs(dg_50 - 0.0) < 1e-9
        and abs(sop_30 - 4.0) < 1e-9
        and abs(ess_30 - 4.0) < 1e-9
        and abs(dg_30 - 3.0) < 1e-9
        and abs(raw_44 - 0.4) < 1e-9
        and abs(ess_44 - 3.8) < 1e-9
        and abs(dg_44 - 0.6) < 1e-9
        and abs(give_back - 0.2) < 1e-9
        and abs(raw_273 - 0.6) < 1e-9
        and abs(ess_10 - 4.0) < 1e-9
        and abs(dg_10 - 4.0) < 1e-9
        and abs(gap - 2.0) < 1e-9
        and abs(dg_backup_raw(7.0, 4.0) - 3.0) < 1e-9
        and abs(pv_curtailment(8.0, 15.0) - 0.0) < 1e-9
        and abs(available_energy(0.3, 0.2, 40.0) - 4.0) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
