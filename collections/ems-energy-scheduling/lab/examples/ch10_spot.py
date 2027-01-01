# @AI_GENERATED
"""ch10 示例：现货放电边际成本与报价（对齐正文 §10.3）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.spot import bid_price, discharge_cost, should_discharge


def main():
    print("电力现货市场：报价决策  [主线: 谷价 350 元/MWh]\n")

    cost = discharge_cost(350.0)
    print("=== 放电边际成本拆解（正文 §10.3） ===")
    print(f"  充电成本 350/0.95 = {350.0 / 0.95:.2f} 元/MWh")
    print(f"  退化成本 5000/76  = {5000.0 / 76.0:.2f} 元/MWh")
    print(f"  运维成本          = 15.79 元/MWh")
    print(f"  合计 discharge_cost = {cost:.2f} 元/MWh")

    for lmp in (400.0, 600.0, 800.0):
        ok = should_discharge(lmp, cost)
        bid = bid_price(cost, lmp, margin=0.1)
        print(f"\n  预测 LMP = {lmp:,.0f} 元/MWh → 应放电 = {ok}，报价 = {bid:,.2f} 元/MWh")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
