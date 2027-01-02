// 把公開快照、Atlas 的圖與文字、三個來源檔組成單一 HTML。只讀取輸入，不修改任何正式資料。
// 用法：node build.mjs <ai-compute-atlas 目錄> <公開快照目錄> <輸出.html>
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const [atlasDir, snapDir, out] = process.argv.slice(2)
if (!out) throw new Error('用法：node build.mjs <atlas> <snapshot> <out.html>')
const read = (...p) => fs.readFileSync(path.join(...p), 'utf8')
const json = (...p) => JSON.parse(read(...p)).data

// 1. Atlas：七個尺度與零件。營收、市占、產能估計不收。
const ctx = { window: {}, document: {}, console }
vm.createContext(ctx)
vm.runInContext(read(atlasDir, 'data.js') + ';this.o={LEVELS,P,SRC}', ctx)
const { LEVELS, P, SRC } = ctx.o
const COMMERCIAL = /營收|市占|毛利|產能|美元|售價/
const slugs = ['transistor', 'die', 'package', 'tray', 'rack', 'hall', 'campus']
// 零件 → 產品的初步對照（inference，第 3 段逐筆核對）
const MAP = {
  metal: ['advanced-logic-wafer'], gaa: ['advanced-logic-wafer'], euv: ['lithography-system', 'photoresist'], sd: ['advanced-logic-wafer'], sheet: ['deposition-etch-tool'], bspr: ['advanced-logic-wafer'],
  d2d: ['interface-ip'], phy: ['interface-ip', 'hbm-stack'], reticle: ['lithography-system'], tensor: ['ai-gpu-accelerator', 'custom-ai-asic'], sram: [], cio: ['interface-ip'],
  hbm: ['hbm-stack'], cdie: ['ai-gpu-accelerator', 'advanced-logic-wafer'], iodie: ['interface-ip'], interposer: ['2p5d-interposer-package'], abf: ['abf-substrate', 'substrate-build-up-dielectric'], lid: ['cold-plate'],
  nic: ['datacenter-network-adapter'], vera: ['processor-ip'], gpu: ['ai-gpu-accelerator'], loop: ['cold-plate', 'liquid-quick-disconnect'], vrm: ['power-module', 'pmic-voltage-regulator'], nvconn: ['high-speed-connector'],
  ctray: ['ai-rack-system'], swtray: [], spine: ['cable-assembly', 'high-speed-connector'], nvl: ['ai-rack-system'], pshelf: ['power-shelf-psu', 'rack-battery-backup'], manifold: ['rack-manifold'],
  optic: ['optical-transceiver', 'optical-dsp', 'inp-laser-chip'], tor: ['datacenter-switch', 'ethernet-switch-asic'], lpx: [], rowr: ['ai-rack-system'], busway: ['datacenter-busway'], cdu: ['liquid-to-liquid-cdu'],
  hall: ['hyperscale-ai-capacity'], grid: ['datacenter-transformer', 'datacenter-switchgear'], gen: [], bess: [], chill: [], across: ['fiber-cable-assembly'],
}
const scales = LEVELS.map((l, i) => ({
  id: slugs[i], fig: l.id, name: l.n, size: l.z, solves: l.q, wall: l.wall,
  parts: l.p.map(id => {
    const p = P[id]
    return {
      id, name: p.n, tag: p.t, cat: p.c, spec: COMMERCIAL.test(p.s) ? '' : p.s, what: p.w, why: p.y,
      specs: (p.k || []).filter(r => !COMMERCIAL.test(r.join(''))),
      sources: (p.r || []).filter(k => SRC[k]).map(k => SRC[k].slice(0, 2)),
      products: MAP[id].map(x => 'product-' + x),
    }
  }),
}))

// 2. 公開快照：供應鏈、產品、公司
const atlas = json(snapDir, 'v2', 'atlas.json')
const claims = list => (list || []).map(c => ({ s: c.statement, c: c.confidence, d: c.reviewed, e: c.evidence.map(e => ({ t: e.title, u: e.url, p: e.applicable_period || '' })) }))
const load = dir => Object.fromEntries(fs.readdirSync(path.join(snapDir, 'v2', dir)).filter(f => f.endsWith('.json')).map(f => {
  const d = json(snapDir, 'v2', dir, f)
  return [d.id, { name: d.name, summary: d.summary, reviewed: d.reviewed, md: d.markdown, claims: claims(d.claims), gaps: d.content.gaps || [], aliases: d.content.aliases || [], chains: (d.chains || []).map(c => ({ id: c.id, products: c.products.map(p => p.id || p) })) }]
}))
const products = load('products')
const companies = load('companies')
const chainText = Object.fromEntries(fs.readdirSync(path.join(snapDir, 'v2', 'applications')).map(f => {
  const d = json(snapDir, 'v2', 'applications', f), c = d.content
  return [d.id, { conditions: c.adoption_conditions || [], bottlenecks: c.bottlenecks || [], limits: c.substitution_limits || [], gaps: c.gaps || [], reviewed: d.reviewed }]
}))

