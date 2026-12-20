"""Generate the two Cyberlogic schematics and the paired simulation trajectories."""
from pathlib import Path
import csv
import sys
import numpy as np
from matplotlib.patches import Rectangle, FancyArrowPatch

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from plot_style import plt, canvas, save, WIDTH, INK, MID, PALE, BLUE, RED, RULE

def box(ax, x, y, w, h, edge=INK, fill="white", dash=False):
    ax.add_patch(Rectangle((x,y),w,h, facecolor=fill, edgecolor=edge, linewidth=.7,
                           linestyle=(0,(4,2.5)) if dash else "-", joinstyle="miter"))

def text(ax, x, y, label, size=8.7, bold=False, color=INK, italic=False, ha="center"):
    ax.text(x,y+.5,label,ha=ha,va="center",fontsize=size,color=color,
            fontweight="bold" if bold else "normal",linespacing=1.13,
            fontstyle="italic" if italic else "normal")

def arrow(ax, coords, color=INK, dashed=False):
    # Use orthogonal routes, a single arrowhead and a continuous dashed line.
    path = np.array(coords, dtype=float)
    v = path[-1]-path[-2]
    path[-1] -= 3.3*v/np.linalg.norm(v)
    ax.plot(*path.T, lw=.87, c=color, linestyle=(0,(3.2,2.3)) if dashed else "-",
            solid_joinstyle="miter")
    ax.add_patch(FancyArrowPatch(path[-1],coords[-1],arrowstyle="-|>",
                                mutation_scale=8.5,lw=.8,color=color,shrinkA=0,shrinkB=0))

def feedback():
    fig, ax = canvas(171)
    stages = [
        (1, "Entity", "Followed account", "A friend posts a\nrace update"),
        (136, "Mapping", "Recorded view", "The viewer watches\nthe friend’s post"),
        (271, "Reasoning", "Topic ranking", "The service promotes\nother running videos"),
    ]
    for x,layer,name,desc in stages:
        box(ax,x,2,98,66)
        ax.add_patch(Rectangle((x+.4,2.4),97.2,16.2,fc=PALE,ec="none"))
        ax.plot([x,x+98],[19,19],lw=.6,c=INK)
        text(ax,x+49,10,layer,9.55,True)
        text(ax,x+49,31,name,8.95,True)
        text(ax,x+49,51,desc)
    for x,lab in [(99,"View"),(234,"Reuse")]:
        arrow(ax,[(x,43),(x+36.6,43)])
        text(ax,x+18.5,34,lab,8.2,italic=True)
    box(ax,1,91,98,36,MID,dash=True)
    text(ax,50,101,"Possible motive",8.95,True)
    text(ax,50,116,"Support for a friend",8.5)
    arrow(ax,[(50,91),(50,79),(117.5,79),(117.5,44)],MID,True)
    box(ax,136,91,98,36,BLUE)
    text(ax,185,101,"Further evidence",8.95,True,BLUE)
    text(ax,185,116,"Views of other posts",8.5)
    arrow(ax,[(320,68),(320,109),(234.4,109)],BLUE)
    arrow(ax,[(185,91),(185,68.4)],BLUE)
    text(ax,286,100,"New exposure",8.45,color=BLUE,italic=True)
    box(ax,1,143,368,26)
    ax.plot([69,69],[143,169],lw=.6,c=INK)
    text(ax,35,156,"Governance",9.2,True,RED)
    text(ax,219,156,"Keep the follow. Exclude these views from the shared topic score.",8.7)
    arrow(ax,[(252.5,143),(252.5,44)],RED,True)
    # The two paths cross without joining.
    ax.plot([249,256],[109,109],lw=4.1,color="white",zorder=4)
    ax.plot([248.8,256.2],[109,109],lw=.87,color=BLUE,zorder=5)
    save(fig,2)

