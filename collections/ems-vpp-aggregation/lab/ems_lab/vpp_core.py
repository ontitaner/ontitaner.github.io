# @AI_GENERATED
"""EMS VPP 课程最小可复算核心。

所有数值均为教学示例，不代表任何现场整定值或市场结算规则。
"""
from __future__ import annotations

import csv
from datetime import datetime
from math import isfinite, sqrt
from pathlib import Path
from typing import Dict, Iterable, Mapping, Optional, Sequence, Tuple

EVENT_RESOURCE_COLUMNS = (
    "bess_actual_mw",
    "pv_actual_mw",
    "hvac_actual_mw",
    "ev_actual_mw",
    "ind_actual_mw",
)


def _finite_float(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} 不能为布尔值")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} 不是有效数值") from exc
    if not isfinite(number):
        raise ValueError(f"{name} 必须为有限数值")
    return number


def aggregate_capability(resources: Iterable[Mapping[str, float]]) -> float:
    """按可用率和置信度折算聚合上调能力。"""
    total = 0.0
    for item in resources:
        capability = _finite_float(item["capability_mw"], "capability_mw")
        availability = _finite_float(item.get("availability", 1.0), "availability")
        confidence = _finite_float(item.get("confidence", 1.0), "confidence")
        if capability < 0:
            raise ValueError("能力不能为负")
        if not 0 <= availability <= 1:
            raise ValueError("可用率必须在0到1之间")
        if not 0 <= confidence <= 1:
            raise ValueError("置信度必须在0到1之间")
        total += capability * availability * confidence
    return total


def baseline_average(samples: Sequence[Sequence[float]], time_index: int) -> float:
    """按同类日序列在指定时段取算术平均基线。"""
    if isinstance(time_index, bool) or not isinstance(time_index, int):
        raise ValueError("时段索引必须为整数")
    if time_index < 0:
        raise ValueError("时段索引不能为负")
    if not samples:
        raise ValueError("基线样本不能为空")
    values = []
    for row in samples:
        if time_index >= len(row):
            raise ValueError("基线序列长度不足")
        values.append(_finite_float(row[time_index], "基线样本"))
    return sum(values) / len(values)


def forecast_metrics(predicted: Sequence[float], measured: Sequence[float]) -> Tuple[float, float]:
    """返回成对预测的 MAE 和 RMSE。"""
    if len(predicted) != len(measured):
        raise ValueError("预测与实测序列长度不一致")
    if not predicted:
        raise ValueError("预测序列不能为空")
    errors = [
        _finite_float(p, "预测值") - _finite_float(m, "实测值")
        for p, m in zip(predicted, measured)
    ]
    mae = sum(abs(error) for error in errors) / len(errors)
    rmse = sqrt(sum(error * error for error in errors) / len(errors))
    return mae, rmse


def forecast_bias(predicted: Sequence[float], measured: Sequence[float]) -> float:
    """返回有符号平均误差 mean(predicted - measured)。"""
    if len(predicted) != len(measured) or not predicted:
        raise ValueError("序列必须非空且长度一致")
    errors = [
        _finite_float(p, "预测值") - _finite_float(m, "实测值")
        for p, m in zip(predicted, measured)
    ]
    return sum(errors) / len(errors)


def allocate_resources(
    target_mw: float,
    resources: Iterable[Mapping[str, float]],
) -> Tuple[dict, float]:
    """按 priority 从小到大分配增量；离线资源不进入可分配池。"""
    target = _finite_float(target_mw, "target_mw")
    if target < 0:
        raise ValueError("目标增量不能为负")
    remaining = target
    allocations: Dict[str, float] = {}
    parsed = []
    for item in resources:
        online = bool(item.get("online", True))
        room = _finite_float(item["room_up_mw"], "room_up_mw")
        if room < 0:
            raise ValueError("可用上调空间不能为负")
        priority = _finite_float(item.get("priority", 0), "priority")
        parsed.append((priority, str(item["id"]), room, online))
    for _, resource_id, room, online in sorted(parsed):
        allocation = min(room, remaining) if online else 0.0
        allocations[resource_id] = allocation
        remaining = max(0.0, remaining - allocation)
    return allocations, remaining


def rolling_reallocate(
    target_mw: float,
    resources: Iterable[Mapping[str, float]],
) -> Tuple[dict, float]:
    """基于最新在线状态和能力重新分配，返回分配与未满足缺口。"""
    return allocate_resources(target_mw, resources)


