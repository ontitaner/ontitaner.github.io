# @AI_GENERATED
"""ch03 示例：最大需量与储能削峰（对齐正文 §03.2/§03.3/§03.5）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.demand import demand_charge, peak_demand, shave, shaved_peak


def main():
    print("需量管理  [主线: 峰值7MW→目标5MW，BESS 2MW]\n")

    load = [3.0, 5.0, 7.0, 6.0]
    peak = peak_demand(load)
    print("=== 需量电费（正文 §03.2） ===")
    print(f"  最大需量 = {peak} MW")
    print(f"  需量电费 = {demand_charge(peak, 40.0):,.0f} 元/月")

    bess = shave(load, 2.0, 5.0)
    new_peak = shaved_peak(load, bess)
    print("\n=== 削峰（正文 §03.3） ===")
    print(f"  BESS 放电序列 = {bess} MW")
    print(f"  削峰后最大需量 = {new_peak} MW")
    print(f"  削峰后电费 = {demand_charge(new_peak, 40.0):,.0f} 元/月")
    print(f"  月节省 = {demand_charge(peak, 40.0) - demand_charge(new_peak, 40.0):,.0f} 元")

    print("\n=== 功率不足（正文 §03.4 手算对照） ===")
    print(f"  6 h 持续削峰 38 MW：74 MWh/0.95 = {76.0 / 0.95:.2f} MWh 充电侧需求")
    print(f"  4 h 持续削峰 19 MW：P≤76/4 = {76.0 / 4:.2f} MW（并网侧）")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
