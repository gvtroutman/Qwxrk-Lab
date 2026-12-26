'use strict'
const byId=id=>document.getElementById(id)
const svg=(content,w=440,h=200)=>'<svg aria-hidden="true" viewBox="0 0 '+w+' '+h+'">'+content+'</svg>'
function sun(){
 const canvas=byId('star'),ctx=canvas.getContext('2d')
 ctx.scale(2,2)
 let seed=31
 const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 const texture=Float32Array.from({length:65536},random)
 const mix=(a,b,f)=>a+(b-a)*f
 function noise(x,y){
  let i=Math.floor(x),j=Math.floor(y)
  const at=(a,b)=>texture[(a&255)+((b&255)<<8)]
  return mix(mix(at(i,j),at(i+1,j),x-i),mix(at(i,j+1),at(i+1,j+1),x-i),y-j)
 }
 for(let i=0;i<700;i++){
  ctx.fillStyle='rgba(247,244,236,'+(random()*.62)+')'
  const size=random()**5*1.8+.35
  ctx.fillRect(random()*550,random()*420,size,size)
 }
 const x=274,y=191,r=142
 const corona=ctx.createRadialGradient(x,y,r-4,x,y,231)
 for(const [k,c] of [[0,'#ffac60a0'],[.15,'#ff792e47'],[.57,'#ff6e2a0f'],[1,'#ff602100']])corona.addColorStop(k,c)
 ctx.fillStyle=corona;ctx.fillRect(0,0,550,460)
 const pixels=ctx.getImageData(0,0,1100,920)
 for(let j=80;j<685;j++)for(let i=246;i<850;i++){
  const u=(i/2-x)/r,v=(j/2-y)/r,d=Math.hypot(u,v)
  if(d>1.01)continue
  const z=Math.sqrt(Math.max(0,1-d*d)),a=u/(1+z)*230,b=v/(1+z)*230
  const s=noise(a*.12,b*.12),grain=noise(a*1.7+s*3,b*1.7+s*3)
  if(d>1+(grain-.5)*.012)continue
  const heat=.4*z+.20*s+.29*grain+.18*random()+.13*noise(a*.6,b*.6)-.12*u
  const n=4*(j*1100+i),p=pixels.data
  p[n]=190+125*heat;p[n+1]=43+191*heat;p[n+2]=12+105*heat*heat;p[n+3]=255
 }
 ctx.putImageData(pixels,0,0)
 const globe=ctx.createRadialGradient(327,205,7,327,205,53)
 globe.addColorStop(0,'#101618');globe.addColorStop(.90,'#151c1f');globe.addColorStop(.98,'#403038');globe.addColorStop(1,'#df8962')
 ctx.fillStyle=globe;ctx.beginPath();ctx.arc(327,205,53,0,Math.PI*2);ctx.fill()
}
function curve(points,w,h,mini=false){
 const coords=points.map(([t,v])=>[w*(t+5000)/10000,h*(1800-v)/6200])
 return '<polyline fill="none" stroke="currentColor" stroke-width="'+(mini?1.4:2)+'" points="'+coords.map(p=>p.join(',')).join(' ')+'"/>'+coords.map(([x,y])=>'<circle fill="currentColor" r="'+(mini?1.7:2.6)+'" cx="'+x+'" cy="'+y+'"/>').join('')
}
function rainMap(inputs){
 const {capacity,design}=inputs
 let flow=Array(13).fill(0),lines=''
 for(let y=0;y<10;y++){
  const next=Array(13).fill(0)
  flow.forEach((v,x)=>{
   const turn=design[y*13+x],to=Math.max(0,Math.min(12,x+turn))
   const amount=Math.min(capacity,v+1)*(turn ? .97 : .99)
   next[to]+=amount
   lines+='<path d="M'+(40+x*30)+' '+(10+y*17)+' l'+(to-x)*30+' 17" fill="none" stroke="currentColor" stroke-opacity="'+(v?'.88':'.32')+'" stroke-width="'+Math.min(10,1+Math.sqrt(amount)*1.45)+'"/>'
  })
  flow=next
 }
 const captured=flow[5]+flow[6]+flow[7]
 return {image:svg(lines+'<rect x="176" y="185" width="88" height="7" rx="3" fill="currentColor"/>'),score:Math.floor(captured/130*10000+.5)}
}
function conflicts(points){
 const bad=new Set()
 let count=0
 for(let i=0;i<points.length;i++)for(let j=0;j<i;j++)for(let k=0;k<j;k++){
  const [a,b,c]=[points[i],points[j],points[k]]
  if((b[0]-a[0])*(c[1]-a[1])===(b[1]-a[1])*(c[0]-a[0])){
   count++;for(const p of [a,b,c])bad.add(String(p))
  }
 }
 return {bad,count}
}
function dip({points,minutes}){
 const middle=values=>{
  const a=values.map(p=>p[1]).sort((a,b)=>a-b)
  return (a[Math.floor(a.length/2)]+a[Math.floor((a.length-1)/2)])/2
 }
 const inside=points.filter(([t])=>Math.abs(t)*60<=minutes*1000),outside=points.filter(([t])=>Math.abs(t)>=2000)
 return {depth_hundredths_ppm:10*(middle(outside)-middle(inside)),inside_bins:inside.length,baseline_bins:outside.length}
}
if(typeof document==='undefined'){
 module.exports={rainMap,conflicts,dip}
}else{
const dots=Array.from({length:36},(_,i)=>{
 const x=i%6,y=Math.floor(i/6),on=studies.grid.inputs.points.some(p=>p[0]===x&&p[1]===y)
 return '<circle cx="'+(100+48*x)+'" cy="'+(20+32*y)+'" r="'+(on?11:3.5)+'" fill="currentColor" opacity="'+(on?1:.4)+'"/>'
}).join('')
sun()
const bins=studies.transit.inputs.points
byId('trace').innerHTML='<g transform="translate(43 356)" color="#ffac98"><path d="M0 19H475" stroke="#b6aaa3" stroke-dasharray="3 5"/>'+curve(bins,475,72,true)+'</g>'
byId('dots').innerHTML=svg(dots)
byId('drops').innerHTML=rainMap(studies.rain.inputs).image
byId('light').innerHTML=svg('<path d="M0 59H440" stroke="#b6aaa3" stroke-dasharray="3 4"/>'+curve(bins,440,200))
const modal=document.querySelector('dialog')
let key,project
const plot=byId('plot'),control=byId('control')
function update(){
 const data=project.inputs
 let label,notes
 if(key==='grid'){
  const {bad,count}=conflicts(data.points),n=data.points.length
  for(const [i,button] of [...plot.querySelectorAll('button')].entries()){
   const pt=[i%6,Math.floor(i/6)]
   button.setAttribute('aria-pressed',data.points.some(p=>String(p)===String(pt)))
   button.setAttribute('aria-label','Column '+(i%6+1)+', row '+(Math.floor(i/6)+1)+(bad.has(String(pt))?', collinear':''))
   button.classList.toggle('bad',bad.has(String(pt)))
  }
  project.expected={points:n,triples:count,solved:n===12&&!count}
  label=n+' / 12 points · '+count+' collinear triples'
  notes=count?'The orange diamonds mark points in a straight triple. Try moving one.':n===12?'Solved. A thirteenth point would put three in one row. Can you find a different solution?':'Select a square to add or remove a point. Diagonals and shallow slopes count too.'
 }else if(key==='rain'){
  const r=rainMap(data)
  plot.innerHTML=r.image
  project.expected={capture_basis_points:r.score,rain_units:130}
  label=(r.score/100).toFixed(2)+'% captured'
  notes='Thicker paths carry more water. The bar marks the three collection outlets. The layout stays fixed. This is a simulation, not a field measurement.'
  byId('amount').textContent=data.capacity+' units'
 }else{
  const half=data.minutes/60*44
  plot.innerHTML=svg('<rect x="'+(220-half)+'" y="0" width="'+2*half+'" height="166" fill="#755048"/><path d="M0 48H440" stroke="#b6aaa3" stroke-dasharray="3 5"/>'+curve(data.points,440,166)+'<g fill="#dcd9d0" font-size="13"><text x="7" y="22">Flux offset (ppm)</text><text x="7" y="188">−5 h</text><text x="208" y="188">0 h</text><text x="398" y="188">+5 h</text></g>')
  project.expected=dip(data)
  label=(project.expected.depth_hundredths_ppm/100).toFixed(2)+' ppm dimmer'
  notes='The shaded window contains '+project.expected.inside_bins+' bins. Compare their median brightness with '+project.expected.baseline_bins+' bins at least two hours from center. Depth is measured in parts per million.'
  byId('amount').textContent='±'+data.minutes+' min'
 }
 byId('reading').textContent=label
 byId('explain').textContent=notes
}
function start(name){
 key=name;project=structuredClone(studies[key])
 const card=document.querySelector('.cards [data-open="'+key+'"]')
 byId('title').textContent=card.querySelector('h3').textContent
 byId('category').textContent=card.querySelector('small').textContent
 byId('question').textContent=project.question
 byId('notes').textContent=project.method+' '+project.notes+' '+({grid:'Try larger grids with the desktop no-three-in-line search.',rain:'Can the same layout outperform straight channels under equal measured flows?',transit:'Does the depth persist in another sector?'})[key]
 byId('source').hidden=key!=='transit'
 if(key==='transit')byId('source').href=project.sources.slice(project.sources.indexOf('https://'))
 byId('protocol').href='guides.html#'+key
 byId('method').open=false
 if(key==='grid'){
  control.replaceChildren()
  plot.innerHTML='<div class="board"></div>'
  for(let i=0;i<36;i++){
   const button=document.createElement('button'),pt=[i%6,Math.floor(i/6)]
   button.setAttribute('aria-label','Column '+(pt[0]+1)+', row '+(pt[1]+1))
   button.onclick=()=>{
    const points=project.inputs.points,index=points.findIndex(p=>String(p)===String(pt))
    if(index>=0)points.splice(index,1)
    else if(points.length<12)points.push(pt)
    else {byId('explain').textContent='Remove one point before adding another.';return}
    update()
   }
   plot.firstChild.append(button)
  }
 }else{
  const rain=key==='rain',field=rain?'capacity':'minutes'
  control.innerHTML='<label for="tune">'+(rain?'Channel capacity':'Time from center')+'<output id="amount"></output></label><input type="range" id="tune">'
  const slider=byId('tune')
  slider.min=rain?5:20;slider.max=rain?50:110;slider.value=project.inputs[field]
  slider.oninput=()=>{project.inputs[field]=Number(slider.value);update()}
 }
 update()
 modal.scrollTop=0
}
function route(){
 const id=location.hash.slice(1)
 if(id==='setup'||id==='guide'){
  location.replace(id==='setup'?'install.html':'guides.html')
  return
 }
 if(['grid','rain','transit'].includes(id)){
  start(id)
  if(!modal.open)modal.showModal()
 }else if(modal.open)modal.close()
}
for(const button of document.querySelectorAll('[data-open]'))button.onclick=()=>{
 history.pushState({experiment:true},'', '#'+button.dataset.open)
 route()
}
window.addEventListener('hashchange',route)
modal.onclose=()=>{
 if(location.hash!=='#'+key)return
 if(history.state?.experiment)history.back()
 else history.replaceState(null,'','#projects')
}
route()
byId('reset').onclick=()=>start(key)
byId('close').onclick=()=>modal.close()
byId('save').onclick=()=>{
 const result=structuredClone(project)
 if(JSON.stringify(result.inputs)!==JSON.stringify(studies[key].inputs)){
  result.revision=2;result.parent=parents[key];result.notes+=' Inputs edited in the browser.'
 }
 const link=document.createElement('a')
 link.download=key+'-r'+result.revision+'.qwxrk'
 link.href=URL.createObjectURL(new Blob([JSON.stringify(result)],{type:'application/json'}))
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}

}
