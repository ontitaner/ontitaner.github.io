# @AI_GENERATED
"""日前充放电收益算例与互斥充放 MILP

对应章节：01 峰谷套利（一充一放），05 日前优化（两充两放）

约定（附录B）：能量 MWh，电价元/MWh，放电为正。
"""
from __future__ import annotations

import math

PRICE_VALLEY = 350.0  # 元/MWh
PRICE_FLAT = 700.0
PRICE_PEAK = 1200.0


def _calc(e_stored: float, buy_price: float, sell_price: float,
          eta_chg: float, eta_dis: float) -> dict:
    e_grid = e_stored / eta_chg
    e_out = e_stored * eta_dis
    cost = e_grid * buy_price
    revenue = e_out * sell_price
    return dict(e_grid=e_grid, e_out=e_out, cost=cost,
                revenue=revenue, profit=revenue - cost)


def one_cycle(e_avail_mwh: float = 80.0,
              price_valley: float = PRICE_VALLEY,
              price_peak: float = PRICE_PEAK,
              eta_chg: float = 0.95, eta_dis: float = 0.95) -> dict:
    """一充一放算术示例：谷段充 e_avail，峰段放尽，不含退化成本。"""
    return _calc(e_avail_mwh, price_valley, price_peak, eta_chg, eta_dis)


def two_cycle(e_avail_mwh: float = 80.0,
              price_valley: float = PRICE_VALLEY,
              price_flat: float = PRICE_FLAT,
              price_peak: float = PRICE_PEAK,
              eta_chg: float = 0.95, eta_dis: float = 0.95) -> dict:
    """两充两放固定模板算术示例，不是通用价格排序优化器或寿命成本模型。"""
    first = _calc(e_avail_mwh, price_valley, price_peak, eta_chg, eta_dis)
    second = _calc(e_avail_mwh, price_flat, price_peak, eta_chg, eta_dis)
    return dict(
        first=first, second=second,
        profit=first["profit"] + second["profit"],
        revenue=first["revenue"] + second["revenue"],
        cost=first["cost"] + second["cost"],
    )


def optimize_dispatch(prices: list[float], initial_soc: float,
                      terminal_soc: float | None = None, dt_h: float = 1.0,
                      p_nom: float = 50.0, e_nom: float = 100.0,
                      soc_min: float = 0.10, soc_max: float = 0.90,
                      eta_chg: float = 0.95, eta_dis: float = 0.95) -> dict:
    """Solve a grid-side dispatch MILP; prices are in 元/MWh and power in MW.

    A binary mode variable and p_nom big-M bounds prohibit simultaneous
    charge/discharge. The terminal SOC is unconstrained unless supplied.
    """
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix

    if not prices:
        raise ValueError("prices must contain at least one period")
    if not all(math.isfinite(price) for price in prices):
        raise ValueError("prices must be finite")
    if not all(math.isfinite(value) for value in (initial_soc, dt_h, p_nom, e_nom,
                                                  soc_min, soc_max, eta_chg, eta_dis)):
        raise ValueError("dispatch parameters must be finite")
    if not 0.0 <= soc_min < soc_max <= 1.0:
        raise ValueError("SOC bounds must satisfy 0 <= soc_min < soc_max <= 1")
    if not soc_min <= initial_soc <= soc_max:
        raise ValueError("initial_soc must be within the operating SOC bounds")
    if terminal_soc is not None and not soc_min <= terminal_soc <= soc_max:
        raise ValueError("terminal_soc must be within the operating SOC bounds")
    if dt_h <= 0.0 or p_nom <= 0.0 or e_nom <= 0.0:
        raise ValueError("dt_h, p_nom, and e_nom must be positive")
    if not all(0.0 < eta <= 1.0 for eta in (eta_chg, eta_dis)):
        raise ValueError("charge and discharge efficiencies must be in (0, 1]")

    n = len(prices)
    i_dis = 0
    i_chg = n
    i_soc = 2 * n
    i_mode = 3 * n + 1
    n_vars = 4 * n + 1
    objective = [0.0] * n_vars
    lower = [0.0] * n_vars
    upper = [math.inf] * n_vars
    integrality = [0] * n_vars

    for t, price in enumerate(prices):
        objective[i_dis + t] = -price * dt_h
        objective[i_chg + t] = price * dt_h
        upper[i_dis + t] = p_nom
        upper[i_chg + t] = p_nom
        lower[i_soc + t] = soc_min
        upper[i_soc + t] = soc_max
        lower[i_mode + t] = 0.0
        upper[i_mode + t] = 1.0
        integrality[i_mode + t] = 1
    lower[i_soc + n] = soc_min
    upper[i_soc + n] = soc_max
    lower[i_soc] = upper[i_soc] = initial_soc
    if terminal_soc is not None:
        lower[i_soc + n] = upper[i_soc + n] = terminal_soc

    constraints = lil_matrix((3 * n, n_vars), dtype=float)
    row_lower = [0.0] * (3 * n)
    row_upper = [0.0] * (3 * n)
    for row in range(n, 3 * n):
        row_lower[row] = -math.inf
    for t in range(n):
        # SOC[t+1] - SOC[t] + P_dis*dt/(eta_dis*E) - eta_chg*P_chg*dt/E = 0
        constraints[t, i_soc + t] = -1.0
        constraints[t, i_soc + t + 1] = 1.0
        constraints[t, i_dis + t] = dt_h / (eta_dis * e_nom)
        constraints[t, i_chg + t] = -eta_chg * dt_h / e_nom

        # P_dis <= P_nom*z; P_chg <= P_nom*(1-z), with z binary.
        constraints[n + t, i_dis + t] = 1.0
        constraints[n + t, i_mode + t] = -p_nom
        row_upper[n + t] = 0.0
        constraints[2 * n + t, i_chg + t] = 1.0
        constraints[2 * n + t, i_mode + t] = p_nom
        row_upper[2 * n + t] = p_nom

    result = milp(
        objective,
        integrality=integrality,
        bounds=Bounds(lower, upper),
        constraints=LinearConstraint(constraints.tocsr(), row_lower, row_upper),
    )
    if not result.success or result.x is None:
        raise RuntimeError(f"MILP dispatch failed: {result.message}")

    p_dis = result.x[i_dis:i_chg].tolist()
    p_chg = result.x[i_chg:i_soc].tolist()
    soc = result.x[i_soc:i_mode].tolist()
    return {
        "p_dis": p_dis,
        "p_chg": p_chg,
        "p_mw": [dis - chg for dis, chg in zip(p_dis, p_chg)],
        "soc": soc,
        "mode": [int(round(value)) for value in result.x[i_mode:]],
        "profit": -float(result.fun),
    }
# @AI_GENERATED: end