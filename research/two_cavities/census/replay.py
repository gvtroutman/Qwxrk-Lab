import json,subprocess,sys,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as td:
    exe=Path(td)/'flood.exe'
    subprocess.run(['g++','-std=c++20','-O3','-march=native','flood.cpp','-o',exe],check=True)
    with open('flood.in','w') as f:
        for i,r in enumerate(json.load(open('patterns.json'))):
            a=r['parts']
            if len(a)==2 and sum(map(len,a))==2:continue
            print(i,len(a),0,0,file=f)
            for b in a:print(len(b),*(v for p in b for v in p),file=f)
    with open('flood.in') as f,open('flood.txt','w') as g:subprocess.run([exe],stdin=f,stdout=g,check=True)
