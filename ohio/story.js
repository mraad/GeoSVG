const get = id => document.getElementById(id)
const all = selector => [...document.querySelectorAll(selector)]
const controls = all('.control'), rows = all('.year'), bars = all('.route')
const lines = all('#highways path'), dots = [0,1,2].map(i => all('.level'+i))
const ramp = x => Math.max(0,Math.min(1,x))
const duration = 28
let time = 0, start = 0, frame = 0
function draw(t) {
  time = t
  const chapter = t < 12 ? 1 : t < 16 ? 2 : t < 22 ? 3 : 4
  get('network').setAttribute('stroke-dasharray', t < 1.6 ? ramp(.05+t/1.6)+' 1' : 'none')
  get('period').textContent = t < 1.6 ? 'Road network' : t < 3.6 ? '2020' : '2020–'+Math.min(24,20+Math.floor((t-1.6)/2))
  rows.forEach((row,i) => {
    const visible = ramp((t-1.6-2*i)*2.5)
    row.style.opacity = .25+.75*visible
    dots.forEach((group,j) => group[i].style.opacity = visible*(j ? 1 : .65*ramp(13-t)))
  })
  get('other').style.opacity = ramp(13-t)
  get('annual').style.display = chapter < 3 ? 'inline' : 'none'
  get('ranking').style.display = chapter >= 3 ? 'inline' : 'none'
  const focus = ramp((t-22)/2)
  const zoom = 1+.45*focus*focus*(3-2*focus)
  get('map').setAttribute('transform','translate(305 370) scale('+zoom+') translate('+(-305+50*focus)+' -370)')
  get('headline').textContent = chapter === 4 ? 'State Route 41' : 'Seven roads, 53% of'
  get('sub').textContent = chapter === 4 ? '20 severe crashes' : 'severe crashes'
  bars.forEach((bar,i) => {
    const progress = ramp((t-16-i*.35)*1.7)
    lines[i].style.opacity = progress*(i ? 1-focus : 1)
    bar.style.opacity = progress*(i ? 1-.62*focus : 1)
    bar.querySelector('rect').setAttribute('transform','translate(842 0) scale('+progress+' 1) translate(-842 0)')
  })
  controls.forEach((button,i) => button.firstElementChild.setAttribute('fill',chapter===i ? '#00766e' : '#21424c'))
}
function seek(t,play=false) {
  cancelAnimationFrame(frame)
  frame = 0
  draw(t)
  controls[0].lastElementChild.textContent = play ? 'Pause' : t>=duration ? 'Replay' : 'Play'
  if (play) {
    start = performance.now()-1000*t
    frame = requestAnimationFrame(tick)
  }
}
function tick(now) {
  const t = (now-start)/1000
  if (t>=duration) return seek(duration)
  draw(t)
  frame = requestAnimationFrame(tick)
}
function activate(i) {
  if (i) seek([0,11,14,21,28][i])
  else seek(time>=duration ? 0 : time,!frame)
}
controls.forEach((b,i) => b.addEventListener('click',()=>activate(i)))
document.addEventListener('keydown',e=>{
  if (e.key===' ' || e.key==='Enter') {
    e.preventDefault()
    activate(Math.max(0,controls.indexOf(document.activeElement)))
  }
})
if (matchMedia('(prefers-reduced-motion: reduce)').matches) seek(21)
else seek(0,true)
