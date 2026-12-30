"""第 04 章端到端示例：二次调频调压 + 多机功率分配手算复现。

运行：python examples/ch04_secondary.py
预期输出与章节 04.2 / 04.3 / 04.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.droop import droop_gain_mw_per_hz  # noqa: E402
from ems_lab.secondary_reg import (  # noqa: E402
    pf_share,
    secondary_pf_ref_step,
    secondary_qu_ref_step,
    steady_delta_f,
)


def main():
    print("孤岛二次调频调压与多机功率分配  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    # ---- 04.2 二次调频 ----
    p_ref0, delta_f0, k_i, dt = 12.0, -0.225, 13.333333333333334, 1.0
    p_ref1 = secondary_pf_ref_step(p_ref0, delta_f0, k_i, dt)

    print("[04.2] 二次调频（P_ref=12 MW, Δf=-0.225 Hz, K_I=13.333, Δt=1 s）:")
    print(f"  ΔP_ref = {p_ref1 - p_ref0:+.3f} MW -> P_ref = {p_ref1:.3f} MW")
    print(f"  新稳态: f = 50.000 Hz, P = {p_ref1:.3f} MW（频差归零）")
    print()

    # ---- 04.3 二次调压 ----
    q_ref0, delta_u0, k_iq = 0.0, -0.1, 20.0
    q_ref1 = secondary_qu_ref_step(q_ref0, delta_u0, k_iq, dt)

    print("[04.3] 二次调压（Q_ref=0, ΔU=-0.100 kV, K_Iq=20, Δt=1 s）:")
    print(f"  ΔQ_ref = {q_ref1 - q_ref0:+.3f} Mvar -> Q_ref = {q_ref1:.3f} Mvar")
    print(f"  新稳态: U = 10.000 kV, Q = {q_ref1:.3f} Mvar（压差归零）")
    print()

    # ---- 04.4 多机分配 ----
    d_p_ess = droop_gain_mw_per_hz(20.0, 3.0, 50.0)  # 13.333 MW/Hz
    d_p_dg = droop_gain_mw_per_hz(2.0, 3.0, 50.0)    # 1.333 MW/Hz
    d_list = [d_p_ess, d_p_dg]
    delta_p_total = 3.0
    delta_f = steady_delta_f(delta_p_total, d_list)
    shares = pf_share(delta_p_total, d_list)

    print("[04.4] 多机分配（储能 20 MW + 柴发单台 2 MW（2×2 MW 中投一台），等调差率 δ=3%）:")
    print(f"  ΣD_p = {d_p_ess:.3f} + {d_p_dg:.3f} = {sum(d_list):.3f} MW/Hz")
    print(f"  Δf = {delta_f:.4f} Hz")
    print(f"  储能承担 ΔP = {shares[0]:.3f} MW（10/11）, 柴发承担 ΔP = {shares[1]:.3f} MW（1/11）")
    print()

    ok = (
        abs((p_ref1 - p_ref0) - 3.0) < 1e-9
        and abs(p_ref1 - 15.0) < 1e-9
        and abs((q_ref1 - q_ref0) - 2.0) < 1e-9
        and abs(q_ref1 - 2.0) < 1e-9
        and abs(delta_f + 0.204545454545454) < 1e-9
        and abs(shares[0] - 30.0 / 11.0) < 1e-9
        and abs(shares[1] - 3.0 / 11.0) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
