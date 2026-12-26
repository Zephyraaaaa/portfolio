'use strict'
const one = (q, origin = document) => origin.querySelector(q)
const all = (q, origin = document) => [...origin.querySelectorAll(q)]
const two = n => String(n).padStart(2,'0')
const library = one('#library')
const shelf = one('.shelf')
const viewer = one('#viewer')
const nativeDialogs = typeof library.showModal === 'function' && typeof viewer.showModal === 'function'
if(!nativeDialogs){
 let opener
 Object.defineProperty(library,'open',{get:()=>library.hasAttribute('open')})
 library.style.cssText='position:fixed;inset:0;height:100vh;overflow:auto;z-index:100;display:none'
 library.showModal=()=>{
  opener=document.activeElement
  library.setAttribute('open','')
  library.style.display='block'
  one('.close',library).focus()
 }
 library.close=()=>{
  library.removeAttribute('open')
  library.style.display='none'
  library.dispatchEvent(new Event('close'))
  opener?.focus()
 }
 document.addEventListener('keydown',e=>{
  if(library.open&&e.key==='Escape')library.close()
 })
}
const chapterSelect = one('select',library)
const sectionLabels = [...chapterSelect.options].slice(1).map(o=>o.text)
const stage = one('.stageView')
const largeImage = one('.picture img')
const zoom = one('.zoom')
const byId = new Map()
const works = all('.image[data-id]').map(link=>{
 const img = one('img',link)
 const item = {link,img,id:link.dataset.id, chapter:link.dataset.ch, url:link.getAttribute('href'),
   thumb:img.dataset.poster || img.getAttribute('src'), gif:!!img.dataset.gif, title:img.alt,
   w:+img.getAttribute('width'), h:+img.getAttribute('height')}
 byId.set(item.id,item)
 return item
})
let mode = 'all', subset = [], slide = 0, queue = []
const gifs = works.filter(m=>m.gif)
const visible = new Set()
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
let playing = !reduced.matches
function load(img,url){
 if (img.getAttribute('src')!==url) img.src=url
}
function displayGif(m){
 load(m.img,playing && visible.has(m) && !viewer.open && !library.open && !document.hidden ? m.url : m.thumb)
}
const shelfVisible=new Set()
function playThumb(img){
 const work=byId.get(img.parentElement.parentElement.dataset.ref)
 if(work)load(img,playing && library.open && !viewer.open && !document.hidden && shelfVisible.has(img)?work.url:work.thumb)
}
const indexWatch=new IntersectionObserver(changes=>{
 for(const e of changes){
  if(!e.target.isConnected)continue
  if(e.isIntersecting)shelfVisible.add(e.target)
  else shelfVisible.delete(e.target)
  playThumb(e.target)
 }
},{root:library,rootMargin:'-100px 0px 24px'})
function resetShelf(){
 indexWatch.disconnect()
 shelfVisible.clear()
 shelf.replaceChildren()
}
function syncMotion(){
 const label=playing?'暂停动图':'播放动图'
 for(const b of all('.toggle')){
  b.classList.toggle('off',!playing)
  b.title=label
  b.setAttribute('aria-label',label)
  one('span',b).textContent=label
 }
 gifs.forEach(displayGif)
 for(const img of shelfVisible)playThumb(img)
 const work=queue[slide]
 if(viewer.open && work?.gif) load(largeImage,playing&&!document.hidden ? work.url : work.thumb)
}
if('IntersectionObserver' in window){
 const observer=new IntersectionObserver(changes=>{
  for(const e of changes){
   const art=byId.get(e.target.dataset.id)
   if(e.isIntersecting)visible.add(art)
   else visible.delete(art)
   displayGif(art)
  }
 },{rootMargin:'64px 0px'})
 for(const g of gifs) observer.observe(g.link)
}else gifs.forEach(g=>visible.add(g))
for(const btn of all('.toggle'))btn.onclick=()=>{playing=!playing;syncMotion()}
reduced.addEventListener?.('change',e=>{playing=!e.matches;syncMotion()})
document.addEventListener('visibilitychange',syncMotion)
syncMotion()

