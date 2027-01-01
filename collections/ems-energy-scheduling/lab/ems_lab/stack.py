# @AI_GENERATED
"""辅助服务叠加的容量分配

对应章节：11 辅助服务叠加

两套口径：
  P-Q 能力圆（主）   pmax_for_q / arbitrage_active_limit：
      P^2 + Q^2 <= S_nom^2。S_nom=50 MVA、Q=5 Mvar 时 P_max=49.75 MW，
      再扣 PFR 10 MW，套利有功上限 39.75 MW。
  标量预算（教学简化） capacity_split：把 Mvar 按 1:1 折算成 MW-equivalent，
      仅作预算演示（35 MW），不是物理校核。
另给出 PFR 备用所需的 SOC 能量裕度。
"""
from __future__ import annotations

import math


def apparent_power(p_mw: float, q_mvar: float) -> float:
    """Return converter apparent power in MVA for an operating P-Q point."""
    if not math.isfinite(p_mw) or not math.isfinite(q_mvar):
        raise ValueError("active and reactive power must be finite")
    return math.hypot(p_mw, q_mvar)


def pq_within_rating(p_mw: float, q_mvar: float, s_nom_mva: float) -> bool:
    """Check the converter domain P^2 + Q^2 <= S_nom^2."""
    if not math.isfinite(s_nom_mva) or s_nom_mva <= 0.0:
        raise ValueError("s_nom_mva must be finite and positive")
    return apparent_power(p_mw, q_mvar) <= s_nom_mva


def mvar_to_mw_equivalent(q_mvar: float, mw_per_mvar: float = 1.0) -> float:
    """Return a teaching-only scalar capacity equivalent for reactive reserve."""
    if not math.isfinite(q_mvar) or not math.isfinite(mw_per_mvar):
        raise ValueError("reactive reserve and conversion factor must be finite")
    if mw_per_mvar < 0.0:
        raise ValueError("mw_per_mvar must be non-negative")
    return abs(q_mvar) * mw_per_mvar


def capacity_split(p_nom: float = 50.0, pfr_reserve: float = 10.0,
                   volt_reserve: float = 0.0, mw_per_mvar: float = 1.0) -> dict:
    """Allocate scalar MW-equivalent reserves before leaving capacity to arbitrage.

    ``volt_reserve`` is in Mvar and is converted using the explicitly
    pedagogical ``mw_per_mvar`` factor; this is not a P-Q capability calculation.
    Shortfall fields expose demand that could not fit within ``p_nom``.
    """
    if not all(math.isfinite(value) for value in (p_nom, pfr_reserve, volt_reserve)):
        raise ValueError("rating and reserve requests must be finite")
    if p_nom <= 0.0:
        raise ValueError("p_nom must be positive")
    if pfr_reserve < 0.0 or volt_reserve < 0.0:
        raise ValueError("reserve requests must be non-negative")
    volt_equivalent = mvar_to_mw_equivalent(volt_reserve, mw_per_mvar)
    pfr = min(pfr_reserve, p_nom)
    volt = min(volt_equivalent, p_nom - pfr)
    arbitrage = p_nom - pfr - volt
    return dict(
        pfr=pfr,
        volt=volt,
        arbitrage=arbitrage,
        total=p_nom,
        pfr_shortfall=pfr_reserve - pfr,
        volt_shortfall=volt_equivalent - volt,
    )


def pmax_for_q(s_nom_mva: float, q_mvar: float) -> float:
    """能力圆 P^2 + Q^2 <= S_nom^2 下，给定无功 Q 的最大有功 P（MW）。"""
    if not math.isfinite(s_nom_mva) or s_nom_mva <= 0.0:
        raise ValueError("s_nom_mva must be finite and positive")
    if not math.isfinite(q_mvar):
        raise ValueError("q_mvar must be finite")
    if abs(q_mvar) > s_nom_mva:
        raise ValueError("|q_mvar| cannot exceed s_nom_mva")
    return math.sqrt(s_nom_mva ** 2 - q_mvar ** 2)


def arbitrage_active_limit(s_nom_mva: float = 50.0, q_reserve_mvar: float = 5.0,
                           pfr_reserve_mw: float = 10.0) -> float:
    """能力圆口径下的套利有功上限 = sqrt(S_nom^2 - Q^2) - PFR（MW，非负）。"""
    if not math.isfinite(pfr_reserve_mw) or pfr_reserve_mw < 0.0:
        raise ValueError("pfr_reserve_mw must be finite and non-negative")
    pmax = pmax_for_q(s_nom_mva, q_reserve_mvar)
    return max(0.0, pmax - pfr_reserve_mw)


def pfr_energy_margin(pfr_mw: float, duration_h: float = 0.25,
                      eta_chg: float = 0.95, eta_dis: float = 0.95) -> dict:
    """一次调频备用所需的电池侧能量裕度（MWh）。

    up_mwh_battery：向上响应（放电）duration_h 需预留的电池侧能量
    = PFR × duration_h / η_dis；
    down_mwh_battery：向下响应（充电）duration_h 需预留的电池侧空余容量
    = PFR × duration_h × η_chg。
    """
    if not math.isfinite(pfr_mw) or pfr_mw < 0.0:
        raise ValueError("pfr_mw must be finite and non-negative")
    if not math.isfinite(duration_h) or duration_h <= 0.0:
        raise ValueError("duration_h must be finite and positive")
    if not all(0.0 < eta <= 1.0 for eta in (eta_chg, eta_dis)):
        raise ValueError("efficiencies must be in (0, 1]")
    return {
        "up_mwh_battery": pfr_mw * duration_h / eta_dis,
        "down_mwh_battery": pfr_mw * duration_h * eta_chg,
    }
# @AI_GENERATED: end