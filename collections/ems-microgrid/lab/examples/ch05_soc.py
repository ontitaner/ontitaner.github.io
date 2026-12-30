"""第 05 章端到端示例：SOC 库仑计数 + 可放电量/可持续时长 + 可放功率 SOP 手算复现。

运行：python examples/ch05_soc.py
预期输出与章节 05.2 / 05.3 / 05.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.soc import (  # noqa: E402
    SocConfig,
    available_energy,
    soc_step,
    sop_discharge,
    sop_hold_kink,
    sustain_hours,
)


def main():
    print("储能 SOC 约束与可调能力评估  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = SocConfig()
    e_n, soc_min, p_max = cfg.e_n_mwh, cfg.soc_min, cfg.p_max_mw

    # ---- 05.2 SOC 库仑计数 ----
    soc0, p_dis, dt = 0.8, 15.0, 1.0
    soc1 = soc_step(soc0, p_dis, e_n, dt)
    delta_soc = soc0 - soc1  # 37.5%

    print(f"[05.2] SOC 库仑计数（P={p_dis:.0f} MW, E_n={e_n:.0f} MWh, Δt={dt:.0f} h）:")
    print(f"  ΔSOC = {delta_soc * 100:.1f}% -> SOC = {soc1 * 100:.1f}%")
    print()

    # ---- 05.3 可放电量与可持续时长 ----
    e_avail = available_energy(soc0, soc_min, e_n)
    t_sus = sustain_hours(e_avail, p_dis)

    print(f"[05.3] 可放电量与可持续时长（SOC=80%, SOC_min=20%, P={p_dis:.0f} MW）:")
    print(f"  E_avail = {e_avail:.3f} MWh")
    print(f"  t_sus = {t_sus:.3f} h = {t_sus * 60:.1f} min")
    print()

    # ---- 05.4 可放功率 SOP ----
    sop1 = sop_discharge(soc0, soc_min, e_n, p_max, 1.0)
    sop2 = sop_discharge(soc0, soc_min, e_n, p_max, 2.0)
    kink = sop_hold_kink(e_avail, p_max)

    print(f"[05.4] 可放功率 SOP（E_avail={e_avail:.0f} MWh, P_max={p_max:.0f} MW）:")
    print(f"  T_hold=1 h -> SOP = {sop1:.3f} MW（功率约束）")
    print(f"  T_hold=2 h -> SOP = {sop2:.3f} MW（能量约束）")
    print(f"  拐点 T_hold* = {kink:.3f} h")
    print()

    ok = (
        abs(delta_soc - 0.375) < 1e-9
        and abs(soc1 - 0.425) < 1e-9
        and abs(e_avail - 24.0) < 1e-9
        and abs(t_sus - 1.6) < 1e-9
        and abs(sop1 - 20.0) < 1e-9
        and abs(sop2 - 12.0) < 1e-9
        and abs(kink - 1.2) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
