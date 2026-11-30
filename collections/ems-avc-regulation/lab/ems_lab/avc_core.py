# @AI_GENERATED
"""AVC 自动电压控制教材计算库。

正文全部手算由本模块复现，tests/test_avc_core.py 逐条断言。参数均为教学示例。

约定：
    标幺值基准 S_B = 100 MVA，U_B = 110 kV（并网点）/ 35 kV（站内母线）
    P > 0：向电网送出有功；Q > 0：向电网发出无功（容性，抬高电压）；Q < 0：吸收无功（感性，降低电压）
    电压偏差 e = U_target − U（e > 0 表示电压偏低，应发出无功）
"""
from __future__ import annotations

import cmath
import math
import struct
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Sequence, Tuple

S_B = 100.0   # MVA


def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(x, hi))


# --------------------------------------------------------------------------
# 主线参数卡
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class GridCard:
    u_kv: float = 110.0
    s_sc_mva: float = 1000.0     # 并网点短路容量
    x_over_r: float = 10.0
    u_target: float = 1.010      # 主站电压目标（pu）

    @property
    def z_pu(self) -> float:
        return S_B / self.s_sc_mva

    @property
    def r_pu(self) -> float:
        return self.z_pu / math.sqrt(1 + self.x_over_r ** 2)

    @property
    def x_pu(self) -> float:
        return self.r_pu * self.x_over_r


@dataclass(frozen=True)
class StationCard:
    p_rated_mw: float = 50.0
    e_mwh: float = 100.0
    n_pcs: int = 10
    s_pcs_mva: float = 5.5       # 单台视在功率（1.1 倍超配）
    svg_mvar: float = 15.0
    reactor_mvar: float = 10.0   # 每组电抗器
    n_reactor: int = 2
    xfmr_mva: float = 63.0
    xfmr_uk: float = 0.105
    tap_step: float = 0.0125
    tap_range: int = 8

    @property
    def s_total_mva(self) -> float:
        return self.n_pcs * self.s_pcs_mva

    @property
    def xt_pu(self) -> float:
        return self.xfmr_uk * S_B / self.xfmr_mva


GRID = GridCard()
STATION = StationCard()


# --------------------------------------------------------------------------
# 01 电压与无功的物理关系
# --------------------------------------------------------------------------
def pcc_voltage(p_mw: float, q_mvar: float, us: float, r: float = GRID.r_pu, x: float = GRID.x_pu) -> float:
    """戴维南等值两节点潮流：V = Us + Z·conj(S/V)，S 为场站注入电网的功率。返回 |V|（pu）。"""
    s = complex(p_mw, q_mvar) / S_B
    z = complex(r, x)
    v = complex(us, 0.0)
    for _ in range(60):
        v = us + z * (s / v).conjugate()
    return abs(v)


def calibrate_us(p_mw: float, q_mvar: float, u_pcc: float, r: float = GRID.r_pu, x: float = GRID.x_pu) -> float:
    """求等值电源电压 Us，使给定 P、Q 下并网点电压为 u_pcc。"""
    lo, hi = 0.8, 1.2
    for _ in range(80):
        mid = (lo + hi) / 2
        if pcc_voltage(p_mw, q_mvar, mid, r, x) > u_pcc:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def du_approx(dp_mw: float, dq_mvar: float, u: float = 1.0, r: float = GRID.r_pu, x: float = GRID.x_pu) -> float:
    """ΔU ≈ (ΔP·R + ΔQ·X) / U（标幺值）。"""
    return (dp_mw / S_B * r + dq_mvar / S_B * x) / u


def sensitivity(p_mw: float, q_mvar: float, us: float, h: float = 0.01) -> Tuple[float, float]:
    """数值灵敏度 (dU/dP, dU/dQ)，单位 pu/MW、pu/Mvar。"""
    dudp = (pcc_voltage(p_mw + h, q_mvar, us) - pcc_voltage(p_mw - h, q_mvar, us)) / (2 * h)
    dudq = (pcc_voltage(p_mw, q_mvar + h, us) - pcc_voltage(p_mw, q_mvar - h, us)) / (2 * h)
    return dudp, dudq


