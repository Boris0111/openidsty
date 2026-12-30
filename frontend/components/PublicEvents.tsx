'use client';
import {useEffect,useRef,useState} from 'react';
import Link from 'next/link';
import {useSearchParams} from 'next/navigation';
import {useApi,segmentUrl,dateLabel} from '@/lib/api';
import {readTime} from '@/lib/display';
import {SNAPSHOT_RELEASE} from '@/lib/public-snapshot';
import type {SegmentLink} from '@/lib/types';
import {EventTabs} from './EventTabs';
import {useReadingState} from './ResearchEntry';
import {searchHref} from './Shell';

// The format is defined by backend/app/public_events.py; tests/static/feed/events.json is checked against it.
type EventLink={id:string;kind:'segment'|'theme'|'company';name:string;relevance:'direct'|'mention'};
type PublicEvent={title:string;url:string;source_name:string;source_nature:'official'|'report'|'rumor';published_at:string;
  published_precision:string;date_semantics:string;links:EventLink[]};
type PublicFeed={schema_version:number;release_id:string;as_of:string|null;window_days:number;paused:boolean;reported:PublicEvent[];observations:PublicEvent[]};

const PAGE=30,STALE_HOURS=48;
const natures:Record<string,string>={official:'官方發布',report:'具名報導',rumor:'未證實傳聞'};
const dates:Record<string,string>={publication:'發布',report_date:'申報',activity_date:'活動'};
const kinds:Record<string,string>={segment:'環節',theme:'題材',company:'公司'};

// Kept while the reader stays on the site: Back shows the list at once, so the browser can return to the same event.
let lastRead:PublicFeed|undefined;

function useFeed(){
  const [attempt,setAttempt]=useState(0),[state,setState]=useState<{feed?:PublicFeed;failed?:boolean}>({feed:lastRead});
  useEffect(()=>{
    const abort=new AbortController();
    if(attempt)setState({});
    fetch('/feed/events.json',{credentials:'omit',signal:abort.signal,cache:attempt?'reload':'default'}).then(async response=>{
      const feed=response.ok?await response.json():null;
      if(feed?.schema_version!==1)throw new Error('unreadable event file');
      lastRead=feed;
      setState({feed});
    }).catch(()=>{if(!abort.signal.aborted&&!lastRead)setState({failed:true})});
    return()=>abort.abort();
  },[attempt]);
  return {...state,retry:()=>setAttempt(value=>value+1)};
}

type Href=(link:EventLink)=>string;

function EventLinks({label,links,href}:{label:string;links:EventLink[];href?:Href}){
  if(!links.length)return null;
  return <div className="event-links"><span>{label}</span><ul>{links.map(link=><li key={link.id}>{href
    ?<Link href={href(link)}><small>{kinds[link.kind]}</small>{link.name}</Link>:<span><small>{kinds[link.kind]}</small>{link.name}</span>}</li>)}</ul></div>;
}

function EventItems({events,href,shown,show}:{events:PublicEvent[];href?:Href;shown:number;show:(count:number)=>void}){
  const list=useRef<HTMLDivElement>(null),added=useRef(false);
  // The button leaves the page after the last batch; continue reading, by keyboard too, from the first added event.
  useEffect(()=>{if(added.current)list.current?.querySelectorAll<HTMLElement>('.event-title')[shown-PAGE]?.focus()},[shown]);
  return <><div className="event-list" ref={list}>{events.slice(0,shown).map(event=><article className="event-row public-event" key={event.url}>
    <div className="event-date"><time dateTime={event.published_at}>{dates[event.date_semantics]||'日期'} {dateLabel(event.published_at,event.published_precision==='minute'?'minute':'day')}{!dates[event.date_semantics]&&'（性質未明）'}</time>
      <span><b className={event.source_nature==='rumor'?'candidate-badge':'source-status'}>{natures[event.source_nature]}</b></span></div>
    <div><a className="event-title" href={event.url} target="_blank" rel="noreferrer">{event.title}<span aria-hidden="true"> ↗</span></a><p>{event.source_name}</p>
      <EventLinks label="直接相關" links={event.links.filter(link=>link.relevance==='direct')} href={href}/>
      <EventLinks label="內容提及" links={event.links.filter(link=>link.relevance==='mention')} href={href}/></div>
  </article>)}</div>
  {events.length>shown&&<div className="pagination"><button onClick={()=>{added.current=true;show(shown+PAGE)}}>載入更多</button><span>已顯示 {shown}／{events.length} 則</span></div>}</>;
}

