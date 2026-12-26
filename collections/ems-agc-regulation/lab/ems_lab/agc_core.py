# @AI_GENERATED
"""AGC 二次调频教材计算库。

正文所有手算结果都由本模块复现，tests/test_agc_core.py 逐条断言。
全部参数均为教学示例，现场以项目适用的调度规程、细则与并网协议为准。

章节对应：
    01  ACE、两区域事件、控制模式            ace / two_area_event / mode_signal
    02  限速链、指令死区、轨迹限速            ramp_chain / accept_target / ramp_step
    03  储能能力窗口、分配、补差              pcs_active_limit_mw / unit_limits / allocate / supplement
    04  事件分段、K1/K2/K3、Kp、调节深度 D    simulate_step / analyze_segment / k_indices
    05  区域规则、Kp 与价格上限                REGIONS / region_indices
    06  IEC 104 帧、一次调频计算与协调、状态机 build_setpoint_frame / pfr_delta_mw / reserve_adjusted_range / PfrAgcCoordinator / AgcStateMachine
    07  投运率、结算                          availability / mileage_revenue / capacity_revenue
    07b 月度序列、吞吐电量、成本、投资回报、市场出清 month_sequence / energy_flow / investment_metrics / clear_market
"""
from __future__ import annotations

import math
import struct
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple

FN_HZ = 50.0


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(value, hi))


def sign(x: float) -> int:
    return (x > 0) - (x < 0)


# --------------------------------------------------------------------------
# 主线电站参数卡（附录 A）
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class StationCard:
    pn_mw: float = 100.0          # 额定功率
    e_mwh: float = 200.0          # 额定能量
    n_units: int = 4              # 储能单元数（每单元 25 MW / 50 MWh）
    soc_min: float = 0.10         # SOC 运行下限
    soc_max: float = 0.90         # SOC 运行上限
    t_hold_h: float = 0.25        # 能量约束的持续时间要求（15 min）
    ramp_mw_s: float = 2.0        # EMS 轨迹限速（软件）
    deadband_mw: float = 0.3      # 指令死区
    band_mw: float = 1.0          # 起止判定带（1% Pn）
    pcs_delay_s: float = 0.8      # 主站发令到 PCS 开始动作的总时延（A1 实测）
    tracking_bias_mw: float = 0.15  # 稳态跟踪偏差（A1 实测）


STATION = StationCard()


# --------------------------------------------------------------------------
# 01 ACE 与控制模式
# --------------------------------------------------------------------------
def ace(dp_tie_mw: float, b_mw_per_hz: float, df_hz: float) -> float:
    """ACE = ΔP_tie + B·Δf。B 取正值、单位 MW/Hz；ΔP_tie 送出为正；ACE<0 表示需增出力。"""
    return dp_tie_mw + b_mw_per_hz * df_hz


def b_from_nerc(b_mw_per_01hz: float) -> float:
    """NERC 写法 ACE = ΔP_tie − 10B·Δf 中 B 为负值、单位 MW/0.1Hz，换算为本书的正值 MW/Hz。"""
    return -10.0 * b_mw_per_01hz


def two_area_event(beta_self: float, beta_other: float, dp_loss_mw: float,
                   fault_in_self: bool) -> Tuple[float, float]:
    """一次调频稳定后（AGC 尚未动作）的 Δf 与本区 ΔP_tie。

    Δf = −ΔP_loss / (β_self + β_other)
    故障在本区：本区少送（被支援）ΔP_tie = −β_other·ΔP_loss/β
    故障在邻区：本区多送（支援） ΔP_tie = +β_self·ΔP_loss/β
    """
    beta = beta_self + beta_other
    df = -dp_loss_mw / beta
    if fault_in_self:
        dp_tie = -beta_other * dp_loss_mw / beta
    else:
        dp_tie = beta_self * dp_loss_mw / beta
    return df, dp_tie


def mode_signal(mode: str, dp_tie_mw: float, b_mw_per_hz: float, df_hz: float) -> float:
    """三种控制模式的区域调节需求（负值 = 需增出力）。"""
    mode = mode.upper()
    if mode == "FFC":
        return b_mw_per_hz * df_hz
    if mode == "FTC":
        return dp_tie_mw
    if mode == "TBC":
        return ace(dp_tie_mw, b_mw_per_hz, df_hz)
    raise ValueError(f"未知控制模式: {mode}")


# --------------------------------------------------------------------------
# 02 限速链、指令死区、轨迹限速
# --------------------------------------------------------------------------
def pn_per_min_to_mw_s(rate_pn_per_min: float, pn_mw: float = STATION.pn_mw) -> float:
    return rate_pn_per_min * pn_mw / 60.0


def ramp_chain(layers_mw_s: Dict[str, float], v_required_mw_s: float,
               margin: float = 1.2) -> dict:
    """多级限速取最小值，并给出瓶颈层与是否满足 v_required × margin。"""
    bottleneck = min(layers_mw_s, key=layers_mw_s.get)
    effective = layers_mw_s[bottleneck]
    target = v_required_mw_s * margin
    return {
        "effective_mw_s": effective,
        "bottleneck": bottleneck,
        "target_mw_s": round(target, 4),
        "pass": effective >= target - 1e-9,
    }


def accept_target(p_new: float, p_current_target: float, deadband_mw: float) -> bool:
    """指令死区：与当前有效目标比较，变化量 ≥ 死区才更新目标（等于死区算更新）。"""
    return abs(p_new - p_current_target) >= deadband_mw - 1e-12


def deadband_upper_limit(min_step_mw: float, dp_allow_mw: float, ratio: float = 0.3) -> float:
    """死区上限 = min(最小指令步长/2, ratio × 允许偏差)。后一项保证被忽略的变化不吃掉 K3。"""
    return min(min_step_mw / 2.0, ratio * dp_allow_mw)


def ramp_step(p_ref: float, p_target: float, ramp_mw_s: float, dt_s: float) -> float:
    """轨迹限速：参考值每步最多移动 ramp×dt，目标值本身不被改写。"""
    step = ramp_mw_s * dt_s
    return p_ref + clamp(p_target - p_ref, -step, step)


