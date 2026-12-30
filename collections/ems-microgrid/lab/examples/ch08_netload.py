"""第 08 章端到端示例：光伏出力波动与净负荷特性（净负荷折算 + 爬坡率量化）手算复现。

运行：python examples/ch08_netload.py
预期输出与章节 08.3 / 08.4 / 08.5 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.netload import (  # noqa: E402
    NetLoadConfig,
    dg_ramp_capacity,
    max_abs_ramp,
    net_load,
    net_load_ramp_rate,
    pv_ramp_rate,
    ramp_gap_mw_per_min,
    series_mean,
    series_std,
)


def main():
    print("光伏出力波动与净负荷特性  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = NetLoadConfig()
    p_load = cfg.p_load_mw
    p_pv_clear = cfg.p_pv_clear_mw
    p_pv_cloud = p_pv_clear * (1.0 - cfg.cloud_drop_ratio)
    dt = cfg.cloud_dt_min

    # ---- 08.3 光伏爬坡：晴空 8 MW -> 云遮 3.2 MW（5 分钟掉 60%） ----
    r_pv = pv_ramp_rate(p_pv_clear, p_pv_cloud, dt)
    print(f"[08.3] 光伏爬坡（5 分钟掉 {cfg.cloud_drop_ratio:.0%}）:")
    print(f"  P_pv = {p_pv_clear:.0f} -> {p_pv_cloud:.1f} MW, R_pv = ({p_pv_cloud:.1f}-{p_pv_clear:.0f})/{dt:.0f} = {r_pv:.3f} MW/min")
    print()

    # ---- 08.4 净负荷爬坡：负荷不变，R_net = -R_pv ----
    p_net_clear = net_load(p_load, p_pv_clear)
    p_net_cloud = net_load(p_load, p_pv_cloud)
    r_net = net_load_ramp_rate(p_load, p_load, p_pv_clear, p_pv_cloud, dt)
    r_dg = dg_ramp_capacity(cfg.dg_ramp_mw_per_min, cfg.dg_units)
    gap = ramp_gap_mw_per_min(r_net, r_dg)

    print(f"[08.4] 净负荷爬坡（负荷 15 MW 不变）:")
    print(f"  P_net = {p_net_clear:.0f} -> {p_net_cloud:.1f} MW, R_net = ({p_net_cloud:.1f}-{p_net_clear:.0f})/{dt:.0f} = {r_net:.3f} MW/min")
    print(f"  柴发爬坡能力 R_dg = {cfg.dg_ramp_mw_per_min:.1f} x {cfg.dg_units} = {r_dg:.1f} MW/min")
    print(f"  |R_net|={abs(r_net):.3f} > R_dg={r_dg:.1f} -> 储能补差 {gap:.3f} MW/min")
    print()

    # ---- 08.5 滚动统计：净负荷序列量化波动 ----
    pv_series = [8.0, 8.0, 3.2, 8.0, 8.0, 8.0]
    net_series = [net_load(p_load, pv) for pv in pv_series]
    max_ramp = max_abs_ramp(net_series, dt)
    mean = series_mean(net_series)
    std = series_std(net_series)

    print(f"[08.5] 滚动统计（净负荷序列 {net_series}）:")
    print(f"  最大爬坡率 = 4.8/{dt:.0f} = {max_ramp:.3f} MW/min")
    print(f"  均值 = {mean:.3f} MW, 标准差 = {std:.3f} MW")
    print()

    ok = (
        abs(r_pv - (-0.96)) < 1e-9
        and abs(p_net_clear - 7.0) < 1e-9
        and abs(p_net_cloud - 11.8) < 1e-9
        and abs(r_net - 0.96) < 1e-9
        and abs(r_dg - 0.8) < 1e-9
        and abs(gap - 0.16) < 1e-9
        and abs(max_ramp - 0.96) < 1e-9
        and abs(mean - 7.8) < 1e-9
        and abs(std - 1.7888543819998317) < 1e-6
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
