"""Offline 18 kHz staggered-array comparison with a common source loss model."""
import json
from pathlib import Path
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.special import j0
from propagation import surface_points, RADIUS_KM
from vlf_losses import winding
from vlf_check import field

F = 18000
K = 2*np.pi*F/299792.458
RATE = 1.05


def layout(nx,ny,length,width,offset):
    i,j = np.indices((nx,ny)).reshape(2,-1)
    x = length*(i/(nx-1)-.5)
    y = width*((j+.5*(i%2)*offset)/(ny-1+.5*offset)-.5)
    return np.column_stack((x,y))


def receiver(nx,ny,length,width,offset,check=False,control=False,series_ohm=None):
    rx = layout(nx,ny,length,width,offset)
    # Integer half-pitches index all possible transverse separations.
    i,j = np.indices((nx,ny),dtype=np.int32).reshape(2,-1)
    j = 2*j+(i%2)*offset
    dx,dy = length/(nx-1),width/(2*(ny-1)+offset)
    if not control and min(2*dy,np.hypot(dx,dy*offset))<1.2:
        raise ValueError('Spacing below the comparison limit')
    u = K*np.hypot(np.arange(nx)[:,None]*dx,np.arange(2*ny)*dy)
    if check:
        z,w = np.polynomial.legendre.leggauss(64)
        kernel = sum(.75*b*(1-a*a)*j0(u*np.sqrt(1-a*a)) for a,b in zip(z,w))
    else:
        u[0,0] = 1
        kernel = 1.5*(np.sin(u)/u+(np.cos(u)-np.sin(u)/u)/u**2)
        kernel[0,0] = 1
    resistance = kernel[abs(i[:,None]-i),abs(j[:,None]-j)]*(40*(K*.6)**2)
    resistance.flat[::len(rx)+1] += winding(18,1.5)['totalOhm'] if series_ohm is None else series_ohm
    factor = cho_factor(resistance,overwrite_a=True)
    def match(v):
        return cho_solve(factor,v.real)+1j*cho_solve(factor,v.imag)
    return rx,match


def solve(site,tx,loss=None,check=False,penalty=None,refinements=0,cap=None,
          diagnostics=False):
    rx,match = site
    if check:
        dlat = (rx[:,1,None]-tx[:,1])/RADIUS_KM
        dlon = (5000+rx[:,0,None]-tx[:,0])/RADIUS_KM
        h = np.sin(dlat/2)**2+np.cos(rx[:,1,None]/RADIUS_KM)*np.cos(tx[:,1]/RADIUS_KM)*np.sin(dlon/2)**2
        d = 2*RADIUS_KM*np.arcsin(np.sqrt(h))
        channel = field(d*1000,1,RATE,F)
        gram = j0(K*cdist(tx,tx))
    else:
        d = RADIUS_KM*np.arccos(surface_points(rx,5000/RADIUS_KM)@surface_points(tx,0).T)
        area = 2*np.pi*RADIUS_KM*1000*np.sin(d/RADIUS_KM)*75000
        channel = np.sqrt(120*np.pi/area)*np.exp(1j*K*d)*10**(-RATE*d/20000)
        az = np.arange(1024)*np.pi/512
        pattern = np.exp(-1j*K*(tx@np.array([np.cos(az),np.sin(az)])))
        gram = (pattern@pattern.conj().T).real/len(az)
    steering = match(np.exp(1j*K*rx[:,0]))
    b = channel.conj().T@steering
    if loss is None:
        # Original unweighted 108-element reference launches 50 of 100 W.
        return float(np.vdot(b,gram@b).real/np.vdot(b,b).real)
    system = gram+(loss if penalty is None else penalty)*np.eye(len(tx))
    feeds = np.linalg.solve(system,b)
    for _ in range(refinements):
        # Alternate the field match and launch weights, keeping hardware loss fixed.
        b = channel.conj().T@match(channel@feeds)
        feeds = np.linalg.solve(system,b/np.linalg.norm(b))
    voltage = 600*(channel@feeds)
    mode = match(voltage)
    norm = np.vdot(mode,voltage).real
    def load(error,rate=RATE):
        a = np.deg2rad(error)
        tilt = K*np.array([np.cos(a)-1,np.sin(a)])
        drive = feeds*np.exp(1j*(tx@tilt))
        launch = np.vdot(drive,gram@drive).real
        total = launch+loss*np.vdot(drive,drive).real
        transfer = channel if rate==RATE else channel*10**(-(rate-RATE)*d/20000)
        v = 600*(transfer@drive)*np.exp(-1j*(rx@tilt))
        source = min(100,cap*total/launch) if cap is not None else 100
        return float(.9*.5*source*abs(np.vdot(mode,v))**2/(4*norm*total)),float(source*launch/total)
    watts,launched = load(0)
    result = dict(watts=watts,launchW=launched,cappedW=watts*min(1,50/launched),
                inputW=float(launched*(1+loss*np.vdot(feeds,feeds).real/np.vdot(feeds,gram@feeds).real)),
                quarterW=load(.25)[0],oneW=load(1)[0],higherLossW=load(0,1.2)[0])
    if diagnostics:
        # Normalize the receive weights to unit Euclidean norm before referring
        # the array to a single equivalent matched port.
        result['modeOhm'] = float(norm/np.vdot(mode,mode).real)
        result['openRmsV'] = float(abs(np.vdot(mode,voltage))/np.linalg.norm(mode)
                                   *np.sqrt(launched/np.vdot(feeds,gram@feeds).real))
    return result


