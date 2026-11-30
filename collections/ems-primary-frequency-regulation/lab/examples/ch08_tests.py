# @AI_GENERATED
"""08 章：阶跃试验各档的预期增量。运行：python lab/examples/ch08_tests.py"""
import _common  # noqa: F401
from ems_lab.pfr_core import pfr_target

for f in (49.975, 49.96, 49.90, 49.85, 49.80, 50.04, 50.10, 50.20):
    print(f"[手算 8.1] 注入 {f:.3f} Hz → 预期 {pfr_target(f):+.2f} MW")
# @AI_GENERATED: end