def q_to_target(p_mw: float, us: float, u_target: float) -> float:
    """求使并网点电压等于 u_target 的 Q（二分）。"""
    lo, hi = -200.0, 200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if pcc_voltage(p_mw, mid, us) > u_target:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def bus35_voltage(u_pcc: float, p_mw: float, q_mvar: float, tap: int = 0,
                  card: StationCard = STATION) -> float:
    """站内 35 kV 母线电压（pu）。

    主变电抗 X_T，功率由 35 kV 侧送往并网点：V_int = V_pcc + jX_T·conj(S/V_pcc)；
    有载分接头在高压侧，档位 tap 每升 1 档低压侧电压降低 tap_step：U35 = |V_int| / (1 + tap·step)。
    """
    s = complex(p_mw, q_mvar) / S_B
    v = complex(u_pcc, 0.0)
    v_int = v + 1j * card.xt_pu * (s / v).conjugate()
    return abs(v_int) / (1 + tap * card.tap_step)


def q_device_side(p_mw: float, q_pcc_mvar: float, u_pcc: float = 1.010, card: StationCard = STATION) -> float:
    """式 (3-1)：并网点无功 → 35 kV 侧（设备端）无功。主变消耗 X_T·|I|²，|I| = |S|/U 两侧相同。"""
    i2 = (p_mw ** 2 + q_pcc_mvar ** 2) / S_B ** 2 / u_pcc ** 2
    return q_pcc_mvar + card.xt_pu * i2 * S_B


# --------------------------------------------------------------------------
# 01 四种控制模式
# --------------------------------------------------------------------------
def q_const(q_set: float) -> float:
    return q_set


def q_pf(p_mw: float, pf: float, absorb: bool) -> float:
    """定功率因数：|Q| = P·tan(arccos PF)，absorb=True 表示吸收无功。"""
    q = abs(p_mw) * math.tan(math.acos(pf))
    return -q if absorb else q


def deadband_cut(e: float, db: float) -> float:
    """截断型：|e| ≤ db 输出 0，否则输出 e（越过死区时有阶跃）。"""
    return 0.0 if abs(e) <= db else e


def deadband_shift(e: float, db: float) -> float:
    """平移型（连续型）：|e| ≤ db 输出 0，否则输出 e ∓ db（连续）。"""
    if abs(e) <= db:
        return 0.0
    return e - db if e > 0 else e + db


def q_droop(u: float, u_ref: float, k_mvar_per_pu: float, db: float = 0.0,
            q_min: float = -1e9, q_max: float = 1e9, shift: bool = True) -> float:
    """Q-U 下垂：Q = K·f(U_ref − U)，f 为死区处理。"""
    e = u_ref - u
    e = deadband_shift(e, db) if shift else deadband_cut(e, db)
    return clamp(k_mvar_per_pu * e, q_min, q_max)


def droop_steady_error(e0: float, k_mvar_per_pu: float, s_pu_per_mvar: float) -> float:
    """下垂闭环稳态偏差：e = e0 / (1 + K·s)（无死区）。"""
    return e0 / (1 + k_mvar_per_pu * s_pu_per_mvar)


@dataclass
class PIController:
    """定电压 PI（位置式）：Q = Kp·e + I；I ← I + Ts·(Ki·e + Kb·(Q_sat − Q_raw))。

    kp：Mvar/pu；ki：Mvar/(pu·s)；kb：反算抗饱和跟踪增益（1/s），0 表示不抗饱和。
    """
    kp: float
    ki: float
    ts: float = 1.0
    q_min: float = -1e9
    q_max: float = 1e9
    kb: float = 0.0
    db: float = 0.0
    integ: float = 0.0
    freeze_on_sat: bool = False

    def step(self, e: float) -> dict:
        e = deadband_shift(e, self.db)
        p_term = self.kp * e
        raw = p_term + self.integ
        sat = clamp(raw, self.q_min, self.q_max)
        i_old = self.integ
        # 条件积分：输出已饱和且偏差继续推向饱和方向时停止积分
        hold = self.freeze_on_sat and sat != raw and (raw - sat) * e > 0
        if not hold:
            self.integ += self.ts * (self.ki * e + self.kb * (sat - raw))
        return {"e": e, "p": p_term, "i": i_old, "raw": raw, "q": sat}

    def bumpless_init(self, q_now: float, e_now: float) -> None:
        """无扰切换：令切换时刻输出等于当前无功。"""
        self.integ = q_now - self.kp * deadband_shift(e_now, self.db)


