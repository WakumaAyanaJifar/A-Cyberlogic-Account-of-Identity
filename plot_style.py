"""Common Matplotlib settings for Figures 2–5. Distances are in printer's points."""
from pathlib import Path
import os
import warnings
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager
from matplotlib import pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
WIDTH = 370
INK = "#161719"
BLUE = "#2955A3"
RED = "#BC431B"
MID = "#535456"
PALE = "#F4F4F4"
RULE = "#B6B7BC"

# For local font files, point FIGURE_FONT_DIR at a licensed Times New Roman folder.
if os.environ.get("FIGURE_FONT_DIR"):
    for f in Path(os.environ["FIGURE_FONT_DIR"]).glob("*.ttf"):
        font_manager.fontManager.addfont(f)
families = {f.name for f in font_manager.fontManager.ttflist}
FONT = next(f for f in ("Times New Roman", "Liberation Serif", "DejaVu Serif") if f in families)
if FONT != "Times New Roman":
    warnings.warn("Times New Roman unavailable. Check layout using fallback " + FONT)
mpl.rcParams.update({
    "font.family": FONT, "font.size": 8.7,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "svg.hashsalt": "ISF-Cyberlogic", "pdf.use14corefonts": False,
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.linewidth": .65,
    "xtick.major.width": .6, "ytick.major.width": .6, "axes.unicode_minus": True,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "lines.solid_capstyle": "butt", "lines.dash_capstyle": "butt",
})

def canvas(height):
    fig = plt.figure(figsize=(WIDTH / 72, height / 72))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH), ylim=(height, 0))
    ax.set_axis_off()
    return fig, ax

def save(fig, number):
    fig.canvas.draw()
    for ext in ("pdf", "svg", "eps", "png"):
        fig.savefig(OUT / f"Fig{number}.{ext}", dpi=600)
    plt.close(fig)
    print(f"Figure {number} exported with {FONT}.")

