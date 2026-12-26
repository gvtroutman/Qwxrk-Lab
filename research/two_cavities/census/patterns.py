"""Generate unordered tuples of cavity components up to full cubic symmetry."""
from itertools import permutations,product,combinations_with_replacement
from functools import lru_cache
from pathlib import Path
import json
D=[tuple(s if j==i else 0 for j in range(3)) for s in (-1,1) for i in range(3)]
def near(p):
    return {(p[0]+x,p[1]+y,p[2]+z) for x,y,z in D}
def shell(A):
    return set().union(*(near(p) for p in A))-set(A)
def norm(parts):
    base=tuple(map(min,zip(*sum(parts,()))))
    return tuple(sorted(tuple(sorted((x-base[0],y-base[1],z-base[2]) for x,y,z in a)) for a in parts))
def orbit(parts):
    return {norm(tuple(tuple(tuple(p[i]*s for i,s in zip(perm,sign)) for p in a) for a in parts))
            for perm in permutations(range(3)) for sign in product((-1,1),repeat=3)}
def proj(a):
    return sum(len({(p[i],p[j]) for p in a}) for i,j in [(0,1),(0,2),(1,2)])
def bound(parts):
    a=sum(parts,())
    f=shell(a).union(a)
    # Gaps are tested only on the whole required set. A connected superset fills each.
    gaps=sum(max(x)-min(x)+1-len(set(x)) for x in zip(*f))
    return proj(f)+2*gaps+sum(map(proj,parts))
def generate():
    pairs=set()
    for a,b,c in combinations_with_replacement(range(18),3):
        if not 2<=a+b+c<=17:continue
        parts=(((0,0,0),),((a,b,c),))
        if bound(parts)<=49:pairs.add(min(orbit(parts)))
    offsets={}
    for k in range(3,7):
        offsets[k]=set()
        for a in pairs:
            if bound(a)+3*(k-2)>49:continue
            for b in orbit(a):
                v=tuple(x-y for x,y in zip(b[0][0],b[1][0]))
                offsets[k].update((v,tuple(-x for x in v)))
    def extend(layouts):
        result=set()
        for parts in layouts:
            if bound(parts)>46:continue
            sites=sum(parts,())
            allowed=offsets[len(parts)+1]
            for v in allowed:
                p=tuple(x+y for x,y in zip(sites[0],v))
                if any(tuple(x-y for x,y in zip(p,q)) not in allowed for q in sites[1:]):continue
                t=parts+((p,),)
                if bound(t)<=49:result.add(min(orbit(t)))
        return result
    triples=extend(pairs)
    quads=extend(triples)
    print("singletons",len(pairs),len(triples),len(quads),flush=True)
    assert not extend(quads)
    todo=pairs|triples|quads
    while todo:
        print(len(sum(next(iter(todo)),())),len(todo),flush=True)
        nxt=set()
        for parts in sorted(todo):
            yield parts
            for i,a in enumerate(parts):
                other=sum(parts[:i]+parts[i+1:],())
                for p in shell(a)-set(other)-shell(other):
                    t=parts[:i]+(a+(p,),)+parts[i+1:]
                    if bound(t)<=49:nxt.add(min(orbit(t)))
        todo=nxt
if __name__=='__main__':
    rows=[]
    with open("patterns.txt","w") as f:
        for parts in generate():
            holes=sum(parts,())
            row=dict(parts=parts,orientations=len(orbit(parts)),walls=len(shell(holes)),bound=bound(parts))
            rows.append(row)
            print(len(rows)-1,len(parts),len(holes),row['orientations'],49-sum(map(proj,parts)),*(v for p in holes for v in p),file=f)
    Path("patterns.json").write_text(json.dumps(rows))
