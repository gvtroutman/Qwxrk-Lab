'use strict'
const form = document.getElementById('betaForm')
const draft = document.getElementById('draft')
const report = document.getElementById('report')
const statusLine = document.getElementById('copyStatus')
form.oninput = event => {
  draft.hidden = true
  report.textContent = ''
  event.target.setCustomValidity('')
}
form.onsubmit = event => {
  event.preventDefault()
  const fields = [...form.querySelectorAll('select,input,textarea')]
  const empty = fields.find(field => field.required && !field.value.trim())
  if (empty) {
    empty.setCustomValidity('Enter a short description.')
    empty.reportValidity()
    return
  }
  report.textContent = ['qwxrk lab '+document.querySelector('#beta .tag').textContent,
    ...fields.map(el => el.parentNode.firstChild.textContent+'\n'+(el.value.trim() || 'Not specified'))
  ].join('\n\n')
  statusLine.textContent = ''
  draft.hidden = false
  draft.scrollIntoView({block:'nearest'})
}
document.getElementById('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(report.textContent)
    statusLine.textContent = 'Report copied.'
  } catch {
    const range = document.createRange()
    range.selectNodeContents(report)
    getSelection().removeAllRanges()
    getSelection().addRange(range)
    statusLine.textContent = 'Report selected. Use your device’s copy command.'
  }
}
document.getElementById('saveReport').onclick = () => {
  const link = document.createElement('a')
  link.download = 'qwxrk-beta-feedback.txt'
  link.href = URL.createObjectURL(new Blob([report.textContent], {type:'text/plain;charset=utf-8'}))
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href), 1000)
}
