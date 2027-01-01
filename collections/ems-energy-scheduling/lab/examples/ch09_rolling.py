# @AI_GENERATED
"""ch09 示例：三时段 regret 上界 + 24h 滚动仿真（对齐正文 §09.2/§09.4）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.rolling import (fixed_plan_profit, arbitrage_profit,
                                 rolling_simulate)

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def main():
    print("日内滚动修正  [主线: 固定计划 vs 滚动重排]\n")

    forecast3 = [350.0, 700.0, 1200.0]
    actual3 = [350.0, 1300.0, 1200.0]
    fixed3 = fixed_plan_profit(forecast3, actual3)
    ideal3 = arbitrage_profit(actual3)
    print("=== 三时段：事后 regret 上界（正文 §09.2） ===")
    print(f"  固定计划收益 = {fixed3:,.2f} 元")
    print(f"  事后理想收益 = {ideal3:,.2f} 元")
    print(f"  regret 上界  = {ideal3 - fixed3:,.2f} 元")

    actual = [600.0 if p == 1200.0 else p for p in PRICES]
    r = rolling_simulate(PRICES, actual, 0.10, 0.10)
    print("\n=== 24 小时滚动仿真（正文 §09.4） ===")
    print(f"  固定计划实际收益 fixed    = {r['fixed_profit']:,.2f} 元")
    print(f"  滚动重排实际收益 rolling  = {r['rolling_profit']:,.2f} 元")
    print(f"  事后理想收益     ideal    = {r['ideal_profit']:,.2f} 元")
    print(f"  滚动改善         improvement = {r['improvement']:,.2f} 元")
    print(f"  剩余遗憾         regret   = {r['regret']:,.2f} 元")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
