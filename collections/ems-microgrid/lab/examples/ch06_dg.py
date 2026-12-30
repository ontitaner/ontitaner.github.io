"""第 06 章端到端示例：柴发最小出力钳制 + 爬坡限幅 + 启停触发手算复现。

运行：python examples/ch06_dg.py
预期输出与章节 06.2 / 06.3 / 06.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.dg import (  # noqa: E402
    DgConfig,
    clamp_dg_power,
    dg_can_stop,
    dg_start_trigger,
    full_time_from_zero_min,
    ramp_limit,
    ramp_time_min,
    start_energy_mwh,
    start_soc,
)


def main():
    print("柴发协调控制与启停策略  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = DgConfig()
    p_min = cfg.p_min_mw
    p_max = cfg.p_max_mw
    r = cfg.ramp_rate_mw_per_min

    # ---- 06.2 最小出力约束 ----
    c1 = clamp_dg_power(0.273, p_min, p_max)
    c2 = clamp_dg_power(0.0, p_min, p_max)

    print(f"[06.2] 最小出力约束（P_n=2 MW）:")
    print(f"  P_min = {p_min:.3f} MW, P_max = {p_max:.3f} MW")
    print(f"  clamp(0.273 MW) = {c1:.3f} MW（禁区抬到最小出力）")
    print(f"  clamp(0 MW) = {c2:.3f} MW（停机）")
    print()

    # ---- 06.3 爬坡约束 ----
    t_full = full_time_from_zero_min(p_max, r)
    t_min_to_max = ramp_time_min(p_min, p_max, r)
    p_beat0 = ramp_limit(p_max, p_min, r, 1.0)
    p_beat1 = ramp_limit(p_max, p_beat0, r, 1.0)

    print(f"[06.3] 爬坡约束（R={r:.1f} MW/min, Δt=1 min）:")
    print(f"  满发时间（0→2 MW）= {t_full:.1f} min")
    print(f"  最小出力→满发 = {t_min_to_max:.1f} min")
    print(f"  拍 0: {p_min:.1f} → {p_beat0:.1f} MW")
    print(f"  拍 1: {p_beat0:.1f} → {p_beat1:.1f} MW")
    print()

    # ---- 06.4 启停策略 ----
    p_disch, t_lead = 15.0, cfg.t_lead_min
    e_start = start_energy_mwh(p_disch, t_lead)
    soc_start = start_soc(0.2, e_start, 40.0)
    trig_hi = dg_start_trigger(24.0, e_start)
    trig_lo = dg_start_trigger(5.0, e_start)
    can_stop = dg_can_stop(0.4, p_min, 20.0, cfg.t_min_run_min)

    print(f"[06.4] 启停策略（P={p_disch:.0f} MW, T_lead={t_lead:.0f} min）:")
    print(f"  E_start = {e_start:.3f} MWh")
    print(f"  触发 SOC = {soc_start * 100:.1f}%")
    print(f"  E_avail=24 MWh -> {'启动' if trig_hi else '不启动'}")
    print(f"  E_avail=5 MWh -> {'启动' if trig_lo else '不启动'}")
    print(f"  P_dg=0.4 MW、运行 20 min -> {'可停机' if can_stop else '不停机'}")
    print()

    ok = (
        abs(p_min - 0.6) < 1e-9
        and abs(p_max - 2.0) < 1e-9
        and abs(c1 - 0.6) < 1e-9
        and abs(c2 - 0.0) < 1e-9
        and abs(r - 0.4) < 1e-9
        and abs(t_full - 5.0) < 1e-9
        and abs(t_min_to_max - 3.5) < 1e-9
        and abs(p_beat0 - 1.0) < 1e-9
        and abs(p_beat1 - 1.4) < 1e-9
        and abs(e_start - 5.0) < 1e-9
        and abs(soc_start - 0.325) < 1e-9
        and trig_hi is False
        and trig_lo is True
        and can_stop is True
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
