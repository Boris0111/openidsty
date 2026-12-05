'use client';

import Link from 'next/link';
import {useEffect} from 'react';
import {useRouter,useSearchParams} from 'next/navigation';
import {useResearch, type ResearchDetail, type ResearchPage} from '@/lib/research-api';
import {useResearchManifest} from '@/lib/research-manifest';
import {ResearchDetailContent} from './ResearchDetailContent';
import {CHAIN_CLASSIFICATION_ID,articleHref,isEditorialResearch} from '@/lib/research-navigation';
import {ResearchReadStatus} from './ResearchReadStatus';

function libraryHref(params: Record<string, string>) {
  return '/research-library?' + new URLSearchParams(params);
}

export function ResearchLibrary() {
  const params = useSearchParams(),router = useRouter();
  const article = params.get('article');
  const requested = params.get('release_id');
  const cursor = params.get('cursor');
  const classification = article===CHAIN_CLASSIFICATION_ID ? '/next?'+new URLSearchParams({
    focus:CHAIN_CLASSIFICATION_ID,...(requested?{release_id:requested}:{}),
  }) : null;
  useEffect(()=>{if(classification)router.replace(classification+window.location.hash)},[classification,router]);
  const manifest = useResearchManifest(params.toString());
  const release = requested || manifest.data?.release_id;
  const directory = useResearch<ResearchPage>(release && !article ? '/api/v2/research?' + new URLSearchParams({
    release_id: release, edition: 'editorial', limit: '20', ...(cursor ? {cursor} : {}),
  }) : null);
  const detail = useResearch<ResearchDetail>(release && article && !classification ?
    '/api/v2/research/' + encodeURIComponent(article) + '?' + new URLSearchParams({release_id: release}) : null);
  const state = article ? detail : directory;
  const error = state.error || (!release ? manifest.error : undefined);
  const lead = detail.data?.data;
  const items = directory.data?.data.items;

  function href(id: string) {
    return isEditorialResearch(id) ? articleHref(id,release) :
      '/next?' + new URLSearchParams({focus: id, ...(release ? {release_id: release} : {})});
  }

  if(classification)return <div className="library"><Link href={classification}>全鏈供應角色分類索引</Link></div>;

  return <div className="library">
    <ResearchReadStatus state={state}/>
    {article ? <nav className="library-nav" aria-label="研究位置"><Link href={release ? libraryHref({release_id: release}) : '/research-library'}>研究圖書館</Link></nav> :
      <header className="library-header"><h1>研究圖書館</h1><p>從證據出發，釐清產業問題與關鍵限制。</p></header>}
    {requested && manifest.data && requested !== manifest.data.release_id && <p className="library-notice">
      <Link href={article ? libraryHref({article}) : '/research-library'}>改看最新研究版本</Link>
    </p>}
    {error ? <p role="alert">{error} <button onClick={release ? state.refresh : manifest.refresh}>重新讀取</button></p> :
      (!lead && !items) && <p role="status">正在載入研究…</p>}
    {lead && <article className="library-article"><ResearchDetailContent item={lead} href={href} release={release} asArticle/></article>}
    {items && <section aria-label="研究專題" className="library-index">
      {items.map(item => <article className="library-entry" key={item.id}>
        <h2><Link href={href(item.id)}>{item.name}</Link></h2>
        <p>{item.summary}</p>
        {item.reviewed && <time dateTime={item.reviewed}>查核 {item.reviewed}</time>}
      </article>)}
      {items.length === 0 && <p>目前還沒有已發布的專題。</p>}
      {directory.data?.data.next_cursor && <Link href={libraryHref({cursor: directory.data.data.next_cursor, ...(release ? {release_id: release} : {})})}>下一頁</Link>}
    </section>}
  </div>;
}
