"""第 03 章核心模块：P-f / Q-U 下垂特性（有功管频率、无功管电压）。

参数与约定对齐章节 03.2 / 03.3 手算：
- D_p：有功下垂系数（MW/Hz），D_p = P_n × 100 / (δ% × f_n)。
- D_q：无功下垂系数（Mvar/kV），D_q = Q_n × 100 / (δ_q% × U_n)。
- ΔP = −D_p·Δf：频率下降（Δf<0）→ 有功增发（ΔP>0）。
- ΔQ = −D_q·ΔU：电压下降（ΔU<0）→ 无功增发（ΔQ>0）。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_droop.py。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DroopConfig:
    """P-f / Q-U 下垂参数（教学示例默认值，对齐正文 03.2 / 03.3）。"""

    p_n_mw: float = 20.0      # 储能有功额定（MW）
    droop_pct: float = 3.0    # 有功调差率 δ（%）
    f_n: float = 50.0         # 额定频率（Hz）
    q_n_mvar: float = 10.0    # 无功额定（Mvar，教学值）
    droop_q_pct: float = 5.0  # 电压调差率 δ_q（%）
    u_n: float = 10.0         # 额定电压（kV）

    def __post_init__(self):
        if self.p_n_mw <= 0:
            raise ValueError(f"P_n 必须为正，实际 {self.p_n_mw}")
        if self.droop_pct <= 0:
            raise ValueError(f"δ% 必须为正，实际 {self.droop_pct}")
        if self.f_n <= 0:
            raise ValueError(f"f_n 必须为正，实际 {self.f_n}")
        if self.q_n_mvar <= 0:
            raise ValueError(f"Q_n 必须为正，实际 {self.q_n_mvar}")
        if self.droop_q_pct <= 0:
            raise ValueError(f"δ_q% 必须为正，实际 {self.droop_q_pct}")
        if self.u_n <= 0:
            raise ValueError(f"U_n 必须为正，实际 {self.u_n}")


def droop_gain_mw_per_hz(p_n_mw: float, droop_pct: float, f_n: float = 50.0) -> float:
    """有功下垂系数 D_p = P_n × 100 / (δ% × f_n)，单位 MW/Hz。"""
    return p_n_mw * 100.0 / (droop_pct * f_n)


def pf_droop_delta_p(delta_f_hz: float, d_p: float) -> float:
    """P-f 下垂：ΔP = −D_p·Δf（频率下降 Δf<0 → 增发 ΔP>0）。"""
    return -d_p * delta_f_hz


def pf_droop_delta_f(delta_p_mw: float, d_p: float) -> float:
    """P-f 下垂反解：Δf = −ΔP / D_p（增发 ΔP>0 → 频率下降 Δf<0）。"""
    return -delta_p_mw / d_p


def droop_gain_mvar_per_kv(q_n_mvar: float, droop_q_pct: float, u_n: float = 10.0) -> float:
    """无功下垂系数 D_q = Q_n × 100 / (δ_q% × U_n)，单位 Mvar/kV。"""
    return q_n_mvar * 100.0 / (droop_q_pct * u_n)


def qu_droop_delta_q(delta_u_kv: float, d_q: float) -> float:
    """Q-U 下垂：ΔQ = −D_q·ΔU（电压下降 ΔU<0 → 增发无功 ΔQ>0）。"""
    return -d_q * delta_u_kv


def qu_droop_delta_u(delta_q_mvar: float, d_q: float) -> float:
    """Q-U 下垂反解：ΔU = −ΔQ / D_q（增发无功 ΔQ>0 → 电压下降 ΔU<0）。"""
    return -delta_q_mvar / d_q
