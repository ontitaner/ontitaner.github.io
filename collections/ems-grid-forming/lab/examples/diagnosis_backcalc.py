# @AI_GENERATED
"""第 14 章端到端示例：验收失败根因诊断（反推对表 + 三类根因 + 整改闭环）。

运行：python lab/examples/diagnosis_backcalc.py
预期输出与章节 14.x 手算完全一致（自检通过）。
说明：SOC 低于门槛只给出优先嫌疑 soc_low，还需按整改闭环核验 SOC 量测/可用能量、
限幅与闭锁、控制使能、实际 J/D 是否生效以及 J_sys0 估计误差，不能仅凭 SOC 定案。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.diagnosis import (  # noqa: E402
    back_calc_D,
    back_calc_station_J,
    diagnose_clock,
    diagnose_direction,
    diagnose_inertia_failure,
    diagnose_pfr_failure,
)


def main():
    print("验收失败根因诊断  [主线: 50MW/100MWh, J_sys0=6.667s, J_vsg=13.333s, D=33.333]")
    print()

    # --- 14.2 反推对表法 ---
    print("[14.2] 反推对表法（结果值 -> 原因值）:")
    d_back = back_calc_D(0.3, -0.6)
    droop = 100.0 / d_back
    print(f"  一次调频: 实测 ΔP=0.3 pu -> 反推 D = 0.3×50/0.6 = {d_back:.1f} pu "
          f"(δ={droop:.1f}%)，配置 D=33.333 -> param_mismatch")
    j_station = back_calc_station_J(10.0, 6.667)
    print(f"  惯量:     J_eq=10 s -> 本站贡献 J = 10-6.667 = {j_station:.3f} s，配置 13.333 s，"
          "SOC 40%<50% -> 优先怀疑 soc_low（仍需核验量测/可用能量/限幅/使能/实际 J 是否生效）")
    print(f"  结算方向: 期望 +0.4 pu / 实测 -0.4 pu -> {diagnose_direction(0.4, -0.4)}")
    print(f"  证据链:   最大偏差 15 ms > 10 ms -> {diagnose_clock(15.0)}")
    print()

    # --- 14.3 案例 A：一次调频失败（D 参数误设） ---
    print("[14.3] 案例 A：一次调频失败（D 参数误设）:")
    for measured, tag in ((0.4, "第 1 拍（达标）"), (0.3, "第 2 拍（失败）")):
        r = diagnose_pfr_failure(measured, 0.4, 0.02, 33.333, -0.6)
        bias = abs(measured - 0.4)
        if r == "pass":
            print(f"  {tag}: ΔP={measured:.1f} vs 期望 0.4 -> 偏差 {bias:.2f} <= 0.02 -> {r}")
        else:
            d = back_calc_D(measured, -0.6)
            print(f"  {tag}: ΔP={measured:.1f} vs 期望 0.4 -> 偏差 {bias:.2f} >  0.02 -> "
                  f"反推 D={d:.1f} != 配置 33.333 -> {r}")
    print()

    # --- 14.4 案例 B：惯量失败（优先怀疑 SOC 不足） ---
    print("[14.4] 案例 B：惯量失败（优先怀疑 SOC 不足，需闭环核验）:")
    for j_eq, soc, tag in ((20.0, 0.60, "第 1 拍（SOC 正常）"), (10.0, 0.40, "第 2 拍（SOC 偏低）")):
        r = diagnose_inertia_failure(j_eq, 20.0, 6.667, 13.333, soc, 0.50)
        if r == "pass":
            print(f"  {tag}: J_eq={j_eq:.0f} s >= 20 s -> {r}")
        else:
            j = back_calc_station_J(j_eq, 6.667)
            print(f"  {tag}: J_eq={j_eq:.0f} s <  20 s -> 反推本站 J={j:.3f} s，"
                  f"SOC {soc:.0%}<50% -> {r}（嫌疑项，需核验后再整改）")
    print("  整改闭环：核对 SOC 量测/可用能量 -> 检查限幅/闭锁/控制使能 -> 核验实际 J/D 与 J_sys0 -> "
          "补容量或重设参数 -> 复测归档")
    print()

    # --- 14.5 案例 C：结算反向（出力方向接反） ---
    print("[14.5] 案例 C：结算反向（出力方向接反）:")
    print(f"  期望 +0.4 / 实测 -0.4 -> {diagnose_direction(0.4, -0.4)}")
    print()

    # --- 14.6 案例 D：证据链失败（时钟未对时） ---
    print("[14.6] 案例 D：证据链失败（时钟未对时）:")
    print(f"  最大偏差 15 ms > 10 ms -> {diagnose_clock(15.0)}")
    print()

    ok = (
        abs(back_calc_D(0.3, -0.6) - 25.0) < 1e-9
        and abs(back_calc_station_J(10.0, 6.667) - 3.333) < 1e-3
        and diagnose_pfr_failure(0.3, 0.4, 0.02, 33.333, -0.6) == "param_mismatch"
        and diagnose_inertia_failure(10.0, 20.0, 6.667, 13.333, 0.40, 0.50) == "soc_low"
        and diagnose_direction(0.4, -0.4) == "reversed"
        and diagnose_clock(15.0) == "clock_drift"
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
