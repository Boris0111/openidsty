'use client';
import {useEffect,useState,type ReactNode} from 'react';
import Link from 'next/link';
import type {SpecDiagram,SpecDiagramRef,SpecStatus} from '@/lib/research-api';
import {ResearchIllustrations} from './ResearchIllustrations';

const documentKinds:Record<string,string>={roadmap:'路線圖（規劃）','vendor-explanation':'廠商說明','formal-specification':'正式規範',draft:'草案',informative:'參考資料'};

export function processHref(productUrl:string, target?:{step?:string;node?:string}){
  const url=new URL(productUrl,'http://local');
  url.searchParams.set('panel','process');
  if(target?.step!==undefined)url.searchParams.set('step',target.step);
  else if(target?.node)url.searchParams.set('node',target.node);
  return url.pathname+url.search;
}

export function SourceNotes({diagram, labels, productUrl, scope, expanded}: {
  diagram: SpecDiagram; labels: string[]; productUrl: string; scope?: string; expanded?: boolean;
}) {
  return <>{[...new Set(labels)].map(label => {
    const source = diagram.sources.find(item => item.label === label);
    if (!source) return null;
    const heading = <>{label} · {scope || source.statement}</>;
    const body = <>
      {scope && <p>{source.statement}</p>}
      {source.evidence.map((evidence, index) => <p key={index}>
        <a href={evidence.url} target="_blank" rel="noreferrer">{evidence.title} ↗</a>{' '}
        {[evidence.publisher, evidence.document_kind && documentKinds[evidence.document_kind], evidence.version_label,
          evidence.published, evidence.locator, evidence.applicable_period, evidence.stance === 'counter' ? '反向證據' : null].filter(Boolean).join(' · ')}
      </p>)}
      <p>{source.confidence} · 查核 {source.reviewed}　<Link href={productUrl + '#claim-' + source.claim_id}>看研究主張</Link></p>
    </>;
    return expanded ? <div key={label} className="rs-spec-source"><h4>{heading}</h4>{body}</div> :
      <details key={label} className="rs-spec-source"><summary>{heading}</summary>{body}</details>;
  })}</>;
}

export function SpecDate({date}:{date:string}){
  const [stale,setStale]=useState(false);
  useEffect(()=>{setStale((Date.now()-Date.parse(date+'T00:00:00Z'))/86400000>60)},[date]);
  return <p className="rs-spec-asof">資料截至 {date}{stale&&' · 已超過 60 天，交期可能已變動。'}</p>;
}

export function StatusBadge({status}:{status:SpecStatus}){
  const level={tight:'紅',strained:'黃',normal:'正常'}[status.level];
  const value=status.basis==='lead-time'?status.multiplier?.display:status.basis==='allocation'?'配額':'排到 '+status.booked_until;
  return <span className="rs-spec-badge" data-level={status.level}>{level}｜{value}</span>;
}

export function ProductSpecSummary({diagram,productUrl,research,claimIds}:{diagram:SpecDiagram;productUrl:string;research:ReactNode;claimIds:Set<string>}){
  const status=diagram.nodes.find(node=>node.kind==='product')?.status;
  const periods=status?diagram.sources.filter(s=>status.sources.includes(s.label)).flatMap(s=>s.evidence.map(e=>e.applicable_period)):[];
  const structure=diagram.structure;
  useEffect(()=>{
    function reveal(){
      const target=document.getElementById(window.location.hash.slice(1));
      if(!target)return;
      for(let el:HTMLElement|null=target;el;el=el.parentElement){
        if(el instanceof HTMLDetailsElement)el.open=true;
      }
      target.scrollIntoView({block:'start'});
    }
    reveal();
    window.addEventListener('hashchange',reveal);
    return ()=>window.removeEventListener('hashchange',reveal);
  },[diagram]);
  return <section className="rs-spec rs-spec-summary" aria-label="產品規格圖解">
    <Link className="rs-process-entry" href={processHref(productUrl)}>查看製程與供應商</Link>
    <details id="structure"><summary id="position">實體結構與接入方式</summary>
      <p>{diagram.position.entry_note}</p>
      <p><strong>{structure.depicts}</strong></p>
      <ResearchIllustrations assets={structure.assets}/>
      {(diagram.position.sources.length + diagram.position.gaps.length + structure.sources.length + structure.gaps.length > 0) &&
        <details><summary>結構來源與註記</summary>
          <SourceNotes diagram={diagram} labels={diagram.position.sources} productUrl={productUrl} scope="接入方式" expanded/>
          {diagram.position.gaps.map(gap => <p key={gap}>{gap}</p>)}
          <SourceNotes diagram={diagram} labels={structure.sources} productUrl={productUrl} scope="實體結構" expanded/>
          {structure.gaps.map(gap => <p key={gap}>{gap}</p>)}
        </details>}
    </details>
    {status?.basis==='lead-time'&&<details><summary>歷史交期 · {status.current_text} · {Array.from(new Set(periods)).join('、')}</summary>
      <p>當期 {status.current_text}／正常 {status.normal_text}　<StatusBadge status={status}/></p>
      <p>{status.summary}</p>
      <SourceNotes diagram={diagram} labels={status.sources} productUrl={productUrl}/>
    </details>}
    <details><summary>詳細研究與主張</summary>{research}
      {diagram.sources.filter(source=>!claimIds.has(source.claim_id)).map(source=>
        <article id={'claim-'+source.claim_id} key={source.claim_id}><strong>{source.statement}</strong>
          <SourceNotes diagram={diagram} labels={[source.label]} productUrl={productUrl}/></article>)}
    </details>
    <SpecDate date={diagram.as_of}/>
  </section>;
}

export function SpecDiagramRefs({refs,href}:{refs:SpecDiagramRef[];href:(id:string)=>string}){
  if(!refs.length)return null;
  return <section className="rs-spec-refs-list" aria-labelledby="spec-refs-title"><h3 id="spec-refs-title">出現在哪些規格圖解</h3><ul>{refs.map(ref=><li key={ref.product_id+':'+ref.node_id}>
    <Link href={processHref(href(ref.product_id),{step:ref.step_id,node:ref.node_id})}>{ref.product_name}</Link>　{ref.node_label}
  </li>)}</ul></section>;
}
