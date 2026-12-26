'use strict'
const tasks = {
 rain:['Water collection','Save a modified simulation','Use the browser rain experiment. Set channel capacity to 10 and save a project another researcher can replay. Stop the timer at the first save.','index.html'],
 transit:['Astronomy','Save a new brightness estimate','Use the browser astronomy experiment. Measure the dip with a 30-minute half-window and save your project. Stop at the first save.','index.html'],
 grid:['Mathematics','Save a changed grid','Find the grid experiment, add a point that creates a straight triple and save the changed layout. Stop at the first save.','index.html'],
 install:['Desktop setup','Install and replay','With 64-bit Python 3.12 ready, install the desktop lab in a fresh folder and replay the bundled cubes.qwxrk example. Stop when you see the replay status. Initial setup needs internet access.','install.html'],
 thermal:['Thermal engineering','Review a claim','Find the thermal study. Identify a setting where fins hurt performance and one reason the model cannot predict measured watts. Stop when you can explain both.','studies.html'],
 plugin:['Plugin development','Build a plugin','Start with the installed desktop lab and its configured Python environment. Create a range plugin, change the example values and expected answer, check it and replay the resulting project. Only run trusted code.','developers.html'],
 notebook:['Research notebook','Test a site exclusion','With the desktop running, compare the paired field trial with the Lake-only result. Save your interpretation as a notebook conclusion. Stop when you can reopen it.','library.html']
}
const el = id=>document.getElementById(id)
const form = el('pilotForm')
let started, interval, seconds
for(const [key,[label]] of Object.entries(tasks))el('track').add(new Option(label,key))
function describe(){
 const [,title,brief,url]=tasks[el('track').value]
 el('taskTitle').textContent=title
 el('brief').textContent=brief
 el('begin').href=url
}
const requested=location.hash.slice(1)
if(Object.hasOwn(tasks,requested))el('track').value=requested
el('track').onchange=describe
describe()
function tick(){
 seconds=Math.max(0,Math.round((performance.now()-started)/1000))
 el('elapsed').textContent=[Math.floor(seconds/60),seconds%60].map(n=>String(n).padStart(2,'0')).join(':')
}
el('begin').onclick=()=>{
 if(started!==undefined)return
 started=performance.now()
 el('track').disabled=true
 el('begin').textContent='Reopen task ↗'
 el('end').disabled=false
 el('timing').textContent='Timing your attempt. Return here to stop the timer.'
 interval=setInterval(tick,500)
}
el('end').onclick=()=>{
 clearInterval(interval)
 tick()
 el('end').disabled=true
 el('preview').disabled=false
 el('timing').textContent='Timer stopped. Record the outcome below.'
 el('outcome').focus()
}
form.oninput=()=>{el('result').hidden=true;el('summary').textContent=''}
form.onsubmit=event=>{
 event.preventDefault()
 if(el('preview').disabled)return
 const data={format:'qwxrk-pilot/1',version:document.querySelector('#pilotKit .tag').textContent.split(' · ')[1],seconds}
 for(const key of ['track','visit','system','outcome','friction','intent'])data[key]=el(key).value
 el('summary').textContent=JSON.stringify(data,null,2)
 el('result').hidden=false
 el('result').scrollIntoView({block:'nearest'})
}
el('download').onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([el('summary').textContent],{type:'application/json'}))
 a.download='qwxrk-'+el('track').value+'-'+el('visit').value+'.json'
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
