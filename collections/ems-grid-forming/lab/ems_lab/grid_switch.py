# @AI_GENERATED
"""第 07/08/09 章核心模块：并网同步、预同步、并离网切换与黑启动带载。

约定（对齐 02.5 / 06.5 / 07～09 章手算）：
- 并网冲击电流：构网型自建电压源与电网通过设备侧等值感抗 X_s 相连，并网瞬间的
  电压差 ΔU 产生冲击电流 I_inrush ≈ ΔU/X_s（一阶近似）。
  · 幅值差 ΔV → ΔU = ΔV
  · 相位差 Δθ_sync（预同步相位差，区别于电网自身相移 Δθ_grid）→
    ΔU ≈ V·sinΔθ_sync ≈ V·Δθ_sync（小角度 sinΔθ≈Δθ）
- 预同步：把幅值差/相位差压进阈值，使并网冲击 ≤ I_max。阈值反推：
  ΔV_sync_max = I_max·X_s；Δθ_sync_max = I_max·X_s/V。
- 预同步追赶时长：调频滑差 Δf_slip 追赶相位，角速度 ω_slip = 2π·Δf_slip，
  t = |Δθ_sync0|/(2π·|Δf_slip|)。这里是「追平到 0」的估计；合闸允许在进入
  ±Δθ_sync_max 带后触发，因此实际合闸时刻可早于追平时刻。
- 解列功率回零：以爬坡速率 ramp 把并网交换功率降到 0，t = P/ramp。
- 黑启动带载：每批带载的**无功阶跃 ΔQ** 在 X_s 上产生电压跌落 ΔV ≈ ΔQ·X_s
  （对齐 06.3「无功推幅值」；黑启动无电网，只由设备侧 X_s 决定）；
  单次最大无功阶跃 ΔQ_max = ΔV_bs_max/X_s。
  以上关系均为小信号/一阶估算，精确结果需 EMT 仿真或现场录波校核。

教学示例默认值（对齐 07～09 章手算，主线 50 MW/100 MWh、S_n=50 MVA）：
- X_s=0.1 pu、允许最大冲击 I_max=0.1 pu → ΔV_sync_max=0.01 pu、
  Δθ_sync_max=0.01 rad≈0.57°
- 未预同步 Δθ_sync=0.1 rad（5.7°）→ 冲击 1.0 pu；预同步达标 Δθ_sync=0.01 rad → 冲击 0.1 pu
- 幅值差 0.02 pu → 冲击 0.2 pu
- 预同步：Δθ_sync0=0.1 rad、Δf_slip=0.05 Hz → t≈0.318 s
- 解列：P=0.2 pu、爬坡 0.5 pu/s → 回零 0.4 s
- 黑启动：X_s=0.1 pu、允许跌落 ΔV_bs_max=0.05 pu → 单次最大无功阶跃 0.5 pu；
  一次带 0.6 pu → 跌落 0.06 pu（越限）
"""
from __future__ import annotations

import math


def inrush_from_amplitude(dv_pu: float, xs: float = 0.1) -> float:
    """幅值差 → 并网冲击电流：I ≈ ΔV/X_s（pu，一阶近似）。

    dv_pu 为并网瞬间两电压源的幅值差（pu），xs 为设备侧等值感抗（pu）。
    """
    if xs <= 0:
        raise ValueError(f"设备侧等值感抗必须为正，实际 {xs}")
    return dv_pu / xs


def inrush_from_phase(dtheta_rad: float, v: float = 1.0, xs: float = 0.1) -> float:
    """相位差 → 并网冲击电流：I ≈ V·Δθ_sync/X_s（pu，小角度一阶近似）。

    小角度近似 sinΔθ_sync≈Δθ_sync，dtheta_rad 为并网瞬间预同步相位差（rad）。
    未考虑线路电阻、PCS 电流限幅与暂态控制，精确值以 EMT 仿真/现场录波为准。
    """
    if xs <= 0:
        raise ValueError(f"设备侧等值感抗必须为正，实际 {xs}")
    if v <= 0:
        raise ValueError(f"电压幅值必须为正，实际 {v}")
    return v * dtheta_rad / xs


def amplitude_threshold_pu(i_max: float = 0.1, xs: float = 0.1) -> float:
    """幅值差阈值：ΔV_sync_max = I_max·X_s（pu）。

    由允许最大冲击电流 I_max 反推并网前允许的幅值差（一阶近似）。
    """
    if xs <= 0:
        raise ValueError(f"设备侧等值感抗必须为正，实际 {xs}")
    return i_max * xs


def phase_threshold_rad(i_max: float = 0.1, xs: float = 0.1, v: float = 1.0) -> float:
    """相位差阈值：Δθ_sync_max = I_max·X_s/V（rad）。

    由允许最大冲击电流 I_max 反推并网前允许的预同步相位差（小角度近似）。
    """
    if xs <= 0:
        raise ValueError(f"设备侧等值感抗必须为正，实际 {xs}")
    if v <= 0:
        raise ValueError(f"电压幅值必须为正，实际 {v}")
    return i_max * xs / v


def pre_sync_time(dtheta0_rad: float, df_hz: float) -> float:
    """预同步追赶时长：t = |Δθ_sync0|/(2π·|Δf_slip|)（s）。

    调频滑差 Δf_slip 追赶相位，追赶角速度 ω_slip = 2π·Δf_slip；时长取绝对值保证对称。
    这是追平到 0 的估计；实际合闸可在 |Δθ_sync| ≤ Δθ_sync_max 时提前触发。
    """
    if df_hz == 0:
        raise ValueError("调频滑差 Δf_slip 不能为 0（无法追赶相位）")
    return abs(dtheta0_rad) / (2.0 * math.pi * abs(df_hz))


def unload_time(p_pu: float, ramp_pu_s: float = 0.5) -> float:
    """解列功率回零时长：t = P/ramp（s）。

    p_pu 为解列前并网交换功率（pu），ramp_pu_s 为功率爬坡速率（pu/s）。
    """
    if p_pu < 0:
        raise ValueError(f"解列前功率不能为负，实际 {p_pu}")
    if ramp_pu_s <= 0:
        raise ValueError(f"爬坡速率必须为正，实际 {ramp_pu_s}")
    return p_pu / ramp_pu_s


def voltage_drop_pu(dq_pu: float, xs: float = 0.1) -> float:
    """黑启动带载电压跌落：ΔV ≈ ΔQ·X_s（pu，一阶近似）。

    dq_pu 为单次带载的无功阶跃（pu），xs 为设备侧等值感抗（pu）。
    """
    if xs <= 0:
        raise ValueError(f"设备侧等值感抗必须为正，实际 {xs}")
    return dq_pu * xs


def max_load_step_pu(dv_bs_max: float = 0.05, xs: float = 0.1) -> float:
    """单次最大无功阶跃：ΔQ_max = ΔV_bs_max/X_s（pu）。

    由允许最大电压跌落 ΔV_bs_max 反推黑启动时单次允许带载的无功阶跃。
    """
    if xs <= 0:
        raise ValueError(f"设备侧等值感抗必须为正，实际 {xs}")
    return dv_bs_max / xs
# @AI_GENERATED: end
