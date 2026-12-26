"""Generate normalized research tables from the three search logs."""
import csv,json,sqlite3
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from patterns import orbit
from groups import fixes

def read(name):
    return [list(map(int,l.split())) for l in open(name+'.txt')]
def key(a):
    return tuple(tuple(map(tuple,b)) for b in a)
rows=json.load(open('patterns.json'))
parts=[key(r['parts']) for r in rows]
lookup={a:i for i,a in enumerate(parts)}
groups=json.load(open('groups.json'))
cols=['fixed','one_sided','free','achiral_free','chiral_pairs']
def rawdata():
    raw=read('counts')
    assert len(raw)==len(rows) and {r[0] for r in raw}==set(lookup.values())
    assert all(len(r)==30 and r[1:4]==[len(parts[r[0]]),len(sum(parts[r[0]],())),rows[r[0]]['orientations']] for r in raw)
    return {r[0]:r[5:] for r in raw}
def burnside(raw):
    jobs=read('symmetric')
    assert Counter(tuple(r[:4]+r[30:]) for r in jobs)==Counter(tuple(r[:4]+r[-11:]) for r in read('symmetry'))
    totals=Counter()
    for r in jobs+[[i,0,0,0,0]+v+[1,0,1,2,1,1,1,0,0,0,15] for i,v in raw.items()]:
        i=r[0]; a=parts[i]
        for n,v in enumerate(r[5:30]):
            if not v:continue
            assert len(a)<=3
            targets=[(i,1)]
            if len(a)==3:
                for j in range(3):
                    if r[-1]>>j&1:targets.append((lookup[min(orbit(a[:j]+a[j+1:]))],-1))
            for t,sign in targets:
                x=v*rows[i]['orientations']*sign
                totals[n,t,48]+=x
                if r[30]==1:totals[n,t,24]+=x
    return totals

def classify(raw):
    log=read('groups')
    fixed={(r[0],r[-1]):r[5:30] for r in log}
    assert len(fixed)==len(log)==sum(len(s)-1 for g,s in groups)
    bins=Counter()
    for i,(G,subs) in enumerate(groups):
        a=parts[i]; exact=[]
        for j,H in enumerate(map(set,subs)):
            values=list(raw[i] if len(H)==1 else fixed[i,j])
            for K,w in exact:
                if H<K:values=[x-y for x,y in zip(values,w)]
            assert min(values)>=0
            if not any(values):continue
            exact.append((H,values))
            assert len(a)<=3
            targets=[(i,H,1)]
            if len(a)==3:
                for b in range(3):
                    K={h for h in H if fixes(G[h],a[b])}
                    targets.append((lookup[min(orbit(a[:b]+a[b+1:]))],K,-1))
            for t,K,sign in targets:
                proper=sum(G[h][0]==1 for h in K)
                assert len(K) in [proper,2*proper]
                for n,v in enumerate(values):
                    if v:bins[n,t,len(K),proper]+=sign*v*rows[i]['orientations']
    return bins
def table(name,fields,items):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(fields);out.writerows(items)
    numeric={'cells','cavities','volume','walls','orientations','order_full','order_proper','first_n','last_n','layouts',*cols}
    db.execute('create table '+name+' ('+', '.join(x+(' INTEGER' if x in numeric else ' TEXT') for x in fields)+')')
    db.executemany('insert into '+name+' values ('+','.join('?'*len(fields))+')',items)

def build():
    global db
    raw=rawdata();check=burnside(raw);bins=classify(raw)
    replay={r[0]:r[1:] for r in read('flood')}
    assert replay=={i:v for i,v in raw.items() if len(sum(parts[i],()))>2}
    detail=[];agg=defaultdict(Counter)
    for (n,i,k,r),x in sorted(bins.items()):
        assert x>=0 and x*k%48==0 and x*r%24==0
        if not x:continue
        f=x*k//48;rot=x*r//24
        v=[x,rot,f,2*f-rot,rot-f]
        detail.append([n,i,k,r,*v])
        agg[n,i].update(dict(zip(cols,v)))
    for n in range(25):
        for i in range(len(rows)):
            z=agg.get((n,i),Counter())
            assert z['one_sided']*24==check[n,i,24] and z['free']*48==check[n,i,48]
        marked=sum(raw[i][n]*row['orientations'] for i,row in enumerate(rows) if len(parts[i])==2)
        assert marked==sum(c['fixed']*(3 if len(parts[i])==3 else 1) for (m,i),c in agg.items() if m==n)
    baseline={(int(r['cells']),lookup[key(json.loads(r['coordinates']))]):[int(r[x]) for x in cols] for r in csv.DictReader(open('baseline.csv'))}
    assert baseline=={(n,i):[c[x] for x in cols] for (n,i),c in agg.items() if n<24 or len(parts[i])==3}
    ids={};geometry=[];families={}
    for i in sorted({i for n,i in agg}):
        a=parts[i];vol='+'.join(map(str,sorted(map(len,a))))
        ids[i]='G%03d'%(len(ids)+1)
        families[i]=(len(a),vol)
        distances=sorted(min(sum(abs(x-y) for x,y in zip(p,q)) for p in b for q in c) for b,c in combinations(a,2))
        shapes=sorted([min(orbit((b,)))[0] for b in a],key=lambda b:(len(b),b))
        geometry.append([ids[i],len(a),vol,len(sum(a,())),min(n for n,j in agg if i==j),rows[i]['walls'],rows[i]['orientations'],json.dumps(distances),json.dumps(shapes),json.dumps(a)])
    db=sqlite3.connect(':memory:')
    table('geometry',['geometry_id','cavities','volumes','volume','first_n','walls','orientations','distances','shapes','coordinates'],geometry)
    table('symmetry',['cells','geometry_id','order_full','order_proper',*cols],[[n,ids[i],*v] for n,i,*v in detail])
    table('layouts',['cells','geometry_id','cavities','volumes',*cols],[[n,ids[i],*families[i],*(c[x] for x in cols)] for (n,i),c in sorted(agg.items())])
    totals=defaultdict(Counter)
    for (n,i),c in agg.items():
        k,vol=families[i]
        for label in [vol,'all']:
            totals[n,k,label].update(c);totals[n,k,label]['layouts']+=1
    table('census',['cells','cavities','volumes','layouts',*cols],[[n,k,v,c['layouts'],*(c[x] for x in cols)] for (n,k,v),c in sorted(totals.items())])
    seq=[]
    for k,v in sorted({(k,v) for n,k,v in totals}):
        first=min(n for n,b,w in totals if (k,v)==(b,w))
        for x in cols:
            seq.append([k,v,x,first,24,','.join(str(totals[n,k,v][x]) for n in range(first,25))])
    table('sequences',['cavities','volumes','convention','first_n','last_n','terms'],seq)
    db.execute('create unique index geometry_key on geometry(geometry_id)')
    db.execute('create unique index layout_key on layouts(cells,geometry_id)')
    db.execute('create view classified as select s.*,g.cavities,g.volumes,g.coordinates,g.distances from symmetry s join geometry g using(geometry_id)')
    db.commit()
    with sqlite3.connect('census.sqlite') as disk:db.backup(disk)
    print(len(geometry),'geometries',len(agg),'layouts by size',len(detail),'symmetry rows')
    for k in [2,3]:print(k,totals[24,k,'all'])
if __name__=='__main__':build()
