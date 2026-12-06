'use client';

import {useEffect,useState} from 'react';
import Link from 'next/link';
import {useResearch} from '@/lib/research-api';
import {PUBLIC_SNAPSHOT,SNAPSHOT_RELEASE} from '@/lib/public-snapshot';

const categories={
  macro:'總體與政策',
  industry:'產業觀點',
  institutional:'機構研究',
};
type Category=keyof typeof categories;
type Highlight={
  id:string; date:string; title:string; summary:string; url:string;
  category:Category; author:string; publisher:string; watch:string;
};
type Disclosure={id:string;date:string;company_id:string;company:string;title:string;url:string;locator:string};
type Entry=Highlight|Disclosure;
type Coverage={source:string;name:string;status:'observed'|'gap';withheld?:number};
type Feed={through:string;start:string;coverage:Coverage[];items:Entry[];truncated:boolean};
type ArchiveIndex=Omit<Feed,'items'|'truncated'>&{
  release_id:string;months:string[];research_months?:string[];disclosure_months?:string[];
  highlights?:Highlight[];published_at:string;
};
type Archive={month:string;items?:Entry[];error?:true};

function isHighlight(item:Entry):item is Highlight {
  return 'category' in item;
}

function latestHighlights(items:Entry[]) {
  return Object.keys(categories).flatMap(category=>items.filter(
    (item):item is Highlight=>isHighlight(item)&&item.category===category
  ).slice(0,2));
}

function Highlights({items}:{items:Highlight[]}) {
  if (!items.length) return <p>這段期間尚無經核對的研究重點。</p>;
  const groups=Object.entries(categories)
    .map(([category,label])=>({category,label,entries:items.filter(item=>item.category===category)}))
    .filter(group=>group.entries.length)
    .sort((left,right)=>right.entries[0].date.localeCompare(left.entries[0].date));
  return <div className="brief-research">{groups.map(({category,label,entries})=><section key={category} aria-label={label}>
      <h2>{label}</h2>
      {entries.map(item=><article key={item.id} className="brief-note">
        <p className="brief-meta"><time dateTime={item.date}>{item.date}</time>　{item.publisher} · {item.author}</p>
        <h3>{item.title}</h3>
        <p>{item.summary}</p>
        <p><strong>接下來追蹤</strong>　{item.watch}</p>
        <a href={item.url} target="_blank" rel="noreferrer">閱讀原文<span className="sr-only">{item.title}</span></a>
      </article>)}
    </section>)}</div>;
}

function Disclosures({items,release}:{items:Disclosure[];release:string}) {
  const [selected,setSelected]=useState('');
  const dates=[...new Set(items.map(item=>item.date))].sort().reverse();
  const day=dates.includes(selected)?selected:dates[0];
  if (!day) return <p>這段期間沒有符合公開條件的公告。</p>;
  return <>
    <label>公告日期 <select value={day} onChange={event=>setSelected(event.target.value)}>
      {dates.map(date=><option key={date}>{date}</option>)}
    </select></label>
    <ul className="brief-list">{items.filter(item=>item.date===day).map(row=><li key={row.id}>
      <Link className="brief-company" href={'/next?'+new URLSearchParams({focus:row.company_id,release_id:release})}>{row.company}</Link>
      <h2>{row.title}</h2>
      <a href={row.url} title={row.locator} target="_blank" rel="noreferrer">官方來源</a>
      <p className="brief-meta">{row.locator}</p>
    </li>)}</ul>
  </>;
}

function coveredMonths(items:Entry[],research:boolean) {
  return [...new Set(items.filter(item=>isHighlight(item)===research).map(item=>item.date.slice(0,7)))].sort().reverse();
}

export function ResearchDaily() {
  const manifest=useResearch<{published_at:string}>(PUBLIC_SNAPSHOT?null:'/api/v2/manifest');
  const release=SNAPSHOT_RELEASE||manifest.data?.release_id;
  if (!release) return <p role="status">{manifest.error?'目前無法載入簡報版本。':'正在載入每日簡報…'}</p>;
  return <DailyFeed key={release} release={release}/>;
}

