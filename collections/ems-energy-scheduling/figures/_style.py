# @AI_GENERATED
"""储能能量管理与经济调度教材配图公共样式（学术风）。

规范：
- 白底、衬线字体（Times New Roman + SimSun）、STIX 数学字体、300 dpi；
- 语义色固定：充电蓝 #0072B2、放电朱红 #D55E00、SOC 紫 #CC79A7、
  光伏绿 #009E73、电价/中性灰 #666666、收益绿、成本红橙、目标黑色虚线；
- 图内不写长标题/不写“[教学示例]”，标题与“注：教学示例参数”放正文图注；
- 单面板不加 (a)(b)；只有多面板才用 panel_label；
- 用 callout(ax, n, ...) 画 ①②③④ 与正文“读图”编号一一对应，白底标注框；
- 同时写入 public/.../img 与 content/.../img，保证构建前后同步。

用法：在 figures/ 目录下运行 `python make_all.py`。
"""
from __future__ import annotations

import shutil
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

fm._load_fontmanager(try_read_cache=False)

ROOT = Path(__file__).resolve().parent.parent          # .../public/collections/<collection>
REPO_ROOT = ROOT.parents[2]
IMG_DIR = ROOT / "img"
CONTENT_IMG_DIR = REPO_ROOT / "content" / "collections" / ROOT.name / "img"
IMG_DIR.mkdir(exist_ok=True)
CONTENT_IMG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": ["Times New Roman", "SimSun", "STIXGeneral"],
        "font.serif": ["Times New Roman", "SimSun", "STIXGeneral"],
        "font.sans-serif": ["Times New Roman", "SimSun", "STIXGeneral"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "axes.edgecolor": "#555555",
        "axes.linewidth": 0.8,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "font.size": 9.5,
        "axes.titlesize": 10,
        "axes.labelsize": 9.5,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8.8,
        "legend.frameon": True,
        "legend.framealpha": 0.92,
        "legend.edgecolor": "#BBBBBB",
    }
)

# ---- 语义色（Okabe-Ito，全课程统一） ----
C_DIS = "#D55E00"      # 放电 / 成本增加
C_CHG = "#0072B2"      # 充电
C_PRICE = "#E69F00"    # 电价（琥珀）
C_LOAD = "#666666"     # 负荷 / 中性灰
C_PV = "#009E73"       # 光伏 / 收益（绿）
C_SOC = "#CC79A7"      # SOC（紫）
C_TARGET = "#000000"   # 目标 / 限值（黑）
C_PROFIT = "#009E73"   # 正收益
C_COST = "#D55E00"     # 成本 / 损失
C_GRID = "#666666"
C_ACC = "#F0E442"      # 强调（黄）
C_NEUTRAL = "#999999"
C_LIGHT = "#BFBFBF"

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"
BOX = dict(boxstyle="round,pad=0.26", fc="white", ec="#707070", lw=0.7, alpha=0.96)
# 统一学术箭头：短而明确，指向目标边缘（shrinkB 保证不插进柱体/线条内部）
ARROW = dict(arrowstyle="-|>", color="#444444", lw=0.85,
             shrinkA=3.0, shrinkB=4.0, mutation_scale=9,
             connectionstyle="angle3,angleA=0,angleB=90")
arrow = dict(arrowstyle="-|>", color="#444444", lw=1.0,
             shrinkA=2.0, shrinkB=3.0, mutation_scale=10)


def card(ax, x: float, y: float, w: float, h: float, *,
         fill: str = "#FFFFFF", edge: str = "#AAAAAA", lw: float = 0.9,
         radius: float = 0.08, zorder: int = 2, accent: str | None = None):
    """画规整的学术卡片；accent 为左侧强调竖条颜色。"""
    from matplotlib.patches import FancyBboxPatch
    patch = FancyBboxPatch(
        (x, y - h / 2), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=fill, edgecolor=edge, linewidth=lw, zorder=zorder,
    )
    ax.add_patch(patch)
    if accent:
        from matplotlib.patches import Rectangle
        ax.add_patch(Rectangle((x, y - h / 2 + 0.06), 0.055, h - 0.12,
                              facecolor=accent, edgecolor="none", zorder=zorder + 1))
    return patch


