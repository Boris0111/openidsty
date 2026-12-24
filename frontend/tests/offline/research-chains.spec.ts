import {test,expect,Page} from '@playwright/test';
import {expectNoHorizontalOverflow} from './layout';
import {entry} from './atlas-fixture';

// Explicitly synthetic supply-chain responses; never seed the application DB.
const release='22222222-2222-4222-8222-222222222222';
const trail=[{id:'segment-thermal',kind:'segment',name:'散熱',url:'/?layer=ai-server&segment=thermal'},{id:'application-sample',kind:'application',name:'合成供應鏈',url:null}];
const steps=[{label:'取熱',here:true},{label:'排熱',here:false}];
const detail=(id:string,kind:string,name:string,extra:Record<string,unknown>={})=>({id,kind,name,summary:'合成供應鏈樣本',reviewed:null,
  markdown:'## 研究內容\n\n合成研究樣本',content:{},claims:[],related:[],assets:[],truncated:false,legacy_return:null,trail:[],chain:null,chains:[],...extra});

const chainProducts={steps:[{label:'取熱',note:'晶片端',products:[entry('product-sample','合成產品',{companies:[{id:'company-sample',name:'合成公司',role:'合成角色'}]})]},{label:'排熱',note:null,products:[]}],
  other_products:[entry('product-other','其他合成產品',{name_en:null,level:null,plain:null,why:null,watch:[]})]};

async function fixtures(page:Page){
  await page.route('**/api/v2/**',async route=>{
    const url=new URL(route.request().url()),path=url.pathname.replace('/api/v2/','');
    let data:unknown;
    if(path==='manifest')data={published_at:'2026-10-20'};
    else if(path==='graphs')data={root:url.searchParams.get('root'),nodes:[],edges:[],truncated:false,continue_from:[]};
    else if(path==='applications/application-sample')data=detail('application-sample','application','合成供應鏈',{trail:trail.slice(0,1),content:{question:'熱怎麼送出去？'},
      chain:{question:'熱怎麼送出去？',diagram:null,...chainProducts}});
    else if(path==='applications/application-two')data=detail('application-two','application','第二條合成供應鏈',{content:{question:'有圖解的供應鏈？'},
      chain:{question:'有圖解的供應鏈？',diagram:{concept:{id:'concept-sample',name:'合成概念'},assets:[{id:'asset-sample',url:'/api/v2/assets/sample',alt:'合成圖解',attribution:'合成'}]},...chainProducts}});
    else if(path.startsWith('assets/'))return route.fulfill({contentType:'image/svg+xml',body:'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="180"/>'});
    else if(path==='products/product-sample')data=detail('product-sample','product','合成產品',{trail,chains:[{id:'application-sample',name:'合成供應鏈',question:'熱怎麼送出去？',steps,products:[]}]});
    else if(path==='companies/company-sample')data=detail('company-sample','company','合成公司',{chains:[
      {id:'application-sample',name:'合成供應鏈',question:'熱怎麼送出去？',steps,products:[{id:'product-sample',name:'合成產品'}]},
      {id:'application-two',name:'第二條合成供應鏈',question:null,steps:[],products:[]}]});
    else if(path==='segments/segment-thermal')data=detail('segment-thermal','segment','散熱',{legacy_return:{url:'/?layer=ai-server&segment=thermal',label:'回到「散熱」產業地圖'}});
    else if(path==='products/product-other')data=detail('product-other','product','其他合成產品');
    else return route.fulfill({status:404,json:{message:'找不到這筆研究。'}});
    await route.fulfill({json:{release_id:release,schema_version:'research-v1',data}}).catch(()=>{});
  });
}

for(const [id,question,diagram] of [['application-sample','熱怎麼送出去？',false],['application-two','有圖解的供應鏈？',true]] as const){
  test((diagram?'有':'沒有')+'圖解的供應鏈頁使用同一種詞條與代表公司清單',async({page})=>{
    await fixtures(page);await page.goto('/next?focus='+id);
    await expect(page.locator('h1')).toHaveText(question);
    await expect(page.getByText('這條供應鏈尚無圖解，先以文字步驟說明交付順序。')).toHaveCount(diagram?0:1);await expect(page.locator('.rs-chain-diagram')).toHaveCount(diagram?1:0);
    await expect(page.getByRole('list',{name:'供應鏈步驟'}).getByRole('listitem')).toHaveText([/取熱晶片端/,/排熱/]);
    const chain=page.getByRole('region',{name:'供應鏈圖解與產品'});
    await expect(chain.locator('.rs-layer-group h4')).toHaveText(['取熱','相關元件與材料']);
    await expect(chain.getByText('代表公司整理自公開產業資料',{exact:false})).toHaveCount(1);
    const first=page.locator('#entry-product-sample');await first.locator('summary').click();
    await expect(first.locator('h5')).toHaveText(['白話解釋','定義','為什麼重要','觀察重點','代表公司']);
    await expect(first.locator('.rs-entry-companies li')).toHaveText(['合成公司合成角色']);
    // Parts that were never authored are omitted instead of announced as missing.
    const second=page.locator('#entry-product-other');await second.locator('summary').click();
    await expect(second.locator('h5')).toHaveText(['定義']);await expect(first).not.toHaveAttribute('open','');
    await expect(page.locator('body')).not.toContainText(/有產品證據|尚未核對/);
    await second.getByRole('link',{name:/產品頁/}).click();await page.goBack();
    await expect(second).toHaveAttribute('open','');await expect(second.locator('summary')).toBeInViewport();
  });
}

test('產品頁位置列標出所在步驟並回到供應鏈；公司頁獨立列出所屬供應鏈',async({page})=>{
  await fixtures(page);await page.setViewportSize({width:390,height:844});
  await page.goto('/next?focus=product-sample&release_id='+release);
  const strip=page.getByRole('complementary',{name:'所在供應鏈'});
  await expect(strip).toBeInViewport();await expect(strip.locator('[aria-current=step]')).toHaveText('取熱');
  await expect(strip.getByRole('link',{name:'看完整圖解與產品'})).toHaveAttribute('href',/focus=application-sample/);
  await expectNoHorizontalOverflow(page);
  await page.goto('/next?focus=company-sample&release_id='+release);
  const chains=page.getByRole('region',{name:'所屬供應鏈與產品'});
  await expect(chains.getByRole('listitem')).toHaveCount(2);
  await expect(chains.getByRole('listitem').first()).toContainText('代表產品：合成產品');
  await expect(chains.getByRole('link',{name:'合成產品'})).toHaveAttribute('href',/focus=product-sample/);
  await expect(chains.getByRole('listitem').nth(1)).toHaveText('第二條合成供應鏈');
  await expect(chains).toContainText('不代表公司之間有具名供貨關係');
  await expect(page.locator('.rs-chain')).toHaveCount(0);await expect(page.getByRole('complementary',{name:'所在供應鏈'})).toHaveCount(0);
});

test('環節的研究網址轉回產業地圖',async({page})=>{
  await fixtures(page);await page.goto('/next?focus=segment-thermal&release_id='+release);
  await expect(page).toHaveURL(/\/\?layer=ai-server&segment=thermal$/);
});
