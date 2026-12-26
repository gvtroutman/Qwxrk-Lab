"""Realize a pure braid as disjoint polygonal tubes in radial half-planes."""
from pathlib import Path
import json
import numpy as np
import trimesh
from PIL import Image
from link_search import search, deletions

COLORS = ['#5be3cb','#ffab59','#a59aff']
SAMPLES = 48
RADIUS = .235


def paths(word):
    if deletions(word) is None:
        raise ValueError('Closure needs three strands')
    labels = [0,1,2]
    frames = []
    for letter in word:
        i = abs(letter)-1
        for step in range(SAMPLES):
            phase = np.pi*step/SAMPLES
            frame = np.zeros((3,2))
            frame[labels,0] = [-1,0,1]
            for side in (-1,1):
                strand = labels[i+(side+1)//2]
                frame[strand] = (i-.5+side*.5*np.cos(phase),
                                 -side*np.sign(letter)*.62*np.sin(phase))
            frames.append(frame)
        labels[i],labels[i+1] = labels[i+1],labels[i]
    return np.array(frames).transpose(1,0,2)


def xyz(points):
    a = np.arange(points.shape[1])*2*np.pi/points.shape[1]
    r,z = points.transpose(2,0,1)
    return np.stack(((4+r)*np.cos(a),(4+r)*np.sin(a),z),axis=-1)


def build(p):
    scene = trimesh.Scene()
    for i,color in enumerate(COLORS):
        a = np.arange(32)*2*np.pi/32
        rings = xyz(p[i]+RADIUS*np.stack([np.cos(a),np.sin(a)],axis=1)[:,None,:])
        ids = np.arange(len(a)*p.shape[1]).reshape(len(a),-1)
        b,c = np.roll(ids,-1,0),np.roll(ids,-1,1)
        d = np.roll(b,-1,1)
        faces = np.array([[ids,c,b],[b,c,d]]).transpose(0,2,3,1).reshape(-1,3)
        mesh = trimesh.Trimesh(rings.reshape(-1,3),faces,process=False)
        if mesh.volume<0:mesh.invert()
        assert mesh.is_volume and mesh.euler_number==0 and mesh.body_count==1
        mesh.visual.vertex_colors = list(bytes.fromhex(color[1:]))+[255]
        scene.add_geometry(mesh,geom_name='Loop '+str(i+1))
    return scene


def preview(points):
    size = 1800
    y,x = np.mgrid[:size,:size]
    rgb = np.zeros((size,size,3),dtype=np.uint8)
    rgb[:] = [12,22,35]
    depth = np.full((size,size),-np.inf)
    scale = size/11.4
    radius = RADIUS*scale
    for loop,color in zip(points,COLORS):
        base = np.array(list(bytes.fromhex(color[1:])))
        for a,b in zip(loop,np.roll(loop,-1,axis=0)):
            for cx,cy,cz in np.linspace(a,b,4,endpoint=False)*scale:
                cx+=size/2
                cy=size/2-cy
                s=np.s_[int(cy-radius):int(cy+radius+1),int(cx-radius):int(cx+radius+1)]
                u,v=(x[s]-cx)/radius,(y[s]-cy)/radius
                z=np.sqrt(np.maximum(0,1-u*u-v*v))
                mask=(z>0)&(cz+radius*z>depth[s])
                depth[s][mask]=(cz+radius*z)[mask]
                l=np.maximum(0,.77*z[mask]-.36*u[mask]-.52*v[mask])
                spec=np.maximum(0,.94*z[mask]-.19*u[mask]-.28*v[mask])**30
                rgb[s][mask]=np.clip((.27+.73*l[:,None])*base+65*spec[:,None],0,255)
    Image.fromarray(rgb).resize((720,720),Image.Resampling.LANCZOS).save('link.png')


if __name__=='__main__':
    result=search()
    p=paths(result['word'])
    build(p).export('link.glb')
    data=xyz(p)
    preview(data)
    html=Path('link_viewer.template').read_text(encoding='utf8')
    Path('link.html').write_text(html.replace('POINTS',json.dumps(data.round(5).tolist())),encoding='utf8')