def compensate_deficit(
    target_mw: float,
    resources: Iterable[Mapping[str, float]],
    actual_by_id: Mapping[str, float],
) -> Tuple[dict, float]:
    """按剩余可调空间对聚合缺口补差；不重复使用已饱和资源。"""
    target = _finite_float(target_mw, "target_mw")
    if target < 0:
        raise ValueError("目标增量不能为负")
    actual_total = 0.0
    parsed = []
    for item in resources:
        resource_id = str(item["id"])
        room = _finite_float(item["room_up_mw"], "room_up_mw")
        if room < 0:
            raise ValueError("可用上调空间不能为负")
        actual = _finite_float(actual_by_id.get(resource_id, 0.0), "actual_mw")
        if actual < 0:
            raise ValueError("实际响应不能为负")
        actual_total += actual
        remaining_room = max(0.0, room - actual)
        online = bool(item.get("online", True))
        priority = _finite_float(item.get("priority", 0), "priority")
        parsed.append((priority, resource_id, remaining_room, online))
    deficit = max(0.0, target - actual_total)
    allocations: Dict[str, float] = {}
    remaining = deficit
    for _, resource_id, remaining_room, online in sorted(parsed):
        extra = min(remaining_room, remaining) if online else 0.0
        allocations[resource_id] = extra
        remaining = max(0.0, remaining - extra)
    return allocations, remaining


def bess_energy_capability(
    soc: float,
    energy_capacity_mwh: float,
    soc_min: float,
    soc_max: float,
    pcs_mw: float,
    duration_h: float,
    eta_dis: float = 0.95,
    eta_chg: float = 0.95,
    current_output_mw: float = 0.0,
    soh: float = 1.0,
) -> dict:
    """计算储能在给定持续时间内受功率与能量双约束的充放能力。

    eta_dis = 交流侧输出能量 / 电池侧消耗能量；
    eta_chg = 电池侧储存能量 / 交流侧输入能量。
    current_output_mw 为正表示当前对电网放电的交流侧功率；
    soh 为健康状态（0–1），当前可用容量 E_now = E_capacity × soh；
    soh=1.0 时与原教学主线（40 MWh）完全一致。
    """
    soc = _finite_float(soc, "soc")
    capacity = _finite_float(energy_capacity_mwh, "energy_capacity_mwh")
    lower = _finite_float(soc_min, "soc_min")
    upper = _finite_float(soc_max, "soc_max")
    pcs = _finite_float(pcs_mw, "pcs_mw")
    duration = _finite_float(duration_h, "duration_h")
    eta_dis = _finite_float(eta_dis, "eta_dis")
    eta_chg = _finite_float(eta_chg, "eta_chg")
    current = _finite_float(current_output_mw, "current_output_mw")
    soh = _finite_float(soh, "soh")
    if not 0 < soh <= 1:
        raise ValueError("SOH 必须在(0,1]范围内")
    if not 0 <= soc <= 1 or not 0 <= lower < upper <= 1:
        raise ValueError("SOC 或 SOC 上下限不合法")
    if capacity <= 0 or pcs < 0 or duration <= 0:
        raise ValueError("容量、PCS 或持续时间不合法")
    if not 0 < eta_dis <= 1 or not 0 < eta_chg <= 1:
        raise ValueError("效率必须在(0,1]范围内")
    if abs(current) > pcs + 1e-9:
        raise ValueError("当前功率超出 PCS 范围")

    capacity_now = capacity * soh
    headroom = max(0.0, (soc - lower) * capacity_now)
    room = max(0.0, (upper - soc) * capacity_now)
    discharge_energy_limit = headroom * eta_dis / duration
    charge_energy_limit = room / (eta_chg * duration)
    discharge_capability = min(pcs, discharge_energy_limit)
    charge_capability = min(pcs, charge_energy_limit)
    up_from_current = min(max(0.0, pcs - current), discharge_energy_limit)
    down_from_current = min(max(0.0, pcs + current), charge_energy_limit)
    return {
        "soh": soh,
        "capacity_now_mwh": capacity_now,
        "headroom_mwh": headroom,
        "room_mwh": room,
        "discharge_energy_limit_mw": discharge_energy_limit,
        "charge_energy_limit_mw": charge_energy_limit,
        "discharge_capability_mw": discharge_capability,
        "charge_capability_mw": charge_capability,
        "up_capability_from_current_mw": up_from_current,
        "down_capability_from_current_mw": down_from_current,
    }


