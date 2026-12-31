# @AI_GENERATED
"""第 04/05 章端到端示例：惯量支撑折算 + 一次调频融合（D↔δ、死区对比、P_lim 限幅）。

运行：python lab/examples/inertia_pfr_fusion.py
预期输出与章节 04.x/05.x 手算完全一致（自检通过）。

要点：
- 0.1 pu（5 MW）是 04 章的惯量/稳态平衡缺口；在 D=33.333 pu 下对应
  Δf = ΔP·f_n/D = 0.1×50/33.333 = 0.15 Hz，即 −0.15 Hz 的工作点。
- Δf=−0.6 Hz 的 0.4 pu（20 MW）是 05 章一次调频下垂需求点，必须与 0.1 pu 缺口区分。
- 实际出力还受额定/合同限幅 P_lim 与 SOC 约束：基线 30 MW、P_lim=50 MW 时，
  构网需求 20 MW 被限到 50 MW（50 MW 出力），传统需求 18 MW 为 48 MW；
  若基线已在 50 MW，则 70 MW 的需求只能限幅到 50 MW。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.inertia import (  # noqa: E402
    D_to_droop_pct,
    droop_to_D,
    gridforming_delta_p_pu,
    inertia_power_pu,
    pfr_delta_p_pu,
    support_duration_h,
    system_inertia_s,
    system_rocof_hz,
)

F_N = 50.0
DP_PU = 0.1  # 系统功率缺口 0.1 pu = 5 MW（00 章主线统一参数）
S_N = 50.0   # MVA
P_LIM_MW = 50.0  # 教学示例额定上限


def main():
    print("惯量支撑与一次调频融合  [主线: 50MW/100MWh 储能电站, SCR≈1.8]")
    print()

    # --- 04.2 惯量折算：RoCoF 反比于等效惯量 ---
    j0 = system_inertia_s(DP_PU, 0.75, F_N)       # 系统原等效惯量（00.1: RoCoF=0.75）
    j_eq = 3.0 * j0                                # 本站虚拟惯量叠加后总惯量 3 倍
    r_new = system_rocof_hz(DP_PU, j_eq, F_N)      # 新 RoCoF
    j_vsg = j_eq - j0                              # 本站虚拟惯量贡献
    print(f"[04.2] 系统原等效惯量 J0 = {j0:.3f} s  ->  RoCoF = 0.750 Hz/s")
    print(f"[04.2] 叠加虚拟惯量后 J_eq = {j_eq:.1f} s（3 倍） ->  RoCoF = {r_new:.3f} Hz/s")
    print(f"[04.2] 本站需提供虚拟惯量 J_vsg = {j_vsg:.3f} s（J=2H → H≈6.667 s）")

    # --- 04.3 惯量支撑功率分摊 ---
    p_sys = inertia_power_pu(j0, r_new, F_N)       # 系统自身惯量顶的功率
    p_vsg = inertia_power_pu(j_vsg, r_new, F_N)    # 本站惯量顶的功率
    print(f"[04.3] 惯量功率分摊（RoCoF={r_new:.3f} Hz/s）：系统 {p_sys*S_N:.2f} MW + "
          f"本站 {p_vsg*S_N:.2f} MW = {(p_sys+p_vsg)*S_N:.2f} MW")
    print(f"[04.3] 惯量支撑能量（{p_vsg*S_N:.2f} MW x 4 s）= {p_vsg*S_N*4/3.6:.2f} kWh "
          f"（100 MWh 的 {p_vsg*S_N*4/3.6/100000*100:.4f}%）")

    # --- 04.3 SOC 可持续时间 ---
    t = support_duration_h(20_000.0, 5_000.0)      # 20 MWh / 5 MW
    print(f"[04.3] SOC 剩 20 MWh、持续顶住 5 MW 缺口 -> 可持续 {t:.1f} h")

    # --- 05.1 一次调频融合：D↔δ ---
    D = droop_to_D(3.0)                            # δ=3% -> D
    df_balance = DP_PU * F_N / D                   # 0.1 pu 缺口对应的稳态频偏
    print()
    print(f"[05.1] 调差率 δ=3% -> D = {D:.3f} pu")
    print(f"[05.1] 反查：D=20 -> δ={D_to_droop_pct(20.0):.1f}%，D=40 -> δ={D_to_droop_pct(40.0):.1f}%")
    print(f"[05.1] 区分工作点：0.1 pu 缺口在 D=33.333 下对应 Δf = -{df_balance:.2f} Hz；"
          "而 Δf=-0.6 Hz 的 0.4 pu 是下垂需求点，不是 5 MW 缺口稳态")

    # --- 05.2 死区对比 + 额定余量限幅 ---
    print()
    print("[05.2] 死区对比（D=33.333 pu，Δf 为频率跌落，增发为正；需求值）:")
    for df in (-0.04, -0.60):
        g = gridforming_delta_p_pu(df, D, F_N)
        p = pfr_delta_p_pu(df, D, 0.06, F_N)
        print(f"  Δf={df:+.2f} Hz -> 构网型需求 {g*S_N:+5.2f} MW | 传统(死区)需求 {p*S_N:+5.2f} MW")

    print()
    print(f"[05.2] 额定余量限幅（P_lim={P_LIM_MW:.0f} MW）：")
    g_dem = gridforming_delta_p_pu(-0.6, D, F_N) * S_N
    p_dem = pfr_delta_p_pu(-0.6, D, 0.06, F_N) * S_N
    for base in (30.0, 50.0):
        g_out = min(base + g_dem, P_LIM_MW)
        p_out = min(base + p_dem, P_LIM_MW)
        print(f"  基线 {base:.0f} MW -> 构网需求 {base + g_dem:.0f} MW，实际 {g_out:.0f} MW；"
              f"传统需求 {base + p_dem:.1f} MW，实际 {p_out:.0f} MW")
    print("  说明：基线 30 MW 时构网 50 MW 已顶到 P_lim（余量用尽）；基线 50 MW 时无上调余量，")
    print("        70 MW 只能限幅到 50 MW，不能把 20 MW 需求当作实际新增出力。")

    # 与正文手算一致的自检
    ok = (
        abs(j0 - 6.667) < 1e-3
        and abs(r_new - 0.25) < 1e-9
        and abs(j_vsg - 13.333) < 1e-3
        and abs(p_vsg * S_N - 3.333) < 1e-3
        and abs(droop_to_D(3.0) - 33.333) < 1e-3
        and abs(df_balance - 0.15) < 1e-9
        and abs(gridforming_delta_p_pu(-0.6, D, F_N) * S_N - 20.0) < 1e-9
        and abs(pfr_delta_p_pu(-0.6, D, 0.06, F_N) * S_N - 18.0) < 1e-9
        and min(30.0 + 20.0, P_LIM_MW) == 50.0
        and min(50.0 + 20.0, P_LIM_MW) == 50.0
    )
    print()
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