# --------------------------------------------------------------------------
# 02 闭环仿真与离散稳定性
# --------------------------------------------------------------------------
def loop_sim(ctrl, u_open: Sequence[float], s: float, alpha: float = 1.0,
             q0: float = 0.0, u_target: float = GRID.u_target, q_lim_actual: Optional[Tuple[float, float]] = None,
             meas_bias: float = 0.0, noise: Optional[Sequence[float]] = None) -> List[dict]:
    """离散闭环：第 k 拍测 U[k] = U_open[k] + s·Q_act[k]，控制器给出 Q_cmd[k]，
    执行器在下一拍到达 Q_act[k+1] = Q_act[k] + α·(Q_cmd[k] − Q_act[k])（α=1 为一拍延时）。"""
    q_act = q0
    out = []
    for k, uo in enumerate(u_open):
        # uo 可以是数值（线性模型 U = U_open + s·Q）或函数 q → U（精确潮流）
        u = uo(q_act) if callable(uo) else uo + s * q_act
        u_meas = u * (1 + meas_bias) + (noise[k] if noise is not None else 0.0)
        r = ctrl(u_meas) if callable(ctrl) and not isinstance(ctrl, PIController) else ctrl.step(u_target - u_meas)
        q_cmd = r["q"] if isinstance(r, dict) else r
        out.append({"k": k, "u": u, "u_meas": u_meas, "q_act": q_act, "q_cmd": q_cmd,
                    **({kk: vv for kk, vv in r.items() if kk != "q"} if isinstance(r, dict) else {})})
        q_new = q_act + alpha * (q_cmd - q_act)
        if q_lim_actual is not None:
            q_new = clamp(q_new, *q_lim_actual)
        q_act = q_new
    return out


def pi_loop_eig(kp: float, ki: float, s: float, ts: float = 1.0, alpha: float = 1.0) -> float:
    """PI + 一阶执行器（离散）闭环特征根的最大模。< 1 稳定。

    状态 x = [Q_act, I]，扰动为零：
        e = −s·Q_act；Q_cmd = Kp·e + I
        Q_act' = Q_act + α(Q_cmd − Q_act)；I' = I + Ts·Ki·e
    """
    a11 = 1 - alpha - alpha * kp * s
    a12 = alpha
    a21 = -ts * ki * s
    a22 = 1.0
    tr = a11 + a22
    det = a11 * a22 - a12 * a21
    disc = cmath.sqrt(tr * tr - 4 * det)
    return max(abs((tr + disc) / 2), abs((tr - disc) / 2))


# --------------------------------------------------------------------------
# 02/03 P-Q 能力
# --------------------------------------------------------------------------
def q_capability(p_mw: float, s_mva: float) -> float:
    return math.sqrt(max(0.0, s_mva ** 2 - p_mw ** 2))


def pq_priority(p_req: float, q_req: float, s_mva: float, mode: str = "p") -> Tuple[float, float]:
    """P 优先 / Q 优先 / 等比例缩放。"""
    if p_req ** 2 + q_req ** 2 <= s_mva ** 2:
        return p_req, q_req
    if mode == "p":
        p = clamp(p_req, -s_mva, s_mva)
        qm = q_capability(p, s_mva)
        return p, clamp(q_req, -qm, qm)
    if mode == "q":
        q = clamp(q_req, -s_mva, s_mva)
        pm = q_capability(q, s_mva)
        return clamp(p_req, -pm, pm), q
    k = s_mva / math.hypot(p_req, q_req)
    return p_req * k, q_req * k


# --------------------------------------------------------------------------
# 03 多资源时间分层仿真
# --------------------------------------------------------------------------
@dataclass
class MultiResourceConfig:
    p_mw: float = 40.0
    s_pcs_mva: float = STATION.s_total_mva
    svg_mvar: float = STATION.svg_mvar
    svg_k: float = 1000.0         # SVG 本地下垂 Mvar/pu
    svg_db: float = 0.002         # SVG 本地死区 pu
    svg_tau: float = 0.05
    pcs_tau: float = 0.3
    pcs_delay: float = 0.4        # EMS → PCS 通信时延
    ems_ts: float = 1.0
    kp: float = 500.0             # 与 02 章主线一致
    ki: float = 500.0
    ems_db: float = 0.001         # 仅用于电抗器投入判据；PI 本身取 db = 0 以看清收敛
    reactor_mvar: float = STATION.reactor_mvar
    n_reactor: int = 0            # 可用电抗器组数
    reactor_trigger_s: float = 10.0  # PCS 饱和持续多久投电抗器
    reactor_delay_s: float = 1.0
    oltc: bool = False
    oltc_delay_s: float = 30.0
    u35_min: float = 0.97
    u35_max: float = 1.07


