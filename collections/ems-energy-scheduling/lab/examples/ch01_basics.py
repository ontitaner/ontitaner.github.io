# @AI_GENERATED
"""ch01 示例：能量流换算与 SOC 递推（对齐正文 §01.3/§01.5）

主线场景：E_nom=100 MWh，SOC 10%~90%，ε_chg=ε_dis=0.95。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lab.ems_lab.energy_flow import out_from_stored, step_soc, stored_from_grid


def main():
    print("基础预备：并网侧 vs 电池侧  [主线: 80 MWh 可用, ε=0.95]\n")

    print("=== 充电换算（正文 §01.3） ===")
    e_grid = 80.0 / 0.95
    print(f"  从电网取 {e_grid:.2f} MWh → 电池存入 {stored_from_grid(e_grid):.2f} MWh")

    print("\n=== 放电换算（正文 §01.3） ===")
    print(f"  电池放出 80.00 MWh → 并网输出 {out_from_stored(80.0):.2f} MWh")

    print("\n=== SOC 递推（正文 §01.5） ===")
    print(f"  充电 50 MW×1 h: SOC 0.10 → {step_soc(0.10, -50.0, 1.0):.4f}")
    print(f"  放电 50 MW×1 h: SOC 0.90 → {step_soc(0.90, 50.0, 1.0):.4f}")


if __name__ == "__main__":
    main()
# @AI_GENERATED: end
