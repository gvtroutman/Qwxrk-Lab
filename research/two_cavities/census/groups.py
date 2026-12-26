"""All subgroups of each cavity layout stabilizer, largest first."""
from symmetry import transforms
from patterns import proj
import json

def subgroups(group):
    # Translation is unique for each linear part preserving a finite layout.
    keys={tuple(g[1:7]):i for i,g in enumerate(group)}
    one=keys[0,1,2,1,1,1]
    def mul(g,h):
        return keys[tuple(h[1+k] for k in g[1:4])+tuple(g[4+j]*h[4+k] for j,k in enumerate(g[1:4]))]
    table=[[mul(g,h) for h in group] for g in group]
    found={frozenset([one])}
    todo=list(found)
    for H in todo:
        for x in range(len(group)):
            if x in H:continue
            generators=H|{x}
            work=[one]; K={one}
            for a in work:
                for b in generators:
                    t=table[a][b]
                    if t not in K:
                        K.add(t);work.append(t)
            K=frozenset(K)
            if K not in found:found.add(K);todo.append(K)
    return sorted(map(sorted,found),key=lambda h:(-len(h),h))

def fixes(g,a):
    return {tuple(p[k]*s+t for k,s,t in zip(g[1:4],g[4:7],g[7:])) for p in a}==set(map(tuple,a))

if __name__=='__main__':
    db=[]
    with open('groups.in','w') as f:
        for i,row in enumerate(json.load(open('patterns.json'))):
            a=row['parts'];holes=sum(a,[])
            G=list(transforms(a));subs=subgroups(G)
            db.append([G,subs])
            for j,H in enumerate(subs):
                if len(H)==1:continue
                print(i,len(a),len(holes),row['orientations'],49-sum(map(proj,a)),*(v for p in holes for v in p),j,len(H),*(v for h in H for v in G[h]),file=f)
    json.dump(db,open('groups.json','w'))
