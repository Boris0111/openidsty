'use client';
import {useEffect,useRef,useState} from 'react';
import {useRouter,useSearchParams} from 'next/navigation';
import Link from 'next/link';
import {useResearch,ResearchDetail,ResearchGraph} from '@/lib/research-api';
import {ResearchNetwork} from './ResearchNetwork';
import {ResearchDetailContent} from './ResearchDetailContent';
import {ResearchDirectory,directoryView,directoryNames,DirectoryView} from './ResearchDirectory';
import {mapReturn,directoryReturn,researchUrl} from '@/lib/research-navigation';
import {ResearchEvents} from './ResearchEvents';
import {EventTabs} from './EventTabs';
import {useResearchManifest} from '@/lib/research-manifest';
import {refreshResearch,resetDynamicResearch} from '@/lib/research-cache';
import {ResearchReadStatus} from './ResearchReadStatus';
import {ResearchWatchButton,ResearchWatchlist} from './ResearchWatch';
import {ResearchAtlas} from './ResearchAtlas';
import {ResearchChainStrip,ResearchChainView,ResearchCompanyChains} from './ResearchChain';
import {PUBLIC_SNAPSHOT,snapshotDate} from '@/lib/public-snapshot';

const collections:Record<string,string>={company:'companies',segment:'segments',theme:'themes',role:'roles',concept:'concepts',application:'applications',research:'research'};
// The public site reads rumors on its event page and has no watchlist update checks.
const serviceNames:Record<string,string>=PUBLIC_SNAPSHOT?{}:{observations:'傳聞觀察',watchlist:'此裝置收藏'};

/** Addresses shared while products had their own page open the same product's entry, in the same release. */
function ProductRedirect({id}:{id:string}){
  const router=useRouter(),params=useSearchParams();
  useEffect(()=>{
    router.replace(researchUrl(id,{release_id:params.get('release_id'),from:mapReturn(params.get('from'))}),{scroll:false});
  },[id,params,router]);
  return <div className="research-service"><div className="rs-content"><p role="status">正在開啟圖鑑詞條…</p></div></div>;
}

/** Rumor links shared from the private service open the same tab of the public event page. */
function ObservationsRedirect(){
  const router=useRouter();
  useEffect(()=>{router.replace('/events?view=observations')},[router]);
  return <div className="research-service"><div className="rs-content"><p role="status">正在開啟傳聞觀察…</p></div></div>;
}

export function ResearchExplorer(){
  const params=useSearchParams(),focus=params.get('focus')||'';
  if(PUBLIC_SNAPSHOT&&params.get('view')==='observations')return <ObservationsRedirect/>;
  return !params.has('view')&&focus.startsWith('product-')?<ProductRedirect id={focus}/>:<ResearchReading/>;
}

