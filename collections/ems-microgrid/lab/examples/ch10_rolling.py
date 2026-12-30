"""第 10 章端到端示例：日内滚动调度与实时功率平衡手算复现。

运行：python examples/ch10_rolling.py
预期输出与章节 10.2 / 10.3 / 10.4 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.rolling import (  # noqa: E402
    RollingConfig,
    dg_correction,
    ess_correction,
    forecast_error,
    residual_mw,
)


def main():
    print("日内滚动调度与实时功率平衡  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = RollingConfig()

    # ---- 10.2 预测误差 ----
    err = forecast_error(cfg.p_net_act_mw, cfg.p_net_plan_mw)
    print(f"[10.2] 预测误差:")
    print(f"  ε = 实际 9 - 计划 7 = {err:+.1f} MW")
    print()

    # ---- 10.3 滚动修正 ----
    ess_full = ess_correction(err, cfg.ess_up_mw, cfg.ess_down_mw)
    dg_full = dg_correction(err, cfg.ess_up_mw, cfg.ess_down_mw)
    ess_lim = ess_correction(err, 1.0, cfg.ess_down_mw)
    dg_lim = dg_correction(err, 1.0, cfg.ess_down_mw)

    print(f"[10.3] 滚动修正（储能优先吸收误差）:")
    print(f"  储能可增发 20 MW -> 储能 +{ess_full:.1f} MW, 柴发 +{dg_full:.1f} MW")
    print(f"  储能可增发 1 MW  -> 储能 +{ess_lim:.1f} MW, 柴发 +{dg_lim:.1f} MW")
    print()

    # ---- 10.4 实时平衡 ----
    p_ess_total = cfg.p_net_plan_mw + ess_full  # 计划 7 + 修正 2 = 9
    p_dg_total = 0.0
    res = residual_mw(cfg.p_net_act_mw, p_ess_total, p_dg_total)
    res_unfixed = residual_mw(cfg.p_net_act_mw, cfg.p_net_plan_mw, p_dg_total)

    print(f"[10.4] 实时功率平衡:")
    print(f"  修正后 P_res = 9 - {p_ess_total:.1f} - 0 = {res:+.1f} MW")
    print(f"  不修正   P_res = 9 - 7 - 0 = {res_unfixed:+.1f} MW")
    print()

    ok = (
        abs(err - 2.0) < 1e-9
        and abs(ess_full - 2.0) < 1e-9
        and abs(dg_full - 0.0) < 1e-9
        and abs(ess_lim - 1.0) < 1e-9
        and abs(dg_lim - 1.0) < 1e-9
        and abs(res - 0.0) < 1e-9
        and abs(res_unfixed - 2.0) < 1e-9
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
