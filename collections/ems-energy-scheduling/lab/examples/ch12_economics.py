# @AI_GENERATED
"""ch12 示例：LCOS 构成、静态回收期与保本峰价（对齐正文 §12.2~§12.4）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.economics import (break_even_peak_price, lcos_components,
                                   payback_period)
from lab.ems_lab.schedule import degradation_per_mwh


def main():
    print("经济性评价  [主线: 50MW/100MWh，投资 9,000 万元，寿命 15 年]\n")

    c = lcos_components()
    print("=== 全口径 LCOS 构成（正文 §12.2） ===")
    print(f"  年放电量   = {c['annual_discharge_mwh']:,.0f} MWh")
    print(f"  全寿命放电 = {c['lifetime_discharge_mwh']:,.0f} MWh")
    print(f"  capex 初投资摊销 = {c['capex']:.2f} 元/MWh")
    print(f"  om 固定运维      = {c['om']:.2f} 元/MWh")
    print(f"  degradation 退化 = {c['degradation']:.2f} 元/MWh")
    print(f"  charging 充电电费= {c['charging']:.2f} 元/MWh")
    print(f"  合计 LCOS        = {c['total']:.2f} 元/MWh")

    c_no = lcos_components(charge_price=None)
    print(f"  不含充电电费     = {c_no['total']:.2f} 元/MWh")

    daily_gross = 76.0 * 1200.0 - (80.0 / 0.95) * 350.0
    annual_net = daily_gross * 330 - 5000.0 * 330 - 2_250_000.0
    print("\n=== 静态投资回收期（正文 §12.3） ===")
    print(f"  年净收益 = {annual_net:,.0f} 元")
    print(f"  静态回收期 = {payback_period(90_000_000.0, annual_net):.2f} 年")

    print("\n=== 保本峰价（正文 §12.4） ===")
    be_base = break_even_peak_price(350.0, 0.95, 0.95,
                                    degradation_per_mwh(), 0.0)
    om_per_mwh = 2_250_000.0 / (76.0 * 330.0)
    be_all = break_even_peak_price(350.0, 0.95, 0.95,
                                   degradation_per_mwh(), om_per_mwh)
    print(f"  仅覆盖充电+退化     = {be_base:.2f} 元/MWh")
    print(f"  再加运维            = {be_all:.2f} 元/MWh")
    print(f"  覆盖全部 LCOS（含初投资）= {c['total']:.2f} 元/MWh")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
