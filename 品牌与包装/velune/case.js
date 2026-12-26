'use strict'

const header = document.querySelector('header')
const menu = document.querySelector('.menu')
const nav = document.querySelector('nav')

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open))
  menu.setAttribute('aria-label', open ? '收起目录' : '展开目录')
}

menu.hidden = false
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'))
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) setMenu(false)
})
header.addEventListener('focusout', event => {
  if (!header.contains(event.relatedTarget)) setMenu(false)
})
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false)
    menu.focus()
  }
})

const sections = Array.from(nav.querySelectorAll('a'), link => ({
  link, section: document.querySelector(link.hash)
}))
function markSection() {
  const current = sections.filter(({section}) => section.getBoundingClientRect().top <= 110).pop()
  for (const {link} of sections) {
    link.classList.toggle('active', current?.link === link)
  }
}
window.addEventListener('scroll', markSection, {passive: true})
markSection()

const film = document.querySelector('video')
const player = document.querySelector('.film')
const play = document.querySelector('#play')
const playText = document.querySelector('#play-text')
const progress = document.querySelector('.progress')
const expand = document.querySelector('.expand')

function showPlayback() {
  player.classList.toggle('playing', !film.paused)
  playText.textContent = !film.paused ? '暂停短片' :
    film.ended ? '重新播放' : film.currentTime ? '继续播放' : '播放短片'
  progress.style.width = film.ended ? '0' : (film.currentTime / 7 * 100) + '%'
}
function nativePlayback() {
  film.controls = true
  play.hidden = true
  progress.hidden = true
  expand.hidden = true
}
async function toggleFilm() {
  if (!film.paused) return film.pause()
  try {
    if (film.ended) film.currentTime = 0
    await film.play()
  } catch {
    nativePlayback()
  }
}
if (film.canPlayType('video/mp4')) {
  film.controls = false
  play.hidden = false
  play.addEventListener('click', toggleFilm)
  film.addEventListener('click', () => {
    if (!film.controls) toggleFilm()
  })
  for (const event of ['play', 'pause', 'timeupdate', 'ended']) {
    film.addEventListener(event, showPlayback)
  }
  film.addEventListener('error', nativePlayback)
  expand.addEventListener('click', async event => {
    if (!film.requestFullscreen && !film.webkitEnterFullscreen) return
    event.preventDefault()
    film.controls = true
    try {
      if (film.requestFullscreen) await film.requestFullscreen()
      else film.webkitEnterFullscreen()
      if (film.paused) await toggleFilm()
    } catch {
      nativePlayback()
    }
  })
  function resetControls() {
    if (!document.fullscreenElement && !play.hidden) film.controls = false
  }
  document.addEventListener('fullscreenchange', resetControls)
  film.addEventListener('webkitendfullscreen', resetControls)
} else expand.hidden = true

const titles = [
  "月光闺阁",
  "晨间片段",
  "六格情绪板",
  "蓝白色谱",
  "百合手稿",
  "蕾丝与信笺",
  "雕花与镜框",
  "月瓣徽章",
  "三种材质",
  "珠绣与十字绣",
  "手写与排版",
  "月下信笺",
  "海报一 · 眼尾微光",
  "海报二 · 百合凝露",
  "海报三 · 月下绮梦",
  "月下绮梦",
  "设计线索",
  "月镜 · 单品",
  "月镜 · 开合与材料",
  "耳语 · 单品",
  "耳语 · 开合与材料",
  "秘密 · 单品",
  "秘密 · 开合与材料",
  "粉妆三款 · 初绯、天使尘与百合凝露",
  "初绯 · 单品",
  "初绯 · 开合与材料",
  "天使尘 · 单品",
  "天使尘 · 开合与材料",
  "百合凝露 · 单品",
  "百合凝露 · 开合与材料",
  "妆色色谱 · 底妆与唇妆",
  "妆色色谱 · 颊彩、眼影与高光",
  "纸盒正面 · 气垫、唇釉与口红",
  "纸盒正面 · 腮红、眼影与高光",
  "三件套礼盒",
  "月下全妆 · 六件套礼盒",
  "六件套 · 内托与取放",
  "品牌手提袋 · 缎带与蕾丝",
  "随身化妆包与雕花手镜",
  "数字图标与社交头像",
  "数字版式 · 横幅与竖版封面",
  "绒月 · 系列落款"
]
const dialog = document.querySelector('dialog')
const slide = document.querySelector('#page')
const count = document.querySelector('#count')
const caption = document.querySelector('#caption')
const seek = document.querySelector('input[type=range]')
const previous = document.querySelector('#prev')
const next = document.querySelector('#next')
const full = document.querySelector('#full')
let currentPage = 1

function renderPage(number) {
  currentPage = Math.min(titles.length, Math.max(1, number))
  const index = String(currentPage).padStart(2, '0')
  slide.src = 'pages/' + index + '.webp'
  slide.alt = titles[currentPage - 1]
  full.href = slide.src
  caption.textContent = slide.alt
  count.textContent = index + ' / ' + titles.length
  previous.disabled = currentPage === 1
  next.disabled = currentPage === titles.length
  seek.value = currentPage
}

if (typeof dialog.showModal === 'function') {
  for (const link of document.querySelectorAll('[data-page]')) {
    link.setAttribute('aria-haspopup', 'dialog')
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      film.pause()
      renderPage(Number(link.dataset.page))
      dialog.showModal()
    })
  }
  document.querySelector('#close').addEventListener('click', () => dialog.close())
  previous.addEventListener('click', () => renderPage(currentPage - 1))
  next.addEventListener('click', () => renderPage(currentPage + 1))
  seek.addEventListener('input', () => renderPage(seek.valueAsNumber))
  dialog.addEventListener('keydown', event => {
    if (event.target === seek) return
    if (event.key === 'ArrowLeft') renderPage(currentPage - 1)
    if (event.key === 'ArrowRight') renderPage(currentPage + 1)
  })
  let start
  slide.addEventListener('touchstart', event => {
    start = event.touches.length === 1 ? event.touches[0] : null
  }, {passive:true})
  slide.addEventListener('touchend', event => {
    if (!start || event.touches.length || window.visualViewport?.scale > 1) return
    const end = event.changedTouches[0]
    const dx = end.clientX - start.clientX
    if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(end.clientY - start.clientY)) {
      event.preventDefault()
      renderPage(currentPage + (dx > 0 ? -1 : 1))
    }
  })
}
