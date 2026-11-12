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
  process_guide:{default:'laminate',node_list:false,phases:[
    {id:'material',label:'備料',steps:[{id:'base',label:'核心板備料',purpose:'準備材料',parts:[{node:'prepreg'}],sources:[]}]},
    {id:'build',label:'逐層增層',steps:[
      {id:'laminate',label:'ABF 壓膜',purpose:'貼合絕緣膜',parts:[{node:'core',equipment:'press'},{node:'film'}],sources:[]},
      {id:'laser',label:'雷射開孔',purpose:'開微孔',parts:[{node:'core',equipment:'laser'}],sources:[]}]},
    {id:'finish',label:'出貨',steps:[{id:'test',label:'電性測試',purpose:'檢查導通',parts:[{node:'substrate'}],sources:[]}]}
  ]},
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
      part('真空壓膜機',{id:'press',suppliers:[text('範例設備商','9998 日')],sources:['S4'],status:{level:'tight',basis:'booked-until',summary:'訂單排到 2031',sources:['S4'],booked_until:'2031'}}),
      part('雷射鑽孔機',{id:'laser',gaps:['尚未核對設備供應商。']})]}),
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
    else if(path==='products/product-old')data=detail('product-old','product','舊載板',{spec_diagram:{...spec,process_guide:undefined}});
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

test('摘要只用應用步驟定位，可展開結構、歷史期別與研究主張',async({page})=>{
  await fixtures(page);await open(page,'product-abf');
  await expect(page.getByRole('complementary',{name:'所在供應鏈'})).toContainText('封裝載板');
  await expect(page.getByText('GPU 晶片',{exact:true})).toHaveCount(0);
  await expect(page.locator('.rs-process')).toHaveCount(0);
  await expect(page.locator('#structure')).not.toHaveAttribute('open','');
  await page.getByText('實體結構與接入方式',{exact:true}).click();
  await expect(page.locator('#structure img')).toBeVisible();
  await expect(page.getByText('合成原廠說明封裝流程',{exact:true})).toBeHidden();
  await page.getByText('結構來源與註記',{exact:true}).click();
  await expect(page.locator('#structure')).toContainText('路線圖（規劃）');
  await page.getByText(/歷史交期 ·/).click();
  await expect(page.getByText('紅｜≈3–4 倍')).toBeVisible();
  await expect(page.locator('summary').filter({hasText:'歷史交期'})).toContainText('合成 2026 年 10 月');
});

test('候選商直接對應設備，來源按需閱讀，鍵盤與瀏覽器返回保留工序',async({page})=>{
  await fixtures(page);await open(page,'product-abf');
  await page.getByRole('link',{name:/查看製程與供應商/}).click();
  const detail=page.locator('#detail-laminate');
  await expect(detail.getByText('範例設備商',{exact:false})).toBeVisible();
  await expect(detail.getByText('紅｜排到 2031')).toBeVisible();
  await expect(detail.getByText('合成設備排程',{exact:true})).toBeHidden();
  await detail.getByText('來源與註記',{exact:true}).click();
  const source=detail.locator('.rs-spec-source').filter({hasText:'合成設備排程'});
  await expect(source).toHaveCount(1);
  await expect(source.getByRole('link',{name:/合成設備新聞/})).toBeVisible();
  await source.getByRole('link',{name:'看研究主張'}).click();
  await expect(page.locator('#claim-press')).toBeInViewport();
  await page.goBack();await expect(detail).toBeVisible();
  const menu=page.getByText('全部工序',{exact:true});
  await menu.focus();await menu.press('Enter');
  const laser=page.getByRole('button',{name:'雷射開孔'});
  await laser.focus();await laser.press('Enter');
  await expect(page.locator('.rs-step-detail')).toHaveCount(1);
  await expect(page.locator('#detail-laser h2')).toBeFocused();
  await expect(laser).toBeHidden();
  await expect(page).toHaveURL(/step=laser/);
  await page.getByText('來源與註記',{exact:true}).click();
  await expect(page.locator('#detail-laser')).not.toContainText('合成設備排程');
  await page.goBack();await expect(detail).toBeVisible();
  await page.getByRole('link',{name:/返回合成 ABF 載板摘要/}).click();
  await expect(page).toHaveURL('/next?focus=product-abf&release_id='+release);
});

