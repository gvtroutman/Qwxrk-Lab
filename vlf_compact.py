"""Compare reduced sites with the original and current-penalized transmit feeds."""
import json
from pathlib import Path

from vlf_losses import components, winding, evaluate, RATES
from vlf_check import audit


def current_check():
    """Stress the 50% launch assumption by charging all baseline loss to I²R."""
    scale = winding(18,1.5)['totalOhm']/components(18,30,1000,.2)['totalOhm']
    cases = []
    for span,length,width in [(415,65,89.5),(425,66,91),(427,66,91)]:
        row = evaluate(18,RATES[18],(52,72,length,width),((54,span/53,3.65),),scale,.2)[0]
        check = audit(54,span*1000/53,3650,length*1000,width*1000,52,72,True,scale,18000,1.05,.2)
        fraction = 1/(1+row['relativeCurrent']**2)
        cases.append(dict(spanKm=span,lengthKm=length,widthKm=width,launchW=100*fraction,
                          relativeCurrent=row['relativeCurrent'],alignedW=2*fraction*row['receivedW'],
                          checkW=2*fraction*check['alignedW'],quarterW=2*fraction*check['quarterDegreeW']))
    return cases


def search():
    layouts = tuple((54,s/53,3.65) for s in (380,395,400,405,410,415,420,425,427))
    sites = [(52,72,a,b) for a,b in [(61.5,85.5),(63,87),(64,88),(65,89.5),(65.5,90),(66,91)]]
    trials = []
    for f in (18,20):
        scale = winding(f,1.5)['totalOhm']/components(f,30,1000,.2)['totalOhm']
        for site in sites:
            for penalty in (None,.2,.05):
                for row in evaluate(f,RATES[f],site,layouts,scale,penalty):
                    trials.append(dict(**row,khz=f,site=site,penalty=penalty,
                                       fraction=max(row['spanKm']/428,site[2]/66.5,site[3]/91.5)))
    def select(metric):
        eligible = [r for r in trials if r[metric]>=1 and r['receivedW']>=1]
        if not eligible:
            return None
        r = min(eligible,key=lambda x:(x['fraction'],x['spanKm'],x['site'][2],x['relativeCurrent']))
        nx,ny,length,width = r['site']
        f = r['khz']
        def replay(factor):
            scale = winding(f,factor)['totalOhm']/components(f,30,1000,.2)['totalOhm']
            return audit(54,r['spanKm']*1000/53,3650,length*1000,width*1000,nx,ny,True,
                         scale,f*1000,RATES[f],r['penalty'])
        check = replay(1.5)
        if max(abs(check['alignedW']-r['receivedW']),abs(check['quarterDegreeW']-r['quarterW']))>1e-5:
            raise ValueError('Voltage replay disagrees')
        control = next(t for t in trials if t['penalty'] is None and t['khz']==f
                       and t['site']==r['site'] and t['spanKm']==r['spanKm'])
        return dict(**r,checkW=check['alignedW'],higherLossW=check['higherLossW'],
                    windingStressW=replay(2.5)['alignedW'],controlW=control['receivedW'])
    return dict(tried=len(trials),passed=sum(t['receivedW']>=1 for t in trials),current=current_check(),
                aligned=select('receivedW'),quarter=select('quarterW'),
                bestOneDegreeW=max(t['oneDegreeW'] for t in trials))


if __name__=='__main__':
    result = search()
    print(result)
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',
                                                  encoding='utf8')
