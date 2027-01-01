# @AI_GENERATED
"""收益复盘与偏差归因

对应章节：13 收益后评估（桥式分解 + 残差）

两个层次：
  attribution        —— 给定各因素贡献做闭合检查（保留旧接口）；
  bridge_attribution —— 从"计划/实际"的电量与价格直接算价差效应、电量效应、
                        交叉项、退化/运维与其他，再与结算利润对账，残差可非零。
"""
from __future__ import annotations


def net_profit(revenue: float, cost: float, degradation: float) -> float:
    """教学净收益算术；degradation 是外部给定的扣项，不推导循环寿命成本。"""
    return revenue - cost - degradation


def attribution(planned_profit: float, actual_profit: float, factors: dict) -> dict:
    """偏差归因：factors 为 {因素名: 造成的利润偏差（元）}。

    返回含残差的归因结果，残差 = 总偏差 − 已解释偏差。
    """
    gap = actual_profit - planned_profit
    explained = sum(factors.values())
    residual = gap - explained
    return dict(
        factors=factors, gap=gap, explained=explained,
        residual=residual, check=abs(residual) < 1e-6,
    )


def _side(record: dict, prefix: str) -> tuple[float, float, float, float]:
    try:
        e_dis = float(record[f"e_dis_mwh"])
        p_dis = float(record[f"price_dis"])
        e_chg = float(record[f"e_chg_mwh"])
        p_chg = float(record[f"price_chg"])
    except KeyError as exc:
        raise ValueError(f"missing bridge field: {exc.args[0]}") from None
    return e_dis, p_dis, e_chg, p_chg


def bridge_attribution(plan: dict, actual: dict,
                       actual_profit: float | None = None) -> dict:
    """桥式归因：把计划净收益到实际净收益的偏差拆成可计算因素。

    plan / actual 字段：
      e_dis_mwh, price_dis   并网侧放电量与结算价（元/MWh）
      e_chg_mwh, price_chg   并网侧充电量与结算价（元/MWh）
      degradation            退化成本扣项（元）
      other                  其他扣项/罚金（元，默认 0）
    actual_profit 为结算单上的实际净收益（元）；缺省时由 actual 字段算出。
    残差 = (actual_profit - plan_net) - 已解释因素合计，用于暴露遗漏因素。
    """
    p_dis, pp_dis, p_chg, pp_chg = _side(plan, "plan")
    a_dis, ap_dis, a_chg, ap_chg = _side(actual, "actual")
    p_deg = float(plan.get("degradation", 0.0))
    p_oth = float(plan.get("other", 0.0))
    a_deg = float(actual.get("degradation", 0.0))
    a_oth = float(actual.get("other", 0.0))

    plan_gross = p_dis * pp_dis - p_chg * pp_chg
    actual_gross = a_dis * ap_dis - a_chg * ap_chg
    plan_net = plan_gross - p_deg - p_oth
    computed_actual_net = actual_gross - a_deg - a_oth
    reported_actual_net = (computed_actual_net if actual_profit is None
                           else float(actual_profit))

    price_effect = ((ap_dis - pp_dis) * p_dis
                    - (ap_chg - pp_chg) * p_chg)
    energy_effect = ((a_dis - p_dis) * pp_dis
                     - (a_chg - p_chg) * pp_chg)
    cross_effect = ((ap_dis - pp_dis) * (a_dis - p_dis)
                    - (ap_chg - pp_chg) * (a_chg - p_chg))
    degradation_effect = -(a_deg - p_deg)
    other_effect = -(a_oth - p_oth)

    explained = (price_effect + energy_effect + cross_effect
                 + degradation_effect + other_effect)
    gap = reported_actual_net - plan_net
    residual = gap - explained
    return {
        "plan_gross": plan_gross, "plan_net": plan_net,
        "actual_gross": actual_gross, "actual_net": reported_actual_net,
        "price_effect": price_effect, "energy_effect": energy_effect,
        "cross_effect": cross_effect,
        "degradation_effect": degradation_effect,
        "other_effect": other_effect,
        "explained": explained, "gap": gap, "residual": residual,
        "check": abs(residual) < 1e-6,
        "factors": {
            "price": price_effect, "energy": energy_effect,
            "cross": cross_effect, "degradation": degradation_effect,
            "other": other_effect, "residual": residual,
        },
    }
# @AI_GENERATED: end