for(const width of [320,390,1024,1440]){
  test('工序於 '+width+'px 直接閱讀、循序切換與返回',async({page})=>{
    await fixtures(page);await page.setViewportSize({width,height:850});
    await open(page,'product-abf','&panel=process&step=laser');
    await expect(page.locator('#detail-laser')).toBeVisible();
    if(width<800){
      const menu=page.getByRole('button',{name:'導覽與搜尋'});
      const nav=page.getByRole('navigation',{name:'主要導覽'});
      await expect(nav).toBeHidden();
      await menu.click();await expect(nav).toBeVisible();
      await expect(page.getByRole('textbox',{name:/搜尋公司/})).toBeVisible();
      await menu.click();await expect(nav).toBeHidden();
    }
    await expect(page.getByRole('button',{name:'ABF 壓膜'})).toBeHidden();
    await expect(page.getByText('尚未核對設備供應商。',{exact:true})).toBeHidden();
    await page.getByRole('link',{name:/上一項.*ABF 壓膜/}).click();
    await expect(page.locator('#detail-laminate')).toBeVisible();
    await expect(page.getByRole('link',{name:/下一項.*雷射開孔/})).toBeVisible();
    await expectNoHorizontalOverflow(page);
    await page.goBack();await expect(page.locator('#detail-laser')).toBeVisible();
  });
}

test('舊入口與反向連結在同版本定位工序，舊版本按節點閱讀',async({page})=>{
  await fixtures(page);
  for(const hash of ['#process','#spec-node-prepreg']){
    await open(page,'product-abf',hash);
    await expect(page.locator(hash==='#process'?'#detail-laminate':'#detail-base')).toBeVisible();
  }
  for(const [id,step] of [['product-ccl','base'],['company-tw','test']]){
    await open(page,id);await page.getByRole('region',{name:'出現在哪些規格圖解'}).getByRole('link').click();
    await expect(page.locator('#detail-'+step)).toBeVisible();
    expect(new URL(page.url()).searchParams.get('release_id')).toBe(release);
  }
  await open(page,'product-abf','&panel=process&step=prepreg');
  await expect(page.locator('#detail-base')).toBeVisible();
  await open(page,'product-old','#spec-node-core');
  await expect(page.locator('#detail-core').getByText('真空壓膜機',{exact:false}).first()).toBeVisible();
  await expect(page.locator('#detail-core .rs-part-rows').getByText('雷射鑽孔機',{exact:true})).toBeVisible();
  await expect(page.getByText('全部項目',{exact:true})).toBeVisible();
});

test('圖片失敗仍可讀替代文字並前往製程，無圖解產品維持既有閱讀',async({page})=>{
  await fixtures(page);await page.route('**/api/v2/assets/**',route=>route.abort());
  await open(page,'product-abf','#structure');
  await expect(page.locator('#structure').getByRole('status')).toContainText('合成載板結構示意');
  await page.getByRole('link',{name:/查看製程與供應商/}).click();await expect(page.locator('#detail-laminate')).toBeVisible();
  await open(page,'product-plain');await expect(page.locator('.rs-detail > h2')).toHaveText('合成一般產品');
  await expect(page.locator('.rs-spec')).toHaveCount(0);
});

test('資料截至日超過 60 天顯示提示',async({page})=>{
  await page.clock.install({time:new Date('2027-01-23T08:00:00Z')});
  await fixtures(page);await open(page,'product-abf');
  await expect(page.locator('.rs-spec-asof')).toContainText('交期可能已變動');
});
