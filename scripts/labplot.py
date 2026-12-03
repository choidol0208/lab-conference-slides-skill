#!/usr/bin/env python3
"""labplot: matplotlib set-up for result charts that sit on a slide of the lab deck.

Charts are drawn at slide scale: a chart made with fig(900, 600) is 900 x 600 px on the 1920 x 1080 slide and is
saved as a 2x image (1800 x 1200), which labdeck's Figure() places at exactly that size. Text sizes are given in
slide px and converted with PX, so "24 * PX" is the same 12 pt as a figure caption on the slide.

    from labplot import setup, fig, save, C, PX
    setup()
    f = fig(900, 600); ax = f.add_axes([0.115, 0.2, 0.86, 0.72])
    ax.plot(x, base, color=C["base"], lw=4.5 * PX, marker="o", ms=12 * PX)
    ax.plot(x, ours, color=C["ours"], lw=4.5 * PX, marker="o", ms=12 * PX)
    label_line(ax, 1.05, 672, "제안 방법", C["ours"])           # name the line on the plot, no legend box
    save(f, "fig/noise.png")

House rules these helpers encode (see references/figures.md):
  - grey for the baseline, one strong colour for the thing the talk is about; a third and fourth colour only for
    further configurations, the same colour for the same configuration on every slide
  - no legend box: write the name next to the line in the line's colour; write the key numbers at the points
  - no chart title inside the image (the slide title says it), light grid, no top/right spines, no tick marks
  - Korean labels, in the figure typeface of the reference talk
"""
import os
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import font_manager

PX = 0.72            # slide px -> pt (figures are laid out at 100 slide px per inch)
DPI = 200            # 2x of the slide's pixel grid

C = dict(
    base="#6b6f76",      # baseline / without the method (neutral grey)
    ours="#eb6834",      # the configuration the talk is about (orange)
    alt="#2a78d6",       # a second comparison configuration (blue)
    ctrl="#1baf7a",      # a control / ablation (green)
    ctrl2="#7fd3b3",     # a lighter step of the control
    ink="#1a2029", ink2="#4d5560", muted="#6a717b", grid="#e4e6ea", axis="#aeb4bd", paper="#ffffff",
)

KIT_FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "tikz", "fonts")


def figure_fonts():
    """Font family list for figures: Noto Sans CJK KR (the reference talk's figure face) when it is installed or its
    files are in assets/tikz/fonts/; otherwise Arial for Latin and digits with the machine's Korean gothic."""
    for f in ("NotoSansCJK-Regular.ttc", "NotoSansCJK-Bold.ttc"):
        p = os.path.join(KIT_FONTS, f)
        if os.path.exists(p):
            try:
                font_manager.fontManager.addfont(p)
            except Exception:
                pass
    have = {f.name for f in font_manager.fontManager.ttflist}
    for fam in ("Noto Sans CJK KR", "Noto Sans KR", "Noto Sans CJK JP"):      # a .ttc registers under its first face (JP); the Hangul is the same
        if fam in have:
            return [fam]
    latin = [f for f in ("Arial", "Liberation Sans") if f in have][:1]
    korean = [f for f in ("Apple SD Gothic Neo", "NanumGothic", "Nanum Gothic", "Malgun Gothic") if f in have][:1]
    return (latin + korean) or ["DejaVu Sans"]


def setup():
    mpl.rcParams.update({
        "font.family": figure_fonts(),
        "font.size": 24 * PX,
        "axes.unicode_minus": False,
        "axes.edgecolor": C["axis"], "axes.linewidth": 1.5 * PX,
        "axes.labelcolor": C["ink2"], "axes.labelsize": 24 * PX,
        "axes.titlesize": 26 * PX, "axes.titleweight": "bold", "axes.titlecolor": C["ink"],
        "axes.facecolor": C["paper"],
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True,
        "grid.color": C["grid"], "grid.linewidth": 1.5 * PX,
        "xtick.color": C["ink2"], "ytick.color": C["ink2"],
        "xtick.labelsize": 24 * PX, "ytick.labelsize": 24 * PX,
        "xtick.major.size": 0, "ytick.major.size": 0,
        "xtick.major.pad": 8 * PX, "ytick.major.pad": 8 * PX,
        "legend.frameon": False, "legend.fontsize": 22 * PX,
        "figure.dpi": DPI, "savefig.dpi": DPI,
    })