def ramp_time_s(dp_mw: float, ramp_mw_s: float) -> float:
    return abs(dp_mw) / ramp_mw_s


# --------------------------------------------------------------------------
# 03 储能能力窗口、分配、补差
# --------------------------------------------------------------------------
@dataclass
class Unit:
    name: str
    soc: float
    p_mw: float
    pn_mw: float = 25.0
    e_mwh: float = 50.0
    p_avail_mw: Optional[float] = None   # PCS/系统降额后的可用功率幅值；None = 额定
    q_mvar: float = 0.0                  # 当前无功出力（Mvar），用于 P-Q 耦合
    s_mva: Optional[float] = None        # PCS 视在容量（MVA）；None = pn_mw
    bms_limit_mw: Optional[float] = None  # BMS 放电/功率限流（温度折减前）
    charge_limit_mw: Optional[float] = None  # BMS 充电限流；None = 同放电限额
    temp_derate: float = 1.0             # 温度折减系数（0~1）
    soh: float = 1.0                     # 健康度，用于折算可用能量 E_eff = E·SOH
    soc_margin: float = 0.0              # SOC 估算误差裕度，运行边界再收紧此值


def pcs_active_limit_mw(s_mva: float, q_mvar: float) -> float:
    """PCS 视在容量与无功出力约束下的有功上限：sqrt(S² − Q²)。"""
    return math.sqrt(max(0.0, s_mva * s_mva - q_mvar * q_mvar))


def unit_available_power(u: Unit) -> Tuple[float, float]:
    """单元当前可用功率幅值（放电、充电），已计入 P-Q、BMS 限流与温度折减。"""
    s_mva = u.pn_mw if u.s_mva is None else u.s_mva
    pcs_limit = pcs_active_limit_mw(s_mva, u.q_mvar)
    base_dis = pcs_limit if u.p_avail_mw is None else min(pcs_limit, u.p_avail_mw)
    if u.bms_limit_mw is not None:
        base_dis = min(base_dis, u.bms_limit_mw)
    base_chg = base_dis if u.charge_limit_mw is None else min(base_dis, u.charge_limit_mw)
    derate = clamp(u.temp_derate, 0.0, 1.0)
    return max(0.0, base_dis * derate), max(0.0, base_chg * derate)


def unit_limits(u: Unit, card: StationCard = STATION) -> Tuple[float, float]:
    """单元功率窗口 [p_min, p_max]（放电为正）。

    P_pq = sqrt(S² − Q²)
    P_avail = min(P_pq, P_CS降额, BMS限流) × 温度折减
    E_eff = E × SOH
    p_max = min(P_avail, max(0, (SOC − SOC_min − SOC裕度)·E_eff / T_hold))
    p_min = −min(P_charge_avail, max(0, (SOC_max − SOC − SOC裕度)·E_eff / T_hold))
    """
    p_dis_avail, p_chg_avail = unit_available_power(u)
    e_eff = u.e_mwh * clamp(u.soh, 0.0, 1.0)
    soc_dis = u.soc - card.soc_min - u.soc_margin
    soc_chg = card.soc_max - u.soc - u.soc_margin
    p_max = min(p_dis_avail, max(0.0, soc_dis * e_eff / card.t_hold_h))
    p_min = -min(p_chg_avail, max(0.0, soc_chg * e_eff / card.t_hold_h))
    return p_min, p_max


def water_fill(amount: float, weights: Dict[str, float], rooms: Dict[str, float]) -> Dict[str, float]:
    """按权重分配非负 amount，单元满额后把剩余量转给其他单元。"""
    alloc = {k: 0.0 for k in rooms}
    remaining = amount
    active = {k for k in rooms if rooms[k] > 1e-12 and weights.get(k, 0.0) > 0}
    while remaining > 1e-9 and active:
        w_sum = sum(weights[k] for k in active)
        saturated = set()
        for k in active:
            share = remaining * weights[k] / w_sum
            if alloc[k] + share >= rooms[k] - 1e-12:
                saturated.add(k)
        if not saturated:
            for k in active:
                alloc[k] += remaining * weights[k] / w_sum
            remaining = 0.0
            break
        for k in saturated:
            remaining -= rooms[k] - alloc[k]
            alloc[k] = rooms[k]
        active -= saturated
    return alloc


def allocate(units: Sequence[Unit], p_total_target: float, mode: str = "available",
             card: StationCard = STATION) -> dict:
    """把全站目标分给各单元。返回 setpoints、各单元增量与未能分配的缺口 shortfall。

    mode:
        capacity  按额定功率比例（满额单元的份额转给其他单元）
        available 按当前方向的可调空间比例
        soc       按可用能量比例（放电看 SOC−SOC_min，充电看 SOC_max−SOC）
    """
    # 单元原有出力先截断到当前窗口（SOC 变化会让窗口收缩）
    base = {}
    for u in units:
        p_min, p_max = unit_limits(u, card)
        base[u.name] = clamp(u.p_mw, p_min, p_max)
    delta = p_total_target - sum(base.values())
    direction = sign(delta)
    rooms: Dict[str, float] = {}
    for u in units:
        p_min, p_max = unit_limits(u, card)
        rooms[u.name] = max(0.0, (p_max - base[u.name]) if direction > 0 else (base[u.name] - p_min))
    if mode == "capacity":
        weights = {u.name: u.pn_mw for u in units}
    elif mode == "available":
        weights = dict(rooms)
    elif mode == "soc":
        if direction > 0:
            weights = {u.name: max(0.0, u.soc - card.soc_min) * u.e_mwh for u in units}
        else:
            weights = {u.name: max(0.0, card.soc_max - u.soc) * u.e_mwh for u in units}
    else:
        raise ValueError(f"未知分配模式: {mode}")
    fill = water_fill(abs(delta), weights, rooms)
    increments = {k: direction * v for k, v in fill.items()}
    setpoints = {u.name: round(base[u.name] + increments[u.name], 6) for u in units}
    shortfall = round(abs(delta) - sum(fill.values()), 6)
    return {"setpoints": setpoints, "increments": increments, "shortfall": shortfall}


