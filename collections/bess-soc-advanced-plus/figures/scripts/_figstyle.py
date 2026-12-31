# @AI_GENERATED
"""Academic figure baseline shared by the BESS SOC course."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
IMG_DIR = ROOT / "img"
LAB_DIR = ROOT / "lab"
IMG_DIR.mkdir(exist_ok=True)

# 让配图脚本直接复用课程实验代码，保证“图里的曲线 = 代码算出来的曲线”
sys.path.insert(0, str(LAB_DIR))

plt.rcParams.update(
    {
        "font.family": ["Times New Roman", "SimSun", "STIXGeneral", "DejaVu Serif"],
        "font.serif": ["Times New Roman", "SimSun", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "axes.grid": True,
        "grid.alpha": 0.22,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "font.size": 10,
        "axes.titlesize": 11,
        "legend.fontsize": 9,
        "legend.fancybox": False,
        "xtick.direction": "in",
        "ytick.direction": "in",
    }
)

# Okabe-Ito-inspired palette: blue/red-orange, green, amber, purple and grey.
C_DIS = "#D55E00"
C_CHG = "#0072B2"
C_GRID = "#595959"
C_LIMIT = "#D55E00"
C_OK = "#009E73"
C_ACC = "#E69F00"
C_PURPLE = "#CC79A7"

# 兼容现有脚本使用的 BRAND/CYCLE/style_axes（映射到上面的命名配色）
BRAND = {
    "text": "#1A2433", "muted": C_GRID, "grid": "#d5dbe3",
    "primary": C_CHG, "accent": C_CHG, "deep": "#005A8D",
    "warn": C_ACC, "alert": C_LIMIT, "ok": C_OK, "neutral": C_GRID,
}
CYCLE = [C_CHG, C_DIS, C_OK, C_ACC, C_PURPLE, "#56B4E9", "#000000", "#F0E442"]


def style_axes(ax):
    """Apply four visible spines and inward ticks to one plot panel."""
    for spine in ax.spines.values():
        spine.set_visible(True)
    ax.tick_params(
        axis="both", which="both", direction="in",
        bottom=True, left=True, top=True, right=True,
    )
    return ax


def save(fig, name: str, *, title: str = None, **_ignored):
    """Add panel labels and save a tightly laid out 300 dpi figure."""
    if title is not None:
        fig.suptitle(title, fontsize=12)
    panel_positions = set()
    panel_index = 0
    for ax in fig.axes:
        style_axes(ax)
        position = tuple(round(value, 4) for value in ax.get_position().bounds)
        if position in panel_positions:
            continue
        panel_positions.add(position)
        label = chr(ord("a") + panel_index)
        panel_index += 1
        ax.text(
            0.015, 0.985, f"({label})", transform=ax.transAxes,
            ha="left", va="top", fontweight="bold", fontsize=9,
            color=BRAND["text"], zorder=1000,
        )
    fig.set_layout_engine("constrained")
    stem = name[:-4] if name.endswith(".png") else name   # 兼容带/不带 .png
    path = IMG_DIR / f"{stem}.png"
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"saved img/{stem}.png")
    return path
# @AI_GENERATED: end