"""Reusable matplotlib drawing primitives for FinTrac report figures.

The goal is to keep every figure visually consistent: same fonts, palette,
rounded boxes, arrow style, and caption-free output (the docx adds captions).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterable, Sequence

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Circle, Ellipse, Rectangle
import matplotlib.patheffects as pe

# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------

PALETTE = {
    "ink":        "#0f172a",  # slate-900
    "muted":      "#475569",  # slate-600
    "line":       "#94a3b8",  # slate-400
    "bg":         "#f8fafc",  # slate-50
    "panel":      "#ffffff",
    "primary":    "#1d4ed8",  # blue-700
    "primary_bg": "#dbeafe",  # blue-100
    "accent":     "#0f766e",  # teal-700
    "accent_bg":  "#ccfbf1",  # teal-100
    "warn":       "#b45309",  # amber-700
    "warn_bg":    "#fde68a",  # amber-200
    "danger":     "#b91c1c",  # red-700
    "danger_bg":  "#fecaca",  # red-200
    "purple":     "#6d28d9",
    "purple_bg":  "#ede9fe",
    "pink":       "#be185d",
    "pink_bg":    "#fbcfe8",
}

plt.rcParams.update({
    "font.family":  "DejaVu Sans",
    "font.size":    10,
    "axes.edgecolor": PALETTE["line"],
    "axes.linewidth": 0.6,
    "savefig.dpi": 180,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "figures")
FIG_DIR = os.path.abspath(FIG_DIR)
os.makedirs(FIG_DIR, exist_ok=True)


def new_canvas(w: float = 10.0, h: float = 6.0, xlim=(0, 100), ylim=(0, 60),
               equal_aspect: bool = True):
    """Create a clean canvas axes for diagram drawing.

    When `equal_aspect=True` (default) the figure size is auto-scaled to
    match the data aspect ratio so circles/ellipses stay round and no
    artists get clipped at the figure edges. Pass `equal_aspect=False` for
    diagrams that don't depend on round shapes (e.g. sequence diagrams).
    """
    data_ratio = (xlim[1] - xlim[0]) / (ylim[1] - ylim[0])
    if equal_aspect:
        # Honor the supplied height; recompute width to preserve aspect.
        w = h * data_ratio
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    if equal_aspect:
        ax.set_aspect("equal")
    else:
        ax.set_aspect("auto")
    ax.set_facecolor(PALETTE["bg"])
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig, ax


def save(fig, name: str):
    """Save figure into docs/figures/<name>.png."""
    path = os.path.join(FIG_DIR, f"{name}.png")
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def box(ax, x, y, w, h, label, *, fc=PALETTE["panel"], ec=PALETTE["ink"],
        text_color=PALETTE["ink"], fontsize=10, weight="normal",
        radius=1.2, sub=None, lw=1.0):
    """Draw a rounded rectangle with centered label and optional sub-text.

    When both `label` and `sub` are provided, the label sits in the top
    third and the sub-text occupies the bottom two thirds so multi-line
    labels do not overlap with the sub-text.
    """
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.2,rounding_size={radius}",
        fc=fc, ec=ec, lw=lw,
    )
    ax.add_patch(patch)
    if sub:
        label_lines = label.count("\n") + 1
        sub_lines = sub.count("\n") + 1
        # Place label in upper area, sub below.  Both blocks are centered
        # inside their share of the box height.
        label_band_h = max(1.6, label_lines * 1.4)
        label_cy = y + h - label_band_h / 2 - 0.6
        sub_cy = y + (h - label_band_h - 0.4) / 2
        ax.text(x + w / 2, label_cy, label, ha="center", va="center",
                fontsize=fontsize, color=text_color, weight=weight)
        ax.text(x + w / 2, sub_cy, sub, ha="center", va="center",
                fontsize=max(7, fontsize - 2), color=PALETTE["muted"])
    else:
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=fontsize, color=text_color, weight=weight)


def header_strip(ax, x, y, w, label, *, fc=PALETTE["primary"], text="white"):
    rect = Rectangle((x, y), w, 2.2, fc=fc, ec="none")
    ax.add_patch(rect)
    ax.text(x + w / 2, y + 1.1, label, ha="center", va="center",
            color=text, fontsize=11, weight="bold")


def arrow(ax, p1, p2, *, color=PALETTE["ink"], lw=1.2, style="-|>", label=None,
          curvature=0.0, label_off=(0, 0.6), dashed=False):
    style_str = "-|>" if style == "-|>" else style
    cs = "arc3,rad=%.2f" % curvature
    ls = (0, (4, 2)) if dashed else "-"
    arr = FancyArrowPatch(p1, p2, arrowstyle=style_str, mutation_scale=14,
                          color=color, lw=lw, connectionstyle=cs, linestyle=ls,
                          shrinkA=2, shrinkB=2)
    ax.add_patch(arr)
    if label:
        mx = (p1[0] + p2[0]) / 2 + label_off[0]
        my = (p1[1] + p2[1]) / 2 + label_off[1]
        ax.text(mx, my, label, ha="center", va="center",
                fontsize=8.5, color=PALETTE["muted"],
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.85))


def title(ax, text, y=None, xlim=None):
    """Place a centered title at the top of the axes."""
    xs = xlim or ax.get_xlim()
    if y is None:
        y = ax.get_ylim()[1] - 1.5
    ax.text((xs[0] + xs[1]) / 2, y, text, ha="center", va="top",
            fontsize=13, weight="bold", color=PALETTE["ink"])


def caption(ax, text, y=None):
    """Small caption at bottom (figures will also have docx caption)."""
    xs = ax.get_xlim()
    if y is None:
        y = ax.get_ylim()[0] + 0.4
    ax.text((xs[0] + xs[1]) / 2, y, text, ha="center", va="bottom",
            fontsize=8.5, color=PALETTE["muted"], style="italic")


# ---------------------------------------------------------------------------
# UML helpers
# ---------------------------------------------------------------------------

def stick_actor(ax, x, y, label, *, color=PALETTE["ink"]):
    ax.add_patch(Circle((x, y + 2.2), 0.7, fc="white", ec=color, lw=1.2))
    ax.plot([x, x], [y - 0.2, y + 1.5], color=color, lw=1.2)
    ax.plot([x - 1.0, x + 1.0], [y + 0.9, y + 0.9], color=color, lw=1.2)
    ax.plot([x, x - 0.9], [y - 0.2, y - 1.6], color=color, lw=1.2)
    ax.plot([x, x + 0.9], [y - 0.2, y - 1.6], color=color, lw=1.2)
    ax.text(x, y - 2.4, label, ha="center", va="top",
            fontsize=9.5, weight="bold", color=color)


def use_case(ax, x, y, label, *, w=12, h=3.4, fc=PALETTE["primary_bg"],
             ec=PALETTE["primary"]):
    ax.add_patch(Ellipse((x, y), w, h, fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, label, ha="center", va="center", fontsize=9, color=PALETTE["ink"])


def boundary_box(ax, x, y, w, h, name):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=PALETTE["muted"],
                           lw=1.0, linestyle=(0, (4, 2))))
    ax.text(x + w / 2, y + h - 0.9, name, ha="center", va="top",
            fontsize=10, color=PALETTE["muted"], style="italic")


def decision(ax, x, y, label, *, w=7, h=4, fc=PALETTE["warn_bg"],
             ec=PALETTE["warn"]):
    pts = [(x, y + h / 2), (x + w / 2, y + h),
           (x + w, y + h / 2), (x + w / 2, y)]
    ax.add_patch(Polygon(pts, fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=9, color=PALETTE["ink"])


def terminator(ax, x, y, label, *, w=8, h=2.5, fc=PALETTE["ink"], text="white"):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=1.2",
                           fc=fc, ec=fc)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            color=text, fontsize=9.5, weight="bold")


def lifeline(ax, x, y_top, y_bot, label, *, color=PALETTE["primary"],
             width=None, fontsize=9.0):
    """Draw a sequence-diagram lifeline: header box + dashed line.

    The header box auto-sizes to the longest label line so multi-line or
    wide labels are not truncated.
    """
    lines = label.split("\n")
    longest = max(len(l) for l in lines)
    if width is None:
        # Generous per-char width to account for kerning/font metrics.
        width = max(12, 0.95 * longest + 4)
    n_lines = len(lines)
    h = 1.6 + 1.4 * n_lines
    ax.add_patch(FancyBboxPatch((x - width / 2, y_top), width, h,
                                boxstyle="round,pad=0.15,rounding_size=0.8",
                                fc=color, ec=color))
    ax.text(x, y_top + h / 2, label, ha="center", va="center",
            color="white", fontsize=fontsize, weight="bold")
    ax.plot([x, x], [y_top, y_bot], color=PALETTE["line"], lw=0.8,
            linestyle=(0, (3, 3)))


def msg(ax, x1, x2, y, label, *, color=PALETTE["ink"], style="-|>", dashed=False):
    arrow(ax, (x1, y), (x2, y), color=color, style=style, dashed=dashed)
    midx = (x1 + x2) / 2
    ax.text(midx, y + 0.6, label, ha="center", va="bottom",
            fontsize=8.8, color=PALETTE["ink"],
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.9))


def swimlane(ax, x, y, w, h, label, *, fc="#f1f5f9"):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=PALETTE["line"], lw=0.6))
    ax.text(x + w / 2, y + h - 0.9, label, ha="center", va="top",
            fontsize=10, color=PALETTE["muted"], style="italic", weight="bold")
