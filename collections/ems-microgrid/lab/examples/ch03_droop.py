"""第 03 章端到端示例：P-f / Q-U 下垂系数折算 + 功率/无功缺口手算复现。

运行：python examples/ch03_droop.py
预期输出与章节 03.2 / 03.3 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.droop import (  # noqa: E402
    droop_gain_mvar_per_kv,
    droop_gain_mw_per_hz,
    pf_droop_delta_f,
    pf_droop_delta_p,
    qu_droop_delta_q,
    qu_droop_delta_u,
)


def main():
    print("孤岛频率与电压调节特性  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    # ---- 03.2 P-f 下垂 ----
    p_n, droop_pct, f_n = 20.0, 3.0, 50.0
    d_p = droop_gain_mw_per_hz(p_n, droop_pct, f_n)
    delta_p = 3.0  # 负荷突增 3 MW
    delta_f = pf_droop_delta_f(delta_p, d_p)
    f_ss = f_n + delta_f
    delta_p_back = pf_droop_delta_p(delta_f, d_p)

    print("[03.2] P-f 下垂（P_n=20 MW, δ=3%）:")
    print(f"  D_p = {d_p:.3f} MW/Hz")
    print(f"  负荷突增 {delta_p:.0f} MW -> Δf = {delta_f:.3f} Hz, f = {f_ss:.3f} Hz")
    print(f"  储能增发 ΔP = {delta_p_back:.3f} MW")
    print()

    # ---- 03.3 Q-U 下垂 ----
    q_n, droop_q_pct, u_n = 10.0, 5.0, 10.0
    d_q = droop_gain_mvar_per_kv(q_n, droop_q_pct, u_n)
    delta_q = 2.0  # 无功缺口 2 Mvar
    delta_u = qu_droop_delta_u(delta_q, d_q)
    u_ss = u_n + delta_u
    delta_q_back = qu_droop_delta_q(delta_u, d_q)

    print("[03.3] Q-U 下垂（Q_n=10 Mvar, δ_q=5%, U_n=10 kV）:")
    print(f"  D_q = {d_q:.3f} Mvar/kV")
    print(f"  无功缺口 {delta_q:.0f} Mvar -> ΔU = {delta_u:.3f} kV, U = {u_ss:.3f} kV")
    print(f"  储能增发无功 ΔQ = {delta_q_back:.3f} Mvar")
    print()

    ok = (
        abs(d_p - 13.3333333333) < 1e-6
        and abs(delta_f + 0.225) < 1e-9
        and abs(f_ss - 49.775) < 1e-9
        and abs(delta_p_back - 3.0) < 1e-9
        and abs(d_q - 20.0) < 1e-9
        and abs(delta_u + 0.1) < 1e-9
        and abs(u_ss - 9.9) < 1e-9
        and abs(delta_q_back - 2.0) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
