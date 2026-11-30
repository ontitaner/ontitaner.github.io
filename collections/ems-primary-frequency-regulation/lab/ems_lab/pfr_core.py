# @AI_GENERATED
"""储能电站一次调频（PFR）教学计算库。

约定（与正文附录 B 一致）：
- Δf = f − fn，频率偏低时 Δf < 0；
- P > 0 表示放电（向电网送出），ΔP > 0 表示增加放电或减少充电；
- 下垂：ΔP = −K·f_db(Δf)，K = Pn / (δ·fn)，单位 MW/Hz；
- 所有参数均为 [教学示例]，现场以项目适用的标准、细则和并网协议为准。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple

FN = 50.0
EPS = 1e-9          # 频率比较容差，避免 49.97 − 50 这类浮点误差越过死区边界


def clamp(x: float, lo: float, hi: float) -> float:
    return lo if x < lo else hi if x > hi else x


# --------------------------------------------------------------------------
# 主线电站与区域规则
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Station:
    pn_mw: float = 100.0          # PCS 额定有功（20 台 × 5 MW）
    n_pcs: int = 20
    e_mwh: float = 200.0          # 额定能量
    soc_min: float = 0.10
    soc_max: float = 0.90
    eta_c: float = 0.95           # 充电效率（交流侧 → 电池）
    eta_d: float = 0.95           # 放电效率（电池 → 交流侧）


STATION = Station()


@dataclass(frozen=True)
class PfrRule:
    name: str
    deadband_hz: float
    mode: str                     # "shift" 平移型 | "cut" 截断型
    droop: float                  # 调差率 δ
    limit_up: float               # 上调（增加放电）限幅，占 Pn 比例
    limit_down: float             # 下调（减少放电 / 增加充电）限幅，占 Pn 比例
    t_lag_max_s: float            # 响应滞后时间限值
    t_rise_max_s: float           # 上升时间（到 90%）限值
    t_settle_max_s: float         # 调节时间限值
    settle_band: float            # 调节时间判定带，占 Pn 比例
    window_s: float               # 考核积分窗口
    completion_min: float         # 积分电量完成率门槛
    penalty_yuan_per_mwh: float   # 不合格时按差额电量计的考核单价
    comp_yuan_per_mwh: float      # 合格时按实际贡献电量计的补偿单价


REGIONS: Dict[str, PfrRule] = {
    "A": PfrRule("A区", 0.05, "shift", 0.03, 0.06, 0.06, 2.0, 5.0, 15.0, 0.02, 60.0, 0.60, 2000.0, 0.0),
    "B": PfrRule("B区", 0.03, "shift", 0.02, 0.10, 0.10, 1.0, 3.0, 10.0, 0.01, 60.0, 0.60, 2000.0, 300.0),
    "C": PfrRule("C区", 0.03, "cut", 0.01, 0.10, 0.20, 1.0, 2.0, 6.0, 0.01, 30.0, 0.70, 3000.0, 500.0),
}
MAIN = REGIONS["B"]


# --------------------------------------------------------------------------
# 01 电网频率动态
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class GridCard:
    s_sys_mw: float = 5000.0      # 教学区域电网在线容量
    h_s: float = 5.0              # 惯性时间常数（以 s_sys 为基准）
    d_pu: float = 1.0             # 负荷频率系数：频率变化 1% 负荷变化 1%
    gov_share: float = 0.5        # 参与一次调频的常规机组容量占比
    gov_droop: float = 0.05       # 常规机组调差率
    gov_db_hz: float = 0.033      # 常规机组调速死区（±2 r/min 对应约 0.033 Hz）
    gov_tau_s: float = 6.0        # 常规机组一次调频等效时间常数
    gov_limit: float = 0.06       # 常规机组一次调频出力限幅（占参与容量）

    @property
    def k_gov(self) -> float:
        return self.gov_share * self.s_sys_mw / (self.gov_droop * FN)

    @property
    def d_mw_per_hz(self) -> float:
        return self.d_pu * self.s_sys_mw / FN


GRID = GridCard()


def rocof_initial(dp_mw: float, grid: GridCard = GRID) -> float:
    """扰动瞬间的频率变化率 df/dt = −ΔP·fn / (2H·S)，Hz/s。dp_mw > 0 表示功率缺额。"""
    return -dp_mw * FN / (2 * grid.h_s * grid.s_sys_mw)


def steady_df(dp_mw: float, k_total_mw_per_hz: float, grid: GridCard = GRID) -> float:
    """准稳态频差（忽略死区与限幅）：Δf = −ΔP / (K_total + D)。"""
    return -dp_mw / (k_total_mw_per_hz + grid.d_mw_per_hz)


def simulate_grid(dp_mw: float, t_step: float = 1.0, t_end: float = 60.0, dt: float = 0.01,
                  grid: GridCard = GRID, es_k: float = 0.0, es_limit_mw: float = 0.0,
                  es_db_hz: float = 0.03, es_delay_s: float = 0.3, es_tau_s: float = 0.1,
                  es_mode: str = "shift") -> Dict[str, List[float]]:
    """单机等值频率模型：2H/fn·S·dΔf/dt = ΔPm + ΔPes − ΔPL − D·Δf。

    常规机组：死区（平移型）+ 下垂 + 一阶惯性 + 限幅；储能：死区 + 下垂 + 纯时延 + 一阶惯性 + 限幅。
    """
    m = 2 * grid.h_s * grid.s_sys_mw / FN          # MW·s/Hz
    gov_lim = grid.gov_limit * grid.gov_share * grid.s_sys_mw
    n_delay = int(round(es_delay_s / dt))
    hist = [0.0] * (n_delay + 1)
    df = pm = pes = 0.0
    out = {k: [] for k in ("t", "f", "pm", "pes", "rocof")}
    n = int(round(t_end / dt))
    for i in range(n + 1):
        t = i * dt
        pl = dp_mw if t >= t_step else 0.0
        gov_ref = clamp(-grid.k_gov * deadband(df, grid.gov_db_hz, "shift"), -gov_lim, gov_lim)
        pm += (gov_ref - pm) * dt / grid.gov_tau_s
        es_ref = clamp(-es_k * deadband(df, es_db_hz, es_mode), -es_limit_mw, es_limit_mw) if es_k else 0.0
        hist.append(es_ref)
        delayed = hist.pop(0)
        pes += (delayed - pes) * (1 - math.exp(-dt / es_tau_s))
        ddf = (pm + pes - pl - grid.d_mw_per_hz * df) / m
        for k, v in (("t", t), ("f", FN + df), ("pm", pm), ("pes", pes), ("rocof", ddf)):
            out[k].append(v)
        df += ddf * dt
    return out


# --------------------------------------------------------------------------
# 02 死区、下垂、限幅
# --------------------------------------------------------------------------
def deadband(df: float, db: float, mode: str = "shift") -> float:
    """平移型：越过死区后输出 Δf ∓ db（连续）；截断型：越过死区后输出 Δf（在边界跳变 db）。"""
    if abs(df) <= db + EPS:
        return 0.0
    if mode == "cut":
        return df
    return df - db if df > 0 else df + db


def k_droop(pn_mw: float, droop: float) -> float:
    return pn_mw / (droop * FN)


def pfr_target(f_hz: float, rule: PfrRule = MAIN, pn_mw: float = STATION.pn_mw) -> float:
    """按规则口径的理论调频增量 ΔP_theory（MW，含限幅）。"""
    dp = -k_droop(pn_mw, rule.droop) * deadband(f_hz - FN, rule.deadband_hz, rule.mode)
    return clamp(dp, -rule.limit_down * pn_mw, rule.limit_up * pn_mw)


def limit_points(rule: PfrRule = MAIN, pn_mw: float = STATION.pn_mw) -> Tuple[float, float]:
    """达到限幅的频率（低频侧，高频侧）。截断型同样从死区边界起算增量，但边界处已有 K·db。"""
    k = k_droop(pn_mw, rule.droop)
    up, dn = rule.limit_up * pn_mw / k, rule.limit_down * pn_mw / k
    if rule.mode == "cut":
        return FN - max(up, rule.deadband_hz), FN + max(dn, rule.deadband_hz)
    return FN - rule.deadband_hz - up, FN + rule.deadband_hz + dn


# --------------------------------------------------------------------------
# 03 储能能力窗口、能量预留与 SOC
# --------------------------------------------------------------------------
def soc_step(soc: float, p_mw: float, dt_s: float, st: Station = STATION) -> float:
    """放电 P > 0：电池侧能量 = P/η_d；充电 P < 0：电池侧能量 = P·η_c。"""
    e_batt = p_mw / st.eta_d if p_mw > 0 else p_mw * st.eta_c
    return soc - e_batt * dt_s / 3600.0 / st.e_mwh


def energy_reserve_mwh(dp_mw: float, hold_s: float, st: Station = STATION, discharge: bool = True) -> float:
    """以 dp_mw 持续 hold_s 所需的电池侧能量（MWh）。"""
    e_ac = dp_mw * hold_s / 3600.0
    return e_ac / st.eta_d if discharge else e_ac * st.eta_c


def pfr_soc_band(rule: PfrRule = MAIN, hold_s: float = 900.0, st: Station = STATION) -> Tuple[float, float]:
    """为满限幅持续 hold_s 预留能量后的 SOC 运行区间（下限，上限）。"""
    e_up = energy_reserve_mwh(rule.limit_up * st.pn_mw, hold_s, st, True)
    e_dn = energy_reserve_mwh(rule.limit_down * st.pn_mw, hold_s, st, False)
    return st.soc_min + e_up / st.e_mwh, st.soc_max - e_dn / st.e_mwh


def capability(p_base_mw: float, soc: float, rule: PfrRule = MAIN, st: Station = STATION,
               hold_s: float = 900.0, pcs_avail: Optional[int] = None) -> Tuple[float, float]:
    """一次调频可用的上调 / 下调空间（MW，均为非负）。

    功率约束：p_base + up ≤ P_avail，p_base − down ≥ −P_avail（储能可越过 0 转为充电）。
    能量约束：SOC 可放出的能量能维持 up 持续 hold_s，可吸收的能量能维持 down 持续 hold_s。
    限幅约束：不超过规则限幅。
    """
    p_avail = st.pn_mw * (pcs_avail if pcs_avail is not None else st.n_pcs) / st.n_pcs
    up_p = max(0.0, p_avail - p_base_mw)
    dn_p = max(0.0, p_base_mw + p_avail)
    e_out = max(0.0, (soc - st.soc_min) * st.e_mwh) * st.eta_d     # 交流侧可放出 MWh
    e_in = max(0.0, (st.soc_max - soc) * st.e_mwh) / st.eta_c       # 交流侧可吸收 MWh
    # 能维持 hold_s 的放电功率 P_dis = e_out/hold，充电功率 P_chg = e_in/hold；
    # 要求 p_base + up ≤ P_dis，p_base − down ≥ −P_chg
    up_e = max(0.0, e_out * 3600.0 / hold_s - p_base_mw)
    dn_e = max(0.0, e_in * 3600.0 / hold_s + p_base_mw)
    up = min(up_p, up_e, rule.limit_up * st.pn_mw)
    down = min(dn_p, dn_e, rule.limit_down * st.pn_mw)
    return up, down


def pfr_room(soc: float, rule: PfrRule = MAIN, st: Station = STATION, hold_s: float = 900.0) -> Tuple[float, float]:
    """一次调频自身可用的上调 / 下调空间：规则限幅与"能维持 hold_s"的能量约束取小（不含 AGC 基点）。"""
    e_out = max(0.0, (soc - st.soc_min) * st.e_mwh) * st.eta_d
    e_in = max(0.0, (st.soc_max - soc) * st.e_mwh) / st.eta_c
    return (min(rule.limit_up * st.pn_mw, e_out * 3600.0 / hold_s),
            min(rule.limit_down * st.pn_mw, e_in * 3600.0 / hold_s))


def compose_setpoint(p_agc_mw: float, dp_pfr_mw: float, soc: float, rule: PfrRule = MAIN,
                     st: Station = STATION, pcs_avail: Optional[int] = None, hold_s: float = 900.0) -> Dict[str, float]:
    """一次调频与 AGC 合成。优先级：设备与安全约束 > 一次调频 > AGC。

    1. 一次调频增量先按 pfr_room() 裁剪；
    2. AGC 基点让出空间：P_cmd 不超过可用功率 ±P_avail；
    3. SOC 到达硬限值时禁止继续放电（SOC ≤ soc_min）或继续充电（SOC ≥ soc_max）。
    """
    p_avail = st.pn_mw * (pcs_avail if pcs_avail is not None else st.n_pcs) / st.n_pcs
    up, down = pfr_room(soc, rule, st, hold_s)
    dp_exec = clamp(dp_pfr_mw, -min(down, 2 * p_avail), min(up, 2 * p_avail))
    agc_eff = clamp(p_agc_mw, -p_avail - dp_exec, p_avail - dp_exec)
    p_cmd = clamp(agc_eff + dp_exec, -p_avail, p_avail)
    if soc <= st.soc_min:
        p_cmd = min(p_cmd, 0.0)
    if soc >= st.soc_max:
        p_cmd = max(p_cmd, 0.0)
    dp_final = p_cmd - agc_eff if abs(p_cmd - (agc_eff + dp_exec)) > 1e-12 else dp_exec
    return {"dp_exec": dp_final, "agc_eff": agc_eff, "p_cmd": p_cmd,
            "pfr_cut": dp_pfr_mw - dp_final, "agc_cut": p_agc_mw - agc_eff}


def allocate_by_soc(dp_mw: float, socs: Sequence[float], p_unit_mw: float, st: Station = STATION) -> List[float]:
    """按 SOC 偏离分配：放电（dp > 0）按 SOC − soc_min 比例，充电按 soc_max − SOC 比例。"""
    w = [max(0.0, s - st.soc_min) if dp_mw > 0 else max(0.0, st.soc_max - s) for s in socs]
    tot = sum(w)
    if tot <= 0:
        return [0.0] * len(socs)
    return [clamp(dp_mw * wi / tot, -p_unit_mw, p_unit_mw) for wi in w]


# --------------------------------------------------------------------------
# 04 执行链路与时序指标
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class ChainCard:
    """频率越死区到并网点出力的执行链：纯时延 + 一阶惯性 + 爬坡限制。"""
    name: str
    meas_s: float          # 测频窗口与滤波
    calc_s: float          # 控制周期平均等待 + 计算
    comm_s: float          # 指令通信
    pcs_s: float           # PCS 解析与功率环启动
    tau_s: float           # PCS 功率环等效时间常数
    ramp_mw_s: float       # PCS 爬坡限制（MW/s）

    @property
    def delay_s(self) -> float:
        return self.meas_s + self.calc_s + self.comm_s + self.pcs_s


CHAIN_LOCAL = ChainCard("快速控制装置本地闭环", 0.10, 0.05, 0.02, 0.03, 0.10, 100.0)
CHAIN_EMS = ChainCard("EMS 计算、Modbus 下发", 0.20, 0.50, 0.30, 0.10, 0.15, 100.0)
CHAIN_SLOW = ChainCard("本地闭环、PCS 爬坡受限", 0.10, 0.05, 0.02, 0.03, 0.10, 2.0)


def simulate_chain(target: Sequence[float], dt: float, chain: ChainCard) -> List[float]:
    """目标增量序列 → 并网点实际增量序列。"""
    n_delay = int(round(chain.delay_s / dt))
    a = 1 - math.exp(-dt / chain.tau_s)
    out, y = [], 0.0
    for i in range(len(target)):
        u = target[i - n_delay] if i >= n_delay else 0.0
        step = clamp(a * (u - y), -chain.ramp_mw_s * dt, chain.ramp_mw_s * dt)
        y += step
        out.append(y)
    return out


def step_metrics(t: Sequence[float], p: Sequence[float], t0: float, dp_target: float,
                 band_mw: float) -> Dict[str, Optional[float]]:
    """阶跃响应指标：滞后时间（达到 10%）、上升时间（达到 90%）、调节时间（进入并保持在 ±band）。"""
    sgn = 1.0 if dp_target >= 0 else -1.0

    def first(frac: float) -> Optional[float]:
        for tt, pp in zip(t, p):
            if tt >= t0 and sgn * pp >= frac * abs(dp_target):
                return tt - t0
        return None

    ts = None
    for i in range(len(t) - 1, -1, -1):
        if abs(p[i] - dp_target) > band_mw:
            ts = t[i + 1] - t0 if i + 1 < len(t) else None
            break
    else:
        ts = 0.0
    if ts is not None and ts < 0:
        ts = 0.0
    return {"t_lag": first(0.10), "t_rise": first(0.90), "t_settle": ts}


# --------------------------------------------------------------------------
# 05/07 事件判定、积分电量与结算
# --------------------------------------------------------------------------
def event_window(t: Sequence[float], f: Sequence[float], rule: PfrRule = MAIN) -> Optional[Tuple[float, float]]:
    """事件起点：|Δf| 首次越过死区；终点：起点 + 考核窗口，或频率回到死区内的时刻（取先到者）。"""
    t0 = None
    for tt, ff in zip(t, f):
        if t0 is None and abs(ff - FN) > rule.deadband_hz + EPS:
            t0 = tt
        elif t0 is not None and (abs(ff - FN) <= rule.deadband_hz + EPS or tt - t0 >= rule.window_s - EPS):
            return t0, tt
    return (t0, t[-1]) if t0 is not None else None


def integral_mwh(t: Sequence[float], p: Sequence[float], t0: float, t1: float) -> float:
    """梯形法积分（带符号），MWh。"""
    w = 0.0
    for i in range(1, len(t)):
        if t[i - 1] >= t0 and t[i] <= t1 + 1e-9:
            w += (p[i - 1] + p[i]) / 2 * (t[i] - t[i - 1])
    return w / 3600.0


def assess(w_theory: float, w_actual: float, rule: PfrRule = MAIN) -> Dict[str, object]:
    """两级判定：方向一致，完成率 ≥ 门槛。不合格时按差额电量考核，合格时按实际贡献电量补偿。"""
    if abs(w_theory) < 1e-12:
        return {"ratio": None, "passed": True, "reason": "无理论电量", "penalty": 0.0, "comp": 0.0}
    ratio = w_actual / w_theory
    if ratio <= 0:
        gap = abs(w_theory) * rule.completion_min
        return {"ratio": ratio, "passed": False, "reason": "方向相反或未动作",
                "penalty": (gap + abs(w_actual)) * rule.penalty_yuan_per_mwh, "comp": 0.0}
    if ratio < rule.completion_min:
        gap = (rule.completion_min - ratio) * abs(w_theory)
        return {"ratio": ratio, "passed": False, "reason": "完成率不足",
                "penalty": gap * rule.penalty_yuan_per_mwh, "comp": 0.0}
    return {"ratio": ratio, "passed": True, "reason": "合格", "penalty": 0.0,
            "comp": abs(w_actual) * rule.comp_yuan_per_mwh}


def freq_event_f1(t_end: float = 120.0, dt: float = 0.1, dp_mw: float = 100.0) -> Tuple[List[float], List[float]]:
    """事件 F1：区域电网 1 s 时失去 dp_mw 电源，频率轨迹由 simulate_grid（无储能）生成；60 s 后 AGC 在 60 s 内线性恢复到 50 Hz。"""
    g = simulate_grid(dp_mw, t_step=1.0, t_end=60.0, dt=0.01)
    ts, fs = [], []
    for i in range(int(round(t_end / dt)) + 1):
        t = i * dt
        if t <= 60.0:
            f = g["f"][min(int(round(t / 0.01)), len(g["f"]) - 1)]
        else:
            f60 = g["f"][-1]
            f = f60 + (FN - f60) * min(1.0, (t - 60.0) / 60.0)
        ts.append(round(t, 6))
        fs.append(f)
    return ts, fs


def freq_step(f_to: float, t_step: float = 1.0, t_end: float = 30.0, dt: float = 0.01) -> Tuple[List[float], List[float]]:
    """阶跃试验用频率信号：t_step 时由 50 Hz 跳到 f_to。"""
    n = int(round(t_end / dt)) + 1
    ts = [round(i * dt, 6) for i in range(n)]
    return ts, [f_to if tt >= t_step else FN for tt in ts]


def run_event(t: Sequence[float], f: Sequence[float], chain: ChainCard = CHAIN_LOCAL, rule: PfrRule = MAIN,
              p_base: float = 0.0, soc0: float = 0.5, st: Station = STATION,
              mode_override: Optional[str] = None) -> Dict[str, object]:
    """站端执行：理论增量 → 与 AGC 合成（compose_setpoint）→ 执行链 → 并网点实际增量，并积分 SOC。

    mode_override 用于复现"EMS 用的死区类型与考核口径不一致"：EMS 按 override 计算，考核仍按 rule。
    """
    dt = t[1] - t[0]
    ems_rule = replace(rule, mode=mode_override) if mode_override else rule
    theory = [pfr_target(ff, rule, st.pn_mw) for ff in f]
    cmd, soc, socs = [], soc0, []
    for ff in f:
        c = compose_setpoint(p_base, pfr_target(ff, ems_rule, st.pn_mw), soc, rule, st)
        cmd.append(c["dp_exec"])
        socs.append(soc)
        soc = soc_step(soc, c["p_cmd"], dt, st)
    actual = simulate_chain(cmd, dt, chain)
    win = event_window(t, f, rule)
    res = {"t": list(t), "f": list(f), "theory": theory, "cmd": cmd, "actual": actual, "soc": socs, "window": win}
    if win:
        wt = integral_mwh(t, theory, *win)
        wa = integral_mwh(t, actual, *win)
        res.update({"w_theory": wt, "w_actual": wa, "assess": assess(wt, wa, rule)})
    return res


# --------------------------------------------------------------------------
# 06 状态机
# --------------------------------------------------------------------------
class PfrState(str, Enum):
    OFF = "退出"
    ARMED = "投入待命"
    ACTIVE = "动作"
    BLOCKED = "闭锁"


class PfrStateMachine:
    """频率有效性按"品质 + 刷新时间戳"判定，不按"数值连续不变"判定；闭锁时增量按斜坡退出。"""

    def __init__(self, rule: PfrRule = MAIN, stale_s: float = 0.5, ramp_out_s: float = 2.0,
                 f_range: Tuple[float, float] = (47.0, 52.0), unblock_s: float = 5.0):
        self.rule = rule
        self.stale_s = stale_s
        self.ramp_out_s = ramp_out_s
        self.f_range = f_range
        self.unblock_s = unblock_s
        self.state = PfrState.OFF
        self.reason = ""
        self.out = 0.0
        self._ok_since: Optional[float] = None
        self.log: List[Tuple[float, str, str]] = []

    def _go(self, t: float, s: PfrState, why: str = "") -> None:
        if s != self.state:
            self.log.append((t, s.value, why))
        self.state, self.reason = s, why

    def arm(self, t: float) -> None:
        if self.state == PfrState.OFF:
            self._go(t, PfrState.ARMED, "远方投入")

    def step(self, t: float, f_hz: float, quality_ok: bool, stamp_t: float, dt: float) -> float:
        """返回本拍下发的调频增量。"""
        if self.state == PfrState.OFF:
            self.out = 0.0
            return 0.0
        valid = quality_ok and (t - stamp_t) <= self.stale_s and self.f_range[0] <= f_hz <= self.f_range[1]
        if not valid:
            self._ok_since = None
            why = "频率品质无效" if not quality_ok else ("频率超时未刷新" if t - stamp_t > self.stale_s else "频率越测量范围")
            self._go(t, PfrState.BLOCKED, why)
        elif self.state == PfrState.BLOCKED:
            self._ok_since = t if self._ok_since is None else self._ok_since
            if t - self._ok_since >= self.unblock_s:
                self._go(t, PfrState.ARMED, "恢复确认")
        if self.state == PfrState.BLOCKED:
            step = STATION.pn_mw * self.rule.limit_up * dt / self.ramp_out_s
            self.out = math.copysign(max(0.0, abs(self.out) - step), self.out) if self.out else 0.0
            return self.out
        target = pfr_target(f_hz, self.rule)
        self._go(t, PfrState.ACTIVE if target != 0.0 else PfrState.ARMED)
        self.out = target
        return target


def frozen_scenario(t_end: float = 80.0, dt: float = 0.1, t_freeze: float = 5.0, t_real_back: float = 10.0,
                    t_source_back: float = 60.0, f_low: float = 49.92) -> Dict[str, List[float]]:
    """手算 6.1：真实频率 0 ~ 10 s 为 49.92 Hz，之后回到 50.00 Hz；测频通道 5 s 起停止刷新、数值停在 49.92 Hz，60 s 恢复。

    对比两种处理：naive 按最后一个数值继续计算；sm 由状态机按刷新时间戳判无效、闭锁并斜坡退出。
    """
    sm = PfrStateMachine()
    sm.arm(0.0)
    out = {k: [] for k in ("t", "f_real", "f_seen", "naive", "sm", "state")}
    stamp, seen = 0.0, FN
    for i in range(int(round(t_end / dt)) + 1):
        t = i * dt
        f_real = f_low if t < t_real_back else FN
        if t < t_freeze or t >= t_source_back:
            stamp, seen = t, f_real
        o = sm.step(t, seen, True, stamp, dt)
        for k, v in (("t", t), ("f_real", f_real), ("f_seen", seen), ("naive", pfr_target(seen)),
                     ("sm", o), ("state", sm.state)):
            out[k].append(v)
    return out


# --------------------------------------------------------------------------
# 07b 经济性
# --------------------------------------------------------------------------
def annual_throughput_mwh(sigma_hz: float, rule: PfrRule = MAIN, pn_mw: float = STATION.pn_mw,
                          n: int = 20001) -> float:
    """频率偏差服从 N(0, σ²) 时，一次调频一年的交流侧吞吐电量（放电 + 充电，MWh）。

    在死区外两侧分别做 Simpson 积分（截断型在 ±db 处有跳变，不能跨越 ±db 积分）。
    """
    k = k_droop(pn_mw, rule.droop)
    db = rule.deadband_hz
    hi = 8 * sigma_hz
    if hi <= db:
        return 0.0
    tot = 0.0
    h = (hi - db) / (n - 1)
    for lim in (rule.limit_up, rule.limit_down):
        acc = 0.0
        for i in range(n):
            x = db + i * h
            pdf = math.exp(-x * x / (2 * sigma_hz ** 2)) / (sigma_hz * math.sqrt(2 * math.pi))
            dp = min(k * (x if rule.mode == "cut" else x - db), lim * pn_mw)
            w = 1 if i in (0, n - 1) else (4 if i % 2 else 2)
            acc += w * dp * pdf
        tot += acc * h / 3
    return tot * 8760.0


def cycle_cost_yuan(throughput_mwh: float, st: Station = STATION, capex_yuan_per_wh: float = 0.6,
                    cycle_life: float = 6000.0, dod: float = 0.8) -> float:
    """按等效全循环折算的电池损耗成本：等效循环数 = 吞吐 /(2·E·DoD)，单次循环成本 = 投资/寿命循环数。"""
    cycles = throughput_mwh / (2 * st.e_mwh * dod)
    capex = st.e_mwh * 1e6 * capex_yuan_per_wh
    return cycles * capex / cycle_life


def loss_cost_yuan(throughput_mwh: float, st: Station = STATION, price_yuan_per_mwh: float = 300.0) -> float:
    """往返效率损耗电费。交流侧充、放电各为吞吐/2 时，电池侧净亏 (1/η_d − η_c)·吞吐/2，
    补回需要从电网多充 (1/(η_c·η_d) − 1)·吞吐/2。"""
    return throughput_mwh / 2 * (1 / (st.eta_c * st.eta_d) - 1) * price_yuan_per_mwh
# @AI_GENERATED: end
