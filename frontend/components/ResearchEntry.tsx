'use client';
import {useLayoutEffect,useRef} from 'react';
import Link from 'next/link';
import {useSearchParams} from 'next/navigation';
import type {AtlasEntry} from '@/lib/research-atlas';

const levels:Record<string,string>={intro:'入門',core:'核心',advanced:'進階'};

/** Page-level reading of every representative-company list; no company is marked with a degree of evidence. */
export function RepresentativeNote(){
  return <p className="rs-scope-note">代表公司整理自公開產業資料，表示公司在這個產品領域的角色，不代表公司之間有具名供貨關係。</p>;
}

/** Reading state in the URL. The History API keeps it instant and shareable: no server round trip for a toggle or a keystroke. */
export function useReadingState(){
  const params=useSearchParams();
  function change(values:Record<string,string|null>,replace=false){
    const next=new URLSearchParams(window.location.search);
    for(const [key,value] of Object.entries(values))if(value)next.set(key,value);else next.delete(key);
    const url=window.location.pathname+'?'+next;
    if(url!==window.location.pathname+window.location.search)window.history[replace?'replaceState':'pushState'](null,'',url);
  }
  return {params,change};
}

/** One product entry, read the same way in the overview and in each supply chain. Parts a release never authored are left out. */
export function ResearchEntry({entry,open,onToggle,href}:{entry:AtlasEntry;open:boolean;onToggle:()=>void;href:(id:string)=>string}){
  const row=useRef<HTMLElement>(null),kept=useRef<number|null>(null);
  // Opening an entry closes the previous one; keep the row the reader just used where it was on screen.
  useLayoutEffect(()=>{
    if(kept.current!==null&&row.current)window.scrollBy({top:row.current.getBoundingClientRect().top-kept.current,behavior:'instant'});
    kept.current=null;
  },[open]);
  return <details className="rs-entry" id={'entry-'+entry.id} open={open} onToggle={event=>{if(event.currentTarget.open&&!open)onToggle()}}>
    <summary ref={row} onClick={event=>{event.preventDefault();kept.current=row.current!.getBoundingClientRect().top;onToggle()}}>
      <span className="rs-entry-name"><strong>{entry.name}</strong>{entry.name_en&&<span lang="en">{entry.name_en}</span>}</span>
      {entry.level&&levels[entry.level]&&<span className="rs-entry-level" data-level={entry.level}>{levels[entry.level]}</span>}
      <span className="rs-entry-summary">{entry.summary}</span>
    </summary>
    <div className="rs-entry-body">
      {entry.plain&&<section><h5>白話解釋</h5><p>{entry.plain}</p></section>}
      {entry.definition&&<section><h5>定義</h5><p>{entry.definition}</p></section>}
      {entry.why&&<section><h5>為什麼重要</h5><p>{entry.why}</p></section>}
      {entry.watch.length>0&&<section><h5>觀察重點</h5><ul>{entry.watch.map(item=><li key={item}>{item}</li>)}</ul></section>}
      {entry.companies.length>0&&<section><h5>代表公司</h5><ul className="rs-entry-companies">{entry.companies.map(company=><li key={company.id}>
        <Link href={href(company.id)}>{company.name}</Link>{company.role&&<span>{company.role}</span>}</li>)}</ul></section>}
      <p><Link className="rs-entry-more" href={href(entry.id)}>閱讀產品頁：{entry.name}</Link></p>
    </div>
  </details>;
}