def allocate_absolute(units: Sequence[Unit], p_total_target: float, mode: str = "soc",
                      card: StationCard = STATION) -> dict:
    """全量重分配：按全站目标从零分配，各单元与全站同号，不产生单元间环流。

    mode: available（按该方向窗口比例）| soc（按该方向可用能量比例）| capacity
    """
    direction = sign(p_total_target)
    rooms, weights = {}, {}
    for u in units:
        p_min, p_max = unit_limits(u, card)
        rooms[u.name] = max(0.0, p_max if direction > 0 else -p_min)
        if mode == "soc":
            e = (u.soc - card.soc_min) if direction > 0 else (card.soc_max - u.soc)
            weights[u.name] = max(0.0, e) * u.e_mwh
        elif mode == "available":
            weights[u.name] = rooms[u.name]
        else:
            weights[u.name] = u.pn_mw
    fill = water_fill(abs(p_total_target), weights, rooms)
    setpoints = {u.name: round(direction * fill[u.name], 6) for u in units}
    return {"setpoints": setpoints, "shortfall": round(abs(p_total_target) - sum(fill.values()), 6)}


def circulation_mw(setpoints: Dict[str, float]) -> float:
    """单元间环流功率 = (Σ|p_i| − |Σp_i|) / 2：一部分单元放电、另一部分同时充电的功率。"""
    return (sum(abs(v) for v in setpoints.values()) - abs(sum(setpoints.values()))) / 2.0


def supplement(units: Sequence[Unit], setpoints: Dict[str, float], actuals: Dict[str, float],
               threshold_mw: float = 0.5, card: StationCard = STATION) -> Dict[str, float]:
    """动态补差：执行不到位的单元，目标改为其实际出力，缺口按其余单元的剩余空间分配。"""
    gap = sum(setpoints[k] - actuals[k] for k in setpoints)
    if abs(gap) < threshold_mw:
        return dict(setpoints)
    direction = sign(gap)
    new = dict(setpoints)
    short_units = {k for k in setpoints if direction * (setpoints[k] - actuals[k]) > threshold_mw / 10}
    rooms: Dict[str, float] = {}
    for u in units:
        if u.name in short_units:
            new[u.name] = actuals[u.name]
            rooms[u.name] = 0.0
            continue
        p_min, p_max = unit_limits(u, card)
        rooms[u.name] = max(0.0, (p_max - setpoints[u.name]) if direction > 0
                            else (setpoints[u.name] - p_min))
    fill = water_fill(abs(gap), rooms, rooms)
    for k, v in fill.items():
        new[k] = round(new[k] + direction * v, 6)
    return new


# --------------------------------------------------------------------------
# 04 / 05 指标、区域规则
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class RegionRule:
    name: str
    v_n_pn_per_min: float       # 标准调节速率
    t_n_s: float                # 标准响应时间
    dp_allow_pct: float         # 允许调节偏差（% Pn）
    k1_cap: float               # K1 上限
    kp_mode: str                # product | weighted
    cmd_cycle_s: float          # 主站指令周期
    settlement: str             # capacity | mileage | market
    availability_min: float     # 投运率要求
    mileage_price: float = 0.0  # 元/MW（固定价里程补偿）
    capacity_price: float = 0.0  # 元/(MW·h)
    kp_min: float = 0.0         # 容量补偿的性能门槛
    kp_max: Optional[float] = None  # 市场规则下的 Kp 上限（如 2024 年 196 号文原则上 ≤ 2）
    mileage_price_cap: Optional[float] = None  # 里程出清价上限（元/MW，如 15）


REGIONS: Dict[str, RegionRule] = {
    "A": RegionRule("规则甲", 1.0, 60.0, 1.5, 3.0, "weighted", 8.0, "capacity", 0.98,
                    capacity_price=1.0, kp_min=0.8),
    "B": RegionRule("规则乙", 1.0, 30.0, 1.0, 5.0, "product", 4.0, "mileage", 0.98,
                    mileage_price=6.0),
    "C": RegionRule("规则丙", 1.5, 30.0, 1.0, 5.0, "product", 4.0, "market", 0.95,
                    kp_max=2.0, mileage_price_cap=15.0),
}
MAIN_RULE = REGIONS["B"]


def k1_index(v_mw_s: float, rule: RegionRule = MAIN_RULE, pn_mw: float = STATION.pn_mw) -> float:
    """K1 = v / v_N，上限 k1_cap。"""
    v_n = pn_per_min_to_mw_s(rule.v_n_pn_per_min, pn_mw)
    return min(v_mw_s / v_n, rule.k1_cap)


def k2_index(t_resp_s: Optional[float], rule: RegionRule = MAIN_RULE) -> float:
    """K2 = 1 − t / t_N，取值 [0, 1]；未响应（None）记 0。"""
    if t_resp_s is None:
        return 0.0
    return clamp(1.0 - t_resp_s / rule.t_n_s, 0.0, 1.0)


def k3_index(dp_mw: float, rule: RegionRule = MAIN_RULE, pn_mw: float = STATION.pn_mw) -> float:
    """K3 = 1 − Δp / Δp_allow，取值 [0, 1]。"""
    allow = rule.dp_allow_pct / 100.0 * pn_mw
    return clamp(1.0 - dp_mw / allow, 0.0, 1.0)


def kp_combine(k1: float, k2: float, k3: float, mode: str = "product") -> float:
    if mode == "product":
        return k1 * k2 * k3
    if mode == "weighted":
        return 0.25 * (2.0 * k1 + k2 + k3)
    raise ValueError(f"未知 Kp 合成方式: {mode}")


