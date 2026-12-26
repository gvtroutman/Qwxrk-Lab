"""Assemble the offline reference library using only named, public artifacts."""
from hashlib import sha256
from pathlib import Path
import json
import sys
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "census"
RECORDS = "census.csv geometry.csv layouts.csv symmetry.csv sequences.csv fixtures.json".split()
RESEARCH = """baseline.csv build.py count.cpp counts.txt explorer.html explorer.py fixtures.py
flood.cpp flood.in flood.txt groups.in groups.json groups.py groups.txt layouts.csv patterns.json
patterns.py patterns.txt README.md replay.py reproduce.py subgroups.cpp symmetric.cpp
symmetric.txt symmetry.csv symmetry.py symmetry.txt template.html witness.cpp""".split()
PACKAGE = """LICENSE README.md example.json pyproject.toml test_reference.py
qwxrk_topology/__init__.py qwxrk_topology/__main__.py""".split()


def assemble(output, *, include_database=True):
    output.mkdir(parents=True,exist_ok=True)
    payload = {name:(ROOT/name).read_bytes() for name in PACKAGE}
    for name in RECORDS:
        local = 'qwxrk_topology/records/'+name
        data = (ROOT/local).read_bytes()
        if data != (SOURCE/name).read_bytes():
            raise ValueError('Snapshot differs from source '+name)
        payload[local] = data
    for name in set(RESEARCH+RECORDS):
        payload['census/'+name] = (SOURCE/name).read_bytes()
    if include_database and (SOURCE/'census.sqlite').exists():
        payload['census/census.sqlite'] = (SOURCE/'census.sqlite').read_bytes()
    index = (SOURCE/'explorer.html').read_text(encoding='utf8')
    links = """<style>.resources{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;margin-bottom:20px}
.resources a,summary{color:#125e4e;font-weight:600;cursor:pointer}.resources a:first-child{padding:10px 14px;background:#164f43;color:white;border-radius:5px;text-decoration:none}
details.guide{margin-bottom:20px}pre{overflow:auto;padding:14px;background:#e6ece7}</style>
<div class="resources"><a href="reference.zip" download>Download library &darr;</a>
<a href="census.csv" download>Counts CSV</a><a href="fixtures.json" download>Voxel tests</a>
<a href="sequences.csv" download>Sequences</a><a href="manifest.json">Release manifest</a></div>
<details class="guide"><summary>Using the library &middot; v0.1.0 &middot; MIT</summary>
<p>Extract the library and open a terminal in its folder. With Python 3.10 or newer, run these commands to test the detector and analyze a solid.</p>
<pre>python -m qwxrk_topology verify
python -m qwxrk_topology analyze example.json</pre>
<p>Provide integer triples in a JSON array. Only face contacts connect voxels. Counts cover two or more cavities through 24 solid cells. See README.md for API examples and census/README.md for the enumeration method. The 24-cell singleton pairs await a separate full recount.</p></details>"""
    index = index.replace('<h1>Polycube cavity census</h1>','<h1>Polycube reference library</h1>'+links)
    if links not in index:
        raise ValueError('Explorer template changed')
    manifest = dict(version='0.1.0',license='MIT',status='Independent verification pending',
                    sha256={k:sha256(v).hexdigest() for k,v in sorted(payload.items())})
    payload['manifest.json'] = json.dumps(manifest,indent=2).encode()
    with ZipFile(output/'reference.zip','w') as bundle:
        for name,data in sorted(payload.items()):
            bundle.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
    (output/'index.html').write_text(index,encoding='utf8')
    for name in ['census.csv','fixtures.json','sequences.csv','manifest.json']:
        (output/name).write_bytes(payload.get(name,payload.get('census/'+name)))
    return ['index.html','reference.zip','manifest.json','census.csv','fixtures.json','sequences.csv']

if __name__=='__main__':
    assemble(Path(sys.argv[1]) if sys.argv[1:] else ROOT/'dist'/'topology')
