# @AI_GENERATED
"""07b 章：M1 序列的电量、折损、损耗、净收益，套利对比与市场出清。

运行：python lab/examples/ch07b_economics.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import arbitrage_day, clear_market, month_economics  # noqa: E402

m = month_economics()
print("[手算 7b.1] M1 电量（每天）")
print(f"  放电 {m['discharge_day']:.2f} MWh  充电 {m['charge_day']:.2f} MWh  电池侧净变化 {m['battery_delta_day']:+.2f} MWh")
print(f"  SOC 恢复需从电网充 {m['recovery_day']:.2f} MWh，损耗电量 {m['loss_day']:.2f} MWh，EFC {m['efc_day']:.3f}")
print("[手算 7b.2] 月度损益")
print(f"  收入 {m['revenue']:,.0f}  折损 {m['degradation']:,.0f}  损耗 {m['loss_cost']:,.0f}  净 {m['net']:,.0f} 元")
print(f"  盈亏平衡里程价 {m['breakeven_price']:.2f} 元/MW")
print("[投资回报] 单靠 AGC 的毛口径")
print(f"  年净收益 {m['annual_net']:,.0f} 元，ROI {m['roi']:.2%}，静态回收 {m['payback_years']:.1f} 年，15 年 IRR {m['irr']:.2%}")

print("[套利比较] 峰谷套利（160 MWh/天，谷价 300 元/MWh）")
for peak in (450, 477, 650):
    print(f"  峰价 {peak} 元/MWh → 月净 {arbitrage_day(160, peak, 300) * 30:,.0f} 元")

print("[手算 7b.3] 报价出清（需求 250 MW）")
r = clear_market([("本站", 8.0, 0.976, 100), ("火电甲", 5.0, 0.5, 100),
                  ("储能乙", 9.0, 0.95, 100), ("火电丙", 4.0, 0.35, 100)], 250)
print(f"  排序 {r['order']}，出清价 {r['clearing_price']:.2f} 元/MW，结算单价 {r['unit_price']}")
rc = clear_market([("主体一", 40.0, 3.0, 100), ("主体二", 12.0, 1.0, 100)], 150,
                  kp_max=2.0, price_cap=15.0)
print(f"  [上限校验] 排序 {rc['order']}，出清价 {rc['clearing_price']:.2f} 元/MW，结算单价 {rc['unit_price']}")
# @AI_GENERATED: end
