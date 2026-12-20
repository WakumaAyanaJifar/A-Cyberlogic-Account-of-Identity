"""Check plotted coordinates against both CSVs. Run after the two Matplotlib scripts."""
from pathlib import Path
import csv
import math
import re
from xml.etree import ElementTree as ET
ROOT = Path(__file__).resolve().parent
SVG = "{http://www.w3.org/2000/svg}"
if not __debug__:
    raise RuntimeError("Run without -O so the checks are enabled.")

def rows(filename):
    with (ROOT / filename).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))

def getpath(doc,key):
    line = doc.find(f".//*[@id='{key}']/{SVG}path")
    clip = line.attrib["clip-path"][5:-1]
    box = doc.find(f".//*[@id='{clip}']/{SVG}rect")
    bounds = [float(box.attrib[x]) for x in ["x","y","width","height"]]
    points = [(float(x), float(y)) for x,y in re.findall(r"[ML]\s*([0-9.]+)\s+([0-9.]+)",line.attrib["d"])]
    return bounds, points

def close(a,b):
    assert abs(a-b)<2.e-6,(a,b)

docs = {n:ET.parse(ROOT / f"figures/Fig{n}.svg") for n in range(2,6)}
for svg in docs.values():
    assert svg.find(".//"+SVG+"text") is not None
    assert svg.find(".//"+SVG+"image") is None

series = {(r["policy"],int(r["step"])):r for r in rows("replication/trajectories.csv") if r["scenario"]=="main"}
for name,policy,field in [
    ("feed-reset","reset","other_topic_pct"),
    ("feed-both","exclude","other_topic_pct"),
    ("feed-both","matched","other_topic_pct"),
    ("second-local","matched","probe_pct"),
    ("second-exclusion","exclude","probe_pct")
]:
    (x0,y0,w,h),plot = getpath(docs[4],name)
    assert len(plot)==16
    for i,(x,y) in enumerate(plot):
        steps = range(i*5+1, i*5+6)
        mean = math.fsum(float(series[policy,k][field]) for k in steps)/5
        close((x-x0)*81/w, i*5+3)
        close((1-(y-y0)/h)*30, mean)
print("PASS. All 64 plotted coordinates match the five-position averages, including both coincident feed series.")

raw = {r["design"]:r for r in rows("analysis/results/robustness.csv")}
keys = set(raw) - {"common_full","two_records","change_in_delta"}
doc = docs[5]
assert len(keys)==13 and keys=={x.get("id")[9:] for x in doc.iter() if x.get("id","").startswith("estimate-")}
labels = [(float(o.get("y")),o.text) for o in doc.iter(SVG+"text") if o.get("y")]
def number(v):
    return f"{v:.2f}".replace("-","−")
for key in sorted(keys):
    r = raw[key]
    (x0,_,w,_),points = getpath(doc,"interval-"+key)
    dot = doc.find(f".//*[@id='estimate-{key}']//{SVG}use")
    x,y = float(dot.get("x")),float(dot.get("y"))
    est,lo,hi = (float(r[col])*1000 for col in ("delta","lower","upper"))
    assert len(points)==2
    for (u,v),value in zip([*points,(x,y)],[lo,hi,est]):
        close((u-x0)*10.8/w-8.4,value)
        close(v,y)
    label_set={s for yy,s in labels if abs(yy-y)<5}
    assert {r["users"],number(est),f"[{number(lo)}, {number(hi)}]"} <= label_set,key
print("PASS. All 13 estimates, 26 interval endpoints, viewer counts and rounded numeric labels match the source.")

