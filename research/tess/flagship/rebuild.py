"""Read only the three pinned FITS files and compare against the recorded forecast."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from astropy.io import fits
from scipy.ndimage import median_filter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from tools.extract_tess import extract
from tess_forecast import summarize


def rebuild():
    sources=json.loads((HERE/"sources.json").read_bytes())
    paths={}
    for sector,info in sources.items():
        path=ROOT/"data/sky"/info["url"].split("/")[-1]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=info["sha256"]:
            raise ValueError("FITS checksum differs for Sector "+sector)
        paths[sector]=path
    old=json.loads((ROOT/"examples/tess-events.json").read_bytes())
    check=extract()
    for k,v in old.items():
        if (check[k]!=v if isinstance(v,dict) else abs(check[k]-v)>1e-9):
            raise ValueError("Calibration differs: "+k)
    with fits.open(paths["8"]) as h:
        if h[0].header["TICID"]!=261136679 or h[0].header["SECTOR"]!=8:
            raise ValueError("Wrong target or sector")
        r=h[1].data
        good=(r["QUALITY"]==0)&np.isfinite(r["TIME"])&np.isfinite(r["PDCSAP_FLUX"])&(r["PDCSAP_FLUX"]>0)
        x,y,raw=[r[key][good].astype(float) for key in ("TIME","PDCSAP_FLUX","SAP_FLUX")]
    y/=median_filter(y,401,mode="nearest")
    timing={k:old[k] for k in ("period_days","epoch_btjd","duration_days")}
    period,epoch,duration=timing.values()
    events=[]
    for width in [100,80,120]:
        d=duration*width/100
        for phase in (range(16) if width==100 else [0,4]):
            for cycle in range(int((min(x)-epoch)/period)-1,int((max(x)-epoch)/period)+2):
                center=epoch+(cycle+phase/16)*period
                if center+2*d<min(x) or center-2*d>max(x):
                    continue
                delta=abs(x-center)
                inside=delta<d/2
                outside=(delta>d)&(delta<2*d)
                row=dict(width=width,phase=phase,cycle=cycle,center=round(center,9),
                         inside=int(inside.sum()),outside=int(outside.sum()),corrected=None,raw=None)
                if min(row["inside"],row["outside"])>=10:
                    row["corrected"]=round(float(np.median(y[outside])-np.median(y[inside]))*1e7)
                    if np.isfinite(raw[inside|outside]).all() and np.median(raw[outside])>0:
                        row["raw"]=round(float(1-np.median(raw[inside])/np.median(raw[outside]))*1e7)
                events.append(row)
    return dict(timing=timing,sources=sources,cadences=len(x),events=events)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,help="Write a new table without replacing existing files")
    args=parser.parse_args()
    table=rebuild()
    if args.output:
        with args.output.open("x",encoding="utf8") as f:
            json.dump(table,f,indent=2)
    elif table!=json.loads((ROOT/"examples/forecast-events.json").read_bytes()):
        sys.exit("Event table differs")
    results=summarize(table)
    if not args.output and results!=json.loads((ROOT/"examples/forecast.qwxrk").read_bytes())["expected"]:
        sys.exit("Summary differs")
    print(table["cadences"],results)
    print([r for r in table["events"] if r["width"]==100 and r["phase"] in (0,4)])