def pfr_delta_mw(df_hz: float, pn_mw: float = STATION.pn_mw, droop_pct: float = 5.0,
                 deadband_hz: float = 0.0, reserve_up_mw: Optional[float] = None,
                 reserve_down_mw: Optional[float] = None, fn_hz: float = FN_HZ) -> float:
    """一次调频增量：死区内为 0，死区外按调差率下垂，并按备用容量限幅。

    K_droop = Pn / ((droop_pct / 100) · f_N)   （MW/Hz）
    ΔP_pfr = −K_droop · (Δf − sign(Δf) · deadband_hz)
    """
    if abs(df_hz) <= deadband_hz + 1e-12:
        return 0.0
    k_droop = pn_mw / ((droop_pct / 100.0) * fn_hz)
    excess = df_hz - sign(df_hz) * deadband_hz
    dp = -k_droop * excess
    up_limit = pn_mw if reserve_up_mw is None else max(0.0, reserve_up_mw)
    down_limit = pn_mw if reserve_down_mw is None else max(0.0, reserve_down_mw)
    return clamp(dp, -down_limit, up_limit)


def reserve_adjusted_range(p_min: float, p_max: float, reserve_up_mw: float,
                           reserve_down_mw: float) -> dict:
    """从 AGC 可调范围中预留一次调频上/下调容量，返回上送主站的有效范围。"""
    up = max(0.0, reserve_up_mw)
    down = max(0.0, reserve_down_mw)
    lo = p_min + down
    hi = p_max - up
    return {"p_min": lo, "p_max": hi, "feasible": lo <= hi}


def simulate_step(p_start: float, p_target: float, card: StationCard = STATION,
                  t_end_s: float = 60.0, dt_s: float = 0.1, ramp_mw_s: Optional[float] = None,
                  delay_s: Optional[float] = None, bias_mw: Optional[float] = None,
                  p0_offset_mw: float = 0.0, zero_pause_s: float = 0.0) -> List[Tuple[float, float]]:
    """生成阶跃指令的并网点出力曲线：纯时延 + 恒速爬坡 + 稳态偏差。

    zero_pause_s：功率过零时 PCS 充放电模式切换的停顿时间（过零试验用）。
    """
    ramp = card.ramp_mw_s if ramp_mw_s is None else ramp_mw_s
    delay = card.pcs_delay_s if delay_s is None else delay_s
    bias = card.tracking_bias_mw if bias_mw is None else bias_mw
    d = sign(p_target - p_start)
    p_from = p_start + p0_offset_mw
    p_final = p_target + bias
    crosses = zero_pause_s > 0 and p_from * p_final < 0
    t_zero = delay + abs(p_from) / ramp if crosses else None
    trace = []
    n = int(round(t_end_s / dt_s))
    for i in range(n + 1):
        t = round(i * dt_s, 6)
        if t <= delay:
            p = p_from
        else:
            t_move = t - delay
            if t_zero is not None and t > t_zero:
                t_move = max(t_zero - delay, t - delay - zero_pause_s)
            p = p_from + d * ramp * t_move
            if d * (p - p_final) > 0:
                p = p_final
        trace.append((t, round(p, 6)))
    return trace


def _crossing(trace: Sequence[Tuple[float, float]], cond_value, start_t: float) -> Optional[float]:
    """首个满足 cond_value(p) >= 0 的时刻（线性插值）。"""
    prev = None
    for t, p in trace:
        if t < start_t:
            continue
        val = cond_value(p)
        if val >= -1e-12:
            if prev is None:
                return t
            t0, v0 = prev
            if val == v0:
                return t
            return t0 + (t - t0) * (0 - v0) / (val - v0)
        prev = (t, val)
    return None


@dataclass
class SegmentResult:
    t_resp_s: Optional[float]
    t_leave_s: Optional[float]
    t_enter_s: Optional[float]
    v_mw_s: Optional[float]
    dp_mw: Optional[float]
    p_end_mw: Optional[float]
    depth_mw: float


def analyze_segment(trace: Sequence[Tuple[float, float]], t_cmd_s: float, p_start: float,
                    p_target: float, band_mw: float = STATION.band_mw,
                    steady_delay_s: float = 5.0, steady_len_s: float = 30.0) -> SegmentResult:
    """事件分段计算。

    t_leave：出力沿指令方向越出 p_start ± band 的时刻 → t_resp = t_leave − t_cmd
    t_enter：出力进入 p_target ± band 的时刻
    v       = (|ΔP| − 2·band) / (t_enter − t_leave)
    Δp      = 稳态窗口 [t_enter+5 s, t_enter+35 s] 内 |P − P_target| 的平均值
    D       = |P_end − P_start|，P_end 取稳态窗口均值
    """
    d = sign(p_target - p_start)
    t_leave = _crossing(trace, lambda p: d * (p - p_start) - band_mw, t_cmd_s)
    if t_leave is None:
        return SegmentResult(None, None, None, None, None, None, 0.0)
    t_enter = _crossing(trace, lambda p: d * (p - p_target) + band_mw, t_leave)
    if t_enter is None:
        return SegmentResult(t_leave - t_cmd_s, t_leave, None, None, None, None, 0.0)
    span = abs(p_target - p_start) - 2 * band_mw
    v = span / (t_enter - t_leave) if t_enter > t_leave else None
    w0, w1 = t_enter + steady_delay_s, t_enter + steady_delay_s + steady_len_s
    window = [p for t, p in trace if w0 - 1e-9 <= t <= w1 + 1e-9]
    dp = sum(abs(p - p_target) for p in window) / len(window)
    p_end = sum(window) / len(window)
    return SegmentResult(round(t_leave - t_cmd_s, 6), round(t_leave, 6), round(t_enter, 6),
                         None if v is None else round(v, 6), round(dp, 6), round(p_end, 6),
                         round(abs(p_end - p_start), 6))


def region_indices(seg: SegmentResult, rule: RegionRule = MAIN_RULE,
                   pn_mw: float = STATION.pn_mw) -> dict:
    """按区域规则计算 K1/K2/K3/Kp。未响应段 K1=K2=K3=0。"""
    if seg.v_mw_s is None or seg.dp_mw is None:
        k1 = 0.0
        k3 = 0.0
    else:
        k1 = k1_index(seg.v_mw_s, rule, pn_mw)
        k3 = k3_index(seg.dp_mw, rule, pn_mw)
    k2 = k2_index(seg.t_resp_s, rule)
    kp = kp_combine(k1, k2, k3, rule.kp_mode)
    if rule.kp_max is not None:
        kp = min(kp, rule.kp_max)
    return {"K1": k1, "K2": k2, "K3": k3, "Kp": kp}