def bess_degradation_cost(
    capex_cny_per_kwh: float,
    cycle_life: float,
    dod_ref: float = 0.9,
    eta_dis: float = 0.95,
    soh_eol: float = 0.8,
) -> dict:
    """把电池本金按线性循环老化折算成单位交流放电量的折损成本。

    口径（与正文一致）：
    - 额定循环寿命 N_rated 对应参考放电深度 DOD_ref（如 6000 次 @ 90% DOD）；
    - 等效循环 N_eq = 累计交流放电量 / (DOD_ref · E_name · η_dis)；
    - 每循环 SOH 损失 a = (1 − SOH_EOL) / N_rated；
    - 折损成本 c_deg [元/MWh_交流放电] = 1000·C_inv[元/kWh] / (N_rated·DOD_ref·η_dis)。

    边界：仅循环老化，不含日历老化、温度/倍率加速、PCS/BOP/运维与财务成本；
    C_inv 为电池侧单位kWh投资（元/kWh），不是全站 EPC 单价。
    """
    capex = _finite_float(capex_cny_per_kwh, "capex_cny_per_kwh")
    cycles = _finite_float(cycle_life, "cycle_life")
    dod = _finite_float(dod_ref, "dod_ref")
    eta = _finite_float(eta_dis, "eta_dis")
    eol = _finite_float(soh_eol, "soh_eol")
    if capex <= 0 or cycles <= 0:
        raise ValueError("投资与循环寿命必须大于0")
    if not 0 < dod <= 1:
        raise ValueError("DOD_ref 必须在(0,1]范围内")
    if not 0 < eta <= 1:
        raise ValueError("放电效率必须在(0,1]范围内")
    if not 0 < eol < 1:
        raise ValueError("SOH_EOL 必须在(0,1)范围内")
    return {
        "c_deg_cny_per_mwh": 1000.0 * capex / (cycles * dod * eta),
        "a_per_cycle": (1.0 - eol) / cycles,
        "cycle_life": cycles,
        "dod_ref": dod,
        "eta_dis": eta,
        "soh_eol": eol,
        "capex_cny_per_kwh": capex,
    }


def implied_cycle_life(
    c_deg_cny_per_mwh: float,
    capex_cny_per_kwh: float,
    dod_ref: float = 0.9,
    eta_dis: float = 0.95,
) -> float:
    """由给定折损成本反推隐含循环寿命（与 bess_degradation_cost 互逆）。"""
    c_deg = _finite_float(c_deg_cny_per_mwh, "c_deg_cny_per_mwh")
    capex = _finite_float(capex_cny_per_kwh, "capex_cny_per_kwh")
    dod = _finite_float(dod_ref, "dod_ref")
    eta = _finite_float(eta_dis, "eta_dis")
    if c_deg <= 0 or capex <= 0:
        raise ValueError("折损成本与投资必须大于0")
    if not 0 < dod <= 1:
        raise ValueError("DOD_ref 必须在(0,1]范围内")
    if not 0 < eta <= 1:
        raise ValueError("放电效率必须在(0,1]范围内")
    return 1000.0 * capex / (c_deg * dod * eta)


def bess_soh_after(
    soh0: float,
    discharge_ac_mwh: float,
    energy_capacity_mwh: float,
    cycle_life: float,
    dod_ref: float = 0.9,
    eta_dis: float = 0.95,
    soh_eol: float = 0.8,
) -> dict:
    """按等效循环递推 SOH（仅循环老化）。

    N_eq = discharge_ac_mwh / (DOD_ref · E_name · η_dis)；
    SOH_after = SOH0 − a·N_eq，a = (1 − SOH_EOL)/N_rated。
    口径边界：只计交流放电量对应的完整循环；充电对应吞吐已隐含在"满充满放"定义中。
    """
    soh0 = _finite_float(soh0, "soh0")
    discharge = _finite_float(discharge_ac_mwh, "discharge_ac_mwh")
    capacity = _finite_float(energy_capacity_mwh, "energy_capacity_mwh")
    cycles = _finite_float(cycle_life, "cycle_life")
    dod = _finite_float(dod_ref, "dod_ref")
    eta = _finite_float(eta_dis, "eta_dis")
    eol = _finite_float(soh_eol, "soh_eol")
    if not 0 < soh0 <= 1:
        raise ValueError("SOH 初值必须在(0,1]范围内")
    if discharge < 0 or capacity <= 0 or cycles <= 0:
        raise ValueError("放电量不能为负，容量与循环寿命必须大于0")
    if not 0 < dod <= 1:
        raise ValueError("DOD_ref 必须在(0,1]范围内")
    if not 0 < eta <= 1:
        raise ValueError("放电效率必须在(0,1]范围内")
    if not 0 < eol < 1:
        raise ValueError("SOH_EOL 必须在(0,1)范围内")
    cycles_delta = discharge / (dod * capacity * eta)
    a = (1.0 - eol) / cycles
    soh_after = max(0.0, soh0 - a * cycles_delta)
    return {
        "equivalent_cycles_delta": cycles_delta,
        "soh_after": soh_after,
        "below_eol": bool(soh_after < eol),
        "a_per_cycle": a,
    }