def multi_resource_sim(us_after: float, us_before: float, cfg: MultiResourceConfig = MultiResourceConfig(),
                       t_end: float = 120.0, dt: float = 0.01, t_step: float = 2.0,
                       u_target: float = GRID.u_target) -> Dict[str, List[float]]:
    """SVG 快速下垂 + EMS 定电压 PI（PCS）+ 电抗器 + 有载分接头的时间分层仿真。

    t_step 时刻等值电源电压由 us_before 跳到 us_after（事件 V1）。
    PI 的输入是并网点电压偏差；SVG 下垂同样作用于偏差，PI 消除偏差后 SVG 出力自然回零（置换）。
    教学简化：各设备无功直接按并网点口径注入，不计主变与箱变的无功损耗。
    电抗器投入判据：PCS 指令贴吸收限值，且电压仍高于目标超过 EMS 死区，持续 reactor_trigger_s。
    """
    q_pcs_lim = q_capability(cfg.p_mw, cfg.s_pcs_mva)
    pi = PIController(cfg.kp, cfg.ki, cfg.ems_ts, -q_pcs_lim, q_pcs_lim, kb=1.0 / cfg.ems_ts)
    q_svg = q_pcs = 0.0
    q_pcs_cmd = 0.0
    q_pcs_target = 0.0
    cmd_queue: List[Tuple[float, float]] = []
    reactors_on = 0
    reactor_pending: Optional[float] = None
    sat_since: Optional[float] = None
    tap = 0
    tap_pending: Optional[float] = None
    out = {k: [] for k in ("t", "u", "q_svg", "q_pcs", "q_reac", "q_total", "u35", "tap", "q_pcs_cmd")}
    n = int(round(t_end / dt))
    next_ems = 0.0
    a_svg = 1 - math.exp(-dt / cfg.svg_tau)
    a_pcs = 1 - math.exp(-dt / cfg.pcs_tau)
    for i in range(n + 1):
        t = i * dt
        us = us_after if t >= t_step else us_before
        q_reac = -reactors_on * cfg.reactor_mvar
        q_tot = q_svg + q_pcs + q_reac
        u = pcc_voltage(cfg.p_mw, q_tot, us)
        u35 = bus35_voltage(u, cfg.p_mw, q_tot, tap)
        # SVG 本地快速下垂
        q_svg_ref = q_droop(u, u_target, cfg.svg_k, cfg.svg_db, -cfg.svg_mvar, cfg.svg_mvar)
        q_svg += a_svg * (q_svg_ref - q_svg)
        # EMS 周期：PI 给 PCS 指令；判断电抗器与分接头
        if t >= next_ems - 1e-9:
            r = pi.step(u_target - u)
            q_pcs_cmd = r["q"]
            cmd_queue.append((t + cfg.pcs_delay, q_pcs_cmd))
            saturated_low = q_pcs_cmd <= -q_pcs_lim + 0.05 and u - u_target > cfg.ems_db
            if cfg.n_reactor and saturated_low and reactors_on < cfg.n_reactor:
                sat_since = t if sat_since is None else sat_since
                if t - sat_since >= cfg.reactor_trigger_s and reactor_pending is None:
                    reactor_pending = t + cfg.reactor_delay_s
            else:
                sat_since = None
            if cfg.oltc and tap_pending is None and (u35 < cfg.u35_min or u35 > cfg.u35_max):
                tap_pending = t + cfg.oltc_delay_s
            elif cfg.oltc and tap_pending is not None and cfg.u35_min <= u35 <= cfg.u35_max:
                tap_pending = None
            next_ems += cfg.ems_ts
        while cmd_queue and cmd_queue[0][0] <= t + 1e-9:
            q_pcs_target = cmd_queue.pop(0)[1]
        q_pcs += a_pcs * (q_pcs_target - q_pcs)
        if reactor_pending is not None and t >= reactor_pending:
            reactors_on += 1
            reactor_pending = None
            sat_since = None
        if tap_pending is not None and t >= tap_pending:
            tap += -1 if u35 < cfg.u35_min else 1
            tap = int(clamp(tap, -STATION.tap_range, STATION.tap_range))
            tap_pending = None
        for k, v in (("t", t), ("u", u), ("q_svg", q_svg), ("q_pcs", q_pcs), ("q_reac", q_reac),
                     ("q_total", q_tot), ("u35", u35), ("tap", tap), ("q_pcs_cmd", q_pcs_cmd)):
            out[k].append(v)
    return out


