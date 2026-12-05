'use client';

import {useState, type CSSProperties} from 'react';
import Link from 'next/link';
import {useSearchParams} from 'next/navigation';
import {useResearch, type ResearchDetail, type ResearchGraph} from '@/lib/research-api';
import {useResearchManifest} from '@/lib/research-manifest';

const parts = [
  {id:'compute', label:'運算托盤', product:'product-ai-gpu-accelerator', amount:'18 個托盤', color:'#4167aa', top:'22%', height:'42%',
    text:'每個運算托盤有四顆 B300 和兩顆 Grace CPU。GPU 與 CPU 的冷板接到液冷歧管。'},
  {id:'fabric', label:'NVSwitch 托盤', product:'product-ai-rack-system', amount:'9 個托盤', color:'#7761a5', top:'5%', height:'16%',
    text:'機櫃內的 NVLink 交換托盤讓不同運算托盤的 GPU 能交換資料。這是機櫃內的 scale-up 互連。'},
  {id:'memory', label:'HBM3E', product:'product-hbm-stack', amount:'GPU 封裝內', color:'#ad6c3a', top:'32%', height:'12%',
    text:'GB300 的 HBM3E 位在 GPU 封裝內。圖上標出它所在的運算托盤，細部尺寸以 GPU 文件為準。'},
  {id:'power', label:'電源架', product:'product-power-shelf-psu', amount:'8 個電源架', color:'#a15438', top:'66%', height:'26%',
    text:'電源架把機櫃供電整合到 busbar。供電用量依負載、冗餘配置和場址條件判讀。'},
  {id:'cooling', label:'液冷歧管', product:'product-rack-manifold', amount:'機櫃背面', color:'#287e7d', top:'13%', height:'72%',
    text:'機櫃歧管分送冷卻液到運算托盤內的冷板，實際液路依場址和廠商設計配置。'},
] as const;

type Part = (typeof parts)[number];

export function RackExplorer() {
  const params = useSearchParams();
  const manifest = useResearchManifest(params.toString());
  const release = params.get('release_id') || manifest.data?.release_id;
  const [selected, select] = useState<Part>(parts[0]);
  const [angle, setAngle] = useState(-22);
  const [exploded, setExploded] = useState(false);
  const [mode, setMode] = useState<'spatial'|'list'>('spatial');
  const detail=useResearch<ResearchDetail>(release ? '/api/v2/products/' + selected.product + '?' + new URLSearchParams({release_id:release}) : null);
  const graph=useResearch<ResearchGraph>(release ? '/api/v2/graphs?' + new URLSearchParams({release_id:release,root:selected.product,depth:'1'}) : null);
  const companies = graph.data?.data.nodes.filter(node=>node.kind==='company'&&graph.data?.data.edges.some(
    edge=>edge.kind==='capability'&&edge.source===node.id&&edge.target===selected.product)) || [];
  const product = detail.data?.data;
  const href=(id:string)=>'/next?' + new URLSearchParams({focus:id,...(release ? {release_id:release} : {})});
  return <div className="rack">
    <header className="rack-header"><Link href={href('product-ai-rack-system')}>AI 整機櫃研究</Link><h1>GB300 NVL72 機櫃圖解</h1>
      <p>沿著運算、互連、配電與液路，查看元件的用途與可查證的供應商。</p></header>
    <div className="rack-columns">
      <section aria-label="機櫃組件">
        <div className="rack-controls" role="group" aria-label="圖解模式">
          <button aria-pressed={mode==='spatial'} onClick={()=>setMode('spatial')}>3D</button>
          <button aria-pressed={mode==='list'} onClick={()=>setMode('list')}>2D 清單</button>
        </div>
        {mode==='spatial' && <>
          <div className="rack-scene">
            <div className="rack-model" style={{'--angle':angle+'deg'} as CSSProperties}>
              <div className="rack-plane rack-plane-back" aria-hidden="true"/>
              <div className="rack-plane rack-plane-side" aria-hidden="true"/>
              <div className="rack-plane rack-plane-top" aria-hidden="true"/>
              {parts.map((part,index)=><button key={part.id} type="button" className={'rack-part rack-part-'+part.id}
                style={{'--part':part.color,'--part-top':part.top,'--part-height':part.height,
                  '--offset':exploded ? (part.id==='cooling' ? -38 : 30 + index*13)+'px' : '0px',
                  '--slide':exploded && part.id==='memory' ? '64px' : '0px'} as CSSProperties}
                aria-label={part.label} aria-pressed={selected.id===part.id} onClick={()=>select(part)}><span>{part.label}</span></button>)}
            </div>
          </div>
          <div className="rack-controls">
            <label>旋轉角度 <input type="range" min="-65" max="60" value={angle} onChange={event=>setAngle(Number(event.target.value))}/></label>
            <button aria-pressed={exploded} onClick={()=>setExploded(value=>!value)}>{exploded?'合上機櫃':'拆解機櫃'}</button>
          </div>
        </>}
        <ul className="rack-legend" aria-label="零件清單">{parts.map(part=><li key={part.id}>
          <button aria-pressed={selected.id===part.id} onClick={()=>select(part)}>
            <span className="rack-key" style={{backgroundColor:part.color}} aria-hidden="true"/>
            <span>{part.label}</span><small>{part.amount}</small>
          </button></li>)}</ul>
      </section>
      <section className="rack-reading" aria-live="polite" aria-label="選定組件">
        <h2>{selected.label}</h2><p>{selected.amount}</p><p>{selected.text}</p>
        {product ? <><p>{product.summary}</p><Link href={href(product.id)}>閱讀產品與證據</Link></> :
          detail.error || manifest.error ? <p role="status">此研究版本暫無法讀取產品。</p> : <p role="status">正在讀取產品…</p>}
        {companies.length>0&&<><h3>有產品證據的公司</h3><ul>{companies.map(company=><li key={company.id}><Link href={href(company.id)}>{company.name}</Link></li>)}</ul></>}
        <p><a href="https://docs.nvidia.com/reference-architectures/nvl72-ai-factory/components" target="_blank" rel="noreferrer">原廠參考架構</a></p>
        <small>參考配置示意，比例與托盤排列經簡化。</small>
      </section>
    </div>
  </div>;
}
