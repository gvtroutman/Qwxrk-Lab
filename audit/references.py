from measure import *
from skimage.measure import marching_cubes
n=int(sys.argv[1]) if len(sys.argv)>1 else 64
x,y,z=g.grid(n)
refs={}
def add(key,v):
 if any(a.min()<=0 for a in (v[0],v[-1],v[:,0],v[:,-1],v[:,:,0],v[:,:,-1])) or v.min()>=0:return
 p,f,*_=marching_cubes(v,0,allow_degenerate=False)
 a=(p.astype(float),f)
 if g.manifold(*a) is not None:
  refs[key]=features(a)
for power in (1.25,2,4):
 for tube in (.19,.33,.49):
  for stretch in (.6,1,1.35):
   r=(abs(x)**power+abs(y/stretch)**power)**(1/power)
   add(f'Supertoroid p{power} t{tube} y{stretch}',abs(r-.55)**power+abs(z)**power-tube**power)
for holes in (1,2,3):
 for radius in (.13,.21,.28):
  for height in (.4,.72,1.0):
   for tilt in (0,.35):
    shell=x*x+y*y+(z/height)**2-1
    for angle in np.arange(holes)*2*np.pi/holes:
     d=.44 if holes>1 else 0
     cut=radius**2-(x-d*np.cos(angle)-tilt*z)**2-(y-d*np.sin(angle))**2
     shell=.5*(shell+cut+np.sqrt((shell-cut)**2+.001))
    add(f'Bored ellipsoid n{holes} r{radius} h{height} tilt{tilt}',shell)
for k in (2.6,3.4,4.2,5.0):
 X,Y,Z=k*x,k*y,k*z
 a,b,c=np.sin(X),np.sin(Y),np.sin(Z)
 u,v,w=np.cos(X),np.cos(Y),np.cos(Z)
 for family,wave in [('Primitive',u+v+w),('Gyroid',a*v+b*w+c*u),('Diamond',a*b*c+a*v*w+u*b*w+u*v*c),('IWP',2*(u*v+v*w+w*u)-(np.cos(2*X)+np.cos(2*Y)+np.cos(2*Z)))]:
  for width in (.3,.6):
   for bias in (0,.37):
    sheet=(wave-bias)**2-width**2
    shell=x*x+y*y+z*z-1
    add(f'{family} k{k} width{width} offset{bias}',.5*(sheet+shell+np.sqrt((sheet-shell)**2+.008)))
(D/('references.json' if n==64 else f'references{n}.json')).write_text(json.dumps(refs))
from collections import Counter
print(len(refs),Counter(k.split()[0] for k in refs),Counter(r['handles'] for r in refs.values()))
