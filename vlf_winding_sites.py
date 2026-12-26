"""Screen smaller staggered sites with a shorter, higher-copper tuning winding."""
import json
from pathlib import Path
from vlf_geometry import receiver, layout, solve
from vlf_losses import winding


def search(cap, loss):
    if cap == 50:
        reference = (409,63,89)
        sites = [(60,74,62.2,88.3),(60,74,62.5,88.5),(60,74,62.8,88.8)]
        spans, penalty = (403,405,406,407,408), .003
    else:
        reference = (310,47,77)
        sites = [(46,64,46.8,76.5),(46,64,46.8,76.8),(46,64,46.9,76.9)]
        spans, penalty = (305,306,307,308,309), .12
    coil = winding(18,1.5,.85,23,12000)
    def run(site,span,check=False):
        return solve(site,layout(2,250,3.44,span,1),loss,check=check,
                     penalty=penalty,refinements=2,cap=cap)
    trials = []
    for dims in sites:
        site = receiver(*dims,1,series_ohm=coil['totalOhm'])
        for span in spans:
            fraction = max(x/y for x,y in zip((span,*dims[2:]),reference))
            trials.append(dict(**run(site,span),span=span,dims=dims,retained=fraction))
        del site
    passed = [r for r in trials if r['watts']>=1]
    choice = min(passed,key=lambda r:(r['retained'],r['span'],r['dims'][2]))
    def verify(r):
        def replay(c):
            return run(receiver(*r['dims'],1,check=True,series_ohm=c['totalOhm']),r['span'],True)['watts']
        check = replay(coil)
        if abs(check-r['watts'])>1e-5:
            raise ValueError('Voltage replay disagrees')
        return dict(**r,checkW=check,originalW=replay(winding(18,1.5)),
                    stressW=replay(winding(18,2.5,.85,23,12000)))
    return dict(cap=cap,tried=len(trials),passed=len(passed),choice=verify(choice),
                peak=verify(max(trials,key=lambda r:r['watts'])),penalty=penalty)


if __name__=='__main__':
    loss = json.loads(Path(__file__).with_name('vlf_geometry.json').read_text())['lossCoefficient']
    report = dict(coil=winding(18,1.5,.85,23,12000),groups=[search(c,loss) for c in (50,83.1)])
    print(report)
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