function DailyFeed({release}:{release:string}) {
  const local=useResearch<Feed>(PUBLIC_SNAPSHOT?null:'/api/v2/research-briefs?'+new URLSearchParams({release_id:release,days:'90'}));
  const [index,setIndex]=useState<ArchiveIndex|null>(null);
  const [indexError,setIndexError]=useState(false);
  const [archive,setArchive]=useState<Archive|null>(null);
  const [view,setView]=useState<'research'|'disclosures'>('research');
  const [researchMonth,setResearchMonth]=useState('');
  const [disclosureMonth,setDisclosureMonth]=useState('');

  useEffect(()=>{
    if (!PUBLIC_SNAPSHOT) return;
    const controller=new AbortController();
    fetch('/data/research/latest.json',{cache:'no-cache',signal:controller.signal}).then(async response=>{
      if (!response.ok) throw new Error();
      const data:ArchiveIndex=await response.json();
      if (data.release_id!==release || !data.months.every(month=>/^\d{4}-\d{2}$/.test(month))) throw new Error();
      if ([...(data.research_months||[]),...(data.disclosure_months||[])].some(month=>!data.months.includes(month))) throw new Error();
      setIndex(data);
    }).catch(()=>{if (!controller.signal.aborted) setIndexError(true)});
    return ()=>controller.abort();
  },[release]);

  const research=view==='research';
  const live=local.data?.data;
  const data=PUBLIC_SNAPSHOT?index:live;
  const localItems=live?.items;
  const researchMonths=index?.research_months||(localItems?coveredMonths(localItems,true):[]);
  const companyMonths=index?.disclosure_months||index?.months||(localItems?coveredMonths(localItems,false):[]);
  const month=research?researchMonth:disclosureMonth||companyMonths[0]||'';

  useEffect(()=>{
    if (!PUBLIC_SNAPSHOT || !month) return;
    const controller=new AbortController();
    fetch('/data/research/'+month+'.json',{cache:'no-cache',signal:controller.signal}).then(async response=>{
      if (!response.ok) throw new Error();
      const result:{release_id:string;items:Entry[]}=await response.json();
      if (result.release_id!==release || !Array.isArray(result.items)) throw new Error();
      setArchive({month,items:result.items});
    }).catch(()=>{if (!controller.signal.aborted) setArchive({month,error:true})});
    return ()=>controller.abort();
  },[release,month]);

  if (indexError||local.error) return <p role="status">每日簡報暫未提供。</p>;
  if (!data) return <p role="status">正在載入每日簡報…</p>;

  const isCompanySource=(source:string)=>['twse-announcements','tpex-announcements','sec-submissions'].includes(source);
  const gaps=data.coverage.filter(row=>isCompanySource(row.source)!==research
    && (row.status==='gap'||(row.withheld??0)>0));
  const failed=PUBLIC_SNAPSHOT&&archive?.month===month&&archive?.error;
  const entries=PUBLIC_SNAPSHOT?(archive?.month===month?archive.items:undefined):localItems?.filter(row=>row.date.startsWith(month));
  return <>
    <div className="brief-views" role="group" aria-label="簡報內容">
      <button type="button" aria-pressed={research} onClick={()=>setView('research')}>研究重點</button>
      <button type="button" aria-pressed={!research} onClick={()=>setView('disclosures')}>公司公告</button>
    </div>
    <section aria-label={research?'研究重點':'官方公告'}>
      <p className="brief-meta">資料範圍 {data.start} 至 {data.through}</p>
      {index&&<p className="brief-meta">更新 <time dateTime={index.published_at}>{new Date(index.published_at).toLocaleString('zh-TW',{timeZone:'Asia/Taipei'})}</time></p>}
      {gaps.length>0&&<p className="brief-notice">{gaps.map(row=>row.name).join('、')} 的資料涵蓋有缺口。</p>}
      {live?.truncated&&<p className="brief-notice">資料量超過單次範圍，目前顯示最近取得的資料。</p>}
      {research&&researchMonths.length>0&&<label>研究月份 <select value={researchMonth} onChange={event=>setResearchMonth(event.target.value)}>
        <option value="">近期重點</option>
        {researchMonths.map(value=><option key={value}>{value}</option>)}
      </select></label>}
      {!research&&companyMonths.length>1&&<label>月份 <select value={month} onChange={event=>setDisclosureMonth(event.target.value)}>
        {companyMonths.map(value=><option key={value}>{value}</option>)}
      </select></label>}
      {failed?<p role="status">這個月份的資料暫無法讀取。</p>:
        research&&!month?<Highlights items={index?.highlights||latestHighlights(localItems||[])}/>:
        month&&!entries?<p role="status">正在載入所選月份…</p>:
        research?<Highlights items={(entries||[]).filter(isHighlight)}/>:
        <Disclosures key={month} items={(entries||[]).filter((item):item is Disclosure=>!isHighlight(item))} release={release}/>}
    </section>
  </>;
}
