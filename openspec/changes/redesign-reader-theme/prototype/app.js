{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)]
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
const { scales, layers, index, products, companies, chainText, figures } = DATA
const narrow = matchMedia('(max-width:940px)')
const main = $('#main')
const CAT = { cp: '運算', me: '記憶體', ic: '互連', pw: '供電', co: '散熱', st: '結構與製造' }
const CONF = { 'well-supported': '有明確證據支持', inference: '有條件推論', 'needs-verification': '仍待核實' }
const NAV = [
  ['scale-package', '尺度', '從電晶體到園區，硬體長什麼樣'], ['map', '產業地圖', '半導體與 AI 伺服器的環節關係'], ['application-ai-memory', '供應鏈', '12 條供應鏈的產品與代表公司'],
  ['companies', '公司', index.length + ' 家公司的角色與產品'], ['themes', '題材', '跨環節的研究題材'], ['events', '事件', '財報與產業事件日期'], ['learn', '原理', '運算、製程、互連與供電的道理'],
]
const layerOf = Object.fromEntries(layers.map(l => [l.id, l]))
const catalog = {} // 產品 → 圖鑑詞條與所在供應鏈
layers.forEach(l => l.groups.forEach(g => g.products.forEach(p => { catalog[p.id] = { ...p, layer: l, group: g.label } })))
const where = {} // 產品 → 在哪些尺度的哪個零件
scales.forEach(s => s.parts.forEach(p => p.products.forEach(id => (where[id] ||= []).push([s, p]))))
const ticker = Object.fromEntries(index.map(c => [c.id, c.listings]))
const tk = id => (ticker[id] || []).map(l => l.ticker).join('、')

/* ---------- 共用片段 ---------- */
const hue = p => `--c:var(--${p.cat})` // 色相代表零件類別
// 標題依中文詞界換行，避免把「記憶體」拆成兩行。
const seg = window.Intl && Intl.Segmenter ? new Intl.Segmenter('zh-Hant', { granularity: 'word' }) : null
const phrase = t => seg ? [...seg.segment(t)].map(x => x.segment.trim() && x.segment.length > 1 ? `<span class="w">${esc(x.segment)}</span>` : esc(x.segment)).join('') : esc(t)
const spots = ids => [...new Map(ids.flatMap(id => where[id] || []).map(x => [x[1].id, x])).values()]
const whereLinks = (...ids) => spots(ids).map(([s, p]) => `<a class="where" style="${hue(p)}" href="#scale-${s.id}-${p.id}"><i></i><span>${esc(s.name)}：${esc(p.name)}</span></a>`).join('')
const coList = list => `<div class="cos">${list.map(c => `<a href="#${c.id}"><b>${esc(c.name)}</b><span class="tick">${esc(tk(c.id))}</span><small>${esc(c.role)}</small></a>`).join('')}</div>`
const conf = c => `<span class="conf" data-c="${esc(c)}">${CONF[c] || esc(c)}</span>`
const ul = (list, cls = 'plain') => `<ul class="${cls}">${list.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`
const inline = s => esc(s)
  .replace(/\[([^\]]+)\]\((\/next\?focus=([\w-]+)[^)]*)\)/g, (_, t, u, id) => (products[id] || companies[id] || layerOf[id]) ? `<a href="#${id}">${t}</a>` : t)
  .replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, '<a href="$2" rel="noreferrer" target="_blank">$1</a>')
  .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '$1')