def settle_value(series: Sequence[float], t: Sequence[float], t_from: float) -> float:
    vals = [v for tt, v in zip(t, series) if tt >= t_from]
    return sum(vals) / len(vals)


# --------------------------------------------------------------------------
# 03 稳态分配
# --------------------------------------------------------------------------
def allocate_q(q_total: float, resources: Dict[str, Tuple[float, float]], mode: str = "capacity",
               order: Optional[Sequence[str]] = None) -> Dict[str, float]:
    """按剩余容量比例（capacity）或按优先顺序（priority）分配全站无功。

    resources：名称 → (q_min, q_max)。
    """
    out = {k: 0.0 for k in resources}
    if q_total == 0:
        return out
    if mode == "priority":
        remaining = q_total
        for name in order or list(resources):
            lo, hi = resources[name]
            take = clamp(remaining, lo, hi)
            out[name] = take
            remaining -= take
        return out
    room = {k: (hi if q_total > 0 else -lo) for k, (lo, hi) in resources.items()}
    tot = sum(room.values())
    for k in resources:
        out[k] = q_total * room[k] / tot if tot > 0 else 0.0
    return out


# --------------------------------------------------------------------------
# 04 考核统计
# --------------------------------------------------------------------------
def pass_rate(values: Sequence[float], lo: float, hi: float) -> float:
    return sum(1 for v in values if lo <= v <= hi) / len(values)


def block_average(values: Sequence[float], n: int) -> List[float]:
    return [sum(values[i:i + n]) / len(values[i:i + n]) for i in range(0, len(values), n)]


def response_time_90(t: Sequence[float], q: Sequence[float], t_cmd: float, q0: float, q1: float) -> Optional[float]:
    """无功从 q0 变化到 q0 + 0.9·(q1 − q0) 的时刻减 t_cmd。"""
    thr = q0 + 0.9 * (q1 - q0)
    sgn = 1 if q1 > q0 else -1
    for tt, qq in zip(t, q):
        if tt >= t_cmd and sgn * (qq - thr) >= 0:
            return tt - t_cmd
    return None


def is_spike(u_prev: float, u_now: float, u_next: float, jump: float = 0.02, back: float = 0.005) -> bool:
    """尖峰：当前点相对前后两点都跳变超过 jump，且前后两点之间相差不超过 back。"""
    return abs(u_now - u_prev) > jump and abs(u_now - u_next) > jump and abs(u_next - u_prev) <= back


def is_frozen(values: Sequence[float], n: int, eps: float = 1e-6) -> bool:
    """最近 n 个点完全不变（测量冻结）。"""
    return len(values) >= n and max(values[-n:]) - min(values[-n:]) <= eps


def reverse_regulation(u: float, u_target: float, dq: float, db: float) -> bool:
    """反向调节：电压偏高（超出死区）时 ΔQ > 0，或偏低时 ΔQ < 0。"""
    e = u_target - u
    return abs(e) > db and e * dq < 0


# --------------------------------------------------------------------------
# 05 区域规则
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class AvcRule:
    name: str
    track_band_pu: float          # AVC 调节合格带 |U − U_target|
    t_resp_s: float               # 无功响应时间限值（90%）
    cycle_s: float                # 主站指令周期
    availability_min: float
    pass_min: float               # 调节合格率门槛
    settlement: str               # capacity | energy
    price: float                  # capacity：元/(Mvar·h)；energy：元/Mvarh
    penalty_per_pct: float        # 低于门槛每 1% 扣减（元）


AVC_REGIONS = {
    "A": AvcRule("A区", 0.005, 30.0, 60.0, 0.98, 0.98, "capacity", 2.0, 2000.0),
    "B": AvcRule("B区", 0.004, 20.0, 30.0, 0.98, 0.99, "capacity", 3.0, 3000.0),
    "C": AvcRule("C区", 0.006, 60.0, 300.0, 0.95, 0.97, "energy", 1.5, 1500.0),
}
MAIN_AVC_RULE = AVC_REGIONS["B"]


