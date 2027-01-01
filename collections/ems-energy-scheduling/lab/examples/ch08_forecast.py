# @AI_GENERATED
"""ch08 示例：预测误差度量与固定计划收益（对齐正文 §08.2/§08.4）

主线场景：日前预测峰价 1200，实际峰价 600（6 个峰段），其余时段一致。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.rolling import mae, mape, rmse
from lab.ems_lab.schedule import optimize_dispatch

PRICES = ([350.0] * 8 + [700.0] * 2 + [1200.0] * 2
          + [700.0] * 5 + [1200.0] * 4 + [700.0] * 2 + [350.0])


def main():
    print("预测与误差  [主线: 峰价预测 1200，实际 600]\n")

    forecast = list(PRICES)
    actual = [600.0 if p == 1200.0 else p for p in PRICES]

    print("=== 误差指标（正文 §08.2） ===")
    print(f"  MAE  = {mae(forecast, actual):.2f} 元/MWh")
    print(f"  RMSE = {rmse(forecast, actual):.2f} 元/MWh")
    print(f"  MAPE = {mape(forecast, actual):.2f} %")

    d = optimize_dispatch(forecast, 0.10, terminal_soc=0.10)
    fixed_profit = sum(p * a for p, a in zip(d["p_mw"], actual))
    print("\n=== 固定计划按实际价格结算（正文 §08.4） ===")
    print(f"  放电合计 = {sum(d['p_dis']):.2f} MWh，充电合计 = {sum(d['p_chg']):.2f} MWh")
    print(f"  固定计划实际收益 = {fixed_profit:,.2f} 元")
    print(f"  峰值预测偏差 = {1200.0 - 600.0:.0f} 元/MWh")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
