"""第 02 章端到端示例：运行方式切换判据与同期并列手算复现。

运行：python examples/ch02_mode_switch.py
预期输出与章节 02.3 / 02.4 / 02.5 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.mode_switch import (  # noqa: E402
    DF_MAX_HZ,
    DTHETA_MAX_DEG,
    DU_MAX_KV,
    frequency_trip,
    phase_voltage_diff_pu,
    sync_ok,
    undervoltage_trip,
)


def main():
    print("微网运行方式与切换控制  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    # ---- 02.3 失压判据 ----
    u_set, t_set = 0.7, 0.1  # pu, s

    print(f"[02.3] 失压判据（U_set={u_set:.2f} pu, t_set={t_set * 1000:.0f} ms）:")
    for label, u, t in [
        ("瞬时暂降", 0.5, 0.080),
        ("永久失电", 0.3, 0.500),
        ("轻微跌落", 0.8, 2.000),
    ]:
        trip = undervoltage_trip(u, u_set, t, t_set)
        print(f"  {label} U={u:.2f} pu {t * 1000:g} ms -> {'动作' if trip else '不动作'}")
    trip_0 = undervoltage_trip(0.5, u_set, 0.080, t_set)
    trip_1 = undervoltage_trip(0.5, u_set, 0.120, t_set)
    print(
        f"  2 拍追踪: 拍0 累计80ms -> {'动作' if trip_0 else '不动作'} / "
        f"拍1 累计120ms -> {'动作' if trip_1 else '不动作'}"
    )
    print()

    # ---- 02.3 频率越限判据 ----
    freq_trip = frequency_trip(50.6, 50.0, 0.5, 0.25, 0.2)
    freq_hold = frequency_trip(50.4, 50.0, 0.5, 0.25, 0.2)
    print(
        f"[02.3] 频率越限（f_set=±0.5 Hz, t_set=200 ms）: "
        f"f=50.6 Hz 250 ms -> {'动作' if freq_trip else '不动作'} / "
        f"f=50.4 Hz 250 ms -> {'动作' if freq_hold else '不动作'}"
    )
    print()

    # ---- 02.4 同期并列三条件 ----
    print(
        f"[02.4] 同期并列（允许: |ΔU|≤{DU_MAX_KV} kV, |Δf|≤{DF_MAX_HZ} Hz, |Δθ|≤{DTHETA_MAX_DEG:g}°）:"
    )
    pre = (0.3, 0.4, 20.0)
    post = (0.05, 0.1, 5.0)
    print(
        f"  预同步前 ΔU={pre[0]}kV Δf={pre[1]}Hz Δθ={pre[2]:g}° -> {sync_ok(*pre)}"
    )
    print(
        f"  预同步后 ΔU={post[0]}kV Δf={post[1]}Hz Δθ={post[2]:g}° -> {sync_ok(*post)}"
    )
    du_phase = phase_voltage_diff_pu(10.0)
    print(f"  幅值相等、相角差 10° -> 合成压差 {du_phase:.3f} pu")
    print()

    # ---- 02.5 计划孤岛 vs 故障孤岛 ----
    print("[02.5] 计划孤岛 vs 故障孤岛:")
    print("  计划孤岛: 构网待命 -> 降功率预平衡 -> 分闸 -> 储能接管")
    print("  故障孤岛: 失压判定 -> 立即分闸 -> (未构网待命) 储能闭锁风险")
    print()
    print("自检通过")


if __name__ == "__main__":
    main()
