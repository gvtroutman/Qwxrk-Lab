"""Reverse the 1 W requirement for the two staggered designs and smaller variants."""
import json
from math import log10, sqrt
from pathlib import Path
from vlf_geometry import layout, receiver, solve


def requirements(link, coil, target=1.):
    """One change at a time. Keep the two complex weight vectors fixed."""
    matched = link['openRmsV']**2/(4*link['modeOhm'])
    if abs(matched*.9*.5-link['watts']) > 1e-8:
        raise ValueError('Equivalent-port power mismatch')
    ratio = target/link['watts']
    # At fixed weights adding dR to each diagonal adds exactly dR at the
    # normalized port. The load is rematched but no new spatial weights are fit.
    residual = link['modeOhm']-coil['totalOhm']
    max_series = link['modeOhm']/ratio-residual
    return dict(matchedW=matched, requiredMatchedW=target/.45,
                neededInputW=link['inputW']*ratio, neededLaunchW=link['launchW']*ratio,
                neededConversion=.5*ratio, offsetConversion=.5*target/link['quarterW'],
                neededOpenRmsV=sqrt(4*link['modeOhm']*target/.45),
                marginDb=10*log10(1/ratio), maxSeriesOhm=max_series,
                maxCoilOhm=max_series-coil['groundOhm'],
                idealCoilW=link['watts']*link['modeOhm']/(residual+coil['groundOhm']))


def reverse():
    def read(name):
        return json.loads(Path(__file__).with_name(name).read_text())
    reference = read('vlf_winding_sites.json')
    loss = read('vlf_geometry.json')['lossCoefficient']
    coil = reference['coil']
    rows = []
    for group in reference['groups']:
        base = group['choice']
        nx,ny,length,width = base['dims']
        for scale in (1,.9,.75,.5,.25):
            # Scale intervals down to retain or increase the original spacing.
            dims = (1+int((nx-1)*scale),int((ny-.5)*scale+.5),length*scale,width*scale)
            columns = int(249.5*scale+.5)
            span = base['span']*scale
            tx = layout(2,columns,3.44,span,1)
            site = receiver(*dims,1,series_ohm=coil['totalOhm'])
            settings = dict(penalty=group['penalty'],refinements=2,cap=group['cap'],diagnostics=True)
            link = solve(site,tx,loss,**settings)
            del site
            check = solve(receiver(*dims,1,check=True,series_ohm=coil['totalOhm']),
                          tx,loss,check=True,**settings)
            if abs(link['watts']-check['watts'])>1e-5:
                raise ValueError('Independent replay mismatch')
            if scale==1 and abs(base['watts']-link['watts'])>1e-8:
                raise ValueError('Reference drift')
            row = dict(cap=group['cap'],scale=scale,spanKm=span,columns=columns,dims=dims,
                       **link,**requirements(link,coil),checkW=check['watts'])
            rows.append(row)
            print(group['cap'],scale,*(round(row[k],6) for k in
                  ('watts','neededLaunchW','neededConversion','maxCoilOhm','idealCoilW')),flush=True)
    return dict(targetW=1,coil=coil,rows=rows)


if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(reverse(),indent=2,allow_nan=False)+'\n')
