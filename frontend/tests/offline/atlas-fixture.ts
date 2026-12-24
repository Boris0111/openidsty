// Explicitly synthetic overview responses; never seed the application DB.
import type {Page} from '@playwright/test';
import type {Atlas,AtlasCompany,AtlasEntry} from '../../lib/research-atlas';

export const release='33333333-3333-4333-8333-333333333333';
export const entry=(id:string,name:string,extra:Partial<AtlasEntry>={}):AtlasEntry=>({id,name,name_en:name+' EN',level:'core',summary:name+'的一句話重點',plain:name+'的白話解釋',
  definition:name+'的定義',why:name+'的重要性',watch:[name+'觀察一',name+'觀察二'],companies:[],...extra});
export const companies:AtlasCompany[]=[
  {id:'company-tsmc',name:'台積電',aliases:['臺積電','TSMC'],listings:[{market:'TW',ticker:'2330.TW'},{market:'US',ticker:'TSM'}]},
  {id:'company-twonly',name:'合成台廠',aliases:['Synthetic TW'],listings:[{market:'TW',ticker:'1234.TW'}]},
  {id:'company-usonly',name:'合成美廠',aliases:[],listings:[{market:'US',ticker:'SYNU'}]},
  {id:'company-korea',name:'合成韓廠',aliases:['Hanguk'],listings:[{market:'KR',ticker:'000001.KS'}]},
  {id:'company-private',name:'合成未上市',aliases:[],listings:[]}];
const names=['算力需求','整櫃與組裝','運算晶片','記憶體','封裝與載板','網路互連','供電','液冷','氣冷','晶片設計','晶圓製造','晶片測試'];

/** Twelve layers, two products each, plus a memory layer with a product outside every step. */
export function atlas():Atlas{
  const layers=names.map((name,index)=>({id:'application-layer-'+(index+1),order:index+1,name,title:name+'應用',question:name+'怎麼運作？',summary:name+'摘要',
    industry:index<9?'ai-server':'semiconductor',steps:['第一步','中間步驟','最後一步'],groups:[
      {label:'第一步',note:'步驟說明',products:[entry(`product-${index+1}-a`,name+'產品甲',{companies:[{id:'company-usonly',name:'合成美廠',role:name+'美廠角色'}]})]},
      {label:'最後一步',note:null,products:[entry(`product-${index+1}-b`,name+'產品乙',{level:'intro'})]}]}));
  layers[3].groups=[{label:'DRAM 堆疊',note:'多層堆疊',products:[
      entry('product-hbm','HBM 高頻寬記憶體',{level:'advanced',companies:[{id:'company-korea',name:'合成韓廠',role:'HBM 堆疊'},{id:'company-tsmc',name:'台積電',role:'base die 代工'}]}),
      entry('product-hbm-next','次世代 HBM',{companies:[{id:'company-korea',name:'合成韓廠',role:'次世代樣品'}]})]},
    {label:null as unknown as string,note:null,products:[entry('product-ssd-controller','SSD 控制器',{companies:[{id:'company-twonly',name:'合成台廠',role:'控制晶片'},{id:'company-private',name:'合成未上市',role:'韌體'}]})]}];
  layers[10].groups[0].products[0].companies=[{id:'company-tsmc',name:'台積電',role:'先進製程代工'}];
  return {layers,companies};
}
/** A release published before the overview existed: ID order, application names and only the older product fields. */
export function oldAtlas():Atlas{
  const bare=(id:string,name:string)=>entry(id,name,{name_en:null,level:null,plain:null,why:null,watch:[]});
  return {companies,layers:[
    {id:'application-chips',order:null,name:'舊版晶圓製造',title:'舊版晶圓製造',question:null,summary:'',industry:'semiconductor',steps:[],groups:[{label:null,note:null,products:[bare('product-wafer','舊版晶圓')]}]},
    {id:'application-cooling',order:null,name:'舊版液冷',title:'舊版液冷',question:'熱怎麼送出去？',summary:'',industry:'ai-server',steps:['取熱','排熱'],groups:[{label:'取熱',note:null,products:[bare('product-plate','舊版冷板')]}]}]};
}

const detail=(id:string,name:string,extra:Record<string,unknown>={})=>({id,kind:id.split('-')[0],name,summary:'合成樣本',reviewed:null,markdown:'## 研究內容\n\n合成研究樣本',
  content:{},claims:[],related:[],assets:[],truncated:false,legacy_return:null,trail:[],chain:null,chains:[],...extra});

export async function atlasRoutes(page:Page,data:Atlas=atlas()){
  await page.route('**/api/v2/**',async route=>{
    const url=new URL(route.request().url()),path=url.pathname.replace('/api/v2/','');
    let body:unknown;
    if(path==='manifest')body={published_at:'2026-12-24',generation:3,reader_profile:'concept-v1'};
    else if(path==='atlas')body=data;
    else if(path==='graphs')body={root:url.searchParams.get('root'),nodes:[],edges:[],truncated:false,continue_from:[]};
    else if(/^(products|companies|applications)\//.test(path))body=detail(path.split('/')[1],companies.find(company=>company.id===path.split('/')[1])?.name||'合成詳情');
    else return route.fulfill({status:404,json:{message:'找不到這筆研究。'}});
    await route.fulfill({json:{release_id:release,schema_version:'research-v1',data:body}}).catch(()=>{});
  });
}
