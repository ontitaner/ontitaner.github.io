# @AI_GENERATED
"""一键生成储能能量管理与经济调度教材全部插图（15 讲，共 25 张）。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _style
from _style import manifest
import ch00_map
import ch01_energy_flow
import ch02_figures
import ch03_figures
import ch04_figures
import ch05_figures
import ch06_figures
import ch07_figures
import ch08_figures
import ch09_figures
import ch10_figures
import ch11_figures
import ch12_figures
import ch13_bridge
import ch14_figures
import cover

MODULES = {
    "cover": cover,
    "ch00": ch00_map,
    "ch01": ch01_energy_flow,
    "ch02": ch02_figures,
    "ch03": ch03_figures,
    "ch04": ch04_figures,
    "ch05": ch05_figures,
    "ch06": ch06_figures,
    "ch07": ch07_figures,
    "ch08": ch08_figures,
    "ch09": ch09_figures,
    "ch10": ch10_figures,
    "ch11": ch11_figures,
    "ch12": ch12_figures,
    "ch13": ch13_bridge,
    "ch14": ch14_figures,
}

if __name__ == "__main__":
    for name, mod in MODULES.items():
        mod.main()
    print(f"\nDone. {len(manifest)} figures saved to {_style.IMG_DIR}")
# @AI_GENERATED: end
