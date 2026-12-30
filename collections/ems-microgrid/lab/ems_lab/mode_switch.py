"""第 02 章核心模块：微网运行方式与切换控制（故障解列判据 + 同期并列条件）。

参数与约定对齐章节 02.3 / 02.4 手算：
- 失压判据：U_pcc < U_set 且 持续时间 t > t_set（幅值 + 持续时间双重条件）。
- 频率越限判据：|f − f_n| > f_set 且 持续时间 t > t_set。
- 同期并列三条件：|ΔU| ≤ 0.1 kV、|Δf| ≤ 0.2 Hz、|Δθ| ≤ 10°（与第 11 章 switch.py 一致）。
- 相角差合成压差（幅值相等时）：ΔU = 2·sin(Δθ/2)（pu）；一般式为 |U1∠θ1 − U2∠θ2|。

口径提醒：本章 ΔU/Δf 为微网侧与主网侧的“两侧之差”（同期并列条件）；
第 03 章起的 Δf = f − f_n、ΔU = U − U_n 为“相对额定值的偏差”，两者不可混用。

全部为无状态的纯计算函数，数值与正文手算一致，一致性测试见 tests/test_mode_switch.py。
"""
from __future__ import annotations

import math

DU_MAX_KV = 0.1
DF_MAX_HZ = 0.2
DTHETA_MAX_DEG = 10.0


def undervoltage_trip(u_pu: float, u_set: float, t_s: float, t_set: float) -> bool:
    """失压判据：U_pcc < U_set 且持续时间 t > t_set 才动作（t 单位为秒或毫秒，与 t_set 一致）。"""
    return u_pu < u_set and t_s > t_set


def frequency_trip(f_hz: float, f_n: float, f_set: float, t_s: float, t_set: float) -> bool:
    """频率越限判据：|f − f_n| > f_set 且持续时间 t > t_set 才动作。"""
    return abs(f_hz - f_n) > f_set and t_s > t_set


def phase_voltage_diff_pu(dtheta_deg: float, u1_pu: float = 1.0, u2_pu: float = 1.0) -> float:
    """两侧电压相量差的幅值（pu）。

    一般式 sqrt(U1² + U2² − 2·U1·U2·cosΔθ)；幅值相等且为 1 pu 时简化为 2·sin(Δθ/2)。
    10° 相角差 → 2·sin(5°) ≈ 0.1743 pu。
    """
    if u1_pu < 0 or u2_pu < 0:
        raise ValueError("电压幅值不能为负")
    rad = math.radians(dtheta_deg)
    return math.sqrt(u1_pu ** 2 + u2_pu ** 2 - 2.0 * u1_pu * u2_pu * math.cos(rad))


def sync_ok(du_kv: float, df_hz: float, dtheta_deg: float,
            du_max_kv: float = DU_MAX_KV,
            df_max_hz: float = DF_MAX_HZ,
            dtheta_max_deg: float = DTHETA_MAX_DEG) -> bool:
    """同期并列是否满足三条件（两侧压差、频差、相角差均在允许范围内）。"""
    return (
        abs(du_kv) <= du_max_kv
        and abs(df_hz) <= df_max_hz
        and abs(dtheta_deg) <= dtheta_max_deg
    )
