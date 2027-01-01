# @AI_GENERATED
"""ch06 示例：贪心反例与 LP 顶点（对齐正文 §06.2/§06.4）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.schedule import one_cycle, optimize_dispatch, two_cycle

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def main():
    print("优化建模入门  [主线: 两充两放 vs 线性规划]\n")

    deg = 40000.0
    print("=== 贪心反例：退化 40,000 元/循环（正文 §06.2） ===")
    two = two_cycle(80.0, degradation_cost_per_cycle=deg)
    one = one_cycle(80.0, degradation_cost_per_cycle=deg)
    print(f"  贪心两充两放：毛 {two['profit']:,.2f} − 退化 {two['degradation']:,.0f}"
          f" = 净 {two['net_profit']:,.2f} 元")
    print(f"  只做一充一放：毛 {one['profit']:,.2f} − 退化 {one['degradation']:,.0f}"
          f" = 净 {one['net_profit']:,.2f} 元")
    print(f"  一充一放多赚 = {one['net_profit'] - two['net_profit']:,.2f} 元")

    print("\n=== MILP 计入退化后的一充一放（正文 §06.3） ===")
    deg_per_mwh = deg / 76.0
    d = optimize_dispatch(PRICES, initial_soc=0.10, terminal_soc=0.10,
                          degradation_per_mwh=deg_per_mwh)
    print(f"  degradation_per_mwh = {deg_per_mwh:.2f} 元/MWh")
    print(f"  MILP 净收益 = {d['profit']:,.2f} 元")
    print(f"  非零时段 P = {[(h, round(p, 2)) for h, p in enumerate(d['p_mw']) if abs(p) > 1e-6]}")

    print("\n=== 两变量 LP 几何（正文 §06.4） ===")
    e_max = 80.0 / 0.95
    x_cap = 60.0 / 0.95
    c_v, c_f = 0.95 * 0.95 * 1200.0 - 350.0, 0.95 * 0.95 * 1200.0 - 700.0
    x, y = x_cap, e_max - x_cap
    print(f"  约束 x+y ≤ {e_max:.2f}，x ≤ {x_cap:.2f}，x,y ≥ 0")
    print(f"  最优顶点 x={x:.2f}, y={y:.2f}，利润 = {c_v * x + c_f * y:,.0f} 元")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