def badge(ax, x: float, y: float, n: int, *, edge: str = "#555555",
          fontcolor: str = "#FFFFFF", size: float = 9.5, zorder: int = 6):
    """卡片内嵌的圆角编号徽章 ①②③（无引线）。"""
    ax.text(x, y, CIRCLED[n - 1], ha="center", va="center", fontsize=size,
            fontweight="bold", color=fontcolor, zorder=zorder,
            bbox=dict(boxstyle="circle,pad=0.16", fc=edge, ec="none", lw=0))

manifest: list[dict] = []


def save(fig: plt.Figure, name: str):
    """保存 PNG(300 dpi) 到 public/img 与 content/img，并登记 manifest。"""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            fig.tight_layout(pad=0.4)
        except Exception:
            pass
    public_path = IMG_DIR / f"{name}.png"
    fig.savefig(public_path, bbox_inches="tight", pad_inches=0.10, dpi=300)
    plt.close(fig)
    content_path = CONTENT_IMG_DIR / f"{name}.png"
    shutil.copyfile(public_path, content_path)
    manifest.append({"file": f"{name}.png"})
    return public_path


def panel_label(ax, label: str = "(a)"):
    """仅多面板图使用：放在坐标区左上外侧，避开图例与数据。"""
    ax.text(-0.02, 1.04, label, transform=ax.transAxes, ha="right", va="bottom",
            fontweight="bold", fontsize=9.5)


def callout(ax, n: int, xytext, text: str = "", xy=None,
            coords: str = "data", fontsize: float = 9.0,
            ha: str = "left", va: str = "center", box: bool = True,
            arrow: bool = True, color: str = "black"):
    """画带圈编号 ①②③… 标注，可带引线箭头。

    coords="data" 时 xytext/xy 使用数据坐标；coords="axes" 时使用 0~1 轴比例。
    引线自动从标注框的近边出发（不斜穿文字框），落点略停在目标外侧，避免插进柱体/曲线。
    """
    label = CIRCLED[n - 1] + (f" {text}" if text else "")
    props = dict(fontsize=fontsize, ha=ha, va=va, color=color, zorder=7)
    if box:
        props["bbox"] = BOX
    if xy is None:
        if coords == "axes":
            ax.text(xytext[0], xytext[1], label, transform=ax.transAxes, **props)
        else:
            ax.text(xytext[0], xytext[1], label, **props)
    else:
        kw = dict(props)
        if arrow:
            # 选择注释框靠近目标的一侧作为引线起点
            dx = xy[0] - xytext[0]
            dy = xy[1] - xytext[1]
            ha_auto = "left" if dx > 0 else "right"
            va_auto = "bottom" if dy > 0 else "top"
            kw["ha"] = ha_auto
            kw["va"] = va_auto
            kw["arrowprops"] = dict(ARROW, connectionstyle="angle3,angleA=0,angleB=90",
                                    patchA=None)
        if coords == "axes":
            ax.annotate(label, xy=xy, xytext=xytext, xycoords="axes fraction",
                        textcoords="axes fraction", **kw)
        else:
            ax.annotate(label, xy=xy, xytext=xytext, **kw)


def note(ax, text, xy, xytext, **kw):
    """普通引线注释（带白底框）。"""
    ax.annotate(text, xy=xy, xytext=xytext,
                fontsize=kw.pop("fontsize", 8.8),
                ha=kw.pop("ha", "left"), va=kw.pop("va", "center"),
                arrowprops=ARROW, bbox=BOX, zorder=6, **kw)
# @AI_GENERATED: end
# @AI_GENERATED: end
