# @AI_GENERATED
"""AVC 教材配图公共样式。在 figures/ 目录执行 `python make_all.py` 生成全部配图。

配图写入 content/collections/ems-avc-regulation/img/（构建时同步到 public）。
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT.parents[2] / "content" / "collections" / ROOT.name / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "lab"))

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "Noto Sans SC", "DengXian"],
    "axes.unicode_minus": False,
    "figure.dpi": 110,
    "savefig.dpi": 150,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.size": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 9,
})

C_DIS = "#e4572e"
C_CHG = "#2e86ab"
C_ACC = "#f4a261"
C_OK = "#2a9d8f"
C_LIMIT = "#c1121f"
C_GRID = "#6c757d"
C_PURPLE = "#7b2cbf"
C_SVG = C_CHG
C_PCS = C_DIS
C_REAC = C_PURPLE
C_U = "#264653"


def save(fig, name: str) -> Path:
    path = IMG_DIR / f"{name}.png"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fig.tight_layout()
        fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {path.name}")
    return path


def manifest(name: str, numbers) -> None:
    payload = {"_comment": "@AI_GENERATED", "figure": f"{name}.png",
               "numbers": [round(float(n), 4) for n in numbers], "_comment_end": "@AI_GENERATED: end"}
    (IMG_DIR / f"{name}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def band(ax, target=1.010, width=0.004, label=True):
    ax.axhspan(target - width, target + width, color=C_OK, alpha=0.12, label="调节合格带 ±0.004" if label else None)
    ax.axhline(target, color=C_GRID, ls="--", lw=1.2)
# @AI_GENERATED: end
