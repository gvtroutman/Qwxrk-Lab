from pathlib import Path

import json
import re
import sys
base = Path(__file__).resolve().parent
out = base / "public"
out.mkdir(exist_ok=True)


def change(old, new):
    global source
    assert source.count(old) == 1, old
    source = source.replace(old, new)


sys.path.insert(0, str(base.parent))
import experiment_library

assets = ['index.html', 'comparison.js', 'citizen.js', 'desk.js', 'discovery.js',
          'workshop.js', 'welcome.js', 'workspace.js']
extras = {'observatory.js','studies.json','experiments.html','experiment.css','experiment.js','inputs.js'}
import community
extras.update(community.ASSETS)
unexpected = {p.name for p in out.iterdir()} - set(assets) - extras
if unexpected:
    raise ValueError(f"Unexpected public assets: {unexpected}")
studies, runnable, parents = [], {}, {}
import qwxrk
registry = qwxrk.builtins()
for entry in experiment_library.catalog():
    project = json.loads(entry['file'])
    key = Path(entry['path']).stem
    fields = {k: project[k] for k in ('question','hypothesis','plugin','method','sources','expected','notes')}
    info = registry.process(project, True)
    if info['status'] != 'match':
        raise ValueError(f"Recorded example differs: {key}")
    if key in ('rain', 'grid', 'transit'):
        runnable[key] = project
        parents[key] = info['sha256']
    studies.append(dict(group=entry['group'], key=key, interactive=key in runnable, **fields))
if set(runnable) != {'rain','grid','transit'}:
    raise ValueError("Missing browser experiment")
site = base.parent/'site'
(out/'inputs.js').write_text('const studies='+json.dumps(runnable)+';\nconst parents='+json.dumps(parents)+';\n',encoding='utf8')
(out/'experiment.css').write_bytes((site/'style.css').read_bytes()+b'\n@media(max-width:360px){nav{gap:4px;font-size:13px}}\n')
source = (site/'app.js').read_text(encoding='utf8')
change("byId('protocol').href='guides.html#'+key", "byId('protocol').href='/#work/research/'+key")
change("location.replace(id==='setup'?'install.html':'guides.html')", "location.replace('/#work/explore')")
(out/'experiment.js').write_text(source,encoding='utf8')
source = (site/'index.html').read_text(encoding='utf8')
change('href="style.css"', 'href="/experiment.css"')
change('href="index.html"', 'href="/"')
source = source[:source.index('<nav ')] + '<nav aria-label="Main"><a href="/">Observatory</a><a href="#projects">Experiments</a><a href="/findings">Findings</a><a href="/take-part">Take part</a></nav>\n' + source[source.index('<a class="github"'):]
change('<a href="install.html" class="btn clear">Get the lab <span>→</span></a>', '<a href="/#work/explore" class="btn clear">All studies →</a>')
source = source[:source.index('<a href="library.html"')] + '<a href="/#work/explore">Study library →</a></div></div>\n' + source[source.index('<div class="cards">'):]
source = source[:source.index('<section class="next">')] + '''<section id="replay" class="next"><div class="wrap">
<h2>Replay on desktop</h2><p>Save a .qwxrk project. In the desktop lab, choose Research → Open .qwxrk → Replay locally.
Compare the result with your browser calculation. The desktop lab is a free public beta. <a href="/findings#desktop">Get it here</a>.</p>
<a href="/">Return to the Observatory →</a></div></section></main>
''' + source[source.index('<dialog '):]
change('Read full protocol →','Open study notebook →')
change('<a id="how" href="install.html#replay">How to replay →</a>', '<button id="how" type="button" aria-expanded="false">How to replay →</button>')
change('</div></dialog>', '''</div><p id="handoff" hidden>Save your .qwxrk file, then choose Research → Open .qwxrk → Replay locally in the desktop lab. The download contains your settings and result. It stays on your device.</p></dialog>''')
change('<script src="studies.js"></script><script src="app.js"></script>', '''<script src="/inputs.js"></script><script src="/experiment.js"></script>
<script>
const how=document.getElementById('how'),handoff=document.getElementById('handoff')
how.onclick=()=>{handoff.hidden=!handoff.hidden;how.setAttribute('aria-expanded',String(!handoff.hidden))}
</script>''')
if re.search(r'\.zip|href="[^"]+\.html',source):
    raise ValueError('Unexpected public download or offline navigation link')
(out/'experiments.html').write_text(source,encoding='utf8')
community.build(out, source)
(out/'studies.json').write_text(json.dumps(studies, ensure_ascii=False), encoding='utf8')
(out/'observatory.js').write_bytes((base/'observatory.js').read_bytes())
for name in assets:
    source = (base.parent / name).read_text(encoding='utf8')
    if name == 'index.html':
        change('<script src="/project_guide.js"></script><script src="/projects.js"></script>',
               '<script src="/observatory.js"></script>')
        source = re.sub(r'<a href="(?:http://127\.0\.0\.1:[^"]+|/thermal|/trials.html|/replication)"[^>]*>.*?</a>', '', source)
        start = source.index("<script>\n(()=>{\n const panel=document.getElementById('historyPanel')")
        source = source[:start] + source[source.index('<script id=revisitModels>', start):]
        change('<article id=spectral>', '<article id=spectral hidden>')
        source = source.replace('</style>', '#voxelToggle,#goals,#sweep,#surveyToggle,#rebuild,#export,#metrics button[id^=btn],.benchBox{display:none!important}</style>', 1)
        change('in your qwxrk lab data folder', 'in this browser')
        change("$('online').textContent=state.workers.length", "$('online').textContent='Live · '+state.workers.length")
        change("refresh();setInterval(refresh,2500)", """async function pollLab(){
 if(!document.hidden)await refresh()
 setTimeout(pollLab,2500)
}
pollLab()""")
    if name == 'citizen.js':
        change(' spectral(false)', '')
        source = source[:source.index(' async function send(')] + """ function saveReview(id){
   delete saving[id]
   try{localStorage.setItem(storage,JSON.stringify(reviews));$('reviewSaved').textContent='Saved in this browser.'}
   catch{$('reviewSaved').textContent='Browser storage unavailable.'}
 }
 try{reviews=JSON.parse(localStorage.getItem(storage)||'{}')}catch{}
 load();setInterval(load,30000)
})()
"""
    if name == 'workshop.js':
        change('  setTimeout(check)', '  // Model Bench stays local.')
        change("   gallery=fresh", """   try{fresh.favorites=JSON.parse(localStorage.getItem('lab-stars')||'[]')}catch{}
   gallery=fresh""")
        change("    try{await post('/favorite',{seed:r.seed,index:r.index,on})}catch(e){$('galleryNote').textContent=e.message;return}", "")
        change("    if(on)gallery.favorites.push([r.seed,r.index])", """    if(on)gallery.favorites.push([r.seed,r.index])
    try{localStorage.setItem('lab-stars',JSON.stringify(gallery.favorites))}catch{}""")
        change(" if(pages[location.hash.slice(1)])", """ setInterval(()=>{if(tab==='gallery'&&!document.hidden)openGallery()},60000)
 if(pages[location.hash.slice(1)]==='gallery')""")
    (out / name).write_text(source, encoding='utf8')