/** Recent events of the public site: titles and links only, with one list for both 官方與報導 and 傳聞觀察. */
export function PublicEvents(){
  const params=useSearchParams(),{change}=useReadingState(),{feed,failed,retry}=useFeed();
  const layers=new Map(useApi<SegmentLink[]>('/api/segments').data?.map(segment=>['segment-'+segment.id,segment]));
  // Straight to the industry map: a redirect on the way could overtake a reader who goes back at once.
  const href=(link:EventLink)=>{const segment=layers.get(link.id);return segment?segmentUrl(segment.id,segment.layer):searchHref(link.id,null)};
  const rumors=params.get('view')==='observations',entity=params.get('entity')||'',name=rumors?'傳聞觀察':'官方與報導';
  const saved=Number(params.get('shown')),shown=Number.isInteger(saved)&&saved>PAGE?saved:PAGE;
  const address=(view:string|null,subject=entity)=>{const query=new URLSearchParams({...(view?{view}:{}),...(subject?{entity:subject}:{})});return '/events'+(query.size?'?'+query:'')};
  // The tab links are redrawn a moment after the filter changes. Read the filter from the address, so a quick reader keeps it.
  const open=(tab:'official'|'rumors')=>{
    const url=address(tab==='rumors'?'observations':null,new URLSearchParams(window.location.search).get('entity')||'');
    if(url!==window.location.pathname+window.location.search)window.history.pushState(null,'',url);
  };
  const events=(feed?.[rumors?'observations':'reported']||[]).filter(event=>!entity||event.links.some(link=>link.id===entity));
  // Options come from both groups, so a filter still names its subject after switching tabs.
  const options=new Map([...feed?.reported||[],...feed?.observations||[]].flatMap(event=>event.links).filter(link=>link.kind!=='company').map(link=>[link.id,link]));
  const stale=feed?.as_of&&Date.now()-Date.parse(feed.as_of)>STALE_HOURS*3600000;
  return <div className="page-content"><div className="page-heading"><h1>近期產業事件</h1><p>近 60 天的產業消息，依日期由新到舊。標題連到原文，環節、題材與公司連到本站研究。</p></div>
    <EventTabs current={rumors?'rumors':'official'} official={address(null)} rumors={address('observations')} open={open}/>
    {failed?<div className="status-box error" role="alert"><p>事件暫時無法讀取，不代表沒有事件。其他研究頁面照常可讀。</p><button onClick={retry}>重新讀取</button></div>
    :!feed?<p role="status">正在讀取事件…</p>
    :feed.paused?<p className="status-box" role="status">事件目前暫停提供。產業地圖、供應鏈、公司與題材研究照常可讀。</p>
    :<>
      <div className="public-event-notes">
        {rumors&&<p><strong>傳聞尚未證實。</strong>每則都保留來源，不會成為本站的供應或客戶關係。</p>}
        <p>分類由規則自動產生，可能誤判，不代表供應關係或已確認的影響。「內容提及」表示報導提到，但不是事件主體。</p>
        <p>事件更新時間（台北）：{feed.as_of&&<time dateTime={feed.as_of}>{readTime(feed.as_of)}</time>}</p>
        {stale&&<p className="public-event-warning" role="status">事件已超過 {STALE_HOURS} 小時沒有更新，以下內容可能過時。</p>}
        {feed.release_id!==SNAPSHOT_RELEASE&&<p className="public-event-warning">事件的分類與本站目前的研究版本不同，暫時只顯示名稱，不連到研究頁。</p>}
      </div>
      <div className="event-toolbar"><label>環節或題材<select aria-label="環節或題材" value={entity} onChange={event=>change({entity:event.target.value||null,shown:null})}><option value="">全部環節與題材</option>
        {entity&&!options.has(entity)&&<option value={entity}>近期沒有事件的分類</option>}
        {(['segment','theme'] as const).map(kind=><optgroup key={kind} label={kinds[kind]}>{[...options.values()].filter(link=>link.kind===kind)
          .sort((a,b)=>a.name.localeCompare(b.name,'zh-Hant')).map(link=><option key={link.id} value={link.id}>{link.name}</option>)}</optgroup>)}
      </select></label><span className="muted" role="status">{name}共 {events.length} 則</span></div>
      {events.length?<EventItems key={name+entity} events={events} href={feed.release_id===SNAPSHOT_RELEASE?href:undefined} shown={shown} show={count=>change({shown:String(count)},true)}/>
        :entity?<div className="empty"><p>這個篩選在近 60 天沒有「{name}」的事件。</p><button onClick={()=>change({entity:null,shown:null})}>清除篩選</button></div>
        :<p className="empty">近 60 天沒有收錄「{name}」的事件。</p>}
    </>}
  </div>;
}
