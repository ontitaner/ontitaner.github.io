# @AI_GENERATED
"""日内滚动修正与预测误差影响

对应章节：08 预测与误差（MAE/RMSE/MAPE），09 日内滚动修正

教学示例（对齐 09.2）：
  三个候选放电时段 [谷, A(平), B(峰)]，日前预测价 [350, 700, 1200]，
  实际价 [350, 1300, 1200]（A 段意外涨过峰段）。
  固定计划：谷充→B 放；事后理想重排：谷充→A 放，差 7600 元（regret 上界）。
  滚动仿真 rolling_simulate 逐时段更新价格并重排，只兑现能抢回的一部分。

约定（附录B）：电价元/MWh，能量 MWh。
"""
from __future__ import annotations

import math

from .schedule import optimize_dispatch


def _best_pair(prices: list) -> tuple:
    """返回 (买小时, 卖小时, 买价, 卖价)：最低价买、最高价卖。"""
    buy = min(range(len(prices)), key=lambda i: prices[i])
    sell = max(range(len(prices)), key=lambda i: prices[i])
    return buy, sell, prices[buy], prices[sell]


def arbitrage_profit(prices: list, e_avail: float = 80.0,
                     eta_chg: float = 0.95, eta_dis: float = 0.95) -> float:
    """理想排程（预知价格）的一充一放收益（元）。"""
    _, _, buy_p, sell_p = _best_pair(prices)
    e_grid = e_avail / eta_chg
    e_out = e_avail * eta_dis
    return e_out * sell_p - e_grid * buy_p


def fixed_plan_profit(forecast: list, actual: list, e_avail: float = 80.0,
                      eta_chg: float = 0.95, eta_dis: float = 0.95) -> float:
    """固定计划：用 forecast 选买/卖时段，按 actual 结算的收益（元）。"""
    buy_h, sell_h, _, _ = _best_pair(forecast)
    e_grid = e_avail / eta_chg
    e_out = e_avail * eta_dis
    return e_out * actual[sell_h] - e_grid * actual[buy_h]


def mape(forecast: list, actual: list) -> float | None:
    """平均绝对百分比误差（%，无量纲百分数，如 5.0 表示 5%）。

    实际值为 0 的点跳过；只对有效点求平均。没有有效点时指标未定义并返回 None。
    """
    if len(forecast) != len(actual):
        raise ValueError("forecast and actual must have the same length")
    total = 0.0
    count = 0
    for f, a in zip(forecast, actual):
        if a != 0.0:
            total += abs((a - f) / a)
            count += 1
    if count == 0:
        return None
    return total / count * 100.0


def _check_series(forecast: list, actual: list) -> None:
    if len(forecast) != len(actual):
        raise ValueError("forecast and actual must have the same length")
    if not forecast:
        raise ValueError("forecast and actual must be non-empty")
    if not all(math.isfinite(v) for v in list(forecast) + list(actual)):
        raise ValueError("forecast and actual must be finite")


def mae(forecast: list, actual: list) -> float:
    """平均绝对误差 MAE = mean(|actual - forecast|)，单位同输入。"""
    _check_series(forecast, actual)
    return sum(abs(a - f) for f, a in zip(forecast, actual)) / len(forecast)


def rmse(forecast: list, actual: list) -> float:
    """均方根误差 RMSE = sqrt(mean((actual - forecast)^2))，单位同输入。"""
    _check_series(forecast, actual)
    return math.sqrt(sum((a - f) ** 2 for f, a in zip(forecast, actual)) / len(forecast))


def rolling_simulate(day_ahead_forecast: list, actual_prices: list,
                     initial_soc: float = 0.10, terminal_soc: float = 0.10,
                     dt_h: float = 1.0, **dispatch_kwargs) -> dict:
    """小型日内滚动仿真（滚动时域 = 剩余全部时段，逐时段重排）。

    假设：t 时刻已观测到实际价格 actual[t]；对未来时段仍使用日前预测价。
    每个时段用当前 SOC 与"已实现价格 + 未来预测价"重新求解 MILP，只执行
    第一个时段，再推进到下一时段。返回：
      fixed_profit   日前计划按实际价格结算的收益（元）
      rolling_profit 滚动重排实际兑现的收益（元）
      ideal_profit   事后预知全部实际价格的理想收益（元）
      improvement    rolling_profit - fixed_profit
      regret         ideal_profit - rolling_profit（事后遗憾，非负）
      day_ahead_plan / rolling_p_mw / rolling_soc
    """
    if len(day_ahead_forecast) != len(actual_prices):
        raise ValueError("forecast and actual must have the same length")
    if not day_ahead_forecast:
        raise ValueError("price series must be non-empty")
    n = len(day_ahead_forecast)

    day_ahead = optimize_dispatch(list(day_ahead_forecast), initial_soc,
                                  terminal_soc=terminal_soc, dt_h=dt_h,
                                  **dispatch_kwargs)
    fixed_profit = sum(p * price * dt_h for p, price
                       in zip(day_ahead["p_mw"], actual_prices))

    soc_min = float(dispatch_kwargs.get("soc_min", 0.10))
    soc_max = float(dispatch_kwargs.get("soc_max", 0.90))
    soc = initial_soc
    rolling_p: list[float] = []
    rolling_soc = [soc]
    rolling_profit = 0.0
    for t in range(n):
        remaining = [actual_prices[t]] + list(day_ahead_forecast[t + 1:])
        plan = optimize_dispatch(remaining, soc, terminal_soc=terminal_soc,
                                 dt_h=dt_h, **dispatch_kwargs)
        p = plan["p_mw"][0]
        rolling_p.append(p)
        rolling_profit += p * actual_prices[t] * dt_h
        # 求解器容差可能把边界状态推离 eps，钳回工作区间避免下一步校验拒绝
        soc = min(soc_max, max(soc_min, plan["soc"][1]))
        rolling_soc.append(soc)

    ideal = optimize_dispatch(list(actual_prices), initial_soc,
                              terminal_soc=terminal_soc, dt_h=dt_h,
                              **dispatch_kwargs)
    return {
        "fixed_profit": fixed_profit,
        "rolling_profit": rolling_profit,
        "ideal_profit": ideal["profit"],
        "improvement": rolling_profit - fixed_profit,
        "regret": ideal["profit"] - rolling_profit,
        "day_ahead_plan": day_ahead,
        "rolling_p_mw": rolling_p,
        "rolling_soc": rolling_soc,
    }
# @AI_GENERATED: end