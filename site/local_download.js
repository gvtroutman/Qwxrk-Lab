if(location.protocol==='file:'){
  for(const link of document.querySelectorAll('a[data-local]')){
    link.addEventListener('click',event=>{
      event.preventDefault()
      const copy=document.createElement('a')
      copy.download=link.download
      copy.href='data:application/octet-stream;base64,'+link.dataset.local
      copy.click()
    })
  }
}