def k2_budget(stages_s: Dict[str, float]) -> float:
    return round(sum(stages_s.values()), 6)


A1_K2_STAGES = {
    "主站发令→通信网关收到": 0.15,
    "网关→EMS（站内协议转换）": 0.25,
    "EMS 处理周期": 0.20,
    "EMS→PCS 下发": 0.20,
    "出力爬过起始判定带（1 MW ÷ 2 MW/s）": 0.50,
}


# --------------------------------------------------------------------------
# 06 IEC 60870-5-104
# --------------------------------------------------------------------------
TYPE_M_ME_NC_1 = 13    # 短浮点测量值
TYPE_C_SC_NA_1 = 45    # 单点命令（AGC 投/退）
TYPE_C_SE_NA_1 = 48    # 归一化设点
TYPE_C_SE_NB_1 = 49    # 标度化设点
TYPE_C_SE_NC_1 = 50    # 短浮点设点
COT_PERCYC, COT_SPONT, COT_ACT, COT_ACTCON, COT_DEACT, COT_ACTTERM = 1, 3, 6, 7, 8, 10

U_FRAMES = {
    "STARTDT_ACT": 0x07, "STARTDT_CON": 0x0B,
    "STOPDT_ACT": 0x13, "STOPDT_CON": 0x23,
    "TESTFR_ACT": 0x43, "TESTFR_CON": 0x83,
}


def u_frame(name: str) -> bytes:
    return bytes([0x68, 0x04, U_FRAMES[name], 0x00, 0x00, 0x00])


def float_le(value: float) -> bytes:
    return struct.pack("<f", value)


def build_setpoint_frame(ioa: int, value: float, ca: int = 1, ns: int = 0, nr: int = 0,
                         cot: int = COT_ACT, select: bool = False, negative: bool = False) -> bytes:
    """C_SE_NC_1 I 帧：COT 2 字节、公共地址 2 字节、信息对象地址 3 字节。"""
    ctrl = struct.pack("<HH", (ns << 1) & 0xFFFF, (nr << 1) & 0xFFFF)
    cot_byte = (cot & 0x3F) | (0x40 if negative else 0)
    asdu = bytes([TYPE_C_SE_NC_1, 0x01, cot_byte, 0x00]) + struct.pack("<H", ca)
    asdu += struct.pack("<I", ioa)[:3] + float_le(value) + bytes([0x80 if select else 0x00])
    body = ctrl + asdu
    return bytes([0x68, len(body)]) + body


def parse_i_frame(frame: bytes) -> dict:
    if frame[0] != 0x68 or frame[1] != len(frame) - 2:
        raise ValueError("起始字节或长度错误")
    if frame[2] & 0x01:
        raise ValueError("不是 I 帧")
    ns, nr = struct.unpack("<HH", frame[2:6])
    type_id, vsq, cot_byte = frame[6], frame[7], frame[8]
    ca = struct.unpack("<H", frame[10:12])[0]
    ioa = int.from_bytes(frame[12:15], "little")
    out = {"ns": ns >> 1, "nr": nr >> 1, "type_id": type_id, "vsq": vsq,
           "cot": cot_byte & 0x3F, "negative": bool(cot_byte & 0x40), "ca": ca, "ioa": ioa}
    if type_id == TYPE_C_SE_NC_1:
        out["value"] = struct.unpack("<f", frame[15:19])[0]
        qos = frame[19]
        out["select"] = bool(qos & 0x80)
        out["ql"] = qos & 0x7F
    return out


def decode_qds(qds: int) -> dict:
    """测量值品质描述词：OV bit0、BL bit4、SB bit5、NT bit6、IV bit7。"""
    flags = {"OV": bool(qds & 0x01), "BL": bool(qds & 0x10), "SB": bool(qds & 0x20),
             "NT": bool(qds & 0x40), "IV": bool(qds & 0x80)}
    flags["usable"] = not (flags["IV"] or flags["NT"] or flags["OV"])
    return flags


def check_104_params(t0: float, t1: float, t2: float, t3: float, k: int, w: int) -> List[str]:
    """常见约束：t2 < t1，t3 > t1，w ≤ 2k/3。返回违规项。"""
    issues = []
    if not t2 < t1:
        issues.append("t2 应小于 t1")
    if not t3 > t1:
        issues.append("t3 应大于 t1")
    if w > 2 * k / 3:
        issues.append("w 应不大于 2k/3")
    if t0 <= 0:
        issues.append("t0 应为正")
    return issues


# --------------------------------------------------------------------------
# 06 目标校验、一次调频协调、状态机
# --------------------------------------------------------------------------
def validate_target(p_cmd: float, phys_min: float, phys_max: float,
                    avail_min: float, avail_max: float, quality_ok: bool = True) -> dict:
    """目标校验：非法值或越物理极限 → 拒绝（负确认）；越当前可调范围 → 截断并告警。"""
    if not quality_ok or p_cmd != p_cmd or p_cmd in (float("inf"), float("-inf")):
        return {"accept": False, "reason": "数值或品质无效", "target": None}
    if p_cmd < phys_min or p_cmd > phys_max:
        return {"accept": False, "reason": "超出物理极限", "target": None}
    target = clamp(p_cmd, avail_min, avail_max)
    reason = "截断到可调范围" if target != p_cmd else "正常"
    return {"accept": True, "reason": reason, "target": target}


