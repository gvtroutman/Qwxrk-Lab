"""Search staggered sites with fixed losses and two explicit launch caps."""
import json
from pathlib import Path
from vlf_geometry import receiver, layout, solve


def same_transmitter_count(cap,loss):
    if cap==50:
        dims,span,penalty = (60,74,63,89),412,.003
    else:
        dims,span,penalty = (46,64,47,77),313,.5
    tx = layout(2,220,3.45,span,1)
    def replay(check):
        return solve(receiver(*dims,1,check=check),tx,loss,check=check,penalty=penalty,
                     refinements=2,cap=cap)
    return dict(**replay(False),dims=dims,span=span,n=220,checkW=replay(True)['watts'])


def refine(cap,loss):
    if cap==50:
        baseline = 415,64,90
        sites = [(60,74,62.5,89),(60,74,63,89),(62,75,63.5,89.5)]
        spans = (403,406,409,412,414)
        options = [(220,.003),(220,.005),(250,.003)]
    else:
        baseline = 320,48,78
        sites = [(44,64,46,77),(46,64,47,77),(46,64,47.5,77.5)]
        spans = (305,310,313,316,319)
        options = [(220,.5),(240,.2),(250,.14)]
    trials = []
    for dims in sites:
        site = receiver(*dims,1)
        for span in spans:
            for n,penalty in options:
                tx = layout(2,n,3.45,span,1)
                result = solve(site,tx,loss,penalty=penalty,refinements=2,cap=cap)
                trials.append(dict(**result,dims=dims,span=span,n=n,penalty=penalty,
                    retained=max(span/baseline[0],dims[2]/baseline[1],dims[3]/baseline[2])))
        del site
    winners = [r for r in trials if r['watts']>=1]
    def verify(row):
        tx = layout(2,row['n'],3.45,row['span'],1)
        site = receiver(*row['dims'],1,check=True)
        check = solve(site,tx,loss,check=True,penalty=row['penalty'],refinements=2,cap=cap)
        if abs(check['watts']-row['watts'])>1e-5:
            raise ValueError('Voltage replay disagrees')
        return dict(**row,checkW=check['watts'])
    choice = min(winners,key=lambda r:(r['retained'],r['span'],r['n'],-r['watts'])) if winners else None
    return dict(cap=cap,tried=len(trials),passed=len(winners),same=same_transmitter_count(cap,loss),
                choice=verify(choice) if choice else None,
                best=verify(max(trials,key=lambda r:r['watts'])),offsetMax=max(r['quarterW'] for r in trials))


if __name__=='__main__':
    loss = json.loads(Path(__file__).with_name('vlf_geometry.json').read_text())['lossCoefficient']
    results = []
    for cap in (50,83.1):
        results.append(refine(cap,loss))
        print(results[-1],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
