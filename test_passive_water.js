const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const source = fs.readFileSync(__dirname+'/passive-water.html','utf8').split('<script>')[1].split('const out=')[0]
const {presets,fields,yields}=vm.runInNewContext(source+';({presets,fields,yields})')
const defaults=Array.from(fields.slice(9),x=>x[3])
for(const [name,row] of Object.entries(presets)){
 const values=[...row,...defaults]
 const result=Array.from(yields(values))
 console.log(name,result)
 assert.equal(values.length,fields.length)
 assert(result.every(x=>Number.isFinite(x)&&x>=0))
 if(name==='Mixed'){
  const expected=[22.95,2.43,.729,2.4]
  result.forEach((x,i)=>assert(Math.abs(x-expected[i])<1e-9))
  for(const [i,j] of [[0,0],[2,1],[3,1],[4,1],[5,2],[6,3],[7,3],[8,3],[15,3]]){
   const copy=values.slice()
   copy[i]=0
   assert.equal(yields(copy)[j],0)
  }
  values[7]=.1
  assert(Math.abs(yields(values)[3]-.15)<1e-9)
 }
 if(name==='Dry spell')assert.deepEqual(result,[0,0,0,.75])
}
const {simulate,summary}=vm.runInNewContext(source+';({simulate,summary})')
for(const [name,row] of Object.entries(presets)){
 for(const windowDays of [7,30]){
  for(const cap of [20,30,35,40,50]){
   const run=(mesh,still,dew)=>simulate([...row.slice(0,5),dew,...row.slice(6),...defaults],[2,mesh,still,cap,1.5],windowDays)
   const rows=run(1,.5,row[5])
   const base=run(0,0,0)
   let left=0
   for(const r of rows){
    assert(Math.abs(left+r.rain+r.mist+r.film+r.solar-r.spill-r.delivered-r.tank)<1e-8)
    assert(r.tank>=0&&r.tank<=cap&&r.delivered<=1.5)
    left=r.tank
   }
   const a=summary(rows,1.5),b=summary(base,1.5)
   assert(a.delivered+1e-8>=b.delivered)
   if(name==='Mixed'||(cap===20&&windowDays===7))console.log(name,windowDays,cap,a.days,a.delivered,a.spill,b.days,b.delivered)
  }
 }
}
for(const [label,mesh,still,dew] of [['Rain',0,0,0],['Roof',0,0,45],['Roof + mesh',1,0,45],['All',1,.5,45]]){
 const weather=[...presets.Mixed,...defaults]
 weather[5]=dew
 const results=simulate(weather,[2,mesh,still,35,1.5],7)
 console.log(label,summary(results,1.5))
}
const trial=(cap,days)=>summary(simulate([...presets.Mixed,...defaults],[2,1,.5,cap,1.5],days),1.5)
assert.equal(trial(20,7).days,20)
assert.equal(trial(35,7).days,30)
assert.equal(trial(20,30).days,30)
assert.throws(()=>simulate([...presets.Mixed.slice(0,2),700,...presets.Mixed.slice(3),...defaults],[2,1,.5,35,1.5],7),/Too many/)
const dryWeather=[...presets['Dry spell'],...defaults]
const v2=(feed=.05,watts=40,hours=6,credit=1,data=dryWeather,area=2)=>
 simulate(data,[2,1,area,35,1.5],7,[2,feed,watts,hours,credit])
const collected=rows=>summary(rows,1.5).extra
const close=(x,y)=>assert(Math.abs(x-y)<1e-8)
for(const [feed,expected] of [[0,0],[.025,.75],[.05,1.5],[.1,3],[.5,10.368]]){
 const rows=v2(feed)
 close(collected(rows),expected)
 console.log('V2 dry',feed,collected(rows))
}
close(collected(v2(.05,40,6,1,dryWeather,.5)),.375)
close(collected(v2(.05,0)),0)
close(collected(v2(.05,40,0)),0)
close(collected(v2(.05,40,6,0)),0)
for(const i of [6,7,15,17]){
 const data=dryWeather.slice();data[i]=0
 close(collected(v2(.05,40,6,1,data)),0)
}
close(collected(v2(1,200)),22.5)
const clear=[...presets['Clear nights'],...defaults]
close(collected(simulate(clear,[0,0,0,35,1.5],7,[2,0,0,0,0])),4.86)
close(collected(simulate(clear,[2,0,0,35,1.5],7,[0,0,0,0,0])),0)
const {foldStudy}=vm.runInNewContext(source+';({foldStudy})')
const folds=(ret=[80,65,40],cap=.15,feed=.05,watts=40)=>
 foldStudy(dryWeather,[2,feed,watts,6,1],ret,cap)
const study=folds()
console.table(study)
close(study[0].ml,75)
close(study[1].ratio,Math.SQRT2)
for(const row of study.slice(1)){
 assert.equal(400%row.pitch,0)
 close(row.ratio*row.threshold,100)
}
for(const row of folds(study.slice(1).map(r=>r.threshold)))close(row.ml,75)
for(const row of folds(undefined,.05))close(row.ml,75)
for(const row of folds(undefined,0))close(row.ml,0)
for(const row of folds(undefined,.15,0))close(row.ml,0)
for(const row of folds(undefined,2,1))assert.equal(row.limit,'Cooling')
for(const row of folds(undefined,2,1,200))assert.equal(row.limit,'Heat')
assert(study[2].ml>study[3].ml && study[2].ml>study[1].ml)
const {geometrySearch}=vm.runInNewContext(source+';({geometrySearch})')
const search=geometrySearch(dryWeather,[2,.05,40,6,1],.15)
const {designs,best}=search
console.log(designs.length)
for(const d of [designs[0],designs.find(d=>!d.folds),designs.find(d=>d.folds&&d.n<=8),designs.find(d=>d.folds===16&&d.depth===20)]){
 const {scores,...spec}=d
 console.log(spec,Math.min(...scores),Math.max(...scores))
}
const {scores:floorScores,...floorSpec}=search.floor
console.log('floor',floorSpec,Math.min(...floorScores),Math.max(...floorScores))
assert.equal(best.length,27)
assert.equal(designs.length,2744)
for(const d of designs){
 assert(d.depth+d.t+7<=30 && d.folds%d.n===0)
 assert(d.scores.every(v=>Number.isFinite(v)&&v>=0&&v<=225))
 assert(d.regret>=designs[0].regret)
 assert(Math.min(...d.scores)<=Math.min(...floorScores))
}
designs.find(d=>!d.folds&&d.n===8&&d.t===.6).scores.forEach(x=>close(x,75))
for(const cap of [0,.01]){
 const limited=geometrySearch(dryWeather,[2,.05,40,6,1],cap)
 limited.best.forEach(x=>close(x,cap*1500))
}
console.log('beats flat control',designs[0].scores.filter(x=>x>75).length)
