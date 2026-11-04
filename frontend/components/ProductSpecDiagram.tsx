'use client';
import {useEffect,useLayoutEffect,useRef,useState,type FocusEvent,type MouseEvent} from 'react';
import Link from 'next/link';
import type {SpecDiagram,SpecDiagramRef,SpecNode,SpecPart,SpecSource,SpecStatus,SpecSupplier} from '@/lib/research-api';
import {ResearchIllustrations} from './ResearchIllustrations';

// Every product's spec diagram reads the same way: where it enters the chain, what it is made of, then the process
// tree with suppliers and dated supply status. Numbers, codes and S labels come from the API so the public snapshot
// shows exactly what the private service shows.

const STALE_DAYS=60;
const levelNames:Record<SpecStatus['level'],string>={tight:'紅',strained:'黃',normal:'正常'};
const documentKinds:Record<string,string>={roadmap:'路線圖','vendor-explanation':'廠商說明','formal-specification':'正式規範',draft:'草案',informative:'參考資料'};
export const SPEC_SECTIONS=['position','structure','process'] as const;

function badgeText(status:SpecStatus){
  const detail=status.basis==='lead-time'?status.multiplier?.display:status.basis==='allocation'?'配額':'排到 '+status.booked_until;
  return levelNames[status.level]+(detail?'｜'+detail:'');
}

function Badge({status}:{status:SpecStatus|null}){
  return status?<span className="rs-spec-badge" data-level={status.level}>{badgeText(status)}</span>:<span className="rs-spec-none">無交期數字</span>;
}

function SourceLabels({labels}:{labels:string[]}){
  if(!labels.length)return null;
  return <span className="rs-spec-labels">（{labels.map((label,index)=><span key={label}>{index>0&&'、'}<a href={'#spec-source-'+label}>{label}</a></span>)}）</span>;
}

function Supplier({supplier,href}:{supplier:SpecSupplier;href:(id:string)=>string}){
  const body=<>{supplier.name}<span className="rs-spec-code">{supplier.code}</span>
    {supplier.kind==='text'&&supplier.listed_as&&<span className="rs-spec-code">（母公司 {supplier.listed_as}）</span>}
    {supplier.taiwan&&<span className="rs-sr">（台廠）</span>}</>;
  return supplier.kind==='company'
    ?<Link className="rs-spec-chip" data-taiwan={supplier.taiwan} href={href(supplier.id)}>{body}</Link>
    :<span className="rs-spec-chip" data-taiwan={supplier.taiwan}>{body}</span>;
}

function StatusLine({status}:{status:SpecStatus}){
  const lead=status.basis==='lead-time'?<>交期：正常 {status.normal_text} → 目前 {status.current_text}</>:status.basis==='allocation'?<>限量配額</>:<>排程到 {status.booked_until}</>;
  return <div className="rs-spec-status"><p><strong>{lead}</strong></p><p>{status.summary}<SourceLabels labels={status.sources}/></p></div>;
}

function PartBody({part,href}:{part:SpecPart;href:(id:string)=>string}){
  return <>
    {part.note&&<p className="rs-spec-note">{part.note}</p>}
    {part.status&&<StatusLine status={part.status}/>}
    {part.suppliers.length>0&&<div className="rs-spec-chips">{part.suppliers.map((supplier,index)=><Supplier key={index} supplier={supplier} href={href}/>)}
      {part.sources.length>0&&<SourceLabels labels={part.sources}/>}</div>}
    {!part.suppliers.length&&part.sources.length>0&&<p className="rs-spec-note">來源<SourceLabels labels={part.sources}/></p>}
    {part.gaps.map(gap=><p key={gap} className="rs-spec-gap">{gap}</p>)}
  </>;
}

