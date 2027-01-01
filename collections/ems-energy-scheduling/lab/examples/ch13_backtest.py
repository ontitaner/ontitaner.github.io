# @AI_GENERATED
"""ch13 示例：桥式收益归因与残差（对齐正文 §13.2/§13.3）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.backtest import attribution, bridge_attribution


def main():
    print("收益后评估：桥式归因  [主线: 计划 vs 实际]\n")

    plan = {"e_dis_mwh": 76.0, "price_dis": 1200.0,
            "e_chg_mwh": 80.0 / 0.95, "price_chg": 350.0,
            "degradation": 5000.0, "other": 0.0}
    actual = {"e_dis_mwh": 70.0, "price_dis": 1100.0,
              "e_chg_mwh": 78.0, "price_chg": 360.0,
              "degradation": 5000.0, "other": 1200.0}

    r = bridge_attribution(plan, actual, actual_profit=42420.0)
    print("=== 桥式分解（正文 §13.2） ===")
    print(f"  计划净收益 = {r['plan_net']:,.2f} 元")
    print(f"  电价效应   = {r['price_effect']:,.2f} 元")
    print(f"  电量效应   = {r['energy_effect']:,.2f} 元")
    print(f"  交叉项     = {r['cross_effect']:,.2f} 元")
    print(f"  退化变化   = {r['degradation_effect']:,.2f} 元")
    print(f"  其他扣项   = {r['other_effect']:,.2f} 元")
    print(f"  已解释合计 = {r['explained']:,.2f} 元")
    print(f"  实际净收益 = {r['actual_net']:,.2f} 元")
    print(f"  总偏差 gap = {r['gap']:,.2f} 元")
    print(f"  残差       = {r['residual']:,.2f} 元（结算单小于按量价重算值）")

    demo = attribution(56726.32, 42420.0,
                       {"price": -8442.11, "energy": -5026.32,
                        "cross": 662.11, "other": -1200.0})
    print("\n=== 闭合检查（正文 §13.3） ===")
    print(f"  gap = {demo['gap']:,.2f}，残差 = {demo['residual']:,.2f} 元"
          f"（结算调整未单列，需回到结算单核对）")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
