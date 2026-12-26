// Six destinations share one editor, notebook and evidence journal.
;(()=>{
 const titles={home:'Home',explore:'Explore',research:'Research',analyze:'Analyze',notebook:'Notebook',publish:'Publish'}
 const hints={
  home:'Start a study or pick up where you left off.',
  explore:'Search the experiment library. Inspect a recorded project before running it.',
  research:'Choose a method, review the inputs and run the experiment locally.',
  analyze:'Compare the calculation with its prediction and inspect the evidence.',
  notebook:'Resume a saved study, record observations and plan follow-up experiments.',
  publish:'Prepare files for review. All downloads stay local until you share them.'
 }
 const icons=[
  'M3 10 12 3l9 7v10h-6v-6H9v6H3Z',
  'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
  'M8 3h8m-6 0v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M7 15h10',
  'M3 3v18h18M8 16v-4m5 4V6m5 10V9',
  'M5 3h15v18H5zM9 3v18m3-13h5m-5 4h4M3 7h3m-3 5h3m-3 5h3',
  'M12 15V3m-5 5 5-5 5 5M4 13v7h16v-7'
 ]
 const nav=document.querySelector('#sidebar nav')
 const stage=document.createElement('div')
 stage.id='workStage'
 stage.hidden=true
 stage.setAttribute('role','main')
 $('welcome').after(stage)
 const host=$('portableLab'),anchor=document.createComment('project editor')
 host.before(anchor)
 const routes=Object.keys(titles)
 nav.querySelector('.sectionLabel').textContent='Tools'
 nav.insertAdjacentHTML('afterbegin','<div class="sectionLabel">Workspace</div>'+routes.map((key,i)=>
  `<a href="#work/${key}" data-space-link="${key}"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[i]}"/></svg>${titles[key]}</a>`).join(''))
 const links=[...nav.querySelectorAll('[data-space-link]')]
 $('crumb').after(Object.assign(document.createElement('button'),{id:'commandKey',textContent:'Find  ·  Ctrl K',title:'Find a destination or experiment'}))
 stage.innerHTML=`<style>
 body[data-space] main,body[data-space] #export,body[data-space] #welcome{display:none!important}
 body[data-space] nav .active{background:transparent;color:#b0b3c2}
 nav a[aria-current=page]{background:#30284a;color:#d3c7ff}
 #workStage{max-width:1210px;margin:auto;padding:clamp(22px,4vw,52px) var(--space) 80px;overflow-wrap:anywhere}
 #workStage h1{font-size:clamp(30px,3vw,42px);outline:0}
 #workStage p{line-height:1.6;color:#b2b6c6}
 #workStage h2{font-size:20px}
 #workStage button,#commandKey{min-height:38px}
 #workStage button.primary,#workStage .forward{background:#c4b5ff;color:#1c1631;border-color:transparent}
 #workStage button.primary:hover,#workStage .forward:hover{background:#ddd4ff}
 #workStage .tools{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:18px 0}
 #workStage .tools:empty{display:none}
 #workStage .kicker{font-size:11px;text-transform:uppercase;letter-spacing:.13em;color:#a7ebdc;font-weight:650}
 #workStage .feature{border:1px solid #454063;border-radius:18px;background:radial-gradient(ellipse at 85% 20%,#34304f,transparent 68%),#191a26;display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:28px;padding:clamp(20px,3vw,38px);margin:26px 0}
 #workStage .feature h2{font-size:clamp(24px,2.5vw,34px);line-height:1.16;margin:14px 0}
 #workStage .feature p{color:#cfcede;max-width:50ch}
 #workStage .feature svg{display:block;width:100%;height:auto}
 #workStage .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:12px;margin:14px 0 26px}
 #workStage .tile{display:flex;align-items:start;flex-direction:column;text-align:left;justify-content:flex-start;gap:10px;padding:19px;background:#191a22;border:1px solid #343645;border-radius:14px;min-width:0}
 #workStage .tile:hover{border-color:#a492ee;background:#242333}
 #workStage .tile strong{color:#f1effa;font-size:16px;line-height:1.4}
 #workStage .tile small{color:#b0afc8;margin-top:auto}
 #workStage .tools input,#workStage .tools select,#quickFind input{background:#15161d;border:1px solid #494a5b;border-radius:9px;padding:12px;color:#fff;font:inherit;max-width:100%}
 #searchStudies{flex:1;min-width:min(100%,230px)}
 #workStage #portableLab{margin:18px 0;padding:clamp(14px,2vw,24px);min-width:0}
 #workStage #portableLab :is(input,textarea,select){font-size:15px}
 #workStage #portableLab label{font-size:14px}
 #workStage #portableLab summary{cursor:pointer;color:#d3c5ff;padding:10px 0}
 #workStage #pShelf{margin-bottom:12px}
 #workStage #pBook,#workStage #pEvidence{margin-top:0;padding-top:0;border:0}
 #workStage #pStatus:empty{display:none}
 #workStage #pStatus.warn{color:#ffd098}
 #workStage #pFinding{font-size:19px;color:#f2efff}
 #phaseChart svg{display:block;width:min(100%,510px);margin:auto}
 #workStage:not([data-view=analyze]) :is(#phaseChart,#runDetails){display:none}
 #workStage #pOutput{max-height:320px}
 #workStage #pForm{margin-top:15px}
 #workStage #pCollection{display:none}
 #workStage:not([data-view=research]) :is(#pSetup,#pAdvanced,#pForm),
 #workStage:not([data-view=notebook]) :is(#pJournal,#pShelf),
 #workStage:not([data-view=publish]) #pExports,
 #workStage:not([data-view=analyze]) :is(#pAdvice,#pFinding,#pOutput,#pPaired,#pDecision),
 #workStage:not([data-view=publish],[data-view=analyze]) #pEvidence,
 #workStage:not([data-view=notebook],[data-view=publish]) #pBook,
 #workStage:is([data-view=home],[data-view=explore]) #portableLab:has(#pStatus:empty){display:none}
 #workStage:is([data-view=home],[data-view=explore]) #portableLab:has(#pStatus:not(.warn)){display:none}
 #workStage #pTimeline pre,#workStage #portableLab pre{overflow:auto;max-width:100%}
 #workStage #pSetup>div:first-child,#workStage #pSetup>p{display:none}
 #workStage .context{background:#1b1d25;padding:16px 18px;border-radius:12px;border:1px solid #343540}
 #workStage .context p{margin:6px 0}
 #quickFind{width:min(540px,94vw);padding:18px;border:1px solid #55516a;border-radius:16px;background:#1a1924;color:white}
 #quickFind::backdrop{background:#05060bc9}
 #quickFind input{width:100%;margin:12px 0}
 #commands{max-height:50vh;overflow:auto}
 #commands button{width:100%;justify-content:flex-start;text-align:left;background:transparent;border:0;padding:12px}
 #commands button:is(:hover,:focus){background:#353048;outline-offset:-2px}
 @media(max-width:760px){#workStage .feature{grid-template-columns:1fr;gap:16px}#workStage .feature svg{max-height:185px}#commandKey{font-size:12px;padding:5px 8px}body:not([data-space]) #commandKey{display:none}}
 </style>
 <div class="row"><h1 id="workTitle" tabindex="-1"></h1><button class="forward" id="workNew">+ New project</button></div>
 <p id="workHint"></p>
 <div id="workHome">
  <div id="openWork" class="context" hidden>
   <div class="kicker">Open in this tab</div>
   <p id="openQuestion"></p>
   <p id="openProgress" role="status"></p>
   <div class="tools">
    <button id="returnProject" data-go="research">Continue project</button>
    <button id="returnResult" data-go="analyze">View result</button>
    <button id="returnBook" data-go="notebook">Open notebook</button>
   </div>
  </div>
  <div class="feature">
   <div><div class="kicker">Featured study &nbsp; / &nbsp; NASA TESS</div>
    <h2>Would the dip return six months later?</h2>
    <p>Check a prediction against three observed cycles of π Mensae. Find out why the missing fourth cycle matters.</p>
    <button id="tryForecast" class="forward" disabled>Inspect the forecast →</button>
   </div>
   <div id="skyPreview"></div>
  </div>
  <div class="row"><h2>Recent notebooks</h2><button data-go="notebook">View all →</button></div>
  <div id="recentWork" class="tiles"></div>
  <div class="tools"><button data-go="explore">Explore experiments</button><button id="firstLesson">First experiment · Compare shapes</button><button id="workOverview">Running labs →</button></div>
 </div>
 <div id="workExplore" hidden>
 <div class="tools"><input id="searchStudies" type="search" placeholder="Search questions, methods or topics" aria-label="Search experiments"><select id="studyGroup" aria-label="Discipline"><option value="">All disciplines</option></select></div>
 <p id="foundStudies" role="status">Loading experiments…</p><div id="studyTiles" class="tiles"></div>
 </div>
 <div class="context" id="workContext" hidden><strong id="workQuestion"></strong><p id="workState"></p><div id="workActions" class="tools"></div></div>
 <div id="editorSlot"></div>
 <div class="tools" id="workNext"></div>`
 document.body.insertAdjacentHTML('beforeend',`<dialog id="quickFind" aria-label="Find in qwxrk lab"><div class="row"><strong>Go to a workspace or experiment</strong><button id="closeFind">Close</button></div><input type="search" id="queryWork" aria-label="Find" placeholder="Type to find…"><div id="commands"></div></dialog>`)


 const chart=document.createElement('div'),details=document.createElement('details')
 chart.id='phaseChart'
 details.id='runDetails'
 details.hidden=true
 details.innerHTML='<summary>Calculation details</summary><pre></pre>'
 $('editorSlot').before(chart)
 $('editorSlot').after(details)
 let current='',catalog=[],last=null
 const label=()=>titles[current]||''
 function go(key,push=true){
  if(!routes.includes(key))return
  if(!$('welcome').hidden)$('overview').click()
  $('shade').click()
  const path=window.publicLab?.path(key)||'#work/'+key
  if(push&&location.hash!==path)history.pushState(null,'',path)
  current=key
  document.body.dataset.space=stage.dataset.view=key
  stage.hidden=false
  if(host.parentNode!==$('editorSlot'))$('editorSlot').append(host)
  for(const a of links){
   if(a.dataset.spaceLink===key)a.setAttribute('aria-current','page')
   else a.removeAttribute('aria-current')
  }
  $('locationName').textContent=$('workTitle').textContent=label()
  $('workHint').textContent=hints[key]
  $('workHome').hidden=key!=='home'
  $('workExplore').hidden=key!=='explore'
  $('workNew').hidden=key==='research'
  sync()
  window.scrollTo(0,0)
  $('workTitle').focus({preventScroll:true})
 }
 function leave(){
  if(!current)return
  current=''
  delete document.body.dataset.space
  stage.hidden=true
  anchor.after(host)
  links.forEach(a=>a.removeAttribute('aria-current'))
  if(state)render()
 }
 function route(){
  const hash=location.hash.slice(1)
  if(!hash||hash==='work/home')go('home',false)
  else if(hash.startsWith('work/'))go(window.publicLab?.route(hash)||hash.slice(5),false)
  else leave()
 }
 nav.addEventListener('click',e=>{
  const a=e.target.closest('a,button')
  if(!a||a.target==='_blank')return
  if(a.dataset.spaceLink){
   e.preventDefault()
   go(a.dataset.spaceLink)
  }else leave()
 },true)
 $('controlLink').addEventListener('click',leave)
 window.addEventListener('hashchange',route)
 const button=(text,action)=>{
  const b=document.createElement('button')
  b.textContent=text
  b.onclick=action
  return b
 }
 function sync(){
  if(!current)return
  if(window.publicLab)return window.publicLab.render(current,catalog,go,preview,tile)
  const editing=!$('pForm').hidden, saved=!$('pBook').hidden, evidence=!$('pEvidence').hidden
  $('workNew').disabled=$('pGuide').disabled
  const box=$('workContext'),actions=$('workActions'),next=$('workNext')
  box.hidden=['home','explore','research'].includes(current)
  actions.replaceChildren();next.replaceChildren()
  $('workQuestion').textContent=editing?$('pQuestion').value:'No project selected'
  if(current==='home'){
   $('openWork').hidden=!editing
   $('openQuestion').textContent=$('pQuestion').value||'Untitled project'
   $('returnResult').hidden=!last
   $('returnBook').hidden=!saved
   $('openProgress').textContent=saved&&!$('pCycle').hidden?$('cProgress').textContent.split('\n')[0]:''
  }
  const add=(title,fn,target=actions)=>target.append(button(title,fn))
  const jump=(key,text,target)=>add(text||titles[key],()=>go(key),target)
  const save=()=>{if(editing&&!$('pSave').hidden)add($('pSave').textContent,()=>$('pSave').click())}
  const start=()=>{jump('research',editing?'Return to project':'Start a project');jump('explore','Browse studies')}
  let note=''
  if(current==='research'&&editing){
   if(last)jump('analyze','Analyze result →',next)
   if(saved)jump('notebook','Open notebook',next)
  }else if(current==='analyze'){
   if(last){
    note=last.status==='match'?'Replay matched the recorded result.':last.status==='mismatch'?'Replay differs. Inspect the recorded and observed results.':'Calculated locally.'
    save()
    jump('research','Inspect inputs')
    if(saved)jump('notebook','Add observation →')
    jump('publish','Prepare exports',next)
   }else{
    note=editing?'Run or replay this project to see results here.':'Choose a study to inspect its inputs before running it.'
    start()
   }
  }else if(current==='notebook'){
   note=saved?'Notes and runs are kept on this coordinator.':'Resume a notebook below or enable recording in Research and run a project.'
   if(!saved)start()
   else{jump('research','Review project');jump('publish','Prepare exports →')}
  }else if(current==='publish'){
   note=saved?'Exports use the last recorded run. Check every revision and note for private information.':'Record a run for notebook exports or resume a saved notebook.'
   save()
   if(!saved||!evidence)jump('notebook','Open notebooks')
   if(!saved)jump('research','Review project')
   if(evidence&&!$('pExchange').hidden)add('Exchange peer review',()=>{
    $('pExchange').open=true
    $('pExchange').scrollIntoView({block:'center'})
   })
  }
  $('workState').textContent=note
 }
 function tile(tag,title,description,action){
  const el=button('',action)
  el.className='tile'
  for(const [name,value] of [['span',tag],['strong',title],['small',description]]){
   const child=document.createElement(name)
   child.textContent=value
   if(name==='span')child.className='kicker'
   el.append(child)
  }
  return el
 }
 function recent(list){
  const area=$('recentWork')
  area.replaceChildren()
  if(!list.length)area.append(tile('First run','Create your first notebook','Record a project to save the inputs and results. →',()=>go('research')))
  for(const entry of list.slice(0,3)){
   area.append(tile(entry.created.slice(0,10),entry.title,'Resume notebook →',()=>{
    if($('pResume').disabled)return
    $('pBooks').value=entry.id
    $('pResume').click()
   }))
  }
 }
 function inspect(entry){
  if(window.publicLab)return window.publicLab.open(entry)
  if(!$('pOpen').disabled)window.inspectStudy(entry)
 }
 function source(plugin){
  const method=plugin.split('@')[0]
  if(['forecast','sector','transit'].includes(method))return 'TESS observations'
  if(['simulation','catchment','rain','ribs'].includes(method))return 'Simulation'
  if(method==='paired')return 'Paired data'
  return method
 }
 function filter(){
  const query=$('searchStudies').value.toLowerCase().trim(),group=$('studyGroup').value
  const found=catalog.filter(e=>(!group||e.group===group)&&e.search.includes(query))
  $('foundStudies').textContent=found.length?found.length+' of '+catalog.length+' experiments':'No results. Try another term or select all disciplines.'
  $('studyTiles').replaceChildren(...found.map(e=>tile(e.group,e.question,(window.publicLab?.evidence(e)||source(e.plugin))+(e.interactive?'  ·  Interactive →':'  ·  Inspect →'),()=>inspect(e))))
 }
 function preview(p,target=$('skyPreview')){
  const peak=Math.max(1,...p.phases.map(v=>Math.abs(v.median)))
  const predicted=p.primary.predicted
  const bars=p.phases.map(({median,step})=>{
   const h=Math.max(1,Math.abs(median)*76/peak)
   return `<rect x="${13+step*22}" y="${median>=0?102-h:102}" width="13" height="${h}" rx="2" fill="${step===0?'#8ce8cf':step===4?'#ffc194':'#b2a0f8'}"/>`
  }).join('')
  target.innerHTML=`<svg viewBox="0 0 374 216" role="img" aria-label="Sector 8 median dip depth by phase. Predicted phase median ${predicted} parts per million.">
  <path d="M8 36H366 M8 69H366 M8 135H366 M8 168H366" stroke="#ffffff18"/>
  <path d="M8 102H366" stroke="#9b98ae"/>${bars}
  <g font-size="12" fill="#c4bfd6"><text x="12" y="15" fill="#8ce8cf">${predicted} ppm</text><text x="12" y="191">Predicted</text><text x="100" y="191" fill="#ffc194">Control</text><text x="364" y="191" text-anchor="end">16 phase offsets</text></g></svg>`
 }
 $('searchStudies').oninput=$('studyGroup').onchange=filter
 if(!window.publicLab){
  const physical=document.createElement('button')
  physical.textContent='Physical experiments ↗'
  physical.onclick=()=>window.open('/physical','_blank','noopener')
  $('workOverview').before(physical)
  const board=document.createElement('a')
  board.href='/community.html'
  board.target='_blank'
  board.rel='noopener'
  board.textContent='Research questions and reproduction challenges ↗'
  $('workExplore').prepend(board)
 }
 $('workOverview').onclick=()=>$('overview').click()
 $('firstLesson').onclick=()=>$('startHere').click()
 $('workNew').onclick=()=>{go('research');$('pGuide').click()}
 stage.querySelectorAll('[data-go]').forEach(el=>el.onclick=()=>go(el.dataset.go))
 const dialog=$('quickFind')
 function search(){
  const q=$('queryWork').value.trim().toLowerCase()
  const results=$('commands')
  results.replaceChildren()
  const item=(title,action)=>results.append(button(title,()=>{dialog.close();action()}))
  for(const key of routes)if((titles[key]+' '+hints[key]).toLowerCase().includes(q))item(titles[key],()=>go(key))
  for(const entry of catalog)if(entry.search.includes(q))item(entry.group+' · '+entry.question,()=>{go('explore');inspect(entry)})
  if(!results.childElementCount)results.textContent='No matching destinations or studies.'
 }
 $('commandKey').onclick=()=>{
  $('queryWork').value=''
  search()
  dialog.showModal()
  $('queryWork').focus()
 }
 $('closeFind').onclick=()=>dialog.close()
 $('queryWork').oninput=search
 dialog.onkeydown=e=>{
  const items=[...$('commands').children],i=items.indexOf(document.activeElement)
  if(e.key==='Enter'&&i===-1&&e.target===$('queryWork'))items[0]?.click()
  if(['ArrowDown','ArrowUp'].includes(e.key)&&items.length){
   e.preventDefault()
   items[(i+(e.key==='ArrowDown'?1:i<0?0:-1)+items.length)%items.length].focus()
  }
 }
 document.addEventListener('keydown',e=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'&&!document.querySelector('dialog[open]')){
   e.preventDefault();$('commandKey').click()
  }
 })
 window.labSpace={label,go,sync,recent,clear(){
  last=null
  chart.replaceChildren()
  details.hidden=true
  details.lastElementChild.textContent=''
  sync()
 },result(info,project){
  chart.replaceChildren()
  details.open=false
  details.hidden=info.status!=='match'
  details.lastElementChild.textContent=details.hidden?'':$('pOutput').textContent
  if(project.plugin==='forecast@1'&&info.result?.matched){
   const r=info.result,[low,high]=r.matched.percentiles
   preview(r,chart)
   const caption=document.createElement('p')
   caption.textContent='TESS observations from cycles '+r.cycles.join(', ')+'. Predicted phase '+r.primary.predicted+' ppm, control '+r.primary.control+' ppm. The bootstrap range is '+low+' to '+high+' ppm.'+
    (low<=0&&high>=0?' It includes zero, so these observations are consistent with no difference.':'')
   chart.append(caption)
  }
  last=info
  if(current==='research')go('analyze')
  else sync()
 }}
 route()
 fetch(window.publicLab?'/studies.json':'/project-library').then(r=>r.json()).then(entries=>{
  catalog=entries.map(e=>{
   const p=window.publicLab?e:JSON.parse(e.file)
   return {...e,search:[e.question,e.group,e.plugin,source(e.plugin),p.method,p.sources,e.key,e.interactive?'interactive':'',window.publicLab?.evidence(e)].join(' ').toLowerCase()}
  })
  for(const group of new Set(catalog.map(e=>e.group)))$('studyGroup').add(new Option(group,group))
  const forecast=catalog.find(e=>e.plugin==='forecast@1')
  if(forecast){
   preview(window.publicLab?forecast.expected:JSON.parse(forecast.file).expected)
   $('tryForecast').disabled=false
   $('tryForecast').onclick=()=>inspect(forecast)
  }
  filter()
  if(window.publicLab)sync()
 }).catch(()=>{$('foundStudies').textContent='Library unavailable. Reload to retry.'})
})()