# --------------------------------------------------------------------------
# 06 IEC 104 与状态机
# --------------------------------------------------------------------------
TYPE_C_SE_NC_1 = 50


def build_setpoint_frame(ioa: int, value: float, ca: int = 1, ns: int = 0, nr: int = 0, cot: int = 6) -> bytes:
    ctrl = struct.pack("<HH", (ns << 1) & 0xFFFF, (nr << 1) & 0xFFFF)
    asdu = bytes([TYPE_C_SE_NC_1, 0x01, cot & 0x3F, 0x00]) + struct.pack("<H", ca)
    asdu += struct.pack("<I", ioa)[:3] + struct.pack("<f", value) + b"\x00"
    body = ctrl + asdu
    return bytes([0x68, len(body)]) + body


def parse_setpoint(frame: bytes) -> float:
    return struct.unpack("<f", frame[15:19])[0]


class AvcState(str, Enum):
    OFF = "退出"
    REMOTE = "远方闭环"
    FREEZE = "冻结"
    LOCAL = "本地自治"
    BLOCK = "闭锁"


class AvcStateMachine:
    """远方闭环 → 冻结（保持冻结前无功）→ 本地自治（超时后绕冻结工作点做 Q-U 下垂）→ 恢复远方（无扰切换）。

    冻结有两种起因：
    - comm：通信中断、测量有效。超时后进入本地自治。
    - meas：测量无效。下垂需要有效测量，超时后进入闭锁，不进入本地自治。
    """

    def __init__(self, freeze_to_local_s: float = 120.0, local_k: float = 500.0, local_db: float = 0.001):
        self.state = AvcState.OFF
        self.freeze_to_local_s = freeze_to_local_s
        self.local_k = local_k        # EMS 执行的下垂，K·s 取约 0.5，保证离散稳定
        self.local_db = local_db
        self.freeze_q: Optional[float] = None
        self.freeze_u: Optional[float] = None
        self.freeze_cause: Optional[str] = None
        self.freeze_since: Optional[float] = None
        self.log: List[Tuple[float, str, str, str]] = []

    def _go(self, t: float, ev: str, new: AvcState) -> None:
        self.log.append((t, self.state.value, ev, new.value))
        self.state = new

    def _clear(self) -> None:
        self.freeze_q = self.freeze_u = self.freeze_cause = self.freeze_since = None

    def on(self, t: float) -> None:
        if self.state == AvcState.OFF:
            self._go(t, "远方投入", AvcState.REMOTE)

    def _freeze(self, t: float, q_now: float, u_now: Optional[float], cause: str, ev: str) -> None:
        if self.state == AvcState.REMOTE:
            self.freeze_q, self.freeze_u, self.freeze_cause, self.freeze_since = q_now, u_now, cause, t
            self._go(t, ev, AvcState.FREEZE)

    def comm_lost(self, t: float, q_now: float, u_now: Optional[float] = None) -> None:
        self._freeze(t, q_now, u_now, "comm", "通信中断")

    def meas_invalid(self, t: float, q_now: float) -> None:
        self._freeze(t, q_now, None, "meas", "测量无效")

    def tick(self, t: float) -> None:
        if self.state == AvcState.FREEZE and t - self.freeze_since >= self.freeze_to_local_s:
            if self.freeze_cause == "comm" and self.freeze_u is not None:
                self._go(t, "冻结超时", AvcState.LOCAL)
            else:
                self._go(t, "测量无效超时", AvcState.BLOCK)

    def comm_back(self, t: float) -> None:
        if self.state in (AvcState.FREEZE, AvcState.LOCAL) and self.freeze_cause == "comm":
            self._go(t, "通信恢复且目标有效", AvcState.REMOTE)
            self._clear()

    def meas_back(self, t: float) -> None:
        if self.state == AvcState.FREEZE and self.freeze_cause == "meas":
            self._go(t, "测量恢复", AvcState.REMOTE)
            self._clear()

    def fault(self, t: float) -> None:
        if self.state != AvcState.OFF:
            self._go(t, "设备故障/电压越闭锁限", AvcState.BLOCK)

    def reset(self, t: float, comm_ok: bool, target_ok: bool) -> None:
        """故障复归：通信正常且目标有效时直接回远方闭环（调用方做无扰初始化），否则回退出。"""
        if self.state == AvcState.BLOCK:
            self._go(t, "复归", AvcState.REMOTE if comm_ok and target_ok else AvcState.OFF)
            self._clear()

    def q_local(self, u: float) -> float:
        """本地自治：绕冻结工作点的下垂 Q = Q_freeze + K·f(U_freeze − U)，进入时无扰。"""
        return self.freeze_q + q_droop(u, self.freeze_u, self.local_k, self.local_db)

    def q_output(self, q_remote: float, u: Optional[float] = None) -> float:
        if self.state == AvcState.REMOTE:
            return q_remote
        if self.state == AvcState.FREEZE:
            return self.freeze_q
        if self.state == AvcState.LOCAL:
            return self.q_local(u)
        return 0.0


