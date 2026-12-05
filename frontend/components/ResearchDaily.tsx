'use client';

import {useEffect, useState} from 'react';
import Link from 'next/link';
import {useResearch} from '@/lib/research-api';
import {PUBLIC_SNAPSHOT} from '@/lib/public-snapshot';

type Entry = {
  id: string;
  date: string;
  company_id: string;
  company: string;
  title: string;
  summary: string;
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
    <ul className="library-daily-list">{rows.map(row=><li key={row.id}>
      <Link href={'/next?' + new URLSearchParams({focus:row.company_id,release_id:release})}>{row.company}</Link>
      <p>{row.title}</p><a href={row.url} title={row.locator} target="_blank" rel="noreferrer">官方來源</a>
      <span>{row.locator}</span>
    </li>)}</ul>
  </>;
}

export function ResearchDaily({release}: {release: string}) {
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
  return <section className="library-daily" aria-label="每日研究簡報">
    <h2>每日研究簡報</h2>
    {feed && <p>公告資料 {feed.start} 至 {feed.through}（台北日期）。</p>}
    {index && <p>上線 <time dateTime={index.published_at}>{new Date(index.published_at).toLocaleString('zh-TW',{timeZone:'Asia/Taipei'})}</time></p>}
    {gaps && gaps.length>0 && <p className="library-notice">來源涵蓋有缺口：{gaps.map(row=>row.name).join('、')}。本期以成功取得並可定位的公告為準。</p>}
    {latest.data?.data.truncated && <p className="library-notice">資料量超過單次範圍，目前顯示最近的公告。</p>}
    {index && index.months.length>1 && <label>月份 <select value={month} onChange={event=>setMonth(event.target.value)}>
      {index.months.map(value=><option key={value}>{value}</option>)}
    </select></label>}
    {failure || latest.error ? <p role="status">每日簡報暫未提供。</p> :
      entries ? <DailyEntries key={release+month} items={entries} release={release}/> :
      index && !index.months.length ? <p>這段期間沒有符合公開條件的公告。</p> :
      <p role="status">正在載入每日簡報…</p>}
  </section>;
}