function Basis({labels,gaps,sources}:{labels:string[];gaps:string[];sources:SpecSource[]}){
  return <p className="rs-spec-basis-line">
    {labels.length>0&&<>依據：{labels.map((label,index)=>{
      const source=sources.find(item=>item.label===label),first=source?.evidence[0];
      const roadmap=source?.evidence.some(evidence=>evidence.document_kind==='roadmap');
      const meta=first?[first.publisher||first.title,first.document_kind?documentKinds[first.document_kind]||null:null,first.published].filter(Boolean).join('・'):'';
      return <span key={label}>{index>0&&'；'}<a href={'#spec-source-'+label}>{label}</a> {meta}{roadmap&&<em>規劃</em>}</span>;
    })}</>}
    {!labels.length&&gaps.length>0&&<>研究示意：</>}{gaps.length>0&&<span className="rs-spec-basis-gaps">{gaps.join(' ')}</span>}
  </p>;
}

type Edge={key:string;d:string;from:string;to:string;product:boolean};

function ProcessTree({diagram,href}:{diagram:SpecDiagram;href:(id:string)=>string}){
  const tree=useRef<HTMLDivElement>(null),cards=useRef(new Map<string,HTMLElement>());
  const [edges,setEdges]=useState<Edge[]>([]),[size,setSize]=useState({width:0,height:0}),[active,setActive]=useState<string|null>(null);
  const names=new Map(diagram.nodes.map(node=>[node.id,node.label]));
  const product=diagram.nodes.find(node=>node.kind==='product')?.id;
  useLayoutEffect(()=>{
    const root=tree.current;
    if(!root)return;
    let frame=0;
    const measure=()=>{
      cancelAnimationFrame(frame);
      frame=requestAnimationFrame(()=>{
        if(window.matchMedia('(max-width:800px)').matches){setEdges([]);return}
        const box=root.getBoundingClientRect(),dx=-box.left-root.clientLeft,dy=-box.top-root.clientTop;
        const next:Edge[]=[];
        for(const node of diagram.nodes)for(const target of node.feeds){
          const a=cards.current.get(node.id)?.getBoundingClientRect(),b=cards.current.get(target)?.getBoundingClientRect();
          if(!a||!b)continue;
          let d:string;
          if(Math.abs(a.left-b.left)<4){
            const x=a.left+a.width/2+dx;d=`M${x} ${a.bottom+dy} L${x} ${b.top+dy}`;
          }else{
            const x1=a.right+dx,y1=a.top+Math.min(a.height/2,32)+dy,x2=b.left+dx,y2=b.top+Math.min(b.height/2,32)+dy,mid=(x1+x2)/2;
            d=`M${x1} ${y1} C${mid} ${y1} ${mid} ${y2} ${x2} ${y2}`;
          }
          next.push({key:node.id+'>'+target,d,from:node.id,to:target,product:target===product});
        }
        setSize({width:root.scrollWidth,height:root.scrollHeight});setEdges(next);
      });
    };
    measure();
    const observer=new ResizeObserver(measure);observer.observe(root);cards.current.forEach(card=>observer.observe(card));
    document.fonts?.ready.then(measure).catch(()=>{});
    window.addEventListener('resize',measure);
    return()=>{cancelAnimationFrame(frame);observer.disconnect();window.removeEventListener('resize',measure)};
  },[diagram,product]);
  const focused=active?diagram.nodes.find(node=>node.id===active):undefined;
  const related=new Set(focused?[...focused.feeds,...focused.fed_by]:[]);
  const register=(id:string)=>(element:HTMLElement|null)=>{if(element)cards.current.set(id,element);else cards.current.delete(id)};
  const watch=(id:string)=>({onFocus:()=>setActive(id),onMouseEnter:()=>setActive(id),
    onBlur:(event:FocusEvent)=>{if(!event.currentTarget.contains(event.relatedTarget as Node|null))setActive(current=>current===id?null:current)},
    onMouseLeave:(event:MouseEvent)=>{if(!event.currentTarget.contains(document.activeElement))setActive(current=>current===id?null:current)}});
  // A render function, not a nested component: a component defined here would remount (and drop focus) on every render.
  const renderNode=(node:SpecNode)=>{
    return <article key={node.id} id={'spec-node-'+node.id} ref={register(node.id)} tabIndex={0} className="rs-spec-node" data-kind={node.kind}
      data-level={node.status?.level} data-active={active===node.id||undefined} data-related={related.has(node.id)||undefined} {...watch(node.id)}>
      <div className="rs-spec-head"><h5>{node.label}</h5><Badge status={node.status}/></div>
      <PartBody part={node} href={href}/>
      {node.equipment.length>0&&<ul className="rs-spec-equipment" aria-label={node.label+'的設備'}>{node.equipment.map((piece,index)=><li key={index} tabIndex={0}>
        <div className="rs-spec-head"><strong>{piece.label}</strong><Badge status={piece.status}/></div><PartBody part={piece} href={href}/>
      </li>)}</ul>}
      {node.ref&&<Link className="rs-spec-ref" href={href(node.ref.id)}>看「{node.ref.name}」研究</Link>}
      {node.feeds.length>0&&<p className="rs-spec-feeds">供給 → {node.feeds.map(target=>names.get(target)||target).join('、')}</p>}
    </article>;
  };
  return <><p className="rs-spec-scroll-hint">製程樹較寬，可在框內左右捲動，看到最右側的成品。</p><div className="rs-spec-scroll">
    <div className="rs-spec-tree" ref={tree} style={{gridTemplateColumns:`repeat(${diagram.stages.length},minmax(0,1fr))`}}>
      <svg className="rs-spec-edges" width={size.width} height={size.height} aria-hidden="true">
        <defs><marker id="rs-spec-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L8 4 L0 8 z" fill="context-stroke"/></marker></defs>
        {edges.map(edge=><path key={edge.key} d={edge.d} data-from={edge.from} data-to={edge.to} data-product={edge.product||undefined}
          data-active={active&&(edge.from===active||edge.to===active)||undefined} markerEnd="url(#rs-spec-arrow)"/>)}
      </svg>
      {diagram.stages.map(stage=><div key={stage.id} className="rs-spec-stage" data-stage={stage.id}><h4>{stage.label}</h4>
        {diagram.nodes.filter(node=>node.stage===stage.id).map(renderNode)}</div>)}
    </div>
  </div></>;
}

