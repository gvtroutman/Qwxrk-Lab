"""Second implementation of the primary Sector 8 comparison, without the lab or SciPy."""
from pathlib import Path
from statistics import median
from hashlib import sha256
import json
import math
from astropy.io import fits

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
src=json.loads((HERE/"sources.json").read_bytes())["8"]
path=ROOT/"data/sky"/src["url"].split("/")[-1]
if sha256(path.read_bytes()).hexdigest()!=src["sha256"]:
    raise SystemExit("Sector 8 file checksum differs.")
with fits.open(path) as h:
    rows=h[1].data
    samples=[(float(t),float(f)) for t,f,q in zip(rows["TIME"],rows["PDCSAP_FLUX"],rows["QUALITY"])
             if q==0 and f>0 and math.isfinite(f) and math.isfinite(t)]
flux=[f for _,f in samples]
padded=[flux[0]]*200+flux+[flux[-1]]*200
norm=[(t,f/median(padded[i:i+401])) for i,(t,f) in enumerate(samples)]
groups=[]
for shift in (0,.25):
    depths={}
    for j in range(30,36):
        center=1325.5106549297964+(j+shift)*6.265585308349193
        inner=[v for t,v in norm if abs(t-center)<.051]
        outer=[v for t,v in norm if .102<abs(t-center)<.204]
        if min(len(inner),len(outer))>=10:
            depths[j]=round((median(outer)-median(inner))*1e7)
    groups.append(depths)
print("Depths in tenths of ppm",groups)
if groups!=[{31:1059,32:1213,34:-163},{31:-437,32:679,34:5}]:
    raise SystemExit("Primary measurements differ.")
print("Median difference in ppm",(median(groups[0].values())-median(groups[1].values()))/10)
