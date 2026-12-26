"""Create and validate solid voxel fixtures. No counts are inferred from witnesses."""
import csv,json,subprocess,sys
from itertools import product
from pathlib import Path
from patterns import near
def flood(start,available):
    seen={start}; todo=[start]
    for p in todo:
        for q in near(p)&available-seen:
            seen.add(q);todo.append(q)
    return seen
def cavities(s):
    assert flood(min(s),s)==s
    box=set(product(*(range(min(ax)-1,max(ax)+2) for ax in zip(*s))))
    empty=box-s
    empty-=flood(min(empty),empty)
    holes=[]
    while empty:
        part=flood(min(empty),empty)
        holes.append(sorted(part));empty-=part
    return sorted(holes)
def generate(exe):
    inputs=Path('patterns.txt').read_text().splitlines()
    ids={json.dumps(r['parts']):i for i,r in enumerate(json.load(open('patterns.json')))}
    rows=list(csv.DictReader(open('geometry.csv')))
    requests={ids[r['coordinates']]:r for r in rows}
    text=''.join(inputs[i]+' '+r['first_n']+'\n' for i,r in requests.items())
    output=subprocess.run([exe],input=text,text=True,capture_output=True,check=True).stdout
    tests=[]
    for line in output.splitlines():
        i,*xyz=map(int,line.split());r=requests[i]
        s=set(zip(xyz[::3],xyz[1::3],xyz[2::3]))
        assert len(s)==int(r['first_n'])
        expected=[list(map(tuple,a)) for a in json.loads(r['coordinates'])]
        assert cavities(s)==expected
        gid=r['geometry_id']
        tests.append(dict(case=gid,solid=sorted(s),cavities=expected))
        # Remove a wall voxel if it opens a cavity and leaves the solid connected.
        for p in sorted(s):
            rest=s-{p}
            if flood(min(rest),rest)!=rest:continue
            c=cavities(rest)
            if len(c)<len(expected) and all(b in expected for b in c):
                tests.append(dict(case=gid+'-opened',solid=sorted(rest),cavities=c))
                break
    assert sum('-' not in t['case'] for t in tests)==len(rows)
    tests.append(dict(case='solid-block',solid=list(product(range(3),repeat=3)),cavities=[]))
    Path('fixtures.json').write_text(json.dumps(tests))
def verify():
    cases=json.load(open('fixtures.json'))
    for t in cases:
        s=set(map(tuple,t['solid']))
        assert len(s)==len(t['solid']) and cavities(s)==[list(map(tuple,a)) for a in t['cavities']]
    print('Verified',len(cases),'voxel cases')
if __name__=='__main__':
    if len(sys.argv)>1:generate(sys.argv[1])
    verify()