def comparison():
    fig, ax = canvas(155)
    for x,t in [(48,"Correction"),(147,"Stored score"),(248,"Main feed"),(333,"Second use")]:
        text(ax,x,8,t,9.3,True)
    for idx,(name,desc,score,second) in enumerate([
        ("Shared exclusion","Remove the source","B","g(B)"),
        ("Local adjustment","Keep the source","A + B","g(A + B)"),
    ]):
        y = 18+idx*50
        box(ax,1,y,94,36)
        text(ax,48,y+10,name,9.05,True)
        text(ax,48,y+25,desc,8.55)
        box(ax,117,y,60,36,INK,PALE)
        text(ax,147,y+18,score,11.2,italic=True)
        for x,weight,col in [(213,"g(B)",BLUE),(298,second,INK if idx==0 else RED)]:
            box(ax,x,y,70,36,col)
            text(ax,x+35,y+18,weight,11.3,True,col,True)
        arrow(ax,[(95,y+18),(116.6,y+18)])
        arrow(ax,[(177,y+18),(212.6,y+18)],BLUE)
        arrow(ax,[(147,y+36),(147,y+43),(333,y+43),(333,y+36.3)],MID,True)
    text(ax,195,77,"Adjust",8.2,color=BLUE,italic=True)
    text(ax,248,122,"Same weight",8.8,True,BLUE)
    text(ax,333,122,"Weights differ",8.8,True,RED)
    ax.plot([1,369],[133,133],color=RULE,lw=.6)
    text(ax,62,144,"A = evidence from a friend",8.45)
    text(ax,183,144,"B = evidence from other sources",8.45)
    text(ax,306,144,"g = ranking weight function",8.45)
    save(fig,3)

def trajectories():
    with (BASE/"trajectories.csv").open(encoding="utf-8") as stream:
        rows = [r for r in csv.DictReader(stream) if r["scenario"]=="main"]
    def series(policy, field):
        sample = sorted((r for r in rows if r["policy"]==policy),key=lambda r:int(r["step"]))
        assert [int(r["step"]) for r in sample] == list(range(1,81))
        return np.asarray([float(r[field]) for r in sample])
    # Show the two coincident trajectories once only after checking all 80 positions.
    shared = series("exclude","other_topic_pct")
    np.testing.assert_allclose(shared,series("matched","other_topic_pct"),rtol=0,atol=1e-10)
    fig,axes = plt.subplots(1,2,figsize=(WIDTH/72,171.5/72))
    fig.subplots_adjust(left=.092,right=.982,top=.857,bottom=.193,wspace=.32)
    centers = np.arange(1,81).reshape(16,5).mean(axis=1)
    for ax,title,y_label in zip(axes,["(a)  Main feed","(b)  Second decision"],
                                ["Share of feed positions (%)","Selection probability (%)"]):
        ax.set(xlim=(0,81),ylim=(0,30),xticks=[0,20,40,60,80],yticks=np.arange(0,31,5))
        ax.set_title(title,loc="left",pad=7,fontsize=9.7,fontweight="bold")
        ax.spines[["top","right"]].set_visible(False)
        ax.tick_params(axis="both",direction="out",length=2.6,pad=2.4,labelsize=8.15)
        ax.set_xlabel("Position after the request",labelpad=4,fontsize=8.8)
        ax.set_ylabel(y_label,labelpad=3.2,fontsize=8.8)
    def draw(ax, values, color, sym, style, label, y, gid):
        averages = values.reshape(16,5).mean(axis=1)
        line, = ax.plot(centers,averages,linewidth=1.08,linestyle=style,
                        color=color,marker=sym,markersize=3.2 if sym=="^" else 2.9,
                        markerfacecolor="white" if sym=="s" else color,
                        markeredgecolor=color,markeredgewidth=.68,label=label,
                        markevery=slice(1,None) if sym=="s" else None)
        line.set_gid(gid)
        ax.text(77.8,y,label,ha="right",va="center",fontsize=8.55,color=color)
    draw(axes[0],series("reset","other_topic_pct"),INK,"s",(0,(4,2)),"One-time reset",27.7,"feed-reset")
    draw(axes[0],shared,BLUE,"o","-","Both matched corrections",7.1,"feed-both")
    draw(axes[1],series("matched","probe_pct"),RED,"^",(0,(4,2)),"Local adjustment",28.4,"second-local")
    draw(axes[1],series("exclude","probe_pct"),BLUE,"o","-","Shared exclusion",7.2,"second-exclusion")
    save(fig,4)

if __name__=="__main__":
    feedback()
    comparison()
    trajectories()

