'use client';

import {useEffect, useState} from 'react';
import Link from 'next/link';
import {useResearch} from '@/lib/research-api';
import {PUBLIC_SNAPSHOT,SNAPSHOT_RELEASE} from '@/lib/public-snapshot';

type Entry = {
  id: string;
  date: string;
  company_id: string;
  company: string;
  title: string;
  url: string;
  locator: string;
};
type Coverage = {source: string; name: string; status: 'observed' | 'gap'; last_success?: string | null; withheld?: number};
type Feed = {through: string; start: string; coverage: Coverage[]; items: Entry[]; truncated: boolean};
type ArchiveIndex = Omit<Feed, 'items'|'truncated'> & {release_id: string; months: string[]; published_at: string};

function DailyEntries({items, release}: {items: Entry[]; release: string}) {
  const [selected, setSelected] = useState<string | null>(null);
  const dates = [...new Set(items.map(item=>item.date))].sort().reverse();
  const day = selected && dates.includes(selected) ? selected : dates[0];
  const rows = items.filter(item=>item.date===day);
  if (!dates.length) return <p>這段期間沒有符合公開條件的公告。</p>;
  return <>
    <label>公告日期 <select aria-label="公告日期" value={day} onChange={event=>setSelected(event.target.value)}>
      {dates.map(date=><option key={date}>{date}</option>)}
    </select></label>
    <ul className="brief-list">{rows.map(row=><li key={row.id}>
      <Link className="brief-company" href={'/next?' + new URLSearchParams({focus:row.company_id,release_id:release})}>{row.company}</Link>
      <h2>{row.title}</h2>
      <a href={row.url} title={row.locator} target="_blank" rel="noreferrer">官方來源</a>
      <p className="brief-meta">{row.locator}</p>
    </li>)}</ul>
  </>;
}

export function ResearchDaily() {
  const manifest = useResearch<{published_at:string}>(PUBLIC_SNAPSHOT ? null : '/api/v2/manifest');
  const release = SNAPSHOT_RELEASE || manifest.data?.release_id;
  if (!release) return <p role="status">{manifest.error ? '目前無法載入簡報版本。' : '正在載入每日簡報…'}</p>;
  return <DailyFeed key={release} release={release}/>;
}

function DailyFeed({release}: {release: string}) {
  const latest = useResearch<Feed>(PUBLIC_SNAPSHOT ? null : '/api/v2/research-briefs?' + new URLSearchParams({release_id:release}));
  const [index, setIndex] = useState<ArchiveIndex | null>(null);
  const [month, setMonth] = useState('');
  const [items, setItems] = useState<{month:string; items:Entry[]} | null>(null);
  const [failure, setFailure] = useState(false);

  useEffect(()=>{
    if(!PUBLIC_SNAPSHOT)return;
    const controller = new AbortController();
    fetch('/data/research/latest.json',{cache:'no-cache',signal:controller.signal}).then(async response=>{
      if (!response.ok) throw new Error();
      const metadata: ArchiveIndex = await response.json();
      if (metadata.release_id!==release || !metadata.months.every(value=>/^\d{4}-\d{2}$/.test(value))) throw new Error();
      setIndex(metadata);
      setMonth(metadata.months[0] || '');
    }).catch(()=>{if (!controller.signal.aborted) setFailure(true)});
    return ()=>controller.abort();
  },[release]);

  useEffect(()=>{
    if(!PUBLIC_SNAPSHOT||!month)return;
    const controller=new AbortController();
    setFailure(false);
    fetch('/data/research/'+month+'.json',{cache:'no-cache',signal:controller.signal}).then(async response=>{
      if (!response.ok) throw new Error();
      const archive: {release_id:string;items:Entry[]} = await response.json();
      if (archive.release_id!==release || !Array.isArray(archive.items)) throw new Error();
      setItems({month,items:archive.items});
    }).catch(()=>{if (!controller.signal.aborted) setFailure(true)});
    return ()=>controller.abort();
  },[release,month]);

  const feed = PUBLIC_SNAPSHOT ? index : latest.data?.data;
  const entries = PUBLIC_SNAPSHOT ? (items?.month===month ? items.items : undefined) : latest.data?.data.items;
  const gaps=feed?.coverage.filter(row=>row.status==='gap'||(row.withheld??0)>0);
  return <section aria-label="官方公告">
    {feed && <p className="brief-meta">公告範圍 {feed.start} 至 {feed.through}（台北日期）</p>}
    {index && <p className="brief-meta">更新 <time dateTime={index.published_at}>{new Date(index.published_at).toLocaleString('zh-TW',{timeZone:'Asia/Taipei'})}</time></p>}
    {gaps && gaps.length>0 && <p className="brief-notice">{gaps.map(row=>row.name).join('、')} 的公告涵蓋有缺口。</p>}
    {latest.data?.data.truncated && <p className="brief-notice">資料量超過單次範圍，目前顯示最近的公告。</p>}
    {index && index.months.length>1 && <label>月份 <select value={month} onChange={event=>setMonth(event.target.value)}>
      {index.months.map(value=><option key={value}>{value}</option>)}
    </select></label>}
    {failure || latest.error ? <p role="status">每日簡報暫未提供。</p> :
      entries ? <DailyEntries key={release+month} items={entries} release={release}/> :
      index && !index.months.length ? <p>這段期間沒有符合公開條件的公告。</p> :
      <p role="status">正在載入每日簡報…</p>}
  </section>;
}
