# @AI_GENERATED
"""辅助服务叠加的容量分配

对应章节：08 辅助服务叠加

教学示例（对齐 08.3）：
  额定 50MW，一次调频（PFR）备用 10MW，剩余 40MW 用于套利放电。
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
# @AI_GENERATED: end