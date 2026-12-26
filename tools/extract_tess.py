"""Rebuild the public event table from the two MAST FITS files using requirements-sky.txt."""
import hashlib
import json
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter

ROOT = Path(__file__).resolve().parents[1]
FILES = {1:"tess2018206045859-s0001-0000000261136679-0120-s_lc.fits",
         4:"tess2018292075959-s0004-0000000261136679-0124-s_lc.fits"}


def extract():
    table = {}
    for sector,name in FILES.items():
        path = ROOT/"data/sky"/name
        with fits.open(path) as hdus:
            header = hdus[0].header
            assert header["TICID"] == 261136679 and header["SECTOR"] == sector
            rows = hdus[1].data
            good = ((rows["QUALITY"] == 0) & np.isfinite(rows["TIME"])
                    & np.isfinite(rows["PDCSAP_FLUX"]) & (rows["PDCSAP_FLUX"] > 0))
            x,y = [rows[k][good].astype(float) for k in ("TIME","PDCSAP_FLUX")]
            raw = rows["SAP_FLUX"][good].astype(float)
        y /= median_filter(y,size=401,mode="nearest")
        if sector == 1:
            k = np.unique(np.floor(x*144),return_inverse=True)[1]
            tx,fy = [np.bincount(k,weights=v)/np.bincount(k) for v in (x,y)]
            bls = BoxLeastSquares(tx,fy).autopower([.06,.10,.15],minimum_period=.8,
                                                  maximum_period=9,frequency_factor=3)
            best = bls.power.argmax()
            period,epoch,duration = [float(v[best]) for v in (bls.period,bls.transit_time,bls.duration)]
            table.update(period_days=period,epoch_btjd=epoch,duration_days=duration)
        sample = dict(url=f"https://archive.stsci.edu/missions/tess/tid/s{sector:04}/0000/0002/6113/6679/{name}",
                      sha256=hashlib.sha256(path.read_bytes()).hexdigest(),cadences=len(x))
        for label,shift in (("predicted",0),("control",.25)):
            sample[label] = []
            for j in range(int(np.floor((x.min()-epoch)/period))-1,int(np.ceil((x.max()-epoch)/period))+1):
                distance = abs(x-(epoch+(j+shift)*period))
                inside = y[distance<duration/2]
                outside = y[(distance>duration)&(distance<2*duration)]
                if len(inside)>=10 and len(outside)>=10:
                    raw_in = raw[distance<duration/2]
                    raw_out = raw[(distance>duration)&(distance<2*duration)]
                    assert np.isfinite(raw_in).all() and np.isfinite(raw_out).all() and np.median(raw_out)>0
                    sample[label].append(dict(event=j,inside=len(inside),outside=len(outside),
                        sap_tenths_ppm=round(float(1-np.median(raw_in)/np.median(raw_out))*1e7),
                        depth_tenths_ppm=round(float(np.median(outside)-np.median(inside))*1e7)))
        table[str(sector)] = sample
    return table


if __name__ == "__main__":
    (ROOT/"examples/tess-events.json").write_text(json.dumps(extract(),indent=2)+"\n",encoding="utf8")
