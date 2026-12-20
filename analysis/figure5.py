"""Figure 5. Forest plot of paired KuaiSAR loss differences, using the stored CIs."""
from pathlib import Path
import sys
import csv
from math import isclose

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from plot_style import canvas, save, INK, MID, RULE, RED, BLUE

# Same 13 specifications as in the manuscript. The common-sample contrasts
# have a different design and are reported in Table 5 and Section 6.6.3.
ROWS = [
    ("primary", "Main analysis"),
    ("early", "Earlier windows"),
    ("late", "Later windows"),
    ("fine", "Finer categories"),
    ("joint", "Joint follow and click"),
    ("repeat", "Previously seen creators"),
    ("skip_flags", "Omit follow events in history"),
    ("first", "First test appearance only"),
    ("no_search", "Exclude prior search results"),
    ("minimum_2", "At least 2 records per group"),
    ("minimum_5", "At least 5 records per group"),
    ("smooth_0", "No smoothing"),
    ("smooth_5", "Five pseudocounts per outcome"),
]

def read_estimates():
    with (BASE / "results" / "robustness.csv").open(encoding="utf-8") as stream:
        raw = list(csv.DictReader(stream))
    data = {r["design"]: r for r in raw}
    assert len(data) == len(raw)
    assert set(data) - {k for k, _ in ROWS} == {"common_full","two_records","change_in_delta"}
    for k, label in ROWS:
        r = data[k]
        delta, lo, hi = [float(r[s]) for s in ["delta","lower","upper"]]
        assert isclose(delta, float(r["loss_left"]) - float(r["loss_right"]), abs_tol=2e-10)
        assert lo <= delta <= hi
        # Multiply once, with no rounding until the text columns are printed.
        yield k, label, int(r["users"]), 1000*delta, 1000*lo, 1000*hi

def display(v):
    return f"{v:.2f}".replace("-", "−")

def plot():
    fig, page = canvas(230)
    left, right, top, bottom = 146, 289, 17, 201
    ax = fig.add_axes([left/370, (230-bottom)/230, (right-left)/370, (bottom-top)/230])
    ax.set(xlim=(-8.4, 2.4), ylim=(bottom, top), xticks=[-8,-6,-4,-2,0,2], yticks=[])
    ax.set_facecolor("none")
    ax.spines[["top","right","left"]].set_visible(False)
    ax.tick_params(axis="x", length=2.8, pad=2.3, labelsize=8.3)
    ax.axvline(0, color=MID, dashes=(3,2), linewidth=.75, zorder=1)
    def text(x, y, s, ha="left", bold=False, size=8.45):
        page.text(x, y+.65, s, ha=ha, va="center", color=INK, fontsize=size,
                  fontweight="bold" if bold else "normal")
    text(1, 8, "Specification", bold=True, size=8.95)
    text(127, 8, "Viewers", "center", True, 8.7)
    text((left+right)/2, 8, "Brier loss difference", "center", True, 8.95)
    text(333, 8, "Estimate [95% CI]", "center", True, 8.8)
    page.plot([1,369],[16,16],color=INK,lw=.7)
    page.plot([1,369],[32,32],color=RULE,lw=.45)
    y = 24
    for i, (key, label, n, est, lo, hi) in enumerate(read_estimates()):
        if i:
            y += 12.85 + {1:3.5, 4:2.7, 9:3.0, 11:3.0}.get(i,0)
        main = key == "primary"
        assert ax.get_xlim()[0] < lo <= est <= hi < ax.get_xlim()[1]
        text(1,y,label,bold=main)
        text(127,y,str(n),"center",main)
        text(315,y,display(est),"right",main)
        text(319.5,y,"["+display(lo)+", "+display(hi)+"]",bold=main)
        # The zero line is a reference, not an estimate. Equal symbol sizes
        # within sensitivity rows do not encode precision or sample size.
        mark = ax.errorbar(est,y,xerr=[[est-lo],[hi-est]],fmt="D" if main else "o",
                            color=RED if main else BLUE, ecolor=RED if main else INK,
                            markersize=5.05 if main else 4.1,
                            markeredgewidth=.45, markeredgecolor="white",
                            elinewidth=1.2 if main else .82, capsize=0, zorder=3)
        mark.lines[0].set_gid("estimate-"+key)
        mark.lines[2][0].set_gid("interval-"+key)
        ax.vlines([lo,hi],y-2.1,y+2.1,colors=RED if main else INK,
                  linewidth=.95 if main else .73,zorder=2)
    text((left+right)/2,222.7,"Pooled − unmarked only (× 1,000)","center",size=8.6)
    save(fig,5)

if __name__ == "__main__":
    plot()