function ResearchReading() {
  const router=useRouter(),params=useSearchParams();
  const queryRelease=params.get('release_id'),focus=params.get('focus')||'',view=directoryView(params.get('view'));
  // Without a focus the reader starts from the supply-chain overview.
  const chainsView=params.get('view')==='chains'||(!params.has('view')&&!focus);
  const from=mapReturn(params.get('from'));
  const serviceView=Object.hasOwn(serviceNames,params.get('view')||'')?params.get('view'):null;
  const navigation=new URLSearchParams(params);navigation.delete('release_id');
  const manifest=useResearchManifest(navigation.toString());
  const current=manifest.data?.release_id;
  const activeProfile=manifest.data?.data.reader_profile;
  const pinnedElsewhere=Boolean(queryRelease&&current&&current!==queryRelease);
  const probePath=!PUBLIC_SNAPSHOT&&pinnedElsewhere&&activeProfile==='concept-v1'
    ? '/api/v2/catalog?limit=1&release_id='+encodeURIComponent(queryRelease!) : null;
  const probe=useResearch(probePath);
  useEffect(()=>{if(probePath)probe.refresh()},[probePath,current,probe.refresh]);
  const retired=PUBLIC_SNAPSHOT&&pinnedElsewhere||probe.errorCode==='release-retired';
  const checking=Boolean(probePath&&!probe.data&&!probe.error);
  const release=retired||checking?undefined:queryRelease||current;
  const kind=focus.split('-')[0],collection=focus?collections[kind]:undefined;
  const replacement=useResearch<ResearchDetail>(retired&&collection&&current
    ? `/api/v2/${collection}/${encodeURIComponent(focus)}?release_id=${current}` : null);
  const detail=useResearch<ResearchDetail>(release&&!view&&!serviceView&&!chainsView&&collection?`/api/v2/${collection}/${encodeURIComponent(focus)}?release_id=${release}`:null);
  const graph=useResearch<ResearchGraph>(release&&!view&&!serviceView&&!chainsView&&collection?`/api/v2/graphs?root=${encodeURIComponent(focus)}&depth=1&release_id=${release}`:null);
  const panel=useRef<HTMLElement>(null),previous=useRef<string|null>(null);
  const [copied,setCopied]=useState('');
  // Pinning the release only rewrites the address. A router navigation here can scroll the static build back to the top.
  // After Back the address already belongs to the previous page while this one is still mounted; leave it alone.
  useEffect(()=>{
    if(!queryRelease&&manifest.data&&window.location.pathname==='/next'){const next=new URLSearchParams(params);next.set('release_id',manifest.data.release_id);window.history.replaceState(null,'','/next?'+next+window.location.hash)}
  },[queryRelease,manifest.data,params]);
  useEffect(()=>{
    const selection=view?'view:'+view:focus||'chains';
    if(previous.current&&previous.current!==selection&&!view){panel.current?.focus({preventScroll:true});if(window.matchMedia('(max-width:800px)').matches)panel.current?.scrollIntoView({block:'start',behavior:window.matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
    previous.current=selection;setCopied('');
  },[focus,view]);
  function viewHref(value:DirectoryView,filters:Record<string,string>={}){const query=new URLSearchParams({view:value,...(release?{release_id:release}:{}),...(from?{from}:{})});for(const [key,value] of Object.entries(filters))if(value)query.set(key,value);return '/next?'+query}
  const index=view?viewHref(view,Object.fromEntries(['market','role','category','cursor'].flatMap(key=>params.get(key)?[[key,params.get(key)!]]:[]))):directoryReturn(params.get('index'),release,from);
  function href(id:string){return researchUrl(id,{release_id:release,from,index})}
  function selectEdge(edge:string|null){const query=new URLSearchParams(params);if(edge)query.set('edge',edge);else query.delete('edge');router.push('/next?'+query,{scroll:false})}
  function navigate(id:string){router.push(href(id),{scroll:false});if(window.matchMedia('(max-width:800px)').matches)panel.current?.scrollIntoView({block:'start',behavior:'auto'})}
  const item=detail.data?.data;
  // A company's products are listed with its supply chains, which also cover industry listings the graph never draws.
  const products=item?.kind!=='company'&&graph.data?.data.nodes.filter(node=>node.kind==='product'&&node.id!==focus)||[];
  function adopt(){
    if(!manifest.data)return;
    const next=new URLSearchParams(params);next.set('release_id',manifest.data.release_id);
    resetDynamicResearch();
    for(const key of ['cursor','financial_cursor','event_cursor','edge','observation_id','before_revision','compare_company','compare_observation','index'])next.delete(key);
    const back=directoryReturn(params.get('index'),manifest.data.release_id,from);
    if(back){const target=new URL(back,window.location.origin);target.searchParams.delete('cursor');next.set('index',target.pathname+'?'+target.searchParams)}
    router.push('/next?'+next,{scroll:false});
  }
  useEffect(()=>{
    // Segments are read on the industry map (which lists their supply chains) and themes on their judgment pages.
    if(window.location.pathname!=='/next')return; // The reader has already gone back.
    if(item?.kind==='segment'&&(from||item.legacy_return))router.replace(from||item.legacy_return!.url);
    if(item?.kind==='theme')router.replace('/themes/'+encodeURIComponent(item.id.replace(/^theme-/,'')));
  },[item,from,router]);
  const crumbs=item?.kind==='company'?[{label:'公司',url:viewHref('companies')}]:[{label:'產業地圖',url:'/'},
    ...(item?.trail||[]).map(step=>({label:step.name,url:step.kind==='segment'?(from||step.url||'/'):href(step.id)}))];
  const updated=Boolean(queryRelease&&manifest.data&&manifest.data.release_id!==queryRelease);
  const error=retired?undefined:(!release?manifest.error:undefined)||detail.error||(params.has('view')&&!view&&!serviceView&&!chainsView?(PUBLIC_SNAPSHOT?'公開版未收錄這個檢視，請從供應鏈或公司重新選擇。':'找不到這個研究目錄，請從供應鏈或公司重新選擇。'):!collection&&!view&&!serviceView&&!chainsView?'找不到這筆研究入口，請從搜尋或公司索引重新選擇。':undefined);
  const title=chainsView?'供應鏈':serviceView?serviceNames[serviceView]:view?directoryNames[view]:item?.kind==='application'?item.content.question||item.name:item?.name||'產業研究';
  const lead=chainsView?'依上下游順序讀完整條供應鏈：每一層有哪些產品、為什麼重要，以及代表公司。':view?'從研究對象找到供應角色、條件與來源。':serviceView==='watchlist'?'查看你收藏的研究、數值與事件是否有實質更新。':item?.kind==='application'?item.summary:'閱讀角色、產品與可追溯的判斷依據。';
  return <div className="research-service">
    <div className="rs-content">{!view&&!serviceView&&item&&<nav className="rs-breadcrumb" aria-label="研究位置"><ol>{crumbs.map(crumb=><li key={crumb.url}><Link href={crumb.url}>{crumb.label}</Link></li>)}<li aria-current="page">{item.name}</li></ol>{index&&<Link href={index}>回原目錄</Link>}</nav>}<div className="rs-intro"><div><h1>{title}</h1><p>{lead}</p></div><div className="rs-page-actions"><div>{serviceView!=='watchlist'&&<button onClick={()=>{navigator.clipboard?.writeText(window.location.href).then(()=>setCopied('連結已複製')).catch(()=>setCopied('可複製網址列分享'))}}>分享這份研究</button>}{!PUBLIC_SNAPSHOT&&<button onClick={refreshResearch} aria-busy={manifest.loading||manifest.refreshing}>檢查更新</button>}{item&&release&&!view&&!serviceView&&!chainsView&&!detail.loading&&<ResearchWatchButton key={item.id} kind={item.kind} id={item.id} name={item.name} release={release}/>}</div><span role="status">{copied}</span></div></div>
    {retired&&<aside className="rs-update" aria-label="研究版本已退場">
      <span>{PUBLIC_SNAPSHOT?`此公開版只收錄 ${snapshotDate()} 發布的研究版本。`:'這份固定版本已退場。'}</span>
      {(!focus||replacement.data)&&<Link href={'/next?'+new URLSearchParams({...(view?{view}:focus?{focus}:{view:'chains',...(params.get('entry')?{entry:params.get('entry')!}:{})}),release_id:current!})}>
        {PUBLIC_SNAPSHOT?'改看公開版本':'開啟新版研究'}
      </Link>}
      {focus&&replacement.error&&<Link href={'/next?'+new URLSearchParams({view:collection&&Object.hasOwn(directoryNames,collection)?collection:'chains',release_id:current!})}>前往新版目錄</Link>}
    </aside>}
    {!retired&&(updated||manifest.refreshError||release&&manifest.error)&&<aside className="rs-update" aria-label="研究更新">{updated&&(PUBLIC_SNAPSHOT?<><span>此公開版只收錄 {snapshotDate()} 發布的研究版本；這個連結指定的版本不在公開版內。</span><button onClick={adopt}>改看公開版本</button></>
        :<><span>有新版研究可閱讀；目前仍保留你正在讀的版本。</span><button onClick={adopt}>載入新版研究</button></>)}{(manifest.refreshError||release&&manifest.error)&&<span role="status">目前無法確認研究更新，已載入的內容保留。</span>}</aside>}
    {[detail,graph].some(result=>result.refreshError)&&<ResearchReadStatus state={{refreshError:'unavailable',refresh:refreshResearch}}/>}
    {error&&<div className="rs-error" role="alert"><p>{error}</p><button onClick={()=>window.location.reload()}>重新讀取</button><Link href="/">回產業地圖</Link></div>}
    {!retired&&!release&&!error&&<p role="status">正在讀取研究…</p>}
    {chainsView&&release&&<ResearchAtlas release={release} href={href}/>}
    {view&&release&&<ResearchDirectory key={view} view={view} release={release} href={href} indexHref={viewHref}/>}
    {serviceView==='observations'&&<EventTabs current="rumors"/>}{serviceView==='observations'&&release&&<ResearchEvents key="global-observations" release={release} rumors href={href}/>}
    {serviceView==='watchlist'&&<ResearchWatchlist href={href}/>}
    {!params.has('view')&&item?.chain&&<ResearchChainView chain={item.chain} href={href}/>}
    {!params.has('view')&&item&&item.kind!=='company'&&item.chains&&<ResearchChainStrip chains={item.chains} href={href}/>}
    {!params.has('view')&&release&&collection&&<div className="rs-workspace rs-single">
      <article className="rs-detail" ref={panel} tabIndex={-1} aria-label="選中研究內容" aria-busy={detail.loading}>
        {item?.kind==='company'&&item.chains&&<ResearchCompanyChains chains={item.chains} href={href}/>}
        {detail.loading?<p role="status">正在讀取這份研究…</p>:item&&<ResearchDetailContent key={release+':'+item.id} item={item} href={href} products={products} release={release}/>}
      </article>
      <div className="rs-network-area">{graph.data?<ResearchNetwork graph={graph.data.data} onSelect={navigate} selectedEdge={params.get('edge')} onEdge={selectEdge}/>:graph.error?<p role="alert">{graph.error}</p>:<p role="status">正在讀取關係…</p>}</div>
    </div>}
    </div>
  </div>;
}
