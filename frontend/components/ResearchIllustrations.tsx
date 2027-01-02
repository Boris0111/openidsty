'use client';
import {useState} from 'react';
import type {ResearchAsset} from '@/lib/research-api';

/** One drawing in its wide, narrow, light and dark versions. Releases published without a dark version show the light one. */
export function AssetPicture({assets,asset,alt=asset.alt,narrow=true,onError}:{assets:ResearchAsset[];asset:ResearchAsset;alt?:string;narrow?:boolean;onError?:()=>void}){
  const find=(id:string)=>assets.find(other=>other.id===id);
  const mobile=narrow&&asset.id.endsWith('-desktop')?find(asset.id.replace(/-desktop$/,'-mobile')):undefined;
  const dark=find(asset.id+'-dark'),mobileDark=mobile&&find(mobile.id+'-dark');
  return <picture>
    {mobileDark&&<source media="(max-width:800px) and (prefers-color-scheme:dark)" srcSet={mobileDark.url}/>}
    {mobile&&<source media="(max-width:800px)" srcSet={mobile.url}/>}
    {dark&&<source media="(prefers-color-scheme:dark)" srcSet={dark.url}/>}
    <img src={asset.url} alt={alt} loading="lazy" onError={onError}/>
  </picture>;
}

/** The versions AssetPicture chooses between are not drawings of their own. */
export function drawings(assets:ResearchAsset[]){
  const ids=new Set(assets.map(asset=>asset.id));
  return assets.filter(({id})=>!(id.endsWith('-dark')&&ids.has(id.replace(/-dark$/,'')))&&!(id.endsWith('-mobile')&&ids.has(id.replace(/-mobile$/,'-desktop'))));
}

function Illustration({asset,assets}:{asset:ResearchAsset;assets:ResearchAsset[]}){
  const [failed,setFailed]=useState(false);
  return <figure className="rs-illustration">{failed?<p role="status">圖解目前無法讀取，可先閱讀下方說明與來源。</p>:<AssetPicture assets={assets} asset={asset} onError={()=>setFailed(true)}/>}<figcaption>{asset.attribution}</figcaption></figure>;
}
export function ResearchIllustrations({assets}:{assets:ResearchAsset[]}){
  return <>{drawings(assets).map(asset=><Illustration key={asset.url} asset={asset} assets={assets}/>)}</>;
}
