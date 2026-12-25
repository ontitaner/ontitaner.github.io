# @AI_GENERATED
"""AGC 二次调频专项教材配图公共样式。

用法：在 figures/ 目录下运行 `python make_all.py` 重新生成全部插图到 ../img/。
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# 配图写入 content 下的 img/（构建时由 generate-doc-data 同步到 public）
IMG_DIR = ROOT.parents[2] / "content" / "collections" / ROOT.name / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)
LAB_DIR = ROOT / "lab"
import sys  # noqa: E402
sys.path.insert(0, str(LAB_DIR))

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "Noto Sans SC", "DengXian"],
    "axes.unicode_minus": False,
    "figure.dpi": 110,
    "savefig.dpi": 150,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#c8ccd4",
    "axes.linewidth": 0.9,
    "font.size": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 9,
})

# AGC 专用配色
C_DIS = "#e4572e"       # 放电/增出力
C_CHG = "#2e86ab"       # 充电/减出力
C_GRID = "#6c757d"      # 电网/参考/调度
C_LIMIT = "#c1121f"     # 限值/警告/不合格
C_OK = "#2a9d8f"        # 合格/达标
C_ACC = "#f4a261"       # 辅助/过渡
C_PURPLE = "#7b2cbf"    # 强调/对比
C_CAPACITY = "#2e86ab"  # 容量补偿蓝色
C_MILEAGE = "#e9c46a"   # 里程补偿金色
C_K1 = "#e4572e"        # K1 红色
C_K2 = "#f4a261"        # K2 橙色
C_K3 = "#2a9d8f"        # K3 绿色
C_BESS = "#e4572e"      # 储能
C_TBC = "#2e86ab"       # TBC 模式
C_FFC = "#e4572e"       # FFC 模式
C_FTC = "#2a9d8f"       # FTC 模式


def save(fig, name: str, tight: bool = True) -> Path:
    path = IMG_DIR / f"{name}.png"
    if tight:
        fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {path.name}")
    return path


# ---------------------------------------------------------------------------
# 学术风格公共样式（04~09 章配图使用）
# 白底、宋体、细坐标轴、点状网格、低饱和配色；
# @AI_GENERATED
import functools  # noqa: E402

A_INK = "#222222"
A_MUTED = "#555555"
A_POS = "#B05A5A"     # 放电 / 增出力
A_NEG = "#3F7FA6"     # 充电 / 减出力
A_GOOD = "#4F7A5A"    # 合格 / 接受
A_WARN = "#C98A3E"    # 过渡 / 辅助
A_ACCENT = "#6D5B95"  # 强调 / 对比
A_GRID = "#999999"
A_SERIES = [A_POS, A_WARN, A_NEG, A_ACCENT, "#7A7A7A"]

ACAD_RC = {
    "font.family": "SimSun",
    "mathtext.fontset": "stix",
    "axes.unicode_minus": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.alpha": 0.35,
    "grid.linestyle": ":",
    "grid.linewidth": 0.6,
    "grid.color": A_GRID,
    "axes.axisbelow": True,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "legend.fontsize": 8.2,
    "legend.frameon": False,
    "savefig.facecolor": "white",
}


def academic(fn):
    """让一个绘图函数在学术风格 rc 参数下执行。"""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with plt.rc_context(ACAD_RC):
            return fn(*args, **kwargs)
    return wrapper


def manifest(name: str, numbers: list[float]) -> None:
    payload = {
        "_comment": "@AI_GENERATED",
        "figure": f"{name}.png",
        "numbers": sorted(set(float(n) for n in numbers)),
        "_comment_end": "@AI_GENERATED: end",
    }
    with open(IMG_DIR / f"{name}.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
# @AI_GENERATED: end