class PfrAgcCoordinator:
    """一次调频与 AGC 协调：同向叠加，反向闭锁，越限时一次调频优先，频率回到死区后延时解锁。"""

    def __init__(self, unlock_delay_s: float = 10.0):
        self.unlock_delay_s = unlock_delay_s
        self.p_agc_eff: Optional[float] = None
        self.last_dir = 0
        self.t_pfr_end: Optional[float] = None

    def update(self, t: float, p_agc_cmd: float, dp_pfr: float, pfr_active: bool,
               p_min: float, p_max: float) -> dict:
        if pfr_active and dp_pfr != 0:
            self.last_dir = sign(dp_pfr)
            self.t_pfr_end = None
        elif self.last_dir != 0 and self.t_pfr_end is None:
            self.t_pfr_end = t
        in_window = self.last_dir != 0 and (
            pfr_active or (self.t_pfr_end is not None and t - self.t_pfr_end < self.unlock_delay_s))
        if not in_window:
            self.last_dir = 0
            self.t_pfr_end = None
        blocked = False
        if self.p_agc_eff is None:
            self.p_agc_eff = p_agc_cmd
        elif in_window and sign(p_agc_cmd - self.p_agc_eff) == -self.last_dir:
            blocked = True
        else:
            self.p_agc_eff = p_agc_cmd
        dp = dp_pfr if pfr_active else 0.0
        base = clamp(self.p_agc_eff, p_min - min(dp, 0.0), p_max - max(dp, 0.0))
        total = clamp(base + dp, p_min, p_max)
        return {"p_agc_eff": self.p_agc_eff, "p_total": round(total, 6), "blocked": blocked}


class AgcState(str, Enum):
    OFF = "退出"
    RECOVER = "恢复过渡"
    ON = "投入"
    SUSPEND = "暂停"
    BLOCK = "闭锁"


_TRANSITIONS = {
    (AgcState.OFF, "remote_on"): AgcState.RECOVER,
    (AgcState.RECOVER, "reached"): AgcState.ON,
    (AgcState.ON, "cmd_timeout"): AgcState.SUSPEND,
    (AgcState.ON, "comm_lost"): AgcState.SUSPEND,
    (AgcState.ON, "quality_invalid"): AgcState.SUSPEND,
    (AgcState.RECOVER, "comm_lost"): AgcState.SUSPEND,
    (AgcState.SUSPEND, "cmd_valid"): AgcState.RECOVER,
    (AgcState.SUSPEND, "long_loss"): AgcState.OFF,
    (AgcState.BLOCK, "reset"): AgcState.SUSPEND,
}


class AgcStateMachine:
    def __init__(self):
        self.state = AgcState.OFF
        self.remote = True
        self.log: List[Tuple[str, str, str]] = []

    def fire(self, event: str) -> AgcState:
        old = self.state
        if event in ("remote_off", "to_local"):
            self.remote = event != "to_local"
            new = AgcState.OFF
        elif event == "to_remote":
            self.remote = True
            new = old
        elif event == "fault" and old != AgcState.OFF:
            new = AgcState.BLOCK
        elif event == "remote_on" and not self.remote:
            new = old
        else:
            new = _TRANSITIONS.get((old, event), old)
        self.state = new
        self.log.append((old.value, event, new.value))
        return new

    @property
    def in_service(self) -> bool:
        return self.state in (AgcState.ON, AgcState.RECOVER)


# --------------------------------------------------------------------------
# 07 投运率与结算
# --------------------------------------------------------------------------
def availability(total_min: float, unavailable_min: float, exempt_min: float = 0.0) -> float:
    """投运率 = (总时长 − 豁免 − 不可用) / (总时长 − 豁免)。"""
    base = total_min - exempt_min
    return (base - unavailable_min) / base


def kp_weighted_by_depth(segments: Sequence[Tuple[float, float]]) -> float:
    """月度 Kp = Σ(D_i·Kp_i) / ΣD_i。"""
    d_sum = sum(d for d, _ in segments)
    return sum(d * k for d, k in segments) / d_sum if d_sum else 0.0


def mileage_revenue(depth_mw: float, kp: float, price_yuan_per_mw: float) -> float:
    return depth_mw * kp * price_yuan_per_mw


def capacity_revenue(cap_mw: float, hours_in_service: float, price_yuan_per_mw_h: float,
                     kp: float, kp_min: float) -> float:
    return cap_mw * hours_in_service * price_yuan_per_mw_h if kp >= kp_min else 0.0


# --------------------------------------------------------------------------
# 07b 月度序列、电量、成本、市场
# --------------------------------------------------------------------------
M1_TARGETS = (5.0, -3.0, 7.0, -9.0)   # 循环目标值（MW），起点 −9 MW
M1_SEG_S = 360.0                      # 每段持续 6 min，每天 240 段


def day_segments(targets: Sequence[float] = M1_TARGETS, seg_s: float = M1_SEG_S,
                 card: StationCard = STATION) -> List[dict]:
    """一天的 AGC 调节段。每段按 simulate_step 的响应模型计算 K 指标与 D。"""
    n = int(round(86400 / seg_s))
    segs = []
    p_prev = targets[-1]
    for i in range(n):
        p_new = targets[i % len(targets)]
        # 上一段稳态带跟踪偏差：发令时刻的实际出力 = p_prev + bias，分段以实际出力为起点
        p_actual0 = p_prev + card.tracking_bias_mw
        trace = simulate_step(p_prev, p_new, card, t_end_s=seg_s, dt_s=0.1,
                              p0_offset_mw=card.tracking_bias_mw)
        res = analyze_segment(trace, 0.0, p_actual0, p_new)
        segs.append({"p_start": p_prev, "p_target": p_new, "trace": trace, "res": res})
        p_prev = p_new
    return segs


def energy_flow(trace_mw: Sequence[Tuple[float, float]], eta_one_way: float) -> dict:
    """并网点电量与电池侧能量变化（MWh）。放电：电池出 P/η；充电：电池进 |P|·η。"""
    dis = chg = 0.0
    for (t0, p0), (t1, _p1) in zip(trace_mw[:-1], trace_mw[1:]):
        dt_h = (t1 - t0) / 3600.0
        if p0 > 0:
            dis += p0 * dt_h
        else:
            chg += -p0 * dt_h
    battery_delta = -dis / eta_one_way + chg * eta_one_way
    return {"discharge_mwh": dis, "charge_mwh": chg, "battery_delta_mwh": battery_delta}