function hasType(m){
 return mode==='all' || (mode==='gif'?m.gif:!m.gif)
}
function fillIndex(){
 const group=works.filter(hasType)
 for(const opt of [...chapterSelect.options].slice(1)){
  opt.disabled=!group.some(m=>m.chapter===opt.value)
 }
 if(chapterSelect.selectedOptions[0]?.disabled)chapterSelect.value='all'
 const filter=chapterSelect.value
 subset=group.filter(m=>filter==='all'||m.chapter===filter)
 for(const b of all('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===mode))
 resetShelf()
 one(".toggle",library).hidden=mode!=="gif"
 sectionLabels.forEach((name,index)=>{
  const set=subset.filter(m=>Number(m.chapter)===index)
  if(!set.length)return
  const heading=document.createElement('h3')
  heading.textContent=name
  const amount=document.createElement('span')
  amount.textContent=two(set.length)+' 件'
  const jump=document.createElement('button')
  jump.textContent='去看这一章 ↘'
  jump.className='jump'
  jump.onclick=()=>{
   library.close()
   requestAnimationFrame(()=>document.querySelectorAll('.chapter')[index].scrollIntoView({block:'start',behavior:'instant'}))
  }
  heading.append(amount,jump)
  const grid=document.createElement('div')
  grid.className='shelf-grid'
  for(const m of set){
   const btn=document.createElement('button')
   btn.className='thumb'
   btn.dataset.ref=m.id
   btn.innerHTML='<span><img alt="" width="'+m.w+'" height="'+m.h+'" src="'+m.thumb+'" loading="lazy">'+(m.gif?'<small>GIF</small>':'')+'</span><b></b>'
   one('b',btn).textContent=m.title
   btn.onclick=()=>nativeDialogs?showImage(m,subset):location.assign(m.url)
   grid.append(btn)
   if(mode==="gif")indexWatch.observe(one("img",btn))
  }
  shelf.append(heading,grid)
 })
 library.scrollTop=0
}
for(const b of all('[data-library]'))b.onclick=()=>{
 mode=b.dataset.library
 chapterSelect.value='all'
 fillIndex()
 library.showModal()
 library.scrollTop=0
 syncMotion()
}
for(const b of all('[data-mode]'))b.onclick=()=>{mode=b.dataset.mode;fillIndex()}
chapterSelect.onchange=fillIndex
for(const modal of [library,viewer]){
 one('.close',modal).onclick=()=>modal.close()
 modal.addEventListener('close',()=>{
  if(modal.open)return
  if(modal===viewer){largeImage.removeAttribute('src');queue=[]}
  else resetShelf()
  syncMotion()
 })
}
function magnify(on){
 zoom.classList.toggle('large',on)
 zoom.setAttribute('aria-label',on?'缩回图片':'放大图片')
 stage.classList.toggle('large',on)
 if(on){
  const m=queue[slide]
  const fitted=Math.min(stage.clientWidth,stage.clientHeight*m.w/m.h,m.w)
  stage.style.setProperty('--zoom',Math.max(fitted*2,m.w)+'px')
  stage.scrollTop=(stage.scrollHeight-stage.clientHeight)/2
  stage.scrollLeft=(stage.scrollWidth-stage.clientWidth)/2
 }else{stage.scrollLeft=0;stage.scrollTop=0}
}
zoom.onclick=largeImage.onclick=()=>magnify(!stage.classList.contains('large'))
stage.addEventListener('click',e=>{if(e.target!==largeImage&&!stage.classList.contains('large'))viewer.close()})
function showImage(m,set){
 queue=set;slide=set.indexOf(m)
 const toggle=one('.toggle',viewer)
 if(!m.gif && document.activeElement===toggle)zoom.focus({preventScroll:true})
 toggle.hidden=!m.gif
 if(!viewer.open)viewer.showModal()
 magnify(false)
 largeImage.alt=m.title
 largeImage.width=m.w
 largeImage.height=m.h
 largeImage.parentElement.classList.toggle('cut',['4','18','23','28','34'].includes(m.id))
 load(largeImage,m.gif&&!playing?m.thumb:m.url)
 one('#art-title').textContent=m.title
 one('.viewer-base p').textContent=sectionLabels[+m.chapter].slice(5)+'  /  '+(m.gif?'GIF · '+m.img.dataset.time+' 秒':m.w+' × '+m.h)
 one('.count').textContent=two(slide+1)+'  /  '+two(queue.length)

 for(const b of all('.viewer-base button'))b.disabled=queue.length===1
 syncMotion()
}
function step(n){if(queue.length)showImage(queue[(slide+n+queue.length)%queue.length],queue)}
if(nativeDialogs)for(const m of works)m.link.onclick=e=>{
 if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return
 e.preventDefault()
 showImage(m,works)
}
one('.back').onclick=()=>step(-1)
one('.forward').onclick=()=>step(1)
document.addEventListener('keydown',e=>{
 if(!viewer.open || e.altKey || e.ctrlKey || e.metaKey)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();step(e.key==='ArrowRight'?1:-1)}
})
let start
stage.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true})
stage.addEventListener('touchend',e=>{
 if(!start||stage.classList.contains('large'))return
 const t=e.changedTouches[0],dx=t.clientX-start.clientX,dy=t.clientY-start.clientY
 if(Math.abs(dx)>45&&Math.abs(dx)>1.5*Math.abs(dy))step(dx>0?-1:1)
 start=null
},{passive:true})

