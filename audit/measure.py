import sys,os,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
os.environ['OPENBLAS_NUM_THREADS']='1'
import modules as m
from modules import geo as g
import numpy as np
from scipy.spatial.transform import Rotation
def features(a):
 return dict(handles=g.genus(*a),sig=g.descriptor(*a).tolist(),local=g.context(*a).tolist())
if __name__=='__main__':
 with (D/'measured.jsonl').open('w') as f:
  for j,r in enumerate(json.loads((D/'gallery.json').read_text())['shapes'],1):
   s=g.parameters(r['seed'],r['index'])
   base=g.surface(s,68)
   out=dict(id=j,**r,params=s,base=features(base),checks=[])
   rng=np.random.default_rng([r['seed'],r['index'],765])
   for n in (72,88,112):
    rot=Rotation.random(random_state=rng).as_matrix().astype('f')
    shift=(rng.uniform(-.5,.5,3)*2.84/(n-1)).astype('f')
    a=g.surface(s,n,(rot,shift))
    mesh=g.manifold(*a) if a else None
    out['checks'].append([n,g.genus(*a) if mesh is not None else None,len(a[1]) if a else 0])
   print(json.dumps(out),file=f,flush=True)
