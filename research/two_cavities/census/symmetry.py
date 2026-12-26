"""List nonidentity layout stabilizers and fixed-component masks."""
from patterns import proj
from itertools import permutations,product
import json
from pathlib import Path

def transforms(parts):
    holes=sorted(map(tuple,sum(parts,[])))
    lo=[min(row) for row in zip(*holes)]
    for p in permutations(range(3)):
        parity=(-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))
        for signs in product((-1,1),repeat=3):
            a,b,c=signs
            image=[tuple(q[k]*s for k,s in zip(p,signs)) for q in holes]
            shift=[x-min(col) for x,col in zip(lo,zip(*image))]
            if sorted(tuple(x+y for x,y in zip(q,shift)) for q in image)==holes:
                yield [parity*a*b*c,*p,*signs,*shift]

if __name__=="__main__":
    with open("symmetry.txt","w") as f:
        for i,row in enumerate(json.loads(Path("patterns.json").read_text())):
            parts=row["parts"]
            group=list(transforms(parts))
            assert len(group)*row["orientations"]==48
            holes=sum(parts,[])

            for g in group:
                if g[1:7]==[0,1,2,1,1,1]:continue
                def image(q):
                    return tuple(q[k]*s+t for k,s,t in zip(g[1:4],g[4:7],g[7:]))
                mask=sum(1<<j for j,a in enumerate(parts) if set(map(image,a))==set(map(tuple,a)))
                print(i,len(parts),len(holes),row['orientations'],49-sum(map(proj,parts)),*(v for q in holes for v in q),*g,mask,file=f)
