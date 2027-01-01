# @AI_GENERATED
"""ch07 示例：日前 MILP 排程与退化成本（对齐正文 §07.3~§07.6）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.schedule import (degradation_per_mwh, one_cycle,
                                  optimize_dispatch, two_cycle)

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def main():
    print("日前优化排程  [主线: 谷0.35/平0.70/峰1.20，24 h MILP]\n")

    one = one_cycle(80.0)
    two = two_cycle(80.0)
    print("=== 两充两放手算（正文 §07.2） ===")
    print(f"  一充一放毛收益 = {one['profit']:.2f} 元")
    print(f"  两充两放毛收益 = {two['profit']:.2f} 元")
    print(f"  对应的完整等效循环退化：{degradation_per_mwh():.2f} 元/MWh 放电")

    print("\n=== 24 小时 MILP（正文 §07.4） ===")
    d = optimize_dispatch(PRICES, initial_soc=0.10, terminal_soc=0.10)
    print(f"  毛收益目标值 = {d['profit']:.2f} 元")
    print(f"  并网侧功率 (MW) = {[round(p, 2) for p in d['p_mw']]}")
    print(f"  SOC (0~1) = {[round(s, 4) for s in d['soc']]}")
    print(f"  充电合计 = {sum(d['p_chg']):.2f} MWh，放电合计 = {sum(d['p_dis']):.2f} MWh")

    print("\n=== 计入退化（5,000 元/循环 = 65.79 元/MWh 放电） ===")
    d2 = optimize_dispatch(PRICES, initial_soc=0.10, terminal_soc=0.10,
                           degradation_per_mwh=degradation_per_mwh())
    print(f"  净收益目标值 = {d2['profit']:.2f} 元")
    print(f"  排程是否变化 = {d2['p_mw'] != d['p_mw']}")
    print(f"  非零时段 P = {[(h, round(p, 2)) for h, p in enumerate(d2['p_mw']) if abs(p) > 1e-6]}")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
