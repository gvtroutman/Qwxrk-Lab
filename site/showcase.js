'use strict'
function comparison(id,labels,min,max,format,read){
  const section=document.getElementById(id)
  const control=section.querySelector('select')
  const panel=section.querySelector('figure div')
  function render(){
    const values=read(control.value)
    panel.replaceChildren()
    labels.forEach((label,i)=>{
      const value=values[i]
      const row=document.createElement('p')
      const number=document.createElement('strong')
      number.textContent=format(value)
      row.append(label,number)
      const track=document.createElement('div'),bar=document.createElement('i')
      track.className='scale'
      track.style.setProperty('--zero',100*(-min)/(max-min)+'%')
      bar.style.left=100*(Math.min(value,0)-min)/(max-min)+'%'
      bar.style.width=100*Math.abs(value)/(max-min)+'%'
      track.append(bar)
      panel.append(row,track)
    })
  }
  control.onchange=render
  render()
}
comparison('catchment',['Original','Four inward rows','Straight'],0,100,v=>v.toFixed(2)+'%',
  i=>['original','selected','straight'].map(k=>results.catchment.capture_pct[k][i]))
comparison('sector',['Predicted time','Shifted control'],-20,350,v=>v.toFixed(1)+' ppm',
  key=>['predicted','control'].map(k=>results.sector['4'][k][key]))
comparison('ribs',['Flat','Six ribs'],0,.4,v=>v.toFixed(5),
  h=>['flat','finned'].map(k=>results.ribs[h][k]))
