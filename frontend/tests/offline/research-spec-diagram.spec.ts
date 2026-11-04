import {test,expect,Page} from '@playwright/test';
import {expectNoHorizontalOverflow} from './layout';

// Explicitly synthetic spec-diagram responses in the API's shape; never seed the application DB.
const release='33333333-3333-4333-8333-333333333333';
const trail=[{id:'segment-substrate',kind:'segment',name:'合成載板環節',url:'/?layer=ai-server&segment=substrate'},{id:'application-chip',kind:'application',name:'合成封裝鏈',url:null}];
const detail=(id:string,kind:string,name:string,extra:Record<string,unknown>={})=>({id,kind,name,summary:'合成規格圖解樣本',reviewed:null,
  markdown:'## 定義與用途\n\n合成產品說明。',content:{},claims:[],related:[],assets:[],truncated:false,legacy_return:null,trail:[],chain:null,chains:[],
  spec_diagram:null,spec_diagram_refs:[],...extra});
const text=(name:string,code:string,taiwan=false,extra:Record<string,unknown>={})=>({kind:'text',name,code,listing:null,home:taiwan?'TW':'JP',listed_as:null,taiwan,...extra});
const part=(label:string,extra:Record<string,unknown>={})=>({label,note:null,suppliers:[],status:null,sources:[],gaps:[],...extra});
const lead=(level:string,normal:string,current:string,display:string,sources:string[])=>({level,basis:'lead-time',summary:'合成交期說明',sources,normal_text:normal,current_text:current,multiplier:{low:0,high:0,display}});
const node=(id:string,stage:string,kind:string,label:string,feeds:string[],fed_by:string[],extra:Record<string,unknown>={})=>({...part(label),id,stage,kind,ref:null,feeds,fed_by,equipment:[],...extra});
const evidence=(title:string,extra:Record<string,unknown>={})=>({title,publisher:null,document_kind:null,document_id:null,revision_id:null,version_label:null,published:null,
  url:'https://example.invalid/'+encodeURIComponent(title),locator:'第一段',stance:'supporting',applicable_period:'合成 2026 年 10 月',...extra});
const spec={
  as_of:'2026-10-25',
  position:{chain:[{items:[{label:'GPU 晶片',note:'合成晶片',ref:null},{label:'HBM 記憶體',note:null,ref:{id:'product-hbm',kind:'product',name:'合成 HBM'}}]},
    {items:[{label:'CoWoS 先進封裝',note:'oS 再接到載板',ref:null}]},{items:[{label:'伺服器主機板',note:null,ref:null}]}],
    enters_at:2,entry_note:'在 oS 這一步接入',sources:['S1'],gaps:[]},
  structure:{depicts:'CoWoS 平台用載板示意',assets:['desktop','mobile'].map(kind=>({id:'asset-spec-'+kind,url:'/api/v2/assets/'+kind+'?release_id='+release,alt:'合成載板結構示意',attribution:'合成原創'})),
    sources:[],gaps:['已查載板廠官方產品頁，未公開層次結構圖。']},
  stages:[{id:'raw',label:'上游原料'},{id:'material',label:'材料'},{id:'process',label:'製程'},{id:'product',label:'成品'}],
  nodes:[
    node('yarn','raw','material','玻纖紗',['prepreg'],[],{sources:['S2'],suppliers:[text('範例材料商','9999 日'),text('合成台灣未上市廠','未上市',true)],
      status:lead('tight','8 週','30 週以上','≈3.8 倍',['S3'])}),
    node('prepreg','material','material','預浸材',['core'],['yarn'],{ref:{id:'product-ccl',kind:'product',name:'合成高速 CCL'},sources:['S2'],
      suppliers:[text('MacDermid Alpha','ESI 美',false,{listed_as:'Element Solutions'})],status:lead('strained','8–10 週','12 週以上','≈1.2–1.5 倍',['S3'])}),
    node('film','material','material','增層膜',['core'],[],{gaps:['尚未核對增層膜供應商。'],status:{level:'tight',basis:'allocation',summary:'限量供應',sources:['S3']}}),
    node('core','process','process','核心板製程',['substrate'],['prepreg','film'],{note:'鑽孔 → 電鍍',equipment:[
      part('真空壓膜機',{suppliers:[text('範例設備商','9998 日')],sources:['S4'],status:{level:'tight',basis:'booked-until',summary:'訂單排到 2031',sources:['S4'],booked_until:'2031'}}),
      part('雷射鑽孔機',{gaps:['尚未核對設備供應商。']})]}),
    node('substrate','product','product','ABF 載板',[],['core'],{sources:['S5'],suppliers:[{kind:'company',id:'company-tw',name:'合成台灣上市廠',code:'3037',taiwan:true}],
      status:{level:'tight',basis:'lead-time',summary:'交期拉長',sources:['S5'],normal_text:'3–4 個月',current_text:'12 個月',multiplier:{low:3,high:4,display:'≈3–4 倍'}}}),
  ],
  sources:[
    {label:'S1',claim_id:'official-flow',statement:'合成原廠說明封裝流程',confidence:'well-supported',reviewed:'2026-10-20',evidence:[evidence('合成平台 roadmap',{publisher:'合成原廠',document_kind:'roadmap',published:'2025-06',version_label:'2025 版'})]},
    {label:'S2',claim_id:'suppliers',statement:'合成供應商名單',confidence:'inference',reviewed:'2026-10-20',evidence:[evidence('合成產業媒體')]},
    {label:'S3',claim_id:'lead',statement:'合成交期報導',confidence:'inference',reviewed:'2026-10-20',evidence:[evidence('合成產業媒體二')]},
    {label:'S4',claim_id:'press',statement:'合成設備排程',confidence:'inference',reviewed:'2026-10-20',evidence:[evidence('合成設備新聞')]},
    {label:'S5',claim_id:'makers',statement:'合成載板交期',confidence:'inference',reviewed:'2026-10-20',evidence:[evidence('合成法說會')]},
  ]};
