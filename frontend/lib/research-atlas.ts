/** Company map search and market filters. Pure functions over the single /api/v2/atlas response, so the app and the public snapshot behave alike. */
import {normalize} from './snapshot-routes';

export type EntryCompany={id:string;name:string;role:string|null};
export type AtlasEntry={id:string;name:string;name_en:string|null;level:string|null;summary:string;plain:string|null;definition:string|null;why:string|null;watch:string[];companies:EntryCompany[]};
export type AtlasGroup={label:string|null;note:string|null;products:AtlasEntry[]};
/** `order` and authored entry parts are null in releases published before the overview existed. */
export type AtlasLayer={id:string;order:number|null;name:string;title:string;question:string|null;summary:string;industry:string|null;steps:string[];groups:AtlasGroup[]};
export type AtlasCompany={id:string;name:string;aliases:string[];listings:{market:string;ticker:string}[]};
export type Atlas={layers:AtlasLayer[];companies:AtlasCompany[]};

export const MARKETS=[['','全部'],['TW','台股'],['US','美股'],['other','海外與未上市']] as const;
export const REST_LABEL='相關元件與材料';

export type MapCompany={id:string;name:string;roles:string[];tickers:string[]};
export type MapLayer={layer:AtlasLayer;groups:{label:string;companies:MapCompany[]}[]};

function inMarket(company:AtlasCompany|undefined,market:string){
  const markets=(company?.listings||[]).map(listing=>listing.market);
  return market==='TW'||market==='US'?markets.includes(market):market!=='other'||!markets.includes('TW')&&!markets.includes('US');
}

/** Companies once per group with every role they play there; groups and layers without a match are dropped. */
export function companyMap(atlas:Atlas,query:string,market:string):{layers:MapLayer[];count:number}{
  const known=new Map(atlas.companies.map(company=>[company.id,company])),q=normalize(query),found=new Set<string>();
  const layers=atlas.layers.map(layer=>{
    const layerMatches=!q||[layer.name,layer.title].some(name=>normalize(name).includes(q));
    const groups=layer.groups.map(group=>{
      const companies=new Map<string,MapCompany>();
      for(const product of group.products)for(const company of product.companies){
        const listed=known.get(company.id);
        if(!inMarket(listed,market))continue;
        const row=companies.get(company.id)||{id:company.id,name:company.name,roles:[],tickers:(listed?.listings||[]).map(listing=>listing.ticker)};
        if(company.role&&!row.roles.includes(company.role))row.roles.push(company.role);
        companies.set(company.id,row);
      }
      const matched=[...companies.values()].filter(company=>layerMatches||
        [company.name,...known.get(company.id)?.aliases||[],...company.tickers,...company.roles].some(value=>normalize(value).includes(q)));
      matched.forEach(company=>found.add(company.id));
      return {label:group.label||REST_LABEL,companies:matched};
    }).filter(group=>group.companies.length);
    return {layer,groups};
  }).filter(row=>row.groups.length);
  return {layers,count:found.size};
}