const markdown = src => {
  let out = '', list = ''
  const close = () => { if (list) { out += `</${list}>`; list = '' } }
  for (const block of (src || '').split(/\n/)) {
    const t = block.trim(); let m
    if (!t) { close(); continue }
    if ((m = t.match(/^(#{2,4}) (.+)/))) { close(); out += `<h${m[1].length}>${inline(m[2])}</h${m[1].length}>` }
    else if ((m = t.match(/^(-|\d+\.) (.+)/))) { const k = m[1] === '-' ? 'ul' : 'ol'; if (list !== k) { close(); out += `<${k}>`; list = k } out += `<li>${inline(m[2])}</li>` }
    else { close(); out += `<p>${inline(t)}</p>` }
  }
  close(); return out
}
const claimList = list => list.length ? `<section class="claims"><h2>判斷與來源</h2><ul>${list.map(c => `<li class="c"><p>${esc(c.s)}</p>${conf(c.c)}<ul>${c.e.map(e => `<li>${e.u ? `<a href="${esc(e.u)}" target="_blank" rel="noreferrer">${esc(e.t)}</a>` : esc(e.t)}</li>`).join('')}</ul></li>`).join('')}</ul></section>` : ''

/* ---------- 首頁：七個尺度，圖解沿用 Atlas 的縮放、標籤與引線 ---------- */
const N = scales.length, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), calm = matchMedia('(prefers-reduced-motion:reduce)')
let scale = scales[2], part = null, pos = 2, raf = 0, timer = 0, playing = false
const next = s => scales[scales.indexOf(s) + 1]
const plain = t => esc(t.replace(/\s*[·•・‧⋅]\s*/g, '、'))
const overview = s => `<h4>主要限制</h4><p class="wall">${esc(s.wall)}</p><h4>看圖的方法</h4><p>點圖上的標籤或零件，看它是什麼、為什麼重要，以及哪些公司在做。</p>${next(s) ? `<h4>所以需要下一層</h4><button class="next" type="button" data-scale="${next(s).id}"><b>${next(s).name}</b>${esc(next(s).solves)}</button>` : ''}`
const partText = p => {
  const list = p.products.filter(id => catalog[id])
  const chains = [...new Set(list.map(id => catalog[id].layer))]
  return `<button class="x" type="button" data-back aria-label="關閉說明">×</button><p class="cat" style="${hue(p)}">${CAT[p.cat] || ''}</p><h3>${esc(p.name)}</h3>${p.spec ? `<p class="spec">${plain(p.spec)}</p>` : ''}<p>${esc(p.what)}</p><h4>為什麼重要</h4><p>${esc(p.why)}</p>
  ${p.specs.length ? `<h4>規格</h4><dl class="specs">${p.specs.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>` : ''}
  <h4>產品與公司</h4><div class="links">${list.map(id => { const c = catalog[id]; const n = c.companies; return `<a href="#${id}">${esc(c.name)}<small>${n.length ? esc(n.slice(0, 4).map(x => x.name).join('、')) + (n.length > 4 ? ` 等 ${n.length} 家` : '') : '尚未列出代表公司'}</small></a>` }).join('') || '<span>這個零件還沒有對應的產品頁。</span>'}</div>
  ${chains.length ? `<h4>在哪條供應鏈</h4><div class="links">${chains.map(l => `<a href="#${l.id}">${esc(l.name)}<small>${esc(l.question)}</small></a>`).join('')}</div>` : ''}
  <details class="src"><summary>規格來源（待重新核對）</summary><ul>${p.sources.map(([t, u]) => `<li><a href="${esc(u)}" target="_blank" rel="noreferrer">${esc(t)}</a></li>`).join('') || '<li>尚未列出來源。</li>'}</ul></details>
  <button class="bt back" type="button" data-back>回到${esc(scale.name)}的說明</button>`
}
const tag = id => $(`.tag[data-part="${id}"]`)
const drawHome = () => {
  main.innerHTML = `<div class="hero"><div><h1>從電晶體到園區，<span class="w">看懂 AI 算力</span><span class="w">怎麼蓋起來</span></h1><p>七個尺度，一層裝進下一層。每一層解決一個問題，也帶來新的限制，因此需要下一層。</p></div></div>
  <section class="explore" aria-label="七個尺度的圖解"><div class="scales" role="group" aria-label="選擇尺度">${scales.map(s => `<button type="button" data-scale="${s.id}">${s.name}</button>`).join('')}</div>
  <div class="zoom"><button class="bt" id="play" type="button">播放</button><input id="range" type="range" min="0" max="${N - 1}" step="0.01" aria-label="在七個尺度之間縮放"></div>
  <div class="split"><div class="figure"><div class="cap" id="cap"></div><div class="plate" id="plate"><div class="tags"></div><svg id="stage" viewBox="0 0 1000 760" role="img">${scales.map((s, i) => `<g id="g${i}">${ART[s.fig]}</g>`).reverse().join('')}<g id="hint"><rect fill="none" stroke="var(--ink)" stroke-width="4" stroke-dasharray="10 7" rx="6"/></g></svg><div class="tags"></div><svg class="wire" id="wire" aria-hidden="true"></svg></div></div>
  <div class="aside"><section class="card" id="over"></section><section class="card" id="tell" aria-live="polite" aria-label="零件說明"></section></div></div></section>
  <section class="onward"><div><h2>從硬體接到產業：12 條供應鏈</h2><ol>${layers.map(l => `<li><a href="#${l.id}"><b>${esc(l.name)}</b>${esc(l.question)}</a></li>`).join('')}</ol></div></section>`
  $('#range').oninput = e => { stop(); const t = +e.target.value, i = Math.round(t); if (scales[i] !== scale) { settle(i); keep() } render(t) }
  $('#range').onchange = () => glide(Math.round(pos), 300)
  // 方向鍵一次走一層
  $('#range').onkeydown = e => { const d = /^(ArrowRight|ArrowUp|PageUp)$/.test(e.key) ? 1 : /^(ArrowLeft|ArrowDown|PageDown)$/.test(e.key) ? -1 : 0; if (d) { e.preventDefault(); go(clamp(scales.indexOf(scale) + d, 0, N - 1)) } }
  $('#play').onclick = () => playing ? (stop(), glide(Math.round(pos), 300)) : play()
  new ResizeObserver(wire).observe($('#plate'))
  settle(scales.indexOf(scale), part); render(scales.indexOf(scale))
}
// 換到某一層：標題、標籤、說明一起換
const settle = (i, p = null) => {
  const s = scale = scales[i]; part = p
  $$('.scales button').forEach(b => b.setAttribute('aria-pressed', b.dataset.scale === s.id))
  $('#cap').innerHTML = `<h2>${s.name}</h2><span>${esc(s.size)}${i ? `，虛線框是「${scales[i - 1].name}」的位置` : ''}</span><p>${esc(s.solves)}</p>`
  $('#stage').setAttribute('aria-label', `${s.name}示意圖，零件名稱見上下方標籤`)
  const btn = p => `<button class="tag" type="button" data-part="${p.id}" style="${hue(p)}"><b>${esc(p.tag)}</b>${plain(p.spec)}</button>`
  $$('#plate .tags').forEach((box, k) => { box.innerHTML = s.parts.slice(k * 3, k * 3 + 3).map(btn).join('') })
  $('#range').setAttribute('aria-valuetext', s.name)
  $('#over').innerHTML = overview(s)
  showPart()
}
// t 是 0–6 的連續位置：只畫相鄰兩層，小的那層縮進大的那層
const render = t => {
  pos = t
  const i = Math.min(Math.floor(t), N - 2), f = t - i, ins = INSET[i + 1], s = ins.s, near = Math.round(t), still = Math.abs(t - near) < .004
  const px = ins.x / (1 - s), py = ins.y / (1 - s), k = Math.pow(s, f - 1), big = `translate(${px} ${py}) scale(${k}) translate(${-px} ${-py})`
  scales.forEach((_, n) => {
    const g = $('#g' + n), show = n === i || n === i + 1 && f > .002, o = n === i ? clamp((.72 - f) / .32) : 1
    g.style.display = show && o ? '' : 'none'; g.classList.toggle('now', still && n === near)
    if (show) { g.setAttribute('transform', n === i ? `${big} translate(${ins.x} ${ins.y}) scale(${s})` : big); g.style.opacity = o }
  })
  const h = INSET[near], box = $('#hint rect')
  $('#hint').style.display = h ? '' : 'none'
  if (h) { const w = Math.max(1000 * h.s, 44) + 6, y = Math.max(760 * h.s, 40) + 6; for (const [a, v] of [['x', h.x - 3], ['y', h.y - 3], ['width', w], ['height', y]]) box.setAttribute(a, v) }
  $('#plate').classList.toggle('moving', !still)
  if (document.activeElement !== $('#range') || still) $('#range').value = t
  if (still) wire()
}
const wire = () => {
  const plate = $('#plate'); if (!plate || plate.classList.contains('moving')) return
  const box = plate.getBoundingClientRect(), a = $('#stage').getBoundingClientRect(), at = TGT[scale.fig], k = a.width / 1000
  const line = (p, i) => {
    const b = tag(p.id).getBoundingClientRect(), on = p === part
    const x = a.left - box.left + at[p.id][0] * k, y = a.top - box.top + at[p.id][1] * k
    const d = `M${clamp(x, b.left - box.left + 12, b.right - box.left - 12)} ${(i < 3 ? b.bottom : b.top) - box.top}L${x} ${y}`
    return `<path d="${d}" stroke="var(--bg)" stroke-width="${on ? 6 : 4}"/><path d="${d}" stroke="var(--ink)" stroke-width="${on ? 3 : 1.5}"/><circle cx="${x}" cy="${y}" r="${on ? 7 : 5}" fill="var(--${p.cat})" stroke="var(--bg)" stroke-width="2.5"/>`
  }
  $('#wire').innerHTML = scale.parts.map((p, i) => [p === part, line(p, i)]).sort((m, n) => m[0] - n[0]).map(x => x[1]).join('')
}
const showPart = () => {
  $('#stage').classList.toggle('pick', !!part)
  $$('#g' + scales.indexOf(scale) + ' [data-p]').forEach(g => g.classList.toggle('on', !!part && g.dataset.p === part.id))
  $$('.tag').forEach(b => b.setAttribute('aria-pressed', b.dataset.part === part?.id))
  const tell = $('#tell'); tell.hidden = !part; tell.innerHTML = part ? partText(part) : ''; tell.scrollTop = 0
  $('#over').hidden = !!part && !narrow.matches
  wire()
}
const glide = (to, ms = 900) => new Promise(done => {
  cancelAnimationFrame(raf)
  const from = pos, t0 = performance.now()
  if (calm.matches || document.hidden || from === to) { render(to); return done() }
  const tick = now => { const x = clamp((now - t0) / ms), e = x < .5 ? 2 * x * x : 1 - (2 - 2 * x) ** 2 / 2; if (!$('#stage')) return; render(from + (to - from) * e); if (x < 1) raf = requestAnimationFrame(tick); else { render(to); done() } }
  raf = requestAnimationFrame(tick)
})
const go = (i, ms) => { settle(i); keep(); return glide(i, ms) }
const stop = () => { playing = false; clearTimeout(timer); cancelAnimationFrame(raf); const b = $('#play'); if (b) b.textContent = '播放' }
const play = () => {
  stop(); playing = true; $('#play').textContent = '暫停'
  const step = () => { if (!playing || !$('#stage')) return; const i = scales.indexOf(scale); if (i === N - 1) return stop(); go(i + 1, 1500).then(() => { if (playing) timer = setTimeout(step, 1300) }) }
  if (scale === scales[N - 1]) go(0, 1).then(() => { timer = setTimeout(step, 900) }); else step()
}
const setTitle = t => { document.title = t + '｜IndustryFlow 改版原型' }
const keep = () => { history.replaceState(null, '', '#scale-' + scale.id + (part ? '-' + part.id : '')); setTitle(part ? part.name : scale.name) }
// 手機的說明從下方滑出，先把圖捲到它上方
const reveal = () => { if (!part || !narrow.matches) return; const a = $('#stage').getBoundingClientRect(), room = innerHeight - $('#tell').offsetHeight; const d = a.bottom + 8 - room; if (d > 0 || a.top < 60) scrollBy({ top: d, behavior: calm.matches ? 'auto' : 'smooth' }) }
const pick = id => { stop(); if (pos !== scales.indexOf(scale)) render(scales.indexOf(scale)); part = part?.id === id ? null : scale.parts.find(p => p.id === id) || null; keep(); showPart(); reveal() }
const unpick = () => { const id = part?.id; part = null; keep(); showPart(); if (id) tag(id)?.focus({ preventScroll: true }) }

/* ---------- 供應鏈 ---------- */
const rail = id => `<div><button class="railbtn" type="button" aria-expanded="false" aria-controls="rail">${id ? esc(layerOf[id].name) : '全部供應鏈'}<span>換一條</span></button><nav class="rail" id="rail" aria-label="供應鏈層級">${[['ai-server', 'AI 伺服器'], ['semiconductor', '半導體']].map(([k, t]) => `<h2>${t}</h2>${layers.filter(l => l.industry === k).map(l => `<a href="#${l.id}"${l.id === id ? ' aria-current="page"' : ''}>${esc(l.name)}<small>${l.groups.reduce((n, g) => n + g.products.length, 0)} 項</small></a>`).join('')}`).join('')}</nav></div>`
const tabs = (on, id) => `<nav class="tabs" aria-label="檢視方式"><a class="bt" href="#${id || layers[3].id}"${on ? '' : ' aria-current="page"'}>圖鑑</a><a class="bt" href="#chain-map"${on ? ' aria-current="page"' : ''}>公司地圖</a></nav>`
const drawChain = l => {
  const x = chainText[l.id], f = figures[l.id]
  main.innerHTML = `<div class="page">${rail(l.id)}<article><p class="kick">${esc(l.title)}</p><h1 tabindex="-1">${phrase(l.question)}</h1><p class="sum">${esc(l.summary)}</p>${tabs(0, l.id)}
  <ol class="flow">${l.steps.map(s => `<li>${esc(s)}</li>`).join('')}</ol>
  ${f ? `<figure class="dia"><img class="d" src="${f[0]}" alt="${esc(l.title)}圖解"><img class="m" src="${f[1]}" alt="${esc(l.title)}圖解"></figure>` : ''}
  ${l.groups.map(g => `<section class="group"><h2>${esc(g.label || '其他產品')}</h2>${g.note ? `<p>${esc(g.note)}</p>` : ''}${g.products.map(p => `<article class="entry" id="e-${p.id}"><h3><a href="#${p.id}">${esc(p.name)}</a><small lang="en">${esc(p.name_en || '')}</small></h3><p class="first">${esc(p.summary)}</p><div class="cols"><div><h4>白話解釋</h4><p>${esc(p.plain)}</p><h4>定義</h4><p>${esc(p.definition)}</p><h4>為什麼重要</h4><p>${esc(p.why)}</p><h4>觀察重點</h4>${ul(p.watch || [], 'watch')}</div><div><h4>代表公司</h4>${p.companies.length ? coList(p.companies) : '<p class="note">尚未列出代表公司。</p>'}${where[p.id] ? `<h4>在硬體的哪裡</h4>${whereLinks(p.id)}` : ''}</div></div></article>`).join('')}</section>`).join('')}
  <section class="extra">${[['採用前要核對', x.conditions], ['瓶頸', x.bottlenecks], ['替代與比較限制', x.limits], ['還沒查清楚的事', x.gaps]].filter(([, v]) => v.length).map(([t, v]) => `<div><h3>${t}</h3>${ul(v)}</div>`).join('')}</section></article></div>`
}
const filterBar = `<div class="filters"><div class="field"><label for="cq">名稱、代號或角色</label><input id="cq" type="search" autocomplete="off"></div><div class="field"><label for="cm">上市市場</label><select id="cm"><option value="">全部</option>${[['TW', '台灣'], ['US', '美國'], ['JP', '日本'], ['KR', '韓國'], ['HK', '香港'], ['DE', '德國']].map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</select></div></div><div id="rows" aria-live="polite"></div>`
const bindFilter = draw => { const go = () => draw($('#cq').value.trim().toLowerCase(), $('#cm').value); $('#cq').oninput = go; $('#cm').onchange = go; go() }
const hitCo = (c, q, m) => (!m || (ticker[c.id] || []).some(l => l.market === m)) && (!q || [c.name, tk(c.id), c.role, ...(companies[c.id]?.aliases || [])].join(' ').toLowerCase().includes(q))
const drawChainMap = () => {
  main.innerHTML = `<div class="page">${rail()}<article><p class="kick">公司地圖</p><h1 tabindex="-1">每一層有哪些公司？</h1><p class="sum">同一家公司可能出現在好幾層，角色各自不同。</p>${tabs(1)}${filterBar}</article></div>`
  bindFilter((q, m) => {
    $('#rows').innerHTML = layers.map(l => {
      const seen = new Map(); l.groups.forEach(g => g.products.forEach(p => p.companies.forEach(c => seen.has(c.id) || seen.set(c.id, c))))
      const list = [...seen.values()].filter(c => hitCo(c, q, m))
      return list.length ? `<section class="maprow"><h2>${esc(l.name)}</h2><div class="cos"><ul>${list.map(c => `<li><a href="#${c.id}"><b>${esc(c.name)}</b><span class="tick">${esc(tk(c.id))}</span><small>${esc(c.role)}</small></a></li>`).join('')}</ul></div></section>` : ''
    }).join('') || '<p class="note">沒有符合的公司。清除關鍵字或改選其他市場再試一次。</p>'
  })
}

/* ---------- 公司與產品 ---------- */
const drawCompanies = () => {
  main.innerHTML = `<div class="page wide"><h1 tabindex="-1">公司</h1><p class="sum">${index.length} 家公司，依供應角色整理。</p>${filterBar}</div>`
  bindFilter((q, m) => { const list = index.map(c => ({ ...c, role: companies[c.id]?.summary || '' })).filter(c => hitCo(c, q, m)); $('#rows').innerHTML = `<p class="note">${list.length} 家</p><div class="cos"><ul class="grid">${list.map(c => `<li><a href="#${c.id}"><b>${esc(c.name)}</b><span class="tick">${esc(tk(c.id))}</span><small>${esc(c.role)}</small></a></li>`).join('')}</ul></div>` })
}
const made = id => Object.values(catalog).filter(p => p.companies.some(c => c.id === id)).map(p => ({ ...p, role: p.companies.find(c => c.id === id).role }))
const drawDetail = (id, d, kind) => {
  const list = kind === 'company' ? made(id) : []
  const c = catalog[id]
  const side = kind === 'company'
    ? `<h2>上市代號</h2><p>${esc(tk(id) || '未列出')}</p>${d.aliases.length ? `<h2>其他名稱</h2><p>${esc(d.aliases.slice(0, 4).join('、'))}</p>` : ''}<h2>產品與供應鏈</h2><div class="links">${list.map(p => `<a href="#${p.id}">${esc(p.name)}<small>${esc(p.layer.name)}：${esc(p.role)}</small></a>`).join('') || '<span>尚未對應到產品。</span>'}</div>${spots(list.map(p => p.id)).length ? `<h2>在硬體的哪裡</h2>${whereLinks(...list.map(p => p.id))}` : ''}`
    : `${where[id] ? `<h2>在硬體的哪裡</h2>${whereLinks(id)}` : ''}${c ? `<h2>所在供應鏈</h2><div class="links"><a href="#${c.layer.id}">${esc(c.layer.name)}<small>${esc(c.group || '')}</small></a></div><h2>代表公司</h2>${coList(c.companies)}` : ''}`
  main.innerHTML = `<div class="page solo"><article><p class="kick">${kind === 'company' ? '公司' : '產品'}</p><h1 tabindex="-1">${phrase(d.name)}</h1><p class="sum">${esc(d.summary)}</p>
  ${c && kind === 'product' ? `<div class="md"><h2>白話解釋</h2><p>${esc(c.plain)}</p><h2>為什麼重要</h2><p>${esc(c.why)}</p></div>` : ''}<div class="md">${markdown(d.md)}</div>${claimList(d.claims)}${d.gaps.length ? `<section class="md"><h2>還沒查清楚的事</h2>${ul(d.gaps)}</section>` : ''}${d.reviewed ? `<p class="note">最後查核 ${esc(d.reviewed)}</p>` : ''}</article><aside class="side card" aria-label="相關資料">${side}</aside></div>`
}
const drawLater = t => { main.innerHTML = `<div class="page wide"><h1 tabindex="-1">${t}</h1><p class="sum">原型先做首頁、供應鏈、產品與公司頁。這一頁會沿用同一套頁首、字級與底色，功能照現在的版本。</p><p class="note"><a href="#scale-package">回到尺度</a></p></div>` }

/* ---------- 導覽與路由 ---------- */
const drawNav = id => { $('#nav').innerHTML = NAV.map(([h, t, s]) => `<a href="#${h}"${t === id ? ' aria-current="page"' : ''}>${t}<small>${s}</small></a>`).join(''); $('#herename').textContent = id }
const shut = () => { for (const [b, p] of [['#navbtn', '#nav'], ['#sbtn', '#search']]) { $(b).setAttribute('aria-expanded', false); $(p).classList.remove('on') } $('#hits').hidden = true }
const toggle = (b, p) => { const on = $(b).getAttribute('aria-expanded') !== 'true'; shut(); $(b).setAttribute('aria-expanded', on); $(p).classList.toggle('on', on); return on }
let first = true
const route = () => {
  const h = location.hash.slice(1) || 'scale-package'
  if (h === 'main') return
  shut(); stop()
  const m = h.match(/^scale-([a-z]+)(?:-(\w+))?$/)
  let sec = '尺度', title = '尺度'
  if (m && scales.some(s => s.id === m[1])) {
    scale = scales.find(s => s.id === m[1]); part = scale.parts.find(p => p.id === m[2]) || null
    drawHome(); title = part ? part.name : scale.name
  } else if (layerOf[h]) { drawChain(layerOf[h]); sec = '供應鏈'; title = layerOf[h].name }
  else if (h === 'chain-map') { drawChainMap(); sec = '供應鏈'; title = '公司地圖' }
  else if (h === 'companies') { drawCompanies(); sec = title = '公司' }
  else if (companies[h]) { drawDetail(h, companies[h], 'company'); sec = '公司'; title = companies[h].name }
  else if (products[h]) { drawDetail(h, products[h], 'product'); sec = '供應鏈'; title = products[h].name }
  else { const n = NAV.find(x => x[0] === h); drawLater(n ? n[1] : '找不到這一頁'); sec = n ? n[1] : '尺度'; title = sec }
  drawNav(sec); setTitle(title)
  // 首頁返回時焦點回到剛才選的零件或尺度，其他頁落在標題
  const spot = m && (part ? tag(part.id) : $('.scales [aria-pressed=true]'))
  if (!first) { scrollTo(0, 0); (spot || $('h1', main))?.focus({ preventScroll: true }) }
  if (m && part) reveal()
  first = false
}
addEventListener('hashchange', route)
main.addEventListener('click', e => {
  const s = e.target.closest('[data-scale]'), p = e.target.closest('[data-part]')
  if (s) {
    stop(); go(scales.findIndex(x => x.id === s.dataset.scale))
    const b = $('.scales [aria-pressed=true]')
    if (s !== b) { b.focus({ preventScroll: true }); if (b.getBoundingClientRect().top < 60) $('.scales').scrollIntoView() }
  } else if (p) pick(p.dataset.part)
  else if (e.target.closest('[data-back]')) unpick()
  else if (e.target.closest('.railbtn')) { const b = e.target.closest('.railbtn'), on = b.getAttribute('aria-expanded') !== 'true'; b.setAttribute('aria-expanded', on); $('#rail').classList.toggle('on', on) }
  else { let g = e.target.closest('#stage .now [data-p]'); while (g && !scale.parts.some(x => x.id === g.dataset.p)) g = g.parentElement.closest('[data-p]'); if (g) pick(g.dataset.p) }
})
main.addEventListener('keydown', e => {
  const b = e.target.closest('.scales button'); if (!b || !/^Arrow/.test(e.key)) return
  const all = $$('.scales button'), d = /Right|Down/.test(e.key) ? 1 : -1, n = all[all.indexOf(b) + d]
  if (n) { e.preventDefault(); n.focus() }
})
narrow.addEventListener('change', () => { if ($('#tell')) showPart() })
document.fonts?.ready.then(() => wire())
$('#navbtn').onclick = () => toggle('#navbtn', '#nav')
$('#sbtn').onclick = () => { if (toggle('#sbtn', '#search')) $('#q').focus() }
addEventListener('keydown', e => { if (e.key !== 'Escape') return; const b = $('[aria-expanded=true].here,[aria-expanded=true].sbtn'); if (b) { shut(); b.focus() } else if (!$('#hits').hidden) shut(); else if (part && $('#tell')) unpick() })
document.addEventListener('click', e => { if (!e.target.closest('.top')) shut() })

/* ---------- 搜尋：零件、產品、公司、供應鏈 ---------- */
const pool = [
  ...scales.flatMap(s => s.parts.map(p => ['硬體零件', '#scale-' + s.id + '-' + p.id, p.name, s.name, p.name])),
  ...Object.values(catalog).map(p => ['產品', '#' + p.id, p.name, p.layer.name, [p.name, p.name_en, ...(products[p.id]?.aliases || [])].join(' ')]),
  ...index.map(c => ['公司', '#' + c.id, c.name, tk(c.id), [c.name, tk(c.id), ...c.aliases, ...made(c.id).map(p => p.role)].join(' ')]),
  ...layers.map(l => ['供應鏈', '#' + l.id, l.name, l.question, l.name + l.title + l.question]),
]
$('#q').oninput = () => {
  const q = $('#q').value.trim().toLowerCase(), box = $('#hits')
  box.hidden = !q; if (!q) return
  const hit = pool.filter(x => x[4].toLowerCase().includes(q))
  box.innerHTML = ['硬體零件', '產品', '公司', '供應鏈'].map(k => { const r = hit.filter(x => x[0] === k); return r.length ? `<h2>${k}</h2>${r.slice(0, 6).map(x => `<a href="${x[1]}">${esc(x[2])}<span>${esc(x[3])}</span></a>`).join('')}` : '' }).join('') || '<p>找不到。試試公司代號，或較短的關鍵字。</p>'
}
$('#search').onsubmit = e => { e.preventDefault(); $('#hits a')?.click() }
$('#hits').onclick = e => { if (e.target.closest('a')) { $('#q').value = ''; shut() } }
route()
}