const claims=['official-flow','suppliers','lead','press','makers'].map(id=>({id,statement:'合成主張 '+id,confidence:'inference',conditions:['僅測試'],reviewed:'2026-10-20',
  evidence:[{document_id:'doc-'+id,revision_id:'rev-'+id,title:'合成來源',url:'https://example.invalid/'+id,locator:'第一段',applicable_period:'合成期間',stance:'supporting'}]}));
const chains=[{id:'application-chip',name:'合成封裝鏈',question:'晶片怎麼接到電路板？',steps:[{label:'中介層',here:false},{label:'封裝載板',here:true}],products:[]}];

async function fixtures(page:Page){
  await page.route('**/api/v2/**',async route=>{
    const url=new URL(route.request().url()),path=url.pathname.replace('/api/v2/','');
    if(path.startsWith('assets/'))return route.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="160"><rect width="400" height="160" fill="#f3efe6"/></svg>'});
    let data:unknown;
    if(path==='manifest')data={published_at:'2026-10-25'};
    else if(path==='graphs')data={root:url.searchParams.get('root'),nodes:[],edges:[],truncated:false,continue_from:[]};
    else if(path==='products/product-abf')data=detail('product-abf','product','合成 ABF 載板',{trail,chains,claims,spec_diagram:spec});
    else if(path==='products/product-ccl')data=detail('product-ccl','product','合成高速 CCL',{trail,chains,
      spec_diagram_refs:[{product_id:'product-abf',product_name:'合成 ABF 載板',node_id:'prepreg',node_label:'預浸材'}]});
    else if(path==='products/product-plain')data=detail('product-plain','product','合成一般產品',{trail,chains});
    else if(path==='companies/company-tw')data=detail('company-tw','company','合成台灣上市廠',{markdown:'## 供應角色\n\n合成\n\n## 研究界線\n\n合成',
      spec_diagram_refs:[{product_id:'product-abf',product_name:'合成 ABF 載板',node_id:'substrate',node_label:'ABF 載板'}]});
    else return route.fulfill({status:404,json:{message:'找不到這筆研究。'}});
    await route.fulfill({json:{release_id:release,schema_version:'research-v1',data}}).catch(()=>{});
  });
}
const open=(page:Page,id:string,hash='')=>page.goto('/next?focus='+id+'&release_id='+release+hash);