def degradation_cost(discharge_mwh: float, e_mwh: float, capex_yuan: float, cycle_life: float) -> float:
    """等效全循环 EFC = 放电量 / 额定能量；折损 = EFC × 投资 / 循环寿命。"""
    return discharge_mwh / e_mwh * capex_yuan / cycle_life


def investment_metrics(monthly_net: float, capex_yuan: float, years: int = 15,
                       residual_yuan: float = 0.0) -> dict:
    """简单投资回报指标：年化收益率、静态回收期、项目期 IRR（年末现金流）。"""
    annual = monthly_net * 12.0
    roi = annual / capex_yuan if capex_yuan > 0 else float("inf")
    payback = capex_yuan / annual if annual > 0 else float("inf")
    irr = None
    if capex_yuan > 0 and annual > 0:
        def npv(r: float) -> float:
            total = -capex_yuan
            for y in range(1, years + 1):
                cf = annual + (residual_yuan if y == years else 0.0)
                total += cf / (1.0 + r) ** y
            return total

        lo, hi = -0.9999, 1.0
        while npv(hi) > 0 and hi < 1e6:
            hi *= 2.0
        if npv(lo) > 0 > npv(hi):
            for _ in range(200):
                mid = (lo + hi) / 2.0
                if npv(mid) > 0:
                    lo = mid
                else:
                    hi = mid
            irr = (lo + hi) / 2.0
    return {"annual_net": annual, "roi": roi, "payback_years": payback, "irr": irr}


def day_trace(segs: Sequence[dict], seg_s: float = M1_SEG_S) -> List[Tuple[float, float]]:
    """把 day_segments 的分段曲线拼接成一天的连续曲线。"""
    full: List[Tuple[float, float]] = []
    off = 0.0
    for x in segs:
        full += [(t + off, p) for t, p in x["trace"][:-1]]
        off += seg_s
    full.append((off, segs[-1]["trace"][-1][1]))
    return full


def month_economics(price_yuan_per_mw: float = 6.0, energy_price_yuan_per_mwh: float = 300.0,
                    capex_yuan: float = 1.2e8, cycle_life: float = 8000.0,
                    rte: float = 0.88, days: int = 30, card: StationCard = STATION) -> dict:
    """M1 序列的月度收入与成本。

    损耗电量 = 充电量 + SOC 恢复充电量 − 放电量（假设调节电量与恢复电量按同一电价结算）
    """
    segs = day_segments(card=card)
    eta = rte ** 0.5
    e = energy_flow(day_trace(segs), eta)
    recovery = -e["battery_delta_mwh"] / eta
    loss_day = e["charge_mwh"] + recovery - e["discharge_mwh"]
    d_day = sum(x["res"].depth_mw for x in segs)
    kp = kp_weighted_by_depth([(x["res"].depth_mw, region_indices(x["res"])["Kp"]) for x in segs])
    revenue = mileage_revenue(d_day * days, kp, price_yuan_per_mw)
    deg = degradation_cost(e["discharge_mwh"] * days, card.e_mwh, capex_yuan, cycle_life)
    loss_cost = loss_day * days * energy_price_yuan_per_mwh
    cost = deg + loss_cost
    net = revenue - cost
    inv = investment_metrics(net, capex_yuan)
    return {"d_day": d_day, "kp": kp, "revenue": revenue, "discharge_day": e["discharge_mwh"],
            "charge_day": e["charge_mwh"], "battery_delta_day": e["battery_delta_mwh"],
            "recovery_day": recovery, "loss_day": loss_day, "efc_day": e["discharge_mwh"] / card.e_mwh,
            "degradation": deg, "loss_cost": loss_cost, "net": net,
            "breakeven_price": cost / (d_day * days * kp), **inv}


def arbitrage_day(e_usable_mwh: float, p_peak: float, p_valley: float, rte: float = 0.88,
                  e_rated_mwh: float = 200.0, capex_yuan: float = 1.2e8, cycle_life: float = 8000.0) -> float:
    """一充一放峰谷套利日净收益（元）。电价单位 元/MWh。"""
    eta = rte ** 0.5
    sell = e_usable_mwh * eta * p_peak
    buy = e_usable_mwh / eta * p_valley
    deg = e_usable_mwh / e_rated_mwh * capex_yuan / cycle_life
    return sell - buy - deg


def soc_trace(trace_mw: Sequence[Tuple[float, float]], soc0: float, e_mwh: float,
              eta_one_way: float) -> List[Tuple[float, float]]:
    """由并网点功率曲线积分电池 SOC（放电为正）。"""
    out = [(trace_mw[0][0], soc0)]
    soc = soc0
    for (t0, p0), (t1, _p1) in zip(trace_mw[:-1], trace_mw[1:]):
        dt_h = (t1 - t0) / 3600.0
        de = -p0 / eta_one_way * dt_h if p0 > 0 else -p0 * eta_one_way * dt_h
        soc += de / e_mwh
        out.append((t1, soc))
    return out


# --------------------------------------------------------------------------
# 扩展仿真（配图与深入阅读用）
# --------------------------------------------------------------------------
@dataclass
class AreaModel:
    m_mws_per_hz: float      # 惯量常数 M = 2H·S/f_N（MW·s/Hz）
    d_mw_per_hz: float       # 负荷频率调节效应
    k_droop_mw_per_hz: float  # 一次调频下垂系数合计
    t_gov_s: float = 6.0     # 调速/执行等效时间常数
    b_mw_per_hz: float = 0.0  # AGC 频率偏差系数
    k_i: float = 0.04        # AGC 积分增益（1/s）
    agc_rate_mw_s: float = 8.0  # AGC 总调节速率上限
    mode: str = "TBC"

    @property
    def beta(self) -> float:
        return self.d_mw_per_hz + self.k_droop_mw_per_hz


