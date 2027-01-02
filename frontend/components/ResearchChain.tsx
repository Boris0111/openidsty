'use client';
import {useEffect} from 'react';
import Link from 'next/link';
import type {ChainIndexItem,ChainMembership,ResearchChain} from '@/lib/research-api';
import {REST_LABEL} from '@/lib/research-atlas';
import {RepresentativeNote,ResearchEntry,useReadingState} from './ResearchEntry';
import {AssetPicture,drawings,ResearchIllustrations} from './ResearchIllustrations';

// Every application is read with the same layout the liquid-cooling flow introduced: question, picture or steps,
// product entries by step, then the remaining products of the chain.

export function ChainSteps({steps,label}:{steps:{label:string;note?:string|null;here?:boolean}[];label:string}){
  return <ol className="rs-chain-steps" aria-label={label}>{steps.map((step,index)=><li key={index} aria-current={step.here?'step':undefined}>
    <strong>{step.label}</strong>{step.note&&<span>{step.note}</span>}</li>)}</ol>;
}

export function ResearchChainView({chain,href}:{chain:ResearchChain;href:(id:string)=>string}){
  const {params,change}=useReadingState(),open=params.get('entry');
  const groups=[...chain.steps.filter(step=>step.products.length),...(chain.other_products.length?[{label:REST_LABEL,note:null,products:chain.other_products}]:[])];
  // Back from a product or company page returns to the entry that was open.
  useEffect(()=>{const saved=new URLSearchParams(window.location.search).get('entry');if(saved)document.getElementById('entry-'+saved)?.scrollIntoView({block:'start',behavior:'instant'})},[]);
  return <section className="rs-chain" aria-label="供應鏈圖解與產品">
    <div className={chain.diagram?'rs-chain-top':'rs-chain-top rs-chain-text'}>
      {chain.diagram&&<div className="rs-chain-diagram"><ResearchIllustrations assets={chain.diagram.assets}/>
        <p className="rs-scope-note">功能示意。公司間的具名交易需另有來源，不能由流程相接推定。<Link href={href(chain.diagram.concept.id)}>讀懂{chain.diagram.concept.name}</Link></p></div>}
      <div>{!chain.diagram&&<p className="rs-scope-note">這條供應鏈尚無圖解，先以文字步驟說明交付順序。</p>}
        {chain.steps.length>0&&<ChainSteps steps={chain.steps} label="供應鏈步驟"/>}</div>
    </div>
    {groups.length>0&&<><h3 className="rs-chain-heading">產品與代表公司</h3><RepresentativeNote/></>}
    {groups.map(group=><div key={group.label} className="rs-layer-group"><h4>{group.label}</h4>
      {group.products.map(product=><ResearchEntry key={product.id} entry={product} href={href} open={open===product.id}
        onToggle={()=>change({entry:open===product.id?null:product.id})}/>)}</div>)}
  </section>;
}

export function ResearchChainStrip({chains,href}:{chains:ChainMembership[];href:(id:string)=>string}){
  const [chain,...others]=chains;
  if(!chain)return null;
  return <aside className="rs-chain-strip" aria-label="所在供應鏈">
    <p><Link href={href(chain.id)}>{chain.name}</Link>{chain.question&&<span>{chain.question}</span>}</p>
    {chain.steps.length>0&&<ChainSteps steps={chain.steps} label={chain.name+'的步驟'}/>}
    <Link className="rs-chain-strip-full" href={href(chain.id)}>看完整圖解與產品</Link>
    {others.length>0&&<p className="rs-chain-also">也屬於：{others.map((other,index)=><span key={other.id}>{index>0&&'、'}<Link href={href(other.id)}>{other.name}</Link></span>)}</p>}
  </aside>;
}

export function ResearchCompanyChains({chains,href}:{chains:ChainMembership[];href:(id:string)=>string}){
  if(!chains.length)return null;
  return <section className="rs-company-chains" aria-label="所屬供應鏈與產品"><h2>所屬供應鏈與產品</h2><RepresentativeNote/><ul>{chains.map(chain=><li key={chain.id}>
    <Link href={href(chain.id)}>{chain.name}</Link>
    {chain.products.length>0&&<span>代表產品：{chain.products.map((product,index)=><span key={product.id}>{index>0&&'、'}<Link href={href(product.id)}>{product.name}</Link></span>)}</span>}
  </li>)}</ul></section>;
}

export function ChainCard({chain,href}:{chain:ChainIndexItem;href:string}){
  const picture=drawings(chain.assets).find(asset=>asset.id.endsWith('-desktop'))||drawings(chain.assets)[0];
  return <Link className="rs-chain-card" href={href}>
    {picture?<AssetPicture assets={chain.assets} asset={picture} alt="" narrow={false}/>:<span className="rs-chain-card-steps" aria-hidden="true">{chain.steps.join(' → ')}</span>}
    <small>{chain.segments.map(segment=>segment.name).join('、')}</small><strong>{chain.name}</strong><span>{chain.question||chain.summary}</span>
  </Link>;
}