test('三段依序呈現，深連結落在製程段且位置列與麵包屑仍在，依據列標示官方路線圖與研究示意',async({page})=>{
  await fixtures(page);await page.setViewportSize({width:1440,height:900});await open(page,'product-abf','#process');
  const spec=page.getByRole('region',{name:'產品規格圖解'});
  await expect(spec.locator(':scope > section > h3')).toHaveText(['① 供應鏈位置','② 實體結構','③ 製程與供應商','規格圖解來源']);
  await expect(page.locator('#process')).toBeInViewport();
  await expect(page.getByRole('complementary',{name:'所在供應鏈'})).toBeAttached();
  await expect(page.getByRole('navigation',{name:'研究位置'})).toBeAttached();
  const basis=page.locator('#position .rs-spec-basis-line');
  await expect(basis).toContainText('合成原廠');await expect(basis).toContainText('路線圖');await expect(basis).toContainText('2025-06');await expect(basis.locator('em')).toHaveText('規劃');
  await expect(page.locator('#structure .rs-spec-basis-line')).toContainText('研究示意：已查載板廠官方產品頁');
  await expect(page.locator('#structure')).toContainText('所示：CoWoS 平台用載板示意');
  await expect(page.locator('.rs-spec-entry')).toContainText('在 oS 這一步接入');
  await expect(page.locator('#position li[data-entry]')).toContainText('CoWoS 先進封裝');
});

test('結構圖失敗時顯示說明，沒有規格圖解的產品頁維持原樣',async({page})=>{
  await fixtures(page);await page.route('**/api/v2/assets/**',route=>route.abort());await open(page,'product-abf');
  await expect(page.locator('#structure')).toContainText('圖解目前無法讀取');
  await expect(page.locator('#process .rs-spec-node')).toHaveCount(5);
  await open(page,'product-plain');await expect(page.locator('.rs-detail > h2')).toHaveText('合成一般產品');
  await expect(page.locator('.rs-spec')).toHaveCount(0);await expect(page.locator('.rs-network-area')).toBeVisible();
});

test('桌機連線接在卡片邊緣，聚焦節點標出上下游，1024 與 1440 都不溢出',async({page})=>{
  await fixtures(page);await page.setViewportSize({width:1440,height:900});await open(page,'product-abf');
  await expect(page.locator('.rs-spec-edges path[data-from]')).toHaveCount(4);
  const gaps=await page.evaluate(()=>[...document.querySelectorAll<SVGPathElement>('.rs-spec-edges path[data-from]')].map(path=>{
    const svg=path.ownerSVGElement!.getBoundingClientRect(),start=path.getPointAtLength(0),end=path.getPointAtLength(path.getTotalLength());
    const from=document.getElementById('spec-node-'+path.dataset.from)!.getBoundingClientRect(),to=document.getElementById('spec-node-'+path.dataset.to)!.getBoundingClientRect();
    const sx=svg.left+start.x,sy=svg.top+start.y,ex=svg.left+end.x,ey=svg.top+end.y;
    const near=(x:number,y:number,box:DOMRect)=>Math.min(Math.abs(x-box.left),Math.abs(x-box.right),Math.abs(y-box.top),Math.abs(y-box.bottom))<=3&&x>=box.left-3&&x<=box.right+3&&y>=box.top-3&&y<=box.bottom+3;
    return near(sx,sy,from)&&near(ex,ey,to);
  }));
  expect(gaps).toEqual([true,true,true,true]);
  await expect(page.locator('.rs-spec-edges path[data-from][data-product]')).toHaveCount(1);
  await page.locator('#spec-node-prepreg').focus();
  await expect(page.locator('#spec-node-prepreg')).toHaveAttribute('data-active','true');
  await expect(page.locator('#spec-node-yarn')).toHaveAttribute('data-related','true');await expect(page.locator('#spec-node-core')).toHaveAttribute('data-related','true');
  await expect(page.locator('#spec-node-film')).not.toHaveAttribute('data-related','true');
  await expect(page.locator('.rs-spec-edges path[data-from][data-active]')).toHaveCount(2);
  await expect(page.locator('#spec-node-prepreg')).toContainText('供給 → 核心板製程');
  await page.keyboard.press('Tab');await expect(page.locator('#spec-node-prepreg a').first()).toBeFocused();
  await expectNoHorizontalOverflow(page);
  await page.setViewportSize({width:1024,height:800});await expectNoHorizontalOverflow(page);
  await expect(page.locator('.rs-spec-edges path[data-from]')).toHaveCount(4);
});

