# @AI_GENERATED
"""示例公共部分：把 lab/ 加入路径，并给出主线事件 V1 的等值电源电压。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from ems_lab.avc_core import calibrate_us, sensitivity  # noqa: E402

US0 = calibrate_us(40, 0, 1.010)   # 事件前：P = 40 MW、Q = 0 时并网点 1.010 pu
US1 = calibrate_us(40, 0, 1.025)   # V1：电网侧电压升高后，Q = 0 时并网点 1.025 pu
S = sensitivity(40, 0, US1)[1]
# @AI_GENERATED: end
