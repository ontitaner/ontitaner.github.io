# @AI_GENERATED
"""ch02 示例：分时电价 + 一充一放 / 两充两放收益（对齐正文 §02.2/§02.4）

主线场景：谷 0.35 / 平 0.70 / 峰 1.20 元/kWh，80 MWh 电池侧能量。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.tariff import peak_hours, period_at, price_at, valley_hours
from lab.ems_lab.schedule import one_cycle, two_cycle


def main():
    print("峰谷套利  [主线: 谷0.35/平0.70/峰1.20 元/kWh]\n")

    print("=== 时段查询（正文 §02.2） ===")
    print(f"  10:00 电价 = {price_at(10):.2f} 元/kWh，时段 = {period_at(10)}")
    print(f"  03:00 电价 = {price_at(3):.2f} 元/kWh，时段 = {period_at(3)}")
    print(f"  谷段小时 = {valley_hours()}")
    print(f"  峰段小时 = {peak_hours()}\n")

    r = one_cycle(80.0)
    print("=== 一充一放（正文 §02.4 手算对照） ===")
    print(f"  并网充电 e_grid = {r['e_grid']:.2f} MWh  (80/0.95)")
    print(f"  并网放电 e_out  = {r['e_out']:.2f} MWh  (80×0.95)")
    print(f"  充电成本 cost   = {r['cost']:.2f} 元    (84.21×350)")
    print(f"  放电收入 revenue= {r['revenue']:.2f} 元    (76×1200)")
    print(f"  毛收益 profit   = {r['profit']:.2f} 元")
    print(f"  退化成本        = {r['degradation']:.2f} 元（1 个完整等效循环）")
    print(f"  净收益 net      = {r['net_profit']:.2f} 元\n")

    t = two_cycle(80.0)
    print("=== 两充两放固定模板（正文 §02.5 预告） ===")
    print(f"  第一段(谷→峰) = {t['first']['profit']:.2f} 元")
    print(f"  第二段(平→峰) = {t['second']['profit']:.2f} 元")
    print(f"  毛收益合计    = {t['profit']:.2f} 元")
    print(f"  退化 2 循环   = {t['degradation']:.2f} 元")
    print(f"  净收益合计    = {t['net_profit']:.2f} 元")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