export function ProductSpecDiagram({diagram,productName,claimIds,href}:{diagram:SpecDiagram;productName:string;claimIds:Set<string>;href:(id:string)=>string}){
  const [stale,setStale]=useState(false);
  useEffect(()=>{
    // Computed in the reader's browser, so the public snapshot ages the same way as the private service.
    const days=(Date.now()-Date.parse(diagram.as_of+'T00:00:00Z'))/86400000;
    setStale(days>STALE_DAYS);
  },[diagram.as_of]);
  useEffect(()=>{
    // A shared #position / #structure / #process or #spec-node-… link lands once the diagram has rendered.
    const hash=decodeURIComponent(window.location.hash.slice(1));
    if(!(SPEC_SECTIONS as readonly string[]).includes(hash)&&!hash.startsWith('spec-node-'))return;
    const frame=requestAnimationFrame(()=>{
      const target=document.getElementById(hash);
      if(!target)return;
      target.scrollIntoView({block:'start'});
      if(hash.startsWith('spec-node-'))target.focus({preventScroll:true});
    });
    return()=>cancelAnimationFrame(frame);
  },[diagram]);
  const {position,structure}=diagram;
  return <section className="rs-spec" aria-label="產品規格圖解">
    <div className="rs-spec-top"><h2>{productName}規格圖解</h2><p className="rs-spec-asof">資料截至 {diagram.as_of}</p></div>
    {stale&&<p className="rs-spec-stale" role="note">資料截至 {diagram.as_of}，已超過 {STALE_DAYS} 天，交期可能已變動；以下數字與來源仍是當時的查核結果。</p>}
    <ul className="rs-spec-legend" aria-label="圖例">
      <li><span className="rs-spec-badge" data-level="tight">紅</span><span className="rs-spec-badge" data-level="strained">黃</span>越紅越卡</li>
      <li><span className="rs-spec-chip" data-taiwan="true">台廠</span>台廠銅色</li>
      <li>倍數＝目前交期 ÷ 正常交期</li>
      <li>供應商名單是有供應能力的候選，不代表已確認對特定客戶的交易</li>
    </ul>
    <nav className="rs-spec-nav" aria-label="規格圖解段落"><a href="#position">① 供應鏈位置</a><a href="#structure">② 實體結構</a><a href="#process">③ 製程與供應商</a></nav>
    <section id="position" aria-labelledby="spec-position-title"><h3 id="spec-position-title">① 供應鏈位置</h3>
      <ol className="rs-spec-chain">{position.chain.map((step,index)=><li key={index} data-entry={index+1===position.enters_at||undefined}>
        {step.items.map((item,itemIndex)=><div key={itemIndex} className="rs-spec-chain-item">
          {item.ref?<Link href={href(item.ref.id)}><strong>{item.label}</strong></Link>:<strong>{item.label}</strong>}{item.note&&<span>{item.note}</span>}</div>)}
        {index+1===position.enters_at&&<div className="rs-spec-entry"><strong>{productName}</strong><span>{position.entry_note}</span><a href="#process">材料與設備 → 製程段</a></div>}
      </li>)}</ol>
      <Basis labels={position.sources} gaps={position.gaps} sources={diagram.sources}/>
    </section>
    <section id="structure" className="rs-spec-structure" aria-labelledby="spec-structure-title"><h3 id="spec-structure-title">② 實體結構</h3>
      <p className="rs-spec-depicts">所示：{structure.depicts}</p>
      {structure.assets.length>0?<ResearchIllustrations assets={structure.assets}/>:<p className="rs-spec-gap">結構圖目前無法讀取，可先閱讀下方製程樹與來源。</p>}
      <Basis labels={structure.sources} gaps={structure.gaps} sources={diagram.sources}/>
    </section>
    <section id="process" aria-labelledby="spec-process-title"><h3 id="spec-process-title">③ 製程與供應商</h3>
      <ProcessTree diagram={diagram} href={href}/>
    </section>
    {diagram.sources.length>0&&<section className="rs-spec-sources" aria-labelledby="spec-sources-title"><h3 id="spec-sources-title">規格圖解來源</h3>
      <ol>{diagram.sources.map(source=><li key={source.label} id={'spec-source-'+source.label}>
        <strong>{source.label}</strong> {source.statement}
        {source.evidence.map((evidence,index)=><span key={index} className="rs-spec-evidence"><a href={evidence.url} target="_blank" rel="noreferrer">{evidence.title}</a>
          {[evidence.publisher&&evidence.publisher!==evidence.title?evidence.publisher:null,evidence.document_kind?documentKinds[evidence.document_kind]:null,
            evidence.version_label,evidence.published,evidence.applicable_period].filter(Boolean).map(text=><span key={text}>　{text}</span>)}
          {evidence.stance==='counter'&&<span>　反向證據</span>}</span>)}
        {claimIds.has(source.claim_id)&&<a className="rs-spec-claim-link" href={'#claim-'+source.claim_id}>看研究主張</a>}
      </li>)}</ol>
    </section>}
  </section>;
}

export function SpecDiagramRefs({refs,href}:{refs:SpecDiagramRef[];href:(id:string)=>string}){
  if(!refs.length)return null;
  return <section className="rs-spec-refs-list" aria-labelledby="spec-refs-title"><h3 id="spec-refs-title">出現在哪些規格圖解</h3><ul>{refs.map(ref=><li key={ref.product_id+':'+ref.node_id}>
    <Link href={href(ref.product_id)+'#spec-node-'+ref.node_id}>{ref.product_name}</Link><span>　{ref.node_label}</span>
  </li>)}</ul></section>;
}
