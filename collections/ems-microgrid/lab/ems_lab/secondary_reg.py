"""第 04 章核心模块：二次调频调压（积分平移）与多机功率分配。

参数与约定对齐章节 04.2 / 04.3 / 04.4 手算：
- 二次调频：P_ref[k+1] = P_ref[k] - K_I·Δf[k]·Δt（频率低 Δf<0 → 参考点上调）。
- 二次调压：Q_ref[k+1] = Q_ref[k] - K_Iq·ΔU[k]·Δt（电压低 ΔU<0 → 参考点上调）。
- 多机分配：ΔP_i = ΔP_total × D_p,i / ΣD_p（等调差率时按容量分配）。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_secondary_reg.py。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass
class SecondaryConfig:
    """二次调频/调压参数（教学示例默认值，对齐正文 04.2 / 04.3）。"""

    k_i: float = 13.333   # 二次调频积分系数（MW/(Hz·s)）
    k_iq: float = 20.0    # 二次调压积分系数（Mvar/(kV·s)）
    dt: float = 1.0       # 离散步长（s）

    def __post_init__(self):
        if self.k_i <= 0:
            raise ValueError(f"K_I 必须为正，实际 {self.k_i}")
        if self.k_iq <= 0:
            raise ValueError(f"K_Iq 必须为正，实际 {self.k_iq}")
        if self.dt <= 0:
            raise ValueError(f"Δt 必须为正，实际 {self.dt}")


def secondary_pf_ref_step(p_ref_mw: float, delta_f_hz: float, k_i: float, dt: float) -> float:
    """二次调频积分一步：P_ref -= K_I·Δf·Δt（频率低 Δf<0 → 参考点上调）。"""
    return p_ref_mw - k_i * delta_f_hz * dt


def secondary_qu_ref_step(q_ref_mvar: float, delta_u_kv: float, k_iq: float, dt: float) -> float:
    """二次调压积分一步：Q_ref -= K_Iq·ΔU·Δt（电压低 ΔU<0 → 参考点上调）。"""
    return q_ref_mvar - k_iq * delta_u_kv * dt


def _check_d_p_list(d_p_list: Sequence[float]) -> float:
    """校验下垂系数序列并返回总和（ΣD_p 必须为正，避免零分母）。"""
    if not d_p_list:
        raise ValueError("D_p 列表不能为空")
    total = float(sum(d_p_list))
    if total <= 0:
        raise ValueError(f"ΣD_p 必须为正，实际 {total}")
    return total


def steady_delta_f(delta_p_total_mw: float, d_p_list: Sequence[float]) -> float:
    """多机并联下垂稳态频差：Δf = −ΔP_total / ΣD_p。"""
    return -delta_p_total_mw / _check_d_p_list(d_p_list)


def pf_share(delta_p_total_mw: float, d_p_list: Sequence[float]) -> list[float]:
    """多机按 D_p 比例分配：ΔP_i = ΔP_total × D_p,i / ΣD_p。

    等调差率时 D_p,i ∝ P_n,i，退化为按容量分配。
    """
    d_total = _check_d_p_list(d_p_list)
    return [delta_p_total_mw * d / d_total for d in d_p_list]