test('手機依 stage 讀清單並寫明供給對象，徽章有文字，台廠可辨識，S 編號跳到來源',async({page})=>{
  await fixtures(page);await page.setViewportSize({width:390,height:844});await open(page,'product-abf');
  await expect(page.locator('.rs-spec-stage > h4')).toHaveText(['上游原料','材料','製程','成品']);
  await expect(page.locator('.rs-spec-edges')).toBeHidden();
  for(const [id,target] of [['yarn','預浸材'],['prepreg','核心板製程'],['film','核心板製程'],['core','ABF 載板']])
    await expect(page.locator('#spec-node-'+id+' .rs-spec-feeds')).toHaveText('供給 → '+target);
  await expect(page.locator('#spec-node-yarn .rs-spec-badge')).toHaveText('紅｜≈3.8 倍');
  await expect(page.locator('#spec-node-prepreg .rs-spec-badge')).toHaveText('黃｜≈1.2–1.5 倍');
  await expect(page.locator('#spec-node-film .rs-spec-badge')).toHaveText('紅｜配額');
  await expect(page.locator('#spec-node-core li').first().locator('.rs-spec-badge')).toHaveText('紅｜排到 2031');
  await expect(page.locator('#spec-node-core li').nth(1)).toContainText('無交期數字');
  await expect(page.locator('#spec-node-yarn')).toContainText('交期：正常 8 週 → 目前 30 週以上');
  const unlisted=page.locator('#spec-node-yarn .rs-spec-chip',{hasText:'合成台灣未上市廠'});
  await expect(unlisted).toHaveAttribute('data-taiwan','true');await expect(unlisted).toContainText('台廠');await expect(unlisted).toContainText('未上市');
  await expect(page.locator('#spec-node-yarn a.rs-spec-chip')).toHaveCount(0);
  await expect(page.locator('#spec-node-prepreg .rs-spec-chip')).toContainText('母公司 Element Solutions');
  await page.locator('#spec-node-yarn .rs-spec-labels a',{hasText:'S2'}).click();
  await expect(page).toHaveURL(/#spec-source-S2$/);await expect(page.locator('#spec-source-S2')).toBeInViewport();
  await page.locator('#spec-source-S2').getByRole('link',{name:'看研究主張'}).click();await expect(page.locator('#claim-suppliers')).toBeInViewport();
  await expectNoHorizontalOverflow(page);
  await page.locator('#spec-node-substrate').getByRole('link',{name:/合成台灣上市廠/}).click();
  await expect(page.locator('.rs-detail > h2')).toHaveText('合成台灣上市廠');
});

test('資料截至日超過 60 天時提示交期可能已變動，數字仍可讀',async({page})=>{
  await page.clock.install({time:new Date('2027-01-23T08:00:00Z')});
  await fixtures(page);await open(page,'product-abf');
  await expect(page.getByRole('note')).toContainText('資料截至 2026-10-25，已超過 60 天，交期可能已變動');
  await expect(page.locator('#spec-node-yarn .rs-spec-badge')).toHaveText('紅｜≈3.8 倍');
  await page.clock.setSystemTime(new Date('2026-11-05T08:00:00Z'));await page.reload();
  await expect(page.locator('#spec-node-yarn')).toBeVisible();await expect(page.locator('.rs-spec-stale')).toHaveCount(0);
});

test('被引用的產品與公司列出所在規格圖解，連回該節點；公司頁不嵌入製程樹',async({page})=>{
  await fixtures(page);await open(page,'product-ccl');
  const refs=page.getByRole('region',{name:'出現在哪些規格圖解'});
  await expect(refs).toContainText('合成 ABF 載板');await expect(refs).toContainText('預浸材');
  await refs.getByRole('link',{name:'合成 ABF 載板'}).click();
  await expect(page).toHaveURL(/focus=product-abf.*#spec-node-prepreg$/);await expect(page.locator('#spec-node-prepreg')).toBeFocused();
  await open(page,'company-tw');
  await expect(page.getByRole('region',{name:'出現在哪些規格圖解'})).toContainText('ABF 載板');
  await expect(page.locator('.rs-spec-tree')).toHaveCount(0);
});
