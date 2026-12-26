"""Offline replay of the frozen sector, with an independent median calculation."""
from hashlib import sha256
import json
from math import floor
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from discovery_replay import table
from tess_holdout import summarize


def reduce_fits(path, source):
    import numpy as np
    from astropy.io import fits
    from scipy.ndimage import median_filter

    if sha256(path.read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError("Unexpected FITS digest")
    with fits.open(path) as h:
        if (h[0].header["SECTOR"], h[0].header["TICID"]) != (11, 261136679):
            raise ValueError("Wrong sector or target")
        frame = h[1].data
        t, corrected, sap = [frame[k].astype(float) for k in ("TIME", "PDCSAP_FLUX", "SAP_FLUX")]
        good = (frame["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(corrected) & (corrected > 0)
        x, flux, raw = t[good], corrected[good], sap[good]
    normalized = flux / median_filter(flux, size=401, mode="nearest")
    timing = json.loads((ROOT/"examples/forecast-events.json").read_bytes())["timing"]
    epoch, period, d = (timing[k] for k in ("epoch_btjd", "period_days", "duration_days"))
    if (epoch, period, d) != (1325.5106549297964, 6.265585308349193, 0.10200000000000001):
        raise ValueError("Timing changed")
    series = flux.tolist()
    padded = [series[0]]*200 + series + [series[-1]]*200
    check = [(float(t), f/median(padded[i:i+401])) for i, (t, f) in enumerate(zip(x, series))]
    events = []
    for cycle in range(floor((min(x)-epoch)/period)-1, floor((max(x)-epoch)/period)+2):
        for phase in range(16):
            center = epoch + period*(cycle+phase/16)
            if center+2*d < min(x) or center-2*d > max(x):
                continue
            delta = abs(x-center)
            inside = delta < d/2
            outside = (delta > d) & (delta < 2*d)
            row = dict(cycle=cycle, phase=phase, width=100, center=round(center, 9),
                       inside=int(inside.sum()), outside=int(outside.sum()), corrected=None, raw=None)
            if min(row["inside"], row["outside"]) >= 10:
                row["corrected"] = round(float(np.median(normalized[outside])-np.median(normalized[inside]))*1e7)
                if np.isfinite(raw[inside | outside]).all() and np.median(raw[outside]) > 0:
                    row["raw"] = round(float(1-np.median(raw[inside])/np.median(raw[outside]))*1e7)
            inner = [v for t,v in check if abs(t-center) < .051]
            outer = [v for t,v in check if .102 < abs(t-center) < .204]
            alt = round((median(outer)-median(inner))*1e7) if min(len(inner),len(outer)) >= 10 else None
            if (len(inner),len(outer),alt) != (row["inside"],row["outside"],row["corrected"]):
                raise ValueError("Window disagreement")
            events.append(row)
    return dict(total=len(t), retained=len(x), timing=timing, events=events)


def run(create=False):
    source = json.loads((HERE/"source.json").read_bytes())
    data = reduce_fits(HERE/"holdout.fits", source)
    rows, summary = summarize(data)
    for name, content in (("events.json",data), ("cycles.csv",rows), ("summary.json",summary)):
        raw = table(content) if name.endswith(".csv") else (json.dumps(content, indent=2)+"\n").encode()
        if create:
            with (HERE/name).open("xb") as f:
                f.write(raw)
        elif (HERE/name).read_bytes().replace(b"\r\n",b"\n") != raw:
            raise ValueError(name+" differs")
    print(data["total"], data["retained"], len(data["events"]), summary)
    print(table(rows).decode())


if __name__ == "__main__":
    run()