def comm_loss_scenario(us_before: float, us_later: float, t_lost: int = 100, t_grid: int = 300,
                       t_back: int = 400, t_end: int = 460, p_mw: float = 40.0,
                       u_target: float = GRID.u_target, alpha: float = 0.7) -> Dict[str, list]:
    """手算 6.2：V1 稳态下 t_lost 通信中断，t_grid 电网电压再升高（us_later），t_back 恢复。

    EMS 每 1 s 一拍；PCS 每拍完成指令变化量的 alpha（一阶惯性）；远方 PI 取主线参数、死区 0。
    """
    sm = AvcStateMachine()
    pi = PIController(500, 500, 1.0, -37.7, 37.7, kb=1.0)
    q = 0.0
    out = {k: [] for k in ("t", "u", "q", "state")}
    for t in range(t_end):
        us = us_later if t >= t_grid else us_before
        u = pcc_voltage(p_mw, q, us)
        if t == 0:
            sm.on(t)
        if t == t_lost:
            sm.comm_lost(t, q, u)
        sm.tick(t)
        if t == t_back:
            sm.comm_back(t)
            pi.bumpless_init(q, u_target - u)
        q_remote = pi.step(u_target - u)["q"] if sm.state == AvcState.REMOTE else 0.0
        q_cmd = sm.q_output(q_remote, u)
        for k, v in (("t", t), ("u", u), ("q", q), ("state", sm.state)):
            out[k].append(v)
        q = q + alpha * (q_cmd - q)
    return out


# --------------------------------------------------------------------------
# 07 考核与结算
# --------------------------------------------------------------------------
def capacity_compensation(q_cap_mvar: float, hours_in_service: float, price: float, coef: float) -> float:
    return q_cap_mvar * hours_in_service * price * coef


def energy_compensation(q_mvarh: float, price: float, coef: float) -> float:
    return q_mvarh * price * coef


def pass_coef(rate: float, rule: AvcRule = MAIN_AVC_RULE) -> float:
    """调节合格率系数：达到门槛为 1；低于门槛按每 1% 线性递减 0.1，最低 0。"""
    if rate >= rule.pass_min:
        return 1.0
    return max(0.0, 1.0 - 0.1 * (rule.pass_min - rate) * 100)


def assessment_penalty(rate: float, rule: AvcRule = MAIN_AVC_RULE) -> float:
    gap = max(0.0, rule.pass_min - rate) * 100
    return gap * rule.penalty_per_pct


# --------------------------------------------------------------------------
# 07b 经济性
# --------------------------------------------------------------------------
def crf(rate: float, years: int) -> float:
    return rate * (1 + rate) ** years / ((1 + rate) ** years - 1)


def svg_annual_cost(mvar: float, capex_per_mvar: float = 12e4, years: int = 15, rate: float = 0.06,
                    loss_ratio: float = 0.008, hours: float = 8760, price_mwh: float = 300.0,
                    om_ratio: float = 0.02) -> dict:
    capex = mvar * capex_per_mvar
    annual_capex = capex * crf(rate, years)
    loss_mwh = mvar * loss_ratio * hours
    loss_cost = loss_mwh * price_mwh
    om = capex * om_ratio
    return {"capex": capex, "annual_capex": annual_capex, "loss_mwh": loss_mwh, "loss_cost": loss_cost,
            "om": om, "total": annual_capex + loss_cost + om}


