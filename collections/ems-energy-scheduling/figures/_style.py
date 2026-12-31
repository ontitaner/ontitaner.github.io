# @AI_GENERATED
"""储能能量管理与经济调度教材配图公共样式。

用法：在 figures/ 目录下运行 `python make_all.py` 重新生成全部插图到 ../img/。
"""
from __future__ import annotations

import warnings

import matplotlib
matplotlib.use("Agg")

import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from pathlib import Path  # noqa: E402

fm._load_fontmanager(try_read_cache=False)

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "img"
IMG_DIR.mkdir(exist_ok=True)

plt.rcParams.update(
    {
        "font.family": ["Times New Roman", "SimSun", "STIXGeneral"],
        "font.serif": ["Times New Roman", "SimSun", "STIXGeneral"],
        "font.sans-serif": ["Times New Roman", "SimSun", "STIXGeneral"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "font.size": 10,
        "axes.titlesize": 11,
        "legend.fontsize": 9,
    }
)

# 颜色语义（能量调度）
C_DIS = "#D55E00"      # Okabe-Ito vermillion
C_CHG = "#0072B2"      # Okabe-Ito blue
C_PRICE = "#E69F00"    # Okabe-Ito orange
C_LOAD = "#666666"     # Neutral gray
C_PV = "#009E73"       # Okabe-Ito bluish green
C_SOC = "#CC79A7"      # Okabe-Ito reddish purple
C_TARGET = "#000000"
C_PROFIT = "#009E73"
C_COST = "#D55E00"
C_GRID = "#666666"
C_ACC = "#F0E442"      # Okabe-Ito yellow

BOX_STYLE = dict(boxstyle="square,pad=0.25", fc="white", ec="#666666")
ARROW_STYLE = dict(arrowstyle="->", color="black", lw=0.8)

manifest: list[dict] = []


def save(fig: plt.Figure, name: str):
    path = IMG_DIR / f"{name}.png"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    manifest.append({"file": f"{name}.png"})
    return path


def note(ax, text, xy, xytext, **kw):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=kw.pop("fontsize", 9.5),
                arrowprops=ARROW_STYLE, bbox=BOX_STYLE, **kw)


def panel_label(ax, label="(a)"):
    ax.text(0.01, 0.98, label, transform=ax.transAxes, ha="left", va="top",
            fontweight="bold")


def main():
    pass
# @AI_GENERATED: end