// 3. 供應鏈圖解：10 種顏色換成 Atlas 配色。SVG 以 <img> 載入，深淺色寫在檔案自己的 <style>
const LIGHT = { zone: '#eef2ff', bg: '#ffffff', ink: '#0b0d14', mut: '#525a70', st: '#66708c', me: '#00a07e', ic: '#e8720c', pw: '#c2257a', cool: '#1f9ad6', hot: '#c8371f' }
const DARK = { zone: '#131a31', bg: '#0a0d18', ink: '#eef1fb', mut: '#a6aec8', st: '#8d97b5', me: '#19b596', ic: '#e8772a', pw: '#c43580', cool: '#3aa3dc', hot: '#f0806a' }
const vars = o => Object.entries(o).map(([k, v]) => `--${k}:${v}`).join(';')
// 重點框用該圖主題的零件類別色；冷卻圖的說明文字提到藍色與紅色，所以保留冷藍與熱紅
const TONE = { 'hbm-stack': 'me', 'package-layers': 'ic', 'power-conversion-chain': 'pw', 'network-tiers': 'ic', 'laminate-to-board': 'st', 'test-insertions': 'st' }
const paint = (name, svg) => {
  const loop = name === 'cooling-loop', tone = loop ? 'hot' : TONE[name], mix = t => `color-mix(in srgb,var(--${t}) 18%,var(--bg))`
  const map = { '#267a97': loop ? 'var(--cool)' : 'var(--st)', '#e3eef3': loop ? mix('cool') : 'var(--bg)', '#c14c38': `var(--${tone})`, '#fae9e4': mix(tone), '#f3f6f7': 'var(--zone)', '#16343a': 'var(--ink)', '#526575': 'var(--mut)', '#203d46': 'var(--ink)', '#a13b2b': 'var(--hot)', '#7d8f96': 'var(--st)', '#fff': 'var(--bg)', white: 'var(--bg)' }
  return svg.replace(/(fill|stroke)="(#[0-9a-f]{3,6}|white)"/gi, (_, a, c) => { if (!map[c.toLowerCase()]) throw new Error(`未對應的顏色 ${name} ${c}`); return `${a}="${map[c.toLowerCase()]}"` })
    .replace(/(<svg[^>]*>)/, `$1<style>svg{${vars(LIGHT)}}@media(prefers-color-scheme:dark){svg{${vars(DARK)}}}</style>`)
}
const FIGS = { 'application-ai-memory': 'hbm-stack', 'application-chip-integration': 'package-layers', 'application-ai-rack-power': 'power-conversion-chain', 'application-ai-rack-cooling': 'cooling-loop', 'application-ai-networking': 'network-tiers', 'application-server-assembly': 'laminate-to-board', 'application-chip-test': 'test-insertions' }
const mapDir = path.resolve(here, '../../../../industry-map/assets')
const figures = {}
for (const [chain, name] of Object.entries(FIGS)) {
  figures[chain] = ['desktop', 'mobile'].map(v => {
    const svg = paint(name, read(mapDir, `${name}-${v}.svg`))
    return 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64')
  })
}

const data = { scales, layers: atlas.layers, index: atlas.companies, products, companies, chainText, figures }
const safe = s => s.replace(/<\/(script)/gi, '<\\/$1')
const html = read(here, 'shell.html')
  .replace('/*STYLE*/', () => read(here, 'style.css'))
  .replace('/*DATA*/', () => 'const DATA=' + safe(JSON.stringify(data)).replace(/</g, '\\u003c'))
  .replace('/*FIGURES*/', () => safe(read(atlasDir, 'figures.js')))
  .replace('/*APP*/', () => safe(read(here, 'app.js')))
fs.mkdirSync(path.dirname(out), { recursive: true })
fs.writeFileSync(out, html)
console.log(out, Math.round(html.length / 1024) + ' KB', scales.reduce((n, s) => n + s.parts.length, 0) + ' 零件', Object.keys(products).length + ' 產品', Object.keys(companies).length + ' 公司')