def pcs_oversize_annual_cost(extra_mva: float, capex_per_mva: float = 15e4, years: int = 15,
                             rate: float = 0.06, om_ratio: float = 0.01) -> dict:
    capex = extra_mva * capex_per_mva
    return {"capex": capex, "annual_capex": capex * crf(rate, years), "om": capex * om_ratio,
            "total": capex * crf(rate, years) + capex * om_ratio}


def opportunity_cost(s_mva: float, q_need: float, p_hours: Sequence[Tuple[float, float]],
                     value_per_mwh: float) -> dict:
    """有功被无功挤占的损失：仅在 P_req > √(S² − Q²) 的时段计算。

    p_hours：(有功需求 MW, 年小时数)。
    """
    p_cap = q_capability(q_need, s_mva)
    lost = sum(max(0.0, p - p_cap) * h for p, h in p_hours)
    return {"p_cap": p_cap, "lost_mwh": lost, "cost": lost * value_per_mwh}


def pcs_reactive_loss(q_mvar: float, hours: float, loss_ratio: float = 0.01, price_mwh: float = 300.0) -> float:
    """PCS 输出无功的附加损耗电费：|Q|·损耗率·小时·电价。"""
    return abs(q_mvar) * loss_ratio * hours * price_mwh


# --------------------------------------------------------------------------
# 09 故障复现
# --------------------------------------------------------------------------
def pt_ratio_reading(u_true_kv: float, ratio_actual: float, ratio_config: float) -> float:
    """二次电压 = U_true / ratio_actual；EMS 用 ratio_config 换算回一次值。"""
    return u_true_kv / ratio_actual * ratio_config


def dual_integrator_sim(us: float, p_mw: float = 40.0, target_ems: float = 1.010, target_svg: float = 1.012,
                        ems_db: float = 0.001, ki_svg: float = 300.0, lim_pcs: float = 37.7,
                        lim_svg: float = 15.0, steps: int = 600) -> List[Tuple[int, float, float, float]]:
    """EMS 主线 PI（Kp = Ki = 500，平移型死区 ems_db，反算抗饱和）与 SVG 无差定电压（纯积分）调同一电压。

    两者目标相差 target_svg − target_ems。差值大于 EMS 死区时两者反向漂移，直到一方饱和。
    返回 (k, U, Q_pcs, Q_svg)。
    """
    pi = PIController(500, 500, 1.0, -lim_pcs, lim_pcs, kb=1.0, db=ems_db)
    q_pcs = q_svg = 0.0
    out = []
    for k in range(steps):
        u = pcc_voltage(p_mw, q_pcs + q_svg, us)
        q_pcs = pi.step(target_ems - u)["q"]
        q_svg = clamp(q_svg + ki_svg * (target_svg - u), -lim_svg, lim_svg)
        out.append((k, u, q_pcs, q_svg))
    return out


def limit_cycle_sim(db: float, mode: str = "cut", hysteresis: float = 0.0, noise_amp: float = 0.0003,
                    steps: int = 60, seed: int = 3, k: float = 1000.0, s: float = 0.001,
                    e0: float = 0.0035) -> dict:
    """下垂 + 死区闭环的投退行为。e = U_ref − U（此处取电压偏低为正）。

    mode：cut（截断型）| shift（平移型）。hysteresis > 0 时退出阈值为 db − hysteresis。
    截断型投入后偏差变为 e0·(1 − K·s)（执行器一拍到位时），只要 K·s ≥ 1 − db/e0 就落回死区内而退出，
    退出后偏差又越过死区，形成极限环。e0 略大于 db 时右边接近 0，几乎任何正增益都会触发。
    """
    import random
    rnd = random.Random(seed)
    active = False
    q = 0.0
    qs, es, toggles = [], [], 0
    for _ in range(steps):
        e_true = e0 - s * q
        e = e_true + rnd.uniform(-noise_amp, noise_amp)
        off_th = db - hysteresis
        new_active = abs(e) > db if not active else abs(e) > off_th
        if new_active != active:
            toggles += 1
        active = new_active
        if not active:
            q_cmd = 0.0
        else:
            q_cmd = k * (e if mode == "cut" else (e - db if e > 0 else e + db))
        q = q + 0.6 * (q_cmd - q)
        qs.append(q)
        es.append(e_true)
    return {"q": qs, "e": es, "toggles": toggles}
# @AI_GENERATED: end
