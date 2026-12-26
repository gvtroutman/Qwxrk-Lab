/* Public workspace. Only a visitor's explicit saves go to browser storage. */
window.publicLab=(()=>{
 const key='qwxrk.observatory.notes.1'
 let notes={},selected='',drafts=new Map()
 try{notes=JSON.parse(localStorage.getItem(key)||'{}')||{}}catch{}
 const hints={
  home:'Qwxrk Lab is an R&D foundation. Explore our studies and follow live experiments.',
  explore:'Search the Observatory by question, topic or method.',
  research:'Read the public study notebook. Try interactive studies in your browser or use the desktop lab for your own data.',
  analyze:'Review recorded results. Viewing these findings does not run a new experiment.',
  notebook:'Save observations in this browser. Anyone using this browser profile can see them.',
  publish:'Review your notes and download a copy. Nothing is posted online.'
 }
 const stages=['research','analyze','notebook','publish']
 const path=view=>'#work/'+view+(stages.includes(view)&&selected?'/'+selected:'')
 function route(hash){
  const [,view,id]=hash.split('/')
  if(stages.includes(view))selected=id||selected
  return Object.hasOwn(hints,view)?view:'home'
 }
 function evidence(e){
  if(e.group==='Astronomy')return 'TESS observations'
  if(e.group==='Geometry')return 'Exact calculation'
  if(e.group==='Field trials')return 'Synthetic measurements'
  return 'Simulation'
 }
 function finding({plugin,expected:r}){
  switch(plugin){
   case 'rain@1':return (r.capture_basis_points/100).toFixed(2)+'% of modeled rainfall reached the center outlets.'
   case 'transit@1':return 'Median dip of '+r.depth_hundredths_ppm/100+' ppm across '+r.inside_bins+' central bins.'
   case 'grid@1':return r.points+' points, '+r.triples+' collinear triples. '+(r.solved?'The arrangement meets both conditions.':'The target is 12 points with no collinear triples.')
   case 'cubes@1':return 'Exposed faces: '+r.A.area+' and '+r.B.area+'. Volumes: '+r.A.volume+' and '+r.B.volume+' unit cubes.'
   case 'simulation@1':return r.hits+' of '+r.count+' candidates met the threshold in this seeded sample.'
   case 'paired@1':return 'Mean B minus A was '+r.mean_change+' '+r.unit+' across '+r.pairs+' pairs. B was higher in '+r.higher+'.'
   case 'forecast@1':return 'Median difference '+r.primary.difference+' ppm. The bootstrap range ('+r.matched.percentiles.join(' to ')+' ppm) includes zero.'
   case 'sector@1':return 'Sector 4 median dip '+r[4].predicted.median_ppm+' ppm compared with '+r[4].control.median_ppm+' ppm at the shifted times.'
   case 'holdout@1':return 'Insufficient coverage. '+r.eligible+' of the three required cycles could be ranked in Sector 11.'
   case 'catchment@1':return 'The model tested '+r.candidates+' layouts and selected inward rows '+r.inward_rows_from_top.join(', ')+'.'
   case 'ribs@1':return 'Modeled gain per volume changed from '+r['0.08'].gain_pct+'% to '+r['0.24'].gain_pct+'% as conductance increased.'
  }
 }
 const experiments=[
  ['transit','Measure a star’s dip','Adjust the TESS time window','M1 8L10 7 19 10 30 7 38 12 44 30 53 34 61 30 67 12 76 7 85 9 99 7'],
  ['rain','Route the rain','Test a channel capacity','M5 4l26 17v14M22 4l9 8 12 12v11M39 4l11 10v21M61 4L50 14M78 4l-9 8-12 12v11M95 4L69 21v14'],
  ['grid','Avoid three in a line','Place points on a 6 × 6 grid','M20 5h1m25 0h1m25 0h1M32 17h1m25 0h1m25 0h1M20 30h1m37 0h1m13 0h1']
 ]
 function launch(key){location.assign('/experiments#'+key)}
 function entrance(tile){
  if($('browserStudies'))return
  $('workHome').querySelector('.feature').insertAdjacentHTML('afterend',
   '<div class="row"><h2>Experiment in your browser</h2><a href="/experiments">View all →</a></div><div class="tiles" id="browserStudies"></div><p>Save a .qwxrk file to replay your result in the desktop lab. <a href="/experiments#replay">How to replay →</a></p>')
  for(const [key,title,description,d] of experiments){
   const card=tile({rain:'Water',grid:'Geometry',transit:'Astronomy'}[key],title,description+' →',()=>launch(key))
   card.id='run-'+key
   card.firstChild.insertAdjacentHTML('afterend','<svg width="100%" height="62" viewBox="0 0 100 40" aria-hidden="true"><path d="'+d+'" stroke="#b7a7ff" stroke-width="'+(key==='grid'?5:1.7)+'" stroke-linecap="round" fill="none"/></svg>')
   $('browserStudies').append(card)
  }
  $('browserStudies').nextElementSibling.insertAdjacentHTML('afterend','<div class="row"><h2>Check our work</h2><a href="/findings">All findings →</a></div><div class="tiles" id="takePart"></div>')
  $('takePart').append(
   tile('Take part','Check a finding yourself','Work out one number and decide if we got it right. About 10 minutes →',()=>location.assign('/take-part')),
   tile('Findings','See what we know so far','Results sorted by evidence, including the ones that failed →',()=>location.assign('/findings')))
  $('workExplore').insertAdjacentHTML('afterbegin','<div class="tools"><a href="/experiments">Run a browser experiment →</a><button id="interactiveOnly">Show interactive studies</button></div>')
  $('interactiveOnly').onclick=()=>{
   $('studyGroup').value=''
   $('searchStudies').value=$('searchStudies').value==='interactive'?'':'interactive'
   $('searchStudies').dispatchEvent(new Event('input'))
  }
  $('searchStudies').addEventListener('input',()=>{
   $('interactiveOnly').textContent=$('searchStudies').value==='interactive'?'Show all studies':'Show interactive studies'
  })
 }
 const open=entry=>{selected=entry.key;window.labSpace.go('research')}
 $('wGuide').textContent='Explore studies'
 $('wGuide').onclick=()=>window.labSpace.go('explore')
 $('wProject').textContent='Inspect cube study'
 $('wProject').onclick=()=>open({key:'cubes'})
 function render(view,list,go,preview,tile){
  entrance(tile)
  document.title='qwxrk lab · Observatory'
  const host=$('portableLab')
  host.replaceChildren()
  host.removeAttribute('aria-labelledby')
  host.hidden=['home','explore'].includes(view)
  $('workContext').hidden=true
  $('workHint').textContent=hints[view]
  $('workNew').textContent='Browse studies'
  $('workNew').hidden=view==='explore'
  $('workNew').onclick=()=>go('explore')
  const recent=list.filter(e=>notes[e.key]).sort((a,b)=>notes[b.key].date.localeCompare(notes[a.key].date))
  $('recentWork').replaceChildren(...recent.slice(0,3).map(e=>tile(e.group,e.question,'Open notes →',()=>{selected=e.key;go('notebook')})))
  if(!recent.length)$('recentWork').append(tile('Notebook','Keep a research note','Choose a study and save an observation in this browser. →',()=>go('notebook')))
  if(host.hidden)return
  const add=(tag,text,parent=host)=>{
   const el=document.createElement(tag)
   el.textContent=text
   parent.append(el)
   return el
  }
  if(!list.length){add('p','Loading studies…');return}
  const match=list.find(e=>e.key===selected)
  if(selected&&!match){
   selected=''
   add('p','This study is unavailable. Choose a study from Explore.')
   add('button','Explore studies').onclick=()=>go('explore')
   return
  }
  const study=match||recent[0]||list.find(e=>e.key==='forecast')||list[0]
  selected=study.key
  document.title=study.question+' · qwxrk lab'
  if(location.hash!==path(view))history.replaceState(null,'',path(view))
  const select=add('select','')
  select.style.cssText='max-width:100%;width:100%;padding:12px;background:#15161d;color:white;border:1px solid #55516a;border-radius:9px'
  select.setAttribute('aria-label','Study')
  for(const e of list)select.add(new Option((notes[e.key]?'• ':'')+e.group+' / '+e.question,e.key))
  select.value=selected
  select.onchange=()=>{selected=select.value;go(view)}
  add('p',evidence(study)+' · '+study.key).className='kicker'
  add('h2',study.question)
  const tools=document.createElement('div')
  tools.className='tools'
  const action=(title,fn)=>add('button',title,tools).onclick=fn
  const read=()=>drafts.get(study.key)??notes[study.key]?.text??''
  const section=(name,body)=>{add('strong',name);add('p',body)}
  if(view==='research'||view==='analyze'){
   if(study.interactive)action('Run in browser →',()=>launch(study.key))
   const share=add('button','Copy public study link')
   share.id='copyStudy'
   share.onclick=async()=>{
    const link=location.origin+'/#work/research/'+study.key
    try{await navigator.clipboard.writeText(link);share.textContent='Study link copied'}
    catch{
     const input=$('publicLink')||add('input','')
     input.id='publicLink'
     input.style.cssText=select.style.cssText
     input.value=link
     input.readOnly=true
     input.setAttribute('aria-label','Public link')
     input.select()
    }
   }
  }
  if(view==='research'){
   section('Prediction',study.hypothesis)
   section('Method',study.method)
   action('View recorded result →',()=>go('analyze'))
  }
  if(view==='analyze'){
   const r=study.expected
   if(study.key==='forecast'){
    const chart=add('div','')
    chart.id='phaseChartPublic'
    chart.style.maxWidth='510px'
    preview(r,chart)
    section('TESS observations','Median difference '+r.primary.difference+' ppm. The bootstrap range ('+r.matched.percentiles.join(' to ')+' ppm) includes zero.')
   }else section('Recorded finding',finding(study))
   const detail=add('details','')
   detail.open=false
   add('summary','Recorded calculation',detail)
   add('pre',JSON.stringify(r,null,2),detail).style.whiteSpace='pre-wrap'
   action('Write observation →',()=>go('notebook'))
  }
  if(view==='notebook'){
   const input=add('textarea','')
   input.style.cssText=select.style.cssText+';box-sizing:border-box;resize:vertical'
   input.rows=7
   input.maxLength=4000
   input.placeholder='What did you notice? What would you check next?'
   input.setAttribute('aria-label','Observation')
   input.value=read()
   const status=add('p','')
   status.setAttribute('role','status')
   input.oninput=()=>{drafts.set(study.key,input.value);status.textContent='Unsaved draft in this tab.'}
   action('Save in browser',()=>{
    const next={...notes}
    if(input.value.trim())next[study.key]={text:input.value,date:new Date().toISOString()}
    else delete next[study.key]
    try{
     localStorage.setItem(key,JSON.stringify(next));notes=next;drafts.delete(study.key)
     status.textContent=input.value.trim()?'Saved in this browser.':'Note cleared.'
    }catch{status.textContent='Storage unavailable. Download your draft from Publish.'}
   })
   action('Prepare download',()=>go('publish'))
  }
  if(view==='publish'){
   section('Observation',read()||'No observation added yet.')
   action('Edit note',()=>go('notebook'))
   action('Download study notes',()=>{
    const text=[study.question,study.hypothesis,study.method,study.sources,'Recorded result',JSON.stringify(study.expected,null,2),'Personal observation',read()].join('\n\n')
    const link=document.createElement('a')
    link.href=URL.createObjectURL(new Blob([text],{type:'text/plain'}))
    link.download=study.key+'-notes.txt'
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),1000)
   })
  }
  if(view==='research'||view==='analyze'){
   if(view==='research')section('Recorded finding',finding(study))
   section('Replay check','The desktop engine matched this recorded result on the original inputs when the site was built. Independent confirmation requires separate evidence.')
   if(study.notes)section('Study notes and limits',study.notes)
   if(study.interactive)host.insertBefore(tools,host.querySelector('#copyStudy'))
  }
  section('Source',study.sources||'qwxrk lab example')
  if(!tools.parentNode)host.append(tools)
  tools.firstChild.className='forward'
 }
 return {open,render,path,route,evidence}
})()