def fixed_site(loss):
    """Keep the selected footprint and compare loading up to 220 elements per row."""
    rows = []
    site = receiver(60,74,64,90,1)
    for n in (80,108,160,220):
        tx = layout(2,n,3.63,415,1)
        r = solve(site,tx,loss)
        rows.append(dict(count=2*n,watts=r['cappedW']))
    del site
    best = max(rows,key=lambda r:r['watts'])
    checked = solve(receiver(60,74,64,90,1,check=True),
                    layout(2,best['count']//2,3.63,415,1),loss,check=True)
    return dict(rows=rows,checkW=checked['cappedW'],
                quarterW=checked['quarterW']*min(1,50/checked['launchW']),
                higherLossW=checked['higherLossW']*min(1,50/checked['launchW']))


def search():
    original = receiver(52,72,66,91,0)
    loss = solve(original,layout(2,54,3.65,425,0))
    del original
    trials = []
    for dims in [(44,64,48,78),(48,68,52,82),(52,72,56,87),
                 (52,72,65,90),(60,74,64,90)]:
        site = receiver(*dims,1)
        for span in (280,300,320,350,380,400,410,415,420):
            for n in (54,80,108,160,220):
                depth = 3.63 if span>=400 else 3.5
                tx = layout(2,n,depth,span,1)
                row = solve(site,tx,loss)
                trials.append(dict(**row,rx=dims,spanKm=span,columns=n,depthKm=depth,
                                   fraction=max(span/425,dims[2]/66,dims[3]/91)))
        del site
    def pick(name,cap,quarter):
        candidates = []
        for r in trials:
            factor = min(1,cap/r['launchW'])
            if r['watts']*factor>=1 and (not quarter or r['quarterW']>=1):
                candidates.append(r)
        if not candidates:
            return None
        r = min(candidates,key=lambda t:(t['fraction'],t['spanKm'],t['columns']))
        tx = layout(2,r['columns'],r['depthKm'],r['spanKm'],1)
        check = solve(receiver(*r['rx'],1,check=True),tx,loss,check=True)
        if abs(check['watts']-r['watts'])>1e-5:
            raise ValueError('Voltage check disagrees')
        # Keep both element counts, align the rows, and enforce the same power budget.
        rectangular = solve(receiver(*r['rx'],0,control=True),layout(2,r['columns'],r['depthKm'],r['spanKm'],0),loss)
        return dict(**r,name=name,capW=cap,outputW=min(1,cap/r['launchW'])*r['watts'],
                    checkW=min(1,cap/check['launchW'])*check['watts'],
                    rectangularW=min(1,cap/rectangular['launchW'])*rectangular['watts'])
    return dict(tried=len(trials),lossCoefficient=loss,fixed=fixed_site(loss),
                passedAt50=sum(r['cappedW']>=1 for r in trials),
                sameCountMaxW=max(r['cappedW'] for r in trials if r['columns']==54 and r['rx'][0]<=52),
                picks=[pick('50 W launch limit',50,False),pick('Shared current',100,False),
                       pick('Shared current with 0.25° tolerance',100,True)])


if __name__=='__main__':
    report = search()
    print(report)
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',
                                                  encoding='utf8')
