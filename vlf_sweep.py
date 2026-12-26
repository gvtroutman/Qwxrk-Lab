"""Offline frequency/geometry sweep. Run from the Field-Lab environment."""
import json
from math import pi, sin
from pathlib import Path

import propagation
import vlf_check

# Approximate graphical readings, Watt curve in Wait & Spies, figure 42.
SOURCE = 'https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote300.pdf#page=75'
RATES = {12:1.3, 14:1.1, 16:1.05, 18:1.05, 20:1.1, 22:1.2, 24:1.4}
SITES = [(50,70,60,84),(52,72,62,86),(52,72,64,88),(52,72,66.5,91.5)]


def evaluate(khz, rate, site, layouts, loss_scale=1, feed_penalty=None):
    nx,ny,length,width = site
    hz = khz*1000
    wave = 299792458/hz
    radiation = 160*pi**2*(600/wave)**2
    loss = loss_scale*(.2 + 1/(2*pi*hz*30e-9*1000))
    area = 2*pi*6371000*sin(5000/6371)*75000
    unit = 25*10**(-rate/2)*120*pi*wave**2/(640*pi**2*area)
    return propagation.focused_link(5000,nx,ny,length,width,loss/radiation,unit,1,
                                    layouts,True,hz,rate,feed_penalty)['rows']


def sensitivity(row):
    best = row['best']
    nx,ny,length,width = best['site']
    layout = (54,best['spanKm']/53,best['depthKm'])
    result = evaluate(row['khz'],row['rate'],best['site'],(layout,),.5)[0]
    audit = vlf_check.audit(54,layout[1]*1000,layout[2]*1000,length*1000,width*1000,
                            nx,ny,True,.5,row['khz']*1000,row['rate'])
    if abs(result['receivedW']-audit['alignedW'])>1e-5:
        raise ValueError('Low-loss voltage check failed')
    row.update(halfLossW=result['receivedW'],halfLossQuarterW=audit['quarterDegreeW'])


def sweep():
    output = []
    for khz,rate in RATES.items():
        # Limit spacing to avoid grating lobes at the high-frequency end.
        layouts = tuple((54,span/53,depth) for span in (360,380,395,400,410,420,428)
                        for depth in sorted({3.65,min(3.68,299.792458/(4*khz))}))
        rows = []
        for site in SITES:
            for trial in evaluate(khz,rate,site,layouts):
                rows.append(dict(site=site,**trial))
        best = max(rows,key=lambda r:r['receivedW'])
        nx,ny,length,width = best['site']
        check = vlf_check.audit(54,1000*best['spanKm']/53,1000*best['depthKm'],
                                length*1000,width*1000,nx,ny,True,1,khz*1000,rate)
        if abs(check['alignedW']-best['receivedW'])>1e-5:
            raise ValueError((khz,check['alignedW'],best['receivedW']))
        flat = evaluate(khz,1,best['site'],((54,best['spanKm']/53,best['depthKm']),))[0]
        row = dict(khz=khz,rate=rate,tried=len(rows),passed=sum(r['receivedW']>=1 for r in rows),
                   best=best,checkW=check['alignedW'],fixedLossW=flat['receivedW'])
        print(khz, best['receivedW'],flat['receivedW'],best['site'],flush=True)
        sensitivity(row)
        output.append(row)
    return dict(source=SOURCE,rows=output)


if __name__=='__main__':
    Path(__file__).with_name('vlf_sweep.json').write_text(
        json.dumps(sweep(),indent=2,allow_nan=False)+'\n',encoding='utf8')
