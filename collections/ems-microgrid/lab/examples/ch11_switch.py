"""第 11 章端到端示例：并网与离网无缝切换（预同步 + 冲击限幅 + 离网准备）手算复现。

运行：python examples/ch11_switch.py
预期输出与章节 11.2 / 11.3 / 11.4 / 11.5 手算完全一致（自检通过）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ems_lab.switch import (  # noqa: E402
    SwitchConfig,
    offgrid_prepare_passed,
    shock_ok,
    shock_power,
    sync_ready,
    sync_violations,
)


def main():
    print("并网与离网无缝切换  [主线: 20MW/40MWh 储能 + 8MW 光伏 + 2x2MW 柴发 + 15MW 负荷]")
    print()

    cfg = SwitchConfig()

    # ---- 11.2 预同步判断 ----
    pre = (0.3, 0.4, 20.0)   # 预同步前
    post = (0.05, 0.1, 5.0)  # 预同步后

    print(f"[11.2] 预同步三条件判断（允许: |ΔU|≤{cfg.du_max_kv:g}kV, |Δf|≤{cfg.df_max_hz:g}Hz, |Δθ|≤{cfg.dtheta_max_deg:g}°）:")
    print(f"  预同步前 ΔU={pre[0]:.2f}kV Δf={pre[1]:g}Hz Δθ={pre[2]:.0f}° -> 越限 {sync_violations(*pre, cfg.du_max_kv, cfg.df_max_hz, cfg.dtheta_max_deg)}")
    print(f"  预同步后 ΔU={post[0]:.2f}kV Δf={post[1]:g}Hz Δθ={post[2]:.0f}° -> 达标 {sync_ready(*post, cfg.du_max_kv, cfg.df_max_hz, cfg.dtheta_max_deg)}")
    print()

    # ---- 11.3 冲击功率 ----
    shock_pre = shock_power(pre[2], cfg.k_shock_mw_per_deg)
    shock_post = shock_power(post[2], cfg.k_shock_mw_per_deg)

    print(f"[11.3] 冲击功率（k_shock={cfg.k_shock_mw_per_deg:g} MW/°）:")
    print(f"  Δθ=20° -> P_shock={shock_pre:.1f} MW -> 限幅 {cfg.p_shock_max_mw:g} MW 内? {shock_ok(shock_pre, cfg.p_shock_max_mw)}")
    print(f"  Δθ=5°  -> P_shock={shock_post:.1f} MW -> 限幅 {cfg.p_shock_max_mw:g} MW 内? {shock_ok(shock_post, cfg.p_shock_max_mw)}")
    print()

    # ---- 11.4 切换时序 ----
    print("[11.4] 切换时序:")
    print("  并网合闸: 检测 -> 预同步(压差/频差/相差收敛) -> 冲击限幅确认 -> 合闸 -> 确认")
    print("  离网分闸: 构网待命 -> 功率预平衡(P_pcc->0) -> 快速孤岛检测 -> 分闸 -> 确认")
    print()

    # ---- 11.5 离网准备（并网 → 孤岛） ----
    prep_ok = offgrid_prepare_passed(True, 0.2, True, cfg.pcc_tol_mw)
    prep_bad = offgrid_prepare_passed(False, 1.5, True, cfg.pcc_tol_mw)

    print(f"[11.5] 离网准备（允许: |P_pcc|<={cfg.pcc_tol_mw:g} MW）:")
    print(f"  构网待命=True, P_pcc=0.2 MW, 柴发后备=True -> 通过? {prep_ok}")
    print(f"  构网待命=False, P_pcc=1.5 MW, 柴发后备=True -> 通过? {prep_bad}")
    print()

    ok = (
        not sync_ready(*pre, cfg.du_max_kv, cfg.df_max_hz, cfg.dtheta_max_deg)
        and sync_ready(*post, cfg.du_max_kv, cfg.df_max_hz, cfg.dtheta_max_deg)
        and sync_violations(*pre, cfg.du_max_kv, cfg.df_max_hz, cfg.dtheta_max_deg) == (True, True, True)
        and sync_violations(*post, cfg.du_max_kv, cfg.df_max_hz, cfg.dtheta_max_deg) == (False, False, False)
        and abs(shock_pre - 4.0) < 1e-9
        and abs(shock_post - 1.0) < 1e-9
        and not shock_ok(shock_pre, cfg.p_shock_max_mw)
        and shock_ok(shock_post, cfg.p_shock_max_mw)
        and prep_ok is True
        and prep_bad is False
    )
    print("自检通过" if ok else "自检失败")


if __name__ == "__main__":
    main()