def two_area_sim(area1: AreaModel, area2: AreaModel, dp_loss_mw: float, fault_in_self: bool,
                 ks_mw_per_rad: float = 80.0, t_end_s: float = 600.0, dt_s: float = 0.05,
                 t_agc_start_s: float = 0.0) -> Dict[str, List[float]]:
    """两区域负荷频率控制仿真：摇摆方程 + 一阶调速 + 联络线同步功率 + AGC 积分（含限速）。

    区域 1 为本区，ΔP_tie 为区域 1 送出为正。返回各时刻的 Δf1、Δf2、ΔP_tie、ACE1、P_agc1、P_agc2。
    """
    import math
    df1 = df2 = tie = 0.0
    pm1 = pm2 = agc1 = agc2 = 0.0
    load1 = dp_loss_mw if fault_in_self else 0.0
    load2 = 0.0 if fault_in_self else dp_loss_mw
    out: Dict[str, List[float]] = {k: [] for k in ("t", "df1", "df2", "tie", "ace1", "agc1", "agc2", "pm1")}
    n = int(round(t_end_s / dt_s))
    for i in range(n + 1):
        t = i * dt_s
        ace1 = mode_signal(area1.mode, tie, area1.b_mw_per_hz, df1)
        ace2 = mode_signal(area2.mode, -tie, area2.b_mw_per_hz, df2)
        for k, v in (("t", t), ("df1", df1), ("df2", df2), ("tie", tie), ("ace1", ace1),
                     ("agc1", agc1), ("agc2", agc2), ("pm1", pm1)):
            out[k].append(v)
        if t >= t_agc_start_s:
            agc1 += clamp(-area1.k_i * ace1, -area1.agc_rate_mw_s, area1.agc_rate_mw_s) * dt_s
            agc2 += clamp(-area2.k_i * ace2, -area2.agc_rate_mw_s, area2.agc_rate_mw_s) * dt_s
        pm1 += (-area1.k_droop_mw_per_hz * df1 + agc1 - pm1) / area1.t_gov_s * dt_s
        pm2 += (-area2.k_droop_mw_per_hz * df2 + agc2 - pm2) / area2.t_gov_s * dt_s
        ddf1 = (pm1 - load1 - area1.d_mw_per_hz * df1 - tie) / area1.m_mws_per_hz
        ddf2 = (pm2 - load2 - area2.d_mw_per_hz * df2 + tie) / area2.m_mws_per_hz
        df1 += ddf1 * dt_s
        df2 += ddf2 * dt_s
        tie += ks_mw_per_rad * 2 * math.pi * (df1 - df2) * dt_s   # 半隐式欧拉，保持振荡模态的数值稳定
    return out


# β_本区 = 600 + 400 = 1000 MW/Hz，β_邻区 = 3000 + 2000 = 5000 MW/Hz（教学示例，阻尼取较大值以便读出准稳态）
A0_AREA_SELF = dict(m_mws_per_hz=4000.0, d_mw_per_hz=600.0, k_droop_mw_per_hz=400.0,
                    t_gov_s=2.0, b_mw_per_hz=1000.0)
A0_AREA_OTHER = dict(m_mws_per_hz=20000.0, d_mw_per_hz=3000.0, k_droop_mw_per_hz=2000.0,
                     t_gov_s=2.0, b_mw_per_hz=5000.0, agc_rate_mw_s=40.0)
A0_KS_MW_PER_RAD = 80.0


def moving_average(trace: Sequence[Tuple[float, float]], window_s: float) -> List[Tuple[float, float]]:
    """尾随滑动平均（模拟上送 1 分钟均值等粗粒度数据）。"""
    out, acc, q = [], 0.0, []
    for t, p in trace:
        q.append((t, p))
        acc += p
        while q and q[0][0] < t - window_s + 1e-9:
            acc -= q.pop(0)[1]
        out.append((t, acc / len(q)))
    return out


def soc_allocation_sim(socs: Sequence[float], targets: Sequence[float], seg_h: float, mode: str,
                       scheme: str = "incremental", rte: float = 0.88, card: StationCard = STATION) -> dict:
    """多单元 SOC 演化：每段把全站设点分到各单元，按单元功率积分 SOC。

    scheme：incremental（在单元现有出力上分配增量）| absolute（每段全量重分配）
    """
    eta = rte ** 0.5
    units = [Unit(f"U{i + 1}", s, 0.0) for i, s in enumerate(socs)]
    hist = {u.name: [u.soc] for u in units}
    short, circ = [], []
    for p_tot in targets:
        if scheme == "absolute":
            r = allocate_absolute(units, p_tot, mode, card)
        else:
            r = allocate(units, p_tot, mode, card)
        short.append(r["shortfall"])
        circ.append(circulation_mw(r["setpoints"]))
        for u in units:
            p = r["setpoints"][u.name]
            de = -p / eta * seg_h if p > 0 else -p * eta * seg_h
            u.soc = clamp(u.soc + de / u.e_mwh, 0.0, 1.0)
            u.p_mw = p
            hist[u.name].append(u.soc)
    return {"soc": hist, "shortfall": short, "circulation": circ}


def clear_market(bids: Sequence[Tuple[str, float, float, float]], demand_mw: float,
                 kp_max: Optional[float] = None, price_cap: Optional[float] = None) -> dict:
    """按排序价格 = 报价 / Kp 升序出清；边际单元的排序价格为统一出清价。

    bids: (名称, 报价 元/MW, Kp, 申报容量 MW)
    kp_max / price_cap：可选市场参数上限（Kp 上限、里程出清价上限）。
    结算单价（每 MW 调节深度）= 出清价 × Kp（Kp 超过 kp_max 时按上限计）。
    """
    def eff_kp(kp: float) -> float:
        return min(kp, kp_max) if kp_max is not None else kp

    ranked = sorted(bids, key=lambda b: b[1] / eff_kp(b[2]))
    cleared, acc, price = [], 0.0, None
    for name, bid, kp, cap in ranked:
        if acc >= demand_mw - 1e-9:
            break
        take = min(cap, demand_mw - acc)
        acc += take
        kp_eff = eff_kp(kp)
        price = bid / kp_eff
        if price_cap is not None:
            price = min(price, price_cap)
        cleared.append((name, take, kp_eff))
    unit_price = {name: price * kp_eff for name, _take, kp_eff in cleared}
    return {"order": [b[0] for b in ranked], "clearing_price": price,
            "cleared": cleared, "unit_price": unit_price}
# @AI_GENERATED: end