def bess_reserve_energy(
    reserve_mw: float,
    reserve_hours: float,
    soc: float,
    energy_capacity_mwh: float,
    soc_min: float,
    eta_dis: float = 0.95,
    soh: float = 1.0,
) -> dict:
    """校核储能承诺 reserve_mw × reserve_hours 备用所需的能量与最低 SOC。

    约束（教学口径，未扣除事件已用能量）：
    reserve_mw · reserve_hours / η_dis ≤ (SOC − SOC_min) · E_name · SOH
    等价于 SOC ≥ SOC_min + reserve_mw·reserve_hours / (η_dis·E_name·SOH)。
    """
    reserve = _finite_float(reserve_mw, "reserve_mw")
    hours = _finite_float(reserve_hours, "reserve_hours")
    soc = _finite_float(soc, "soc")
    capacity = _finite_float(energy_capacity_mwh, "energy_capacity_mwh")
    soc_min = _finite_float(soc_min, "soc_min")
    eta = _finite_float(eta_dis, "eta_dis")
    soh = _finite_float(soh, "soh")
    if reserve < 0 or hours <= 0:
        raise ValueError("备用功率不能为负，备用时长必须大于0")
    if not 0 <= soc <= 1 or not 0 <= soc_min < 1:
        raise ValueError("SOC 或 SOC 下限不合法")
    if capacity <= 0:
        raise ValueError("额定容量必须大于0")
    if not 0 < eta <= 1:
        raise ValueError("放电效率必须在(0,1]范围内")
    if not 0 < soh <= 1:
        raise ValueError("SOH 必须在(0,1]范围内")
    energy_now = capacity * soh
    available_side = max(0.0, (soc - soc_min) * energy_now)
    available_ac = available_side * eta
    required_ac = reserve * hours
    required_side = required_ac / eta
    min_soc = soc_min + required_side / energy_now
    return {
        "energy_now_mwh": energy_now,
        "available_side_mwh": available_side,
        "available_ac_mwh": available_ac,
        "required_ac_mwh": required_ac,
        "required_side_mwh": required_side,
        "min_soc_pct": min_soc * 100.0,
        "max_reserve_mw": available_ac / hours,
        "feasible": bool(soc >= soc_min and required_side <= available_side + 1e-12),
    }


def ramp_limited_response(
    initial_mw: float,
    requested_mw: float,
    ramp_mw_per_min: float,
    dt_min: float,
    lower_mw: Optional[float] = None,
    upper_mw: Optional[float] = None,
) -> float:
    """按爬坡率和可行上下界返回本拍可执行增量。"""
    initial = _finite_float(initial_mw, "initial_mw")
    requested = _finite_float(requested_mw, "requested_mw")
    ramp = _finite_float(ramp_mw_per_min, "ramp_mw_per_min")
    dt = _finite_float(dt_min, "dt_min")
    if ramp < 0 or dt < 0:
        raise ValueError("爬坡率和时间步不能为负")
    lower = -float("inf") if lower_mw is None else _finite_float(lower_mw, "lower_mw")
    upper = float("inf") if upper_mw is None else _finite_float(upper_mw, "upper_mw")
    if lower > upper:
        raise ValueError("可行下界不能大于上界")
    max_step = ramp * dt
    if requested >= initial:
        candidate = min(requested, initial + max_step)
    else:
        candidate = max(requested, initial - max_step)
    return min(max(candidate, lower), upper)