const swatches=all('[data-color]'), field=one('.colour')
for(const chip of swatches)chip.onclick=()=>{
 const code=chip.dataset.color,dark=code==='#4B2A17'
 field.style.backgroundColor=code
 field.classList.toggle('dark',dark)
 for(const el of swatches)el.setAttribute('aria-pressed',String(el===chip))
 for(const img of all('.lock img')){
  const base=img.dataset.base ||= img.getAttribute('src').replace('.svg','')
  img.src=base+(dark?'-light':'')+'.svg'
 }
 one('output',field).textContent=chip.getAttribute('aria-label')+'   '+code
}
const variants=all('.options button')
variants.forEach((b,i)=>b.onclick=()=>{
 one('.stack').classList.toggle('round',!!i)
 variants.forEach(el=>el.setAttribute('aria-pressed',String(el===b)))
})
const nav=all('nav a'), sections=nav.map(a=>one(a.hash)), progress=one('.progress')
let current=-2
function updateScroll(){
 const length=document.documentElement.scrollHeight-innerHeight
 progress.style.transform='scaleX('+Math.min(1,Math.max(0,scrollY/Math.max(1,length)))+')'
 let active=-1
 sections.forEach((el,i)=>{if(el.getBoundingClientRect().top<innerHeight*.36)active=i})
 if(active===current)return
 current=active
 nav.forEach((a,i)=>{if(active===i)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})
}
addEventListener('scroll',updateScroll,{passive:true})
addEventListener('resize',updateScroll)
updateScroll()

const film = one('#film video')
one('.to-film',library).onclick=()=>{
 library.close()
 requestAnimationFrame(()=>{one('#film').scrollIntoView({block:'center',behavior:'instant'});film.focus({preventScroll:true})})
}
for (const d of [library,viewer]) {
 new MutationObserver(()=>{if(d.open)film.pause()}).observe(d,{attributes:true,attributeFilter:['open']})
}
if('IntersectionObserver' in window)new IntersectionObserver(entries=>{
 if(!entries[0].isIntersecting)film.pause()
}).observe(film)
