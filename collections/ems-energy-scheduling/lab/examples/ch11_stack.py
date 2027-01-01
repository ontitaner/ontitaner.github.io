# @AI_GENERATED
"""ch11 示例：P-Q 能力圆、PFR 能量裕度与标量预算（对齐正文 §11.2/§11.3）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.stack import (arbitrage_active_limit, capacity_split,
                               pfr_energy_margin, pmax_for_q)


def main():
    print("辅助服务叠加：容量分配  [主线: S=50MVA, Q=5Mvar, PFR=10MW]\n")

    p_max = pmax_for_q(50.0, 5.0)
    arb = arbitrage_active_limit(50.0, 5.0, 10.0)
    print("=== 能力圆口径（正文 §11.2） ===")
    print(f"  Q = 5 Mvar → P_max = sqrt(50^2 - 5^2) = {p_max:.2f} MW")
    print(f"  扣 PFR 10 MW → 套利有功上限 = {arb:.2f} MW")

    m = pfr_energy_margin(10.0)
    print("\n=== PFR SOC 能量裕度（正文 §11.3） ===")
    print(f"  向上响应（放电 15 min）需预留 = {m['up_mwh_battery']:.2f} MWh（电池侧）")
    print(f"  向下响应（充电 15 min）需留空 = {m['down_mwh_battery']:.2f} MWh（电池侧）")

    s = capacity_split(50.0, 10.0, 5.0, 1.0)
    print("\n=== 标量预算（教学简化，正文 §11.4） ===")
    print(f"  PFR 10 + 调压折算 5 → 剩余套利 = {s['arbitrage']:.2f} MW")
    print("  注意：1 Mvar 折 1 MW 只是教学预算，不是物理能力圆校核。")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