def response_settlement(
    baseline_mw: float,
    measured_mw: float,
    target_mw: float,
    duration_h: float,
    price_per_mwh: float,
    performance_factor: float,
) -> dict:
    """计算 E1 型响应量、响应率和代理结算。"""
    baseline = _finite_float(baseline_mw, "baseline_mw")
    measured = _finite_float(measured_mw, "measured_mw")
    target = _finite_float(target_mw, "target_mw")
    duration = _finite_float(duration_h, "duration_h")
    price = _finite_float(price_per_mwh, "price_per_mwh")
    pf = _finite_float(performance_factor, "performance_factor")
    if duration <= 0:
        raise ValueError("持续时间必须为正")
    if price < 0:
        raise ValueError("结算价格不能为负")
    if not 0 <= pf <= 1:
        raise ValueError("性能系数必须在0到1之间")
    if target <= 0:
        raise ValueError("目标增量必须为正")
    response_mw = measured - baseline
    response_mwh = response_mw * duration
    response_rate = response_mw / target
    settlement = response_mwh * price * pf
    return {
        "response_mw": response_mw,
        "response_rate": response_rate,
        "response_mwh": response_mwh,
        "settlement_cny": settlement,
    }


def e1_proxy_economics(
    response_mw: float,
    duration_h: float,
    response_price_per_mwh: float,
    performance_factor: float,
    degradation_cost_per_mwh: float,
) -> dict:
    """计算 E1 毛代理收入、折算结算、折损成本和净收益代理值。"""
    response = _finite_float(response_mw, "response_mw")
    duration = _finite_float(duration_h, "duration_h")
    price = _finite_float(response_price_per_mwh, "response_price_per_mwh")
    pf = _finite_float(performance_factor, "performance_factor")
    degradation_price = _finite_float(degradation_cost_per_mwh, "degradation_cost_per_mwh")
    if response < 0:
        raise ValueError("响应功率不能为负")
    if duration <= 0:
        raise ValueError("持续时间必须为正")
    if price < 0 or degradation_price < 0:
        raise ValueError("代理价格不能为负")
    if not 0 <= pf <= 1:
        raise ValueError("性能系数必须在0到1之间")
    response_mwh = response * duration
    gross_proxy_revenue = response_mwh * price
    settlement_proxy = gross_proxy_revenue * pf
    degradation_cost = response_mwh * degradation_price
    net_proxy_revenue = settlement_proxy - degradation_cost
    return {
        "gross_proxy_revenue_cny": gross_proxy_revenue,
        "settlement_proxy_cny": settlement_proxy,
        "degradation_cost_cny": degradation_cost,
        "net_proxy_revenue_cny": net_proxy_revenue,
    }


def validate_command(
    command: Mapping[str, object],
    seen_keys: set,
    target_bounds_kw: Tuple[float, float],
) -> Tuple[bool, str]:
    """校验资源目标边界和内存幂等键；时效与持久化由调用方负责。"""
    try:
        resource_id = str(command.get("resource_id", ""))
        command_id = str(command.get("command_id", ""))
        sequence = command.get("sequence")
        if (
            not resource_id
            or not command_id
            or not isinstance(sequence, int)
            or isinstance(sequence, bool)
            or sequence < 0
        ):
            return False, "INVALID_COMMAND"
        key = (resource_id, command_id, sequence)
        if key in seen_keys:
            return False, "REJECT_DUPLICATE"
        target_value = command.get("target_kw")
        if isinstance(target_value, bool):
            return False, "INVALID_COMMAND"
        target_kw = _finite_float(target_value, "target_kw")
        lower_kw = _finite_float(target_bounds_kw[0], "lower_kw")
        upper_kw = _finite_float(target_bounds_kw[1], "upper_kw")
    except (TypeError, ValueError, OverflowError, IndexError):
        return False, "INVALID_COMMAND"
    if lower_kw > upper_kw:
        raise ValueError("资源目标边界无效")
    if target_kw < lower_kw or target_kw > upper_kw:
        return False, "OUT_OF_RANGE"
    seen_keys.add(key)
    return True, "ACCEPTED"


