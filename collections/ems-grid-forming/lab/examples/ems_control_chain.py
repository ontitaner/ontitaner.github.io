# @AI_GENERATED
"""第 10/11 章端到端示例：构网型 EMS 控制链路（五级流水线 + 参数校验 + 四状态状态机）。

运行：python lab/examples/ems_control_chain.py
预期输出与章节 10.x/11.x 手算完全一致（自检通过）。
说明：状态机四状态 STANDBY/ON_GRID/ISLAND/BLACK_START；
只有已确认失电/停机的 STANDBY 允许进入黑启动，并网/离网状态下直接触发黑启动属非法迁移。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.ems_control import (  # noqa: E402
    EV_BLACKOUT,
    EV_CONNECT,
    EV_GRID_LOSS,
    EV_LOADED,
    EV_RESYNC,
    EV_SHUTDOWN,
    EV_UNLOAD,
    GridMode,
    resync_duration_s,
    transition,
    unload_duration_s,
    validate_vsg_params,
)
from ems_lab.inertia import D_to_droop_pct  # noqa: E402


def main():
    print("构网型 EMS 控制链路  [主线: 50MW/100MWh 储能电站, SCR≈1.8]")
    print()

    # --- 10.3 参数一致性校验 ---
    print("[10.3] 参数一致性校验（跟网: 死区/调差率 -> 构网: J/D/V_ref）:")
    errs = validate_vsg_params(4.0, 20.0, 1.0)
    print(f"  早期教学值 J=4.0, D=20, V_ref=1.0 -> {'合法' if not errs else '非法: ' + '; '.join(errs)}")
    errs_main = validate_vsg_params(13.333, 33.333, 1.0)
    print(f"  主线参数 J=13.333, D=33.333, V_ref=1.0 -> "
          f"{'合法' if not errs_main else '非法: ' + '; '.join(errs_main)}")
    print(f"  D=20 -> 折算调差率 δ = {D_to_droop_pct(20.0):.1f}%；"
          f"D=33.333 -> δ = {D_to_droop_pct(33.333):.1f}%")
    for J, D, v in ((0.0, 20.0, 1.0), (4.0, 0.0, 1.0), (4.0, 200.0, 1.0), (4.0, 20.0, 1.2)):
        errs = validate_vsg_params(J, D, v)
        tag = "非法: " + "; ".join(errs) if errs else "合法"
        print(f"  J={J}, D={D}, V_ref={v} -> {tag}")

    # --- 11.1 状态机：四状态 + 合法迁移 ---
    print()
    print("[11.1] 并离网状态机（四状态 + 迁移）:")
    s = GridMode.STANDBY
    print(f"  初始状态: {s.value}")
    s = transition(s, EV_CONNECT)
    print(f"  事件「{EV_CONNECT}」-> {s.value}")
    s = transition(s, EV_UNLOAD)
    print(f"  事件「{EV_UNLOAD}」-> {s.value}（计划解列 {unload_duration_s():.1f} s）")
    s = transition(s, EV_RESYNC)
    print(f"  事件「{EV_RESYNC}」-> {s.value}（再并网 {resync_duration_s():.2f} s）")
    s = transition(s, EV_GRID_LOSS)
    print(f"  事件「{EV_GRID_LOSS}」-> {s.value}（非计划孤岛：保护跳闸/甩负荷后进入）")
    s = transition(s, EV_SHUTDOWN)
    print(f"  事件「{EV_SHUTDOWN}」-> {s.value}（确认停机/失电后才允许黑启动）")
    s = transition(s, EV_BLACKOUT)
    print(f"  事件「{EV_BLACKOUT}」-> {s.value}（黑启动：分批带载）")
    s = transition(s, EV_LOADED)
    print(f"  事件「{EV_LOADED}」-> {s.value}（带载完成，进入孤岛运行）")

    # 展示非法迁移：并网状态不能直接跳黑启动
    try:
        transition(GridMode.ON_GRID, EV_BLACKOUT)
        illegal_ok = False
    except ValueError:
        illegal_ok = True
    print(f"  非法迁移检查：ON_GRID + EV_BLACKOUT -> {'已拒绝（ValueError）' if illegal_ok else '未拒绝'}")

    # 与正文手算一致的自检
    ok = (
        validate_vsg_params(4.0, 20.0, 1.0) == []
        and validate_vsg_params(13.333, 33.333, 1.0) == []
        and abs(D_to_droop_pct(20.0) - 5.0) < 1e-9
        and abs(unload_duration_s() - 0.5) < 1e-9
        and abs(resync_duration_s() - 0.9183) < 1e-3
        and transition(GridMode.STANDBY, EV_CONNECT) is GridMode.ON_GRID
        and transition(GridMode.ON_GRID, EV_UNLOAD) is GridMode.ISLAND
        and transition(GridMode.ON_GRID, EV_GRID_LOSS) is GridMode.ISLAND
        and transition(GridMode.ISLAND, EV_RESYNC) is GridMode.ON_GRID
        and transition(GridMode.ISLAND, EV_SHUTDOWN) is GridMode.STANDBY
        and transition(GridMode.STANDBY, EV_BLACKOUT) is GridMode.BLACK_START
        and transition(GridMode.BLACK_START, EV_LOADED) is GridMode.ISLAND
        and illegal_ok
    )
    print()
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
