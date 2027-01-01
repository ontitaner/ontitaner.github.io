# @AI_GENERATED
"""ch14 示例：24 小时能量调度全流程复盘（对齐正文 §14.2/§14.3）"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.backtest import bridge_attribution
from lab.ems_lab.economics import lcos_components
from lab.ems_lab.rolling import rolling_simulate
from lab.ems_lab.schedule import degradation_per_mwh, optimize_dispatch

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def main():
    print("综合实战：24 小时能量调度全流程\n")

    d = optimize_dispatch(PRICES, 0.10, terminal_soc=0.10)
    deg = degradation_per_mwh()
    d_net = optimize_dispatch(PRICES, 0.10, terminal_soc=0.10,
                              degradation_per_mwh=deg)
    print("=== 1. 日前排程（正文 §14.2） ===")
    print(f"  两充两放毛收益 = {d['profit']:,.2f} 元")
    print(f"  计入退化 {deg:.2f} 元/MWh → 净收益 = {d_net['profit']:,.2f} 元")
    active = [(h, round(p, 2)) for h, p in enumerate(d["p_mw"]) if abs(p) > 1e-6]
    print(f"  非零时段 (h, MW) = {active}")

    actual = [600.0 if p == 1200.0 else p for p in PRICES]
    r = rolling_simulate(PRICES, actual, 0.10, 0.10)
    print("\n=== 2. 不确定性与滚动（正文 §14.3） ===")
    print(f"  固定计划 {r['fixed_profit']:,.2f} → 滚动 {r['rolling_profit']:,.2f}"
          f" → 理想 {r['ideal_profit']:,.2f} 元")

    c = lcos_components()
    print("\n=== 3. 经济性视角（正文 §14.4） ===")
    print(f"  LCOS = {c['total']:.2f} 元/MWh（capex {c['capex']:.2f} + om {c['om']:.2f}"
          f" + deg {c['degradation']:.2f} + 充电 {c['charging']:.2f}）")

    plan = {"e_dis_mwh": 76.0, "price_dis": 1200.0,
            "e_chg_mwh": 80.0 / 0.95, "price_chg": 350.0,
            "degradation": 5000.0, "other": 0.0}
    actual_rec = {"e_dis_mwh": 70.0, "price_dis": 1100.0,
                  "e_chg_mwh": 78.0, "price_chg": 360.0,
                  "degradation": 5000.0, "other": 1200.0}
    b = bridge_attribution(plan, actual_rec, actual_profit=42420.0)
    print("\n=== 4. 事后归因（正文 §14.5） ===")
    print(f"  计划净收益 {b['plan_net']:,.2f} → 实际 {b['actual_net']:,.2f} 元，"
          f"残差 {b['residual']:,.2f} 元")
    print(f"  电价 {b['price_effect']:,.2f} · 电量 {b['energy_effect']:,.2f}"
          f" · 交叉 {b['cross_effect']:,.2f} · 其他 {b['other_effect']:,.2f}")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