def fig(w_px, h_px):
    """A figure that is w_px x h_px on the slide."""
    return plt.figure(figsize=(w_px / 100, h_px / 100), dpi=DPI, facecolor=C["paper"])


def save(f, path):
    """Opaque, on white, 2x."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    f.savefig(path, transparent=False, facecolor=C["paper"])
    plt.close(f)
    print("saved", path)


HALO = [pe.withStroke(linewidth=7 * PX, foreground="#ffffff")]


def label_line(ax, x, y, text, color, size=26):
    """Name a line on the plot itself, in the line's colour."""
    ax.text(x, y, text, ha="left", va="center", fontsize=size * PX, fontweight="bold", color=color, path_effects=HALO, zorder=6)


def label_value(ax, x, y, text, color, above=True, dy=None, size=24):
    """Write a value at a data point (white halo, so it stays readable over the grid and other lines)."""
    lo, hi = ax.get_ylim()
    dy = (hi - lo) * 0.032 if dy is None else dy
    ax.text(x - 0.05, y + (dy if above else -dy), text, ha="right", va="bottom" if above else "top",
            fontsize=size * PX, fontweight="bold", color=color, path_effects=HALO, zorder=6)


def fmt(v, digits=1):
    return ("%.*f" % (digits, v)).rstrip("0").rstrip(".")


def compare_lines(path, ticks, series, ylabel, ylim, yticks=None, labels=None, values=None, size=(900, 600)):
    """The standard result chart of the deck: two to four configurations over a few conditions.

    ticks:  condition names on the x axis (["공칭", "약", "중", "강"])
    series: [(name, colour key or hex, values), ...] in drawing order, baseline first
    labels: {name: (x, y)} to write a name at a chosen spot on the plot; names without an entry are written at the
            right end of their line (pushed apart when two lines end close together)
    values: "points" writes the value at every point but the first (default for one or two series);
            "none" leaves the numbers to the table beside the chart (default for three or more series, where
            point values collide)
    """
    setup()
    labels = labels or {}
    values = values or ("points" if len(series) <= 2 else "none")
    ends = [s for s in series if s[0] not in labels]
    f = fig(*size)
    ax = f.add_axes([0.115, 0.2, 0.86, 0.72])
    n = len(ticks)
    xmax = n - 0.7
    if ends:                                                   # room at the right for the names, from their width in px
        label_px = max(sum(23 if ord(ch) > 0x2E7F else 13 for ch in s[0]) for s in ends) + 26
        share = min(0.45, label_px / (size[0] * 0.86))         # part of the axes width the longest name takes
        xmax = max(xmax, ((n - 1) + 0.12 + share * 0.3) / (1 - share))
    ax.set_xlim(-0.3, xmax); ax.set_xticks(range(n)); ax.set_xticklabels(ticks)
    ax.set_ylim(*ylim); ax.set_ylabel(ylabel)
    if yticks:
        ax.set_yticks(yticks)
    for name, col, vals in series:
        ax.plot(range(len(vals)), vals, color=C.get(col, col), lw=4.5 * PX, marker="o", ms=12 * PX, zorder=3)
    if values == "points":
        for i in range(1, n):
            pts = sorted(((vals[i], C.get(col, col)) for _, col, vals in series if i < len(vals)), reverse=True)
            for k, (v, col) in enumerate(pts):
                label_value(ax, i, v, fmt(v), col, above=(k == 0))
    for name, col, vals in series:
        if name in labels:
            label_line(ax, labels[name][0], labels[name][1], name, C.get(col, col))
    if ends:
        gap = (ylim[1] - ylim[0]) * 0.075
        placed = sorted(((vals[-1], name, C.get(col, col), len(vals) - 1) for name, col, vals in ends), reverse=True)
        ys = [p[0] for p in placed]
        for k in range(1, len(ys)):                            # push labels apart, top to bottom
            ys[k] = min(ys[k], ys[k - 1] - gap)
        for y, (v, name, col, x) in zip(ys, placed):
            label_line(ax, x + 0.12, y, name, col, size=24)
    save(f, path)