class CommandValidator:
    """带有效期、序列新旧性和幂等检查的内存指令校验器。

    该类用于课程测试，不替代持久化防重放存储、签名验证和生产级时钟。
    """

    def __init__(self) -> None:
        self._seen_keys = set()
        self._last_sequence: Dict[str, int] = {}

    def validate(
        self,
        command: Mapping[str, object],
        target_bounds_kw: Tuple[float, float],
        now: Optional[object] = None,
    ) -> Tuple[bool, str]:
        try:
            resource_id = str(command.get("resource_id", ""))
            command_id = str(command.get("command_id", ""))
            sequence = command.get("sequence")
            if (
                not resource_id
                or not command_id
                or not isinstance(sequence, int)
                or isinstance(sequence, bool)
                or sequence < 0
            ):
                return False, "INVALID_COMMAND"
            key = (resource_id, command_id, sequence)
            if key in self._seen_keys:
                return False, "REJECT_DUPLICATE"
            last_sequence = self._last_sequence.get(resource_id)
            if last_sequence is not None and sequence <= last_sequence:
                return False, "REJECT_STALE"
            target_value = command.get("target_kw")
            if isinstance(target_value, bool):
                return False, "INVALID_COMMAND"
            target_kw = _finite_float(target_value, "target_kw")
            lower_kw = _finite_float(target_bounds_kw[0], "lower_kw")
            upper_kw = _finite_float(target_bounds_kw[1], "upper_kw")
            if lower_kw > upper_kw:
                raise ValueError("资源目标边界无效")
            if now is not None:
                now_dt = self._parse_time(now)
                valid_from = command.get("valid_from")
                valid_to = command.get("valid_to")
                if valid_from is not None and now_dt < self._parse_time(valid_from):
                    return False, "NOT_YET_VALID"
                if valid_to is not None and now_dt >= self._parse_time(valid_to):
                    return False, "EXPIRED"
            if target_kw < lower_kw or target_kw > upper_kw:
                return False, "OUT_OF_RANGE"
        except (TypeError, ValueError, OverflowError, IndexError):
            return False, "INVALID_COMMAND"
        self._seen_keys.add(key)
        self._last_sequence[resource_id] = sequence
        return True, "ACCEPTED"

    @staticmethod
    def _parse_time(value: object) -> datetime:
        if isinstance(value, datetime):
            return value
        if not isinstance(value, str):
            raise ValueError("时间格式非法")
        return datetime.fromisoformat(value)


def _read_csv_rows(path: Path) -> list:
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def _parse_row_numbers(row: Mapping[str, str]) -> dict:
    parsed = dict(row)
    for key, value in row.items():
        if key in {"timestamp", "in_event_window", "phase"} or value in (None, ""):
            continue
        parsed[key] = _finite_float(value, key)
    parsed["_timestamp"] = datetime.fromisoformat(row["timestamp"])
    parsed["_in_event"] = row["in_event_window"].strip().lower() == "true"
    return parsed


def load_e1_event(csv_path: object) -> dict:
    """读取 E1 主数据并校验资源级净注入闭合与事件窗口。"""
    path = Path(csv_path)
    raw_rows = _read_csv_rows(path)
    if not raw_rows:
        raise ValueError("E1 数据为空")
    missing = [name for name in EVENT_RESOURCE_COLUMNS if name not in raw_rows[0]]
    if missing:
        raise ValueError(f"E1 数据缺少资源列: {missing}")
    rows = [_parse_row_numbers(row) for row in raw_rows]
    for row in rows:
        resource_sum = sum(row[name] for name in EVENT_RESOURCE_COLUMNS)
        if abs(resource_sum - row["measured_mw"]) > 1e-6:
            raise ValueError(
                f"{row['timestamp']} 资源净注入之和 {resource_sum} 与 measured_mw 不一致"
            )
        if row["_in_event"] and row.get("target_mw") in (None, ""):
            raise ValueError(f"{row['timestamp']} 事件行缺少 target_mw")
    event_rows = [row for row in rows if row["_in_event"]]
    if not event_rows:
        raise ValueError("E1 数据没有事件窗口行")
    baseline_mean = sum(row["baseline_mw"] for row in event_rows) / len(event_rows)
    target_mean = sum(row["target_mw"] for row in event_rows) / len(event_rows)
    measured_mean = sum(row["measured_mw"] for row in event_rows) / len(event_rows)
    resource_means = {
        name: sum(row[name] for row in event_rows) / len(event_rows)
        for name in EVENT_RESOURCE_COLUMNS
    }
    return {
        "rows": rows,
        "event_rows": event_rows,
        "baseline_mean_mw": baseline_mean,
        "target_mean_mw": target_mean,
        "measured_mean_mw": measured_mean,
        "resource_means_mw": resource_means,
        "response_mw": measured_mean - baseline_mean,
    }


def load_e1_forecast(csv_path: object) -> list:
    """读取 E1 资源预测与实测对照数据。"""
    path = Path(csv_path)
    rows = []
    for row in _read_csv_rows(path):
        rows.append(
            {
                "timestamp": row["timestamp"],
                "resource": row["resource"],
                "predicted_mw": _finite_float(row["predicted_mw"], "predicted_mw"),
                "measured_mw": _finite_float(row["measured_mw"], "measured_mw"),
            }
        )
    if not rows:
        raise ValueError("预测数据为空")
    return rows
# @AI_GENERATED: end
