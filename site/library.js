const search = document.getElementById('filterStudy')
function filterStudies(){
  const term = search.value.trim().toLowerCase()
  let count = 0
  for(const section of document.querySelectorAll('#collection section')){
    const subject = section.querySelector('h2').textContent
    let visible = 0
    for(const link of section.querySelectorAll('.studyLink')){
      link.hidden = !(subject+' '+link.textContent+' '+link.getAttribute('href')).toLowerCase().includes(term)
      if(!link.hidden)visible++
    }
    section.hidden = !visible
    count += visible
  }
  document.getElementById('countStudies').textContent = count ? count+(count===1?' experiment':' experiments') : 'No matches. Try another subject or clear the search.'
}
search.addEventListener('input',filterStudies)
filterStudies()
