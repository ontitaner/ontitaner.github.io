# @AI_GENERATED
"""01 章：两区域事件 A0 的 ACE 与三种控制模式。运行：python lab/examples/ch01_ace.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ems_lab.agc_core import ace, mode_signal, two_area_event  # noqa: E402

BETA_SELF, BETA_OTHER, LOSS = 1000.0, 5000.0, 600.0

for fault_in_self, title in ((True, "A0-1 本区机组跳闸"), (False, "A0-2 邻区机组跳闸")):
    df, tie = two_area_event(BETA_SELF, BETA_OTHER, LOSS, fault_in_self)
    print(f"[{title}]  Δf = {df:+.3f} Hz   ΔP_tie = {tie:+.1f} MW   B·Δf = {BETA_SELF * df:+.1f} MW")
    for mode in ("FFC", "FTC", "TBC"):
        print(f"    {mode}: {mode_signal(mode, tie, BETA_SELF, df):+8.1f} MW")

df, tie = two_area_event(BETA_SELF, BETA_OTHER, LOSS, False)
print("[B 与 β 失配，非故障区]")
for b in (500.0, 1000.0, 1500.0):
    print(f"    B = {b:6.0f} MW/Hz  ACE = {ace(tie, b, df):+6.1f} MW")
# @AI_GENERATED: end
