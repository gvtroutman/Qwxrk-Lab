/* One question per step. Answers stay in this tab until the visitor copies or shares them. */
(()=>{
 const $=id=>document.getElementById(id)
 const names=['Choose','Predict','Calculate','Decide','Share']
 const store='qwxrk.takepart.1'
 const verdicts={pass:'It passes the rule',fail:'It fails the rule',unsure:'I can’t tell'}
 const fresh=id=>({id,step:0,reached:0,prediction:'',answer:'',tries:0,solved:false,shown:false,verdict:'',note:''})
 let s=fresh(checks[0].id)
 try{
  const old=JSON.parse(sessionStorage.getItem(store))
  if(old&&checks.some(c=>c.id===old.id)&&names[old.step])s={...s,...old}
 }catch{}
 const linked=location.hash.slice(1)
 if(checks.some(c=>c.id===linked)&&linked!==s.id)s=fresh(linked)
 const study=()=>checks.find(c=>c.id===s.id)
 const known=()=>s.solved||s.shown

 function el(tag,text,parent,props={}){
  const node=document.createElement(tag)
  if(text!==undefined)node.textContent=text
  Object.assign(node,props)
  parent?.append(node)
  return node
 }
 function save(){try{sessionStorage.setItem(store,JSON.stringify(s))}catch{}}
 function go(step){
  s.step=step
  s.reached=Math.max(s.reached,step)
  save()
  draw()
  const heading=$('stage').querySelector('h2')
  heading.tabIndex=-1
  heading.focus({preventScroll:true})
  if($('steps').getBoundingClientRect().top<0)$('steps').scrollIntoView()
 }
 function choices(label,items,value,pick){
  const group=el('fieldset',undefined,$('stage'),{className:'choices'})
  el('legend',label,group,{className:'sr'})
  for(const [key,title,detail] of items){
   const row=el('label',undefined,group)
   const input=el('input',undefined,row,{type:'radio',name:'choice',value:key,checked:key===value})
   const text=el('span',undefined,row)
   el('b',title,text)
   if(detail)el('small',detail,text)
   input.onchange=()=>{pick(key);save();summary()}
  }
  return group
 }
 function buttons(next,ready){
  const row=el('div',undefined,$('stage'),{className:'actions'})
  if(s.step)el('button','← Back',row,{type:'button',className:'back',onclick:()=>go(s.step-1)})
  return el('button',next+' →',row,{type:'button',className:'btn',id:'next',disabled:!ready,onclick:()=>go(s.step+1)})
 }
 function table(c){
  const wrap=el('div',undefined,$('stage'),{className:'scroll'})
  const t=el('table',undefined,wrap)
  const head=el('tr',undefined,el('thead',undefined,t))
  for(const h of c.head)el('th',h,head,{scope:'col'})
  const body=el('tbody',undefined,t)
  c.table.forEach((r,i)=>{
   const row=el('tr',undefined,body,{className:i===c.hidden?'yours':''})
   r.forEach((v,j)=>el('td',i===c.hidden&&j===3&&!known()?'Your turn':v,row))
  })
 }
 const steps=[
  c=>{
   el('h2','Which question do you want to check?',$('stage'))
   el('p','Pick whichever interests you. You don’t need a background in any of them.',$('stage'))
   choices('Question',checks.map(x=>[x.id,x.title,x.field+' · '+x.blurb]),c.id,id=>{
    s=fresh(id)
    history.replaceState(null,'','#'+id)
    progress()
   })
   buttons('Next: make a prediction',true)
  },
  c=>{
   el('h2','What do you expect?',$('stage'))
   el('p',c.predict,$('stage'))
   el('p','Why ask first? Once you’ve seen the numbers, it’s hard to remember what you really expected.',$('stage'),{className:'why'})
   const group=choices('Prediction',c.options.map(o=>[o,o]),s.prediction,v=>{s.prediction=v;$('next').disabled=false})
   if(s.reached>1){
    group.disabled=true
    el('p','Locked, because you’ve already seen the numbers.',$('stage'))
   }
   buttons('Next: do the calculation',!!s.prediction)
  },
  c=>{
   el('h2',c.calculate,$('stage'))
   el('p','Working out one value yourself is a quick test of whether to trust the rest of our table.',$('stage'),{className:'why'})
   table(c)
   el('p',c.worked,$('stage'),{className:'worked'})
   const label=el('label',c.prompt,$('stage'),{className:'ask'})
   const line=el('span',undefined,label,{className:'line'})
   const input=el('input',undefined,line,{id:'answer',autocomplete:'off',value:s.answer,disabled:s.shown})
   if(c.unit)el('span',c.unit,line)
   const said=el('p','',$('stage'),{id:'said'})
   said.setAttribute('role','status')
   const show=el('button','Show me the answer',$('stage'),{type:'button',className:'back',id:'show',hidden:true})
   const next=buttons('Next: make your decision',known())
   function react(){
    const raw=s.answer.trim().replace(/[−–]/g,'-').replace(',','.').replace(/^\+/,'').replace(/\s*(%|points?|st|nd|rd|th)$/i,'')
    const n=raw===''?NaN:Number(raw)
    const near=x=>Math.abs(x-c.answer)<=c.tolerance+1e-9
    s.solved=!s.shown&&near(n)
    said.className='said'+(s.solved?' good':'')
    said.textContent=s.shown?'The answer is '+c.table[c.hidden][3]+'. '+c.help:
     s.solved?'That matches our table. We’ve filled in the row above.':
     !s.answer.trim()?c.help:
     !Number.isFinite(n)?'Enter a number, such as 12.3.':
     c.unit&&near(n*100)?'Nearly. Multiply by 100 to turn that into '+(c.unit==='%'?'a percentage.':'percentage points.'):
     'That doesn’t match ours yet. '+c.help
    // Later steps rely on a finished calculation.
    if(!known()&&s.reached>2){s.reached=2;progress()}
    show.hidden=known()||!s.tries
    next.disabled=!known()
    document.querySelector('.yours td:last-child').textContent=known()?c.table[c.hidden][3]:'Your turn'
    save()
    summary()
   }
   input.oninput=()=>{s.answer=input.value;react()}
   input.onchange=()=>{if(s.answer.trim()&&!s.solved){s.tries++;react()}}
   show.onclick=()=>{s.shown=true;input.disabled=true;react();next.focus()}
   react()
  },
  c=>{
   el('h2','Does the result pass?',$('stage'))
   el('p',c.rule+' We fixed this rule before running the comparison.',$('stage'))
   table(c)
   const box=el('div',undefined,null,{className:'reveal'})
   box.setAttribute('role','status')
   const reveal=()=>{
    box.replaceChildren()
    if(!s.verdict)return
    el('h3',s.verdict===c.verdict?'We reached the same decision.':'We decided differently.',box)
    for(const text of [c.because,c.twist,c.limit])el('p',text,box)
   }
   choices('Decision',Object.entries(verdicts),s.verdict,v=>{s.verdict=v;reveal();$('next').disabled=false})
   $('stage').append(box)
   reveal()
   const label=el('label','What did we miss, or what would you check next? (optional)',$('stage'),{className:'ask'})
   const note=el('textarea',undefined,label,{id:'note',rows:3,maxLength:500,value:s.note,placeholder:'For example: '+c.next})
   note.oninput=()=>{s.note=note.value;save()}
   buttons('Next: see your summary',!!s.verdict)
  },
  c=>{
   el('h2','Your check is ready',$('stage'))
   el('p','Send this to whoever invited you, or post it on GitHub. Disagreements help us most.',$('stage'))
   const text=report(c)
   el('pre',text,$('stage'),{id:'report'})
   const row=el('div',undefined,$('stage'),{className:'actions'})
   const copy=el('button','Copy summary',row,{type:'button',className:'btn',id:'copy'})
   copy.onclick=async()=>{
    try{await navigator.clipboard.writeText(text);copy.textContent='Copied'}
    catch{getSelection().selectAllChildren($('report'));copy.textContent='Selected. Press Ctrl+C or ⌘C'}
   }
   el('button','Download',row,{type:'button',className:'back',id:'download',onclick:()=>{
    const link=el('a',undefined,null,{href:URL.createObjectURL(new Blob([text],{type:'text/plain'})),download:c.id+'-check.txt'})
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),1000)
   }})
   el('a','Post on GitHub ↗',row,{id:'post',target:'_blank',rel:'noopener',
    href:issues+'?title='+encodeURIComponent('Outside check: '+c.title)+'&body='+encodeURIComponent(text)})
   el('p','GitHub opens with this text filled in. Your post will be public and show your username, so read it first.',$('stage'),{className:'fine'})
   el('p','This counts as recalculating our published numbers. An independent replication would need new measurements or a separate model.',$('stage'),{className:'why'})
   const end=el('div',undefined,$('stage'),{className:'actions'})
   el('button','← Back',end,{type:'button',className:'back',onclick:()=>go(3)})
   el('button','Check another finding',end,{type:'button',className:'back',id:'again',onclick:()=>{
    s=fresh(checks[(checks.indexOf(c)+1)%checks.length].id)
    history.replaceState(null,'','#'+s.id)
    go(0)
   }})
   el('a','See all findings →',end,{href:'/findings'})
  }
 ]
 function outcome(c){
  if(s.shown)return 'Used the shown answer'
  if(!s.solved)return ''
  return s.answer.trim()+(c.unit&&!/[%a-z]/i.test(s.answer)?(c.unit==='%'?'':' ')+c.unit:'')+', matches'
 }
 function report(c){
  return ['Outside check of a Qwxrk Lab finding','',
   'Question: '+c.title,
   'My prediction: '+s.prediction,
   'Calculation: '+outcome(c),
   'Rule: '+c.rule,
   'My decision: '+verdicts[s.verdict],
   'Recorded decision: '+verdicts[c.verdict],
   'What I would check next: '+(s.note.trim()||'Nothing added'),
   'Type of check: recalculated from the published table'].join('\n')
 }
 function summary(){
  const c=study()
  $('summary').replaceChildren()
  for(const [k,v] of [['Question',c.title],['Prediction',s.prediction],['Calculation',outcome(c)],['Decision',verdicts[s.verdict]]]){
   el('dt',k,$('summary'))
   el('dd',v||'Not yet',$('summary'),{className:v?'':'empty'})
  }
 }
 function progress(){
  $('steps').replaceChildren(...names.map((name,i)=>{
   const item=el('li')
   const open=i<=s.reached&&i!==s.step
   const node=el(open?'button':'span',name,item,open?{type:'button',onclick:()=>go(i)}:{})
   if(i===s.step)node.setAttribute('aria-current','step')
   if(i<s.reached)item.className='done'
   return item
  }))
 }
 function draw(){
  progress()
  $('stage').replaceChildren()
  steps[s.step](study())
  summary()
 }
 addEventListener('hashchange',()=>{
  const id=location.hash.slice(1)
  if(id!==s.id&&checks.some(c=>c.id===id)){s=fresh(id);go(0)}
 })
 draw()
})()
