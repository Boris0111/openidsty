'use client';
import {Fragment,useEffect,useLayoutEffect,useMemo,useRef,useState} from 'react';
import Link from 'next/link';
import {useResearch} from '@/lib/research-api';
import {companyMap,MARKETS,REST_LABEL,type Atlas,type AtlasLayer} from '@/lib/research-atlas';
import {CompanyButton} from './CompanyButton';
import {RepresentativeNote,ResearchEntry,useReadingState} from './ResearchEntry';

const industries:[string|null,string][]=[['ai-server','AI 伺服器'],['semiconductor','半導體'],[null,'其他供應鏈']];
// A layer counts as the one being read once its heading passes this line (below the phone's sticky layer row).
const READING_LINE=150;

export function ResearchAtlas({release,href}:{release:string;href:(id:string)=>string}){
  const result=useResearch<Atlas>(`/api/v2/atlas?release_id=${release}`);
  if(result.error)return <p role="alert">{result.error}</p>;
  if(!result.data)return <p role="status">正在讀取供應鏈…</p>;
  return <AtlasReading atlas={result.data.data} href={href}/>;
}

function AtlasReading({atlas,href}:{atlas:Atlas;href:(id:string)=>string}){
  const {params,change}=useReadingState();
  const companies=params.get('mode')==='companies',layer=params.get('layer'),entry=params.get('entry');
  const market=MARKETS.some(([key])=>key&&key===params.get('market'))?params.get('market')!:'',query=params.get('q')||'';
  // The box owns its text: the URL follows each keystroke but arrives later, so only Back and Forward may write it back.
  const [typed,setTyped]=useState(query),composing=useRef(false);
  // The entry the reader toggled here or reached with Back; any other change of address comes from a link to a product.
  const settled=useRef(entry);
  useEffect(()=>{
    const restore=()=>{const query=new URLSearchParams(window.location.search);setTyped(query.get('q')||'');settled.current=query.get('entry')};
    window.addEventListener('popstate',restore);return()=>window.removeEventListener('popstate',restore);
  },[]);
  function search(value:string){change({q:value.trim()?value:null},true)}
  const map=useMemo(()=>companies?companyMap(atlas,query,market):null,[atlas,companies,query,market]);
  const layers=map?map.layers.map(row=>row.layer):atlas.layers;
  const root=useRef<HTMLDivElement>(null),navigation=useRef<HTMLElement>(null);
  const [reading,setReading]=useState<string|null>(null);

  function show(target:string,smooth=false){
    const behavior=smooth&&!window.matchMedia('(prefers-reduced-motion:reduce)').matches?'smooth':'instant';
    document.getElementById(target)?.scrollIntoView({block:'start',behavior});
  }
  // Opening a shared link, returning from another page or switching the view all land on the saved place.
  useLayoutEffect(()=>{
    const current=new URLSearchParams(window.location.search),target=!companies&&current.get('entry');
    if(target&&document.getElementById('entry-'+target))show('entry-'+target);
    else if(current.get('layer'))show(current.get('layer')!);
  },[companies]);
  useLayoutEffect(()=>{
    if(entry===settled.current)return;
    settled.current=entry;if(entry)show('entry-'+entry);
  },[entry]);
  function toggle(id:string,layer:string){const next=entry===id?null:id;settled.current=next;change(next?{entry:next,layer}:{entry:null})}

  // The layer row follows the reader's scroll position; an explicitly chosen last layer may never reach the reading line.
  const visible=layers.map(row=>row.id).join(' ');
  useEffect(()=>{
    let frame=0;
    function follow(){
      frame=0;
      const sections=[...root.current?.querySelectorAll<HTMLElement>('.rs-layer')||[]];
      const passed=sections.filter(section=>section.getBoundingClientRect().top<=READING_LINE).pop()||sections[0];
      const chosen=sections.find(section=>section.id===new URLSearchParams(window.location.search).get('layer'));
      const atEnd=window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-2;
      setReading((atEnd&&chosen&&chosen.getBoundingClientRect().top<window.innerHeight?chosen:passed)?.id||null);
    }
    const schedule=()=>{frame||=requestAnimationFrame(follow)};
    schedule();
    window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule);
    return()=>{cancelAnimationFrame(frame);window.removeEventListener('scroll',schedule);window.removeEventListener('resize',schedule)};
  },[visible,layer]);
  useEffect(()=>{
    const row=navigation.current,item=row?.querySelector<HTMLElement>('[aria-current]');
    if(row&&item&&row.scrollWidth>row.clientWidth)row.scrollLeft=item.offsetLeft-(row.clientWidth-item.offsetWidth)/2;
  },[reading]);

  function choose(id:string){change({layer:id});show(id,true)}
  function switchMode(mode:string|null){setTyped(query);change({mode,layer:window.scrollY>READING_LINE?reading:layer})}
  const products=new Set(atlas.layers.flatMap(row=>row.groups.flatMap(group=>group.products.map(product=>product.id))));

  return <div className="rs-atlas" ref={root}>
    <div className="rs-atlas-top">
      <div className="rs-atlas-modes" role="group" aria-label="檢視方式">
        <button aria-pressed={!companies} onClick={()=>switchMode(null)}>圖鑑</button>
        <button aria-pressed={companies} onClick={()=>switchMode('companies')}>公司地圖</button>
      </div>
      <RepresentativeNote/>
      {companies&&<div className="rs-atlas-filters">
        <label>搜尋公司<input type="search" value={typed} placeholder="名稱、代號、角色或層名" autoComplete="off"
          onChange={event=>{setTyped(event.target.value);if(!composing.current)search(event.target.value)}}
          onCompositionStart={()=>{composing.current=true}} onCompositionEnd={event=>{composing.current=false;search(event.currentTarget.value)}}/></label>
        <div role="group" aria-label="上市市場">{MARKETS.map(([key,label])=><button key={key} aria-pressed={market===key} onClick={()=>change({market:key})}>{label}</button>)}</div>
      </div>}
      <p className="rs-atlas-count" role="status">{map?(query||market?`符合條件的公司 ${map.count} 家`:`共 ${map.count} 家公司`):`共 ${atlas.layers.length} 層、${products.size} 個產品`}</p>
      {!companies&&entry&&!products.has(entry)&&<p role="status">找不到這項產品，可能不在這個研究版本。可以從下方各層或搜尋重新選擇。</p>}
    </div>
    {map&&!map.layers.length?<div className="rs-atlas-empty"><p>{query||market?'沒有符合條件的公司。可以換個名稱、代號或市場再找一次。':'這個研究版本尚未列出代表公司。'}</p>
      {(query||market)&&<button onClick={()=>{setTyped('');change({q:null,market:null})}}>清除搜尋與篩選</button>}</div>
    :<div className="rs-atlas-body">
      <nav className="rs-atlas-nav" aria-label="供應鏈層級" ref={navigation}>{industries.map(([industry,label])=>{
        const rows=layers.filter(row=>row.industry===industry);
        return rows.length>0&&<Fragment key={label}><span>{label}</span>{rows.map(row=><button key={row.id} aria-current={reading===row.id?'true':undefined} onClick={()=>choose(row.id)}>
          {row.order!==null&&<b>{row.order}</b>}{row.name}</button>)}</Fragment>;
      })}</nav>
      <div className="rs-atlas-layers">{industries.map(([industry,label])=>{
        const rows=layers.filter(row=>row.industry===industry);
        return rows.length>0&&<section key={label} className="rs-atlas-industry" aria-label={label}><h2>{label}</h2>{rows.map(row=>
          // Leaving through any link remembers this layer, so the browser's Back returns here.
          <section key={row.id} id={row.id} className="rs-layer" aria-labelledby={'name-'+row.id}
            onClickCapture={event=>{if((event.target as HTMLElement).closest('a'))change({layer:row.id},true)}}>
            <LayerHeading layer={row} href={href}/>
            {map?map.layers.find(item=>item.layer.id===row.id)!.groups.map(group=><div key={group.label} className="rs-layer-group"><h4>{group.label}</h4>
              <ul className="rs-map-companies company-buttons">{group.companies.map(company=><li key={company.id}>
                <CompanyButton href={href(company.id)} name={company.name} tickers={company.tickers} role={company.roles.join('、')}/></li>)}</ul></div>)
            :row.groups.map(group=><div key={group.label||REST_LABEL} className="rs-layer-group"><h4>{group.label||REST_LABEL}{group.note&&<small>{group.note}</small>}</h4>
              {group.products.map(product=><ResearchEntry key={product.id} entry={product} href={href} open={entry===product.id}
                onToggle={()=>toggle(product.id,row.id)}/>)}</div>)}
          </section>)}</section>;
      })}</div>
    </div>}
  </div>;
}

function LayerHeading({layer,href}:{layer:AtlasLayer;href:(id:string)=>string}){
  return <header className="rs-layer-heading"><h3 id={'name-'+layer.id}>{layer.order!==null&&<b>{layer.order}</b>}{layer.name}</h3>
    {layer.question&&<p>{layer.question}</p>}
    {layer.steps.length>0&&<p className="rs-layer-steps">{layer.steps.join(' → ')}</p>}
    <Link href={href(layer.id)}>圖解與研究：{layer.title}</Link></header>;
}
