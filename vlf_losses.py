"""Reproduce the receiver loss study offline with the corrected voltage budget."""
import json
from math import pi, sqrt
from pathlib import Path

import vlf_check
from vlf_sweep import evaluate, RATES

SITE = (52,72,66.5,91.5)
SPANS = (380,400,410,420,428)
CASES = (
    ('Original',30,1000,.20),
    ('Litz coil target',30,2000,.20),
    ('Larger top load',60,2000,.20),
    ('High capacitance',120,2000,.20),
    ('Moderate ground target',60,2000,.15),
    ('Lower ground target',60,2000,.10),
    ('Combined targets',120,2000,.10),
    ('Ground sensitivity',120,2000,.05),
)


def components(khz,nf,q,ground):
    omega = 2*pi*khz*1000
    c = nf*1e-9
    coil = 1/(omega*c*q)
    return dict(capacitanceNf=nf,coilQ=q,groundOhm=ground,inductanceMh=1000/(omega**2*c),
                coilOhm=coil,totalOhm=coil+ground)


def radial_copper(khz,count,length=300,radius=.002):
    """Parallel copper only. Equal full-length currents, one skin-depth annulus."""
    rho = 1.72e-8
    skin = sqrt(rho/(pi*khz*1000*4e-7*pi))
    section = pi*(radius**2-max(0,radius-skin)**2)
    return dict(count=count,lengthM=length,diameterMm=2000*radius,
                skinMm=1000*skin,copperOhm=rho*length/(count*section))


def winding(khz,ac_factor,radius=1.5,turns=20,strands=6000):
    """First-order Wheeler single-layer estimate. AC and joint losses are scenarios."""
    target = components(khz,120,2000,.2)
    # L in microhenries, Wheeler dimensions in inches.
    length = (radius**2*turns**2/(.0254*target['inductanceMh']*1000)-9*radius)/10
    copper_length = 1.1*sqrt((turns*2*pi*radius)**2+length**2)
    dc = 1.72e-8*copper_length/(strands*pi*.0001**2)
    series = dc*ac_factor+.004
    q = 2*pi*khz*target['inductanceMh']/series
    return dict(khz=khz,radiusM=radius,turns=turns,strands=strands,lengthM=length,
                copperLengthM=copper_length,dcOhm=dc,acFactor=ac_factor,
                copperKg=8960*copper_length*strands*pi*.0001**2,
                **components(khz,120,q,.2))


def winding_trials():
    results = []
    for khz in (18,20):
        for factor in (1.5,2.5):
            case = winding(khz,factor)
            scale = case['totalOhm']/components(khz,30,1000,.2)['totalOhm']
            trial = evaluate(khz,RATES[khz],SITE,((54,428/53,3.68),),scale)[0]
            audit = vlf_check.audit(54,428000/53,3680,66500,91500,52,72,True,
                                    scale,khz*1000,RATES[khz])
            if abs(trial['receivedW']-audit['alignedW'])>1e-5:
                raise ValueError('Winding replay failed')
            results.append(dict(**case,alignedW=trial['receivedW'],checkW=audit['alignedW'],
                                offsetW=audit['quarterDegreeW'],higherLossW=audit['higherLossW']))
    return results


def study():
    rows = []
    for khz in (18,20):
        baseline = components(khz,30,1000,.2)['totalOhm']
        for label,nf,q,ground in CASES:
            budget = components(khz,nf,q,ground)
            scale = budget['totalOhm']/baseline
            trials = evaluate(khz,RATES[khz],SITE,tuple((54,s/53,3.68) for s in SPANS),scale)
            rows.append(dict(khz=khz,label=label,**budget,reduction=1-scale,
                             aligned=[t['receivedW'] for t in trials],
                             offset=[t['quarterW'] for t in trials]))
            print(khz,label,round(scale,3),[round(t['receivedW'],4) for t in trials],flush=True)
    checks = []
    for khz in (18,20):
        for label in ('High capacitance','Lower ground target','Combined targets'):
            row = next(r for r in rows if r['khz']==khz and r['label']==label)
            i = next((i for i,w in enumerate(row['aligned']) if w>=1),len(SPANS)-1)
            audit = vlf_check.audit(54,1000*SPANS[i]/53,3680,66500,91500,52,72,True,
                                    1-row['reduction'],khz*1000,RATES[khz])
            if max(abs(audit['alignedW']-row['aligned'][i]),
                   abs(audit['quarterDegreeW']-row['offset'][i]))>1e-5:
                raise ValueError('Independent voltage check disagrees')
            checks.append(dict(khz=khz,label=label,spanKm=SPANS[i],alignedW=audit['alignedW'],
                               quarterW=audit['quarterDegreeW'],higherLossW=audit['higherLossW']))
    return dict(rows=rows,checks=checks,spans=SPANS,site=SITE,windings=winding_trials(),
                radials=[dict(khz=f,**radial_copper(f,n)) for f in (18,20) for n in (120,360)],
                coilSource='https://www.navy-radio.com/manuals/0101-1xx/0101_113-03.pdf#page=29',
                capacitanceSource='https://cv.ecberg.com/Cutler.pdf#page=2')


if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(study(),indent=2,allow_nan=False)+'\n',
                                                  encoding='utf8')
