# @AI_GENERATED
"""一键生成 AVC 教材全部配图。在 figures/ 目录执行 `python make_all.py [模块名 ...]`。"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
modules = sorted(p.stem for p in HERE.glob("ch[0-9][0-9]*_*.py"))
for name in sys.argv[1:] or modules:
    print(f"[{name}]")
    importlib.import_module(name).main()
# @AI_GENERATED: end
