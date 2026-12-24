import {test,expect,Page} from '@playwright/test';
import {expectNoHorizontalOverflow} from './layout';

// Explicitly synthetic reader responses; never seed the application DB.
const release='11111111-1111-4111-8111-111111111111';
const summary=(id:string)=>({id,kind:'company',name:id==='company-a'?'合成甲公司':'合成乙公司',summary:'明示合成的流程樣本',reviewed:null});
async function fixtures(page:Page){
  const requests:string[]=[];
  await page.route('**/api/v2/**',async route=>{
    const url=new URL(route.request().url()),path=url.pathname.replace('/api/v2/','');requests.push(path+'?'+url.searchParams);
    let data:unknown;
    if(path==='manifest')data={published_at:'2026-10-17'};
    else if(path==='graphs')data={root:url.searchParams.get('root'),nodes:[],edges:[],truncated:false,continue_from:[]};
    else if(path==='search')data={items:['company-a','company-b','company-c','company-d','company-e'].map(summary),has_more:false,next_cursor:null};
    else if(path==='events'||path==='observations'){
      const rumor=path==='observations',cursor=url.searchParams.get('cursor');
      data={as_of:'2026-10-18T01:00:00Z',items:cursor?[]:[{id:1,title:rumor?'合成未證實消息':'合成官方發布',excerpt:'明示合成資訊，非實際事件。',url:'https://example.invalid/event',source_name:'合成來源',source_nature:rumor?'rumor':'official',published_at:null,reported_at:null,published_precision:'unknown',date_unknown:true,period:null,entities:[{entity_id:'company-a',name:'合成甲公司',kind:'company',relevance:'mention'}],entities_truncated:false}],has_more:!cursor,next_cursor:'synthetic-event-next',classification_limit:'自動分類仍需核對'};
    }else if(path.startsWith('companies/'))data={...summary(path.split('/')[1]),markdown:'## 商業模式\n\n保留合成研究內容',content:{listings:[{ticker:'SAMPLE',market:'US'}]},claims:[],related:[],assets:[],truncated:false};
    else return route.fulfill({status:404,json:{message:'找不到這筆研究。'}});
    return route.fulfill({json:{release_id:release,schema_version:'research-v1',data}}).catch(()=>{});
  });return requests;
}

test('基本公司概覽可讀，舊財務連結不會載入近期資訊',async({page})=>{
  const requests=await fixtures(page);
  await page.setViewportSize({width:390,height:844});
  await page.goto('/next?focus=company-a&release_id='+release+'&panel=financials#company-data');
  await expect(page.getByRole('heading',{level:1})).toHaveText('合成甲公司');
  await expect(page.locator('.rs-prose')).toContainText('保留合成研究內容');
  await expect(page.locator('#company-data')).toHaveCount(0);
  expect(requests.some(path=>/^(events|observations|compare)\?/.test(path))).toBe(false);
  await expectNoHorizontalOverflow(page);
});

test('公司比較頁與 view 皆已退場',async({page,request})=>{
  const requests=await fixtures(page);
  expect((await page.goto('/compare'))?.status()).toBe(404);
  await page.goto('/next?view=compare&release_id='+release);
  await expect(page.locator('.rs-error')).toContainText('找不到這個研究目錄');
  expect(requests.some(path=>path.startsWith('compare?'))).toBe(false);
  const result=await request.get('/api/v2/compare',{params:{release_id:release,company_ids:'company-a,company-b'},
    headers:{'If-None-Match':'W/"old-comparison"'}});
  expect(result.status()).toBe(404);
});

test('傳聞獨立查詢、未知發布日與提及標籤、日期篩選及返回分頁',async({page})=>{
  const requests=await fixtures(page);
  await page.goto('/next?view=observations&release_id='+release);
  await expect(page.getByRole('navigation',{name:'事件類型'}).getByRole('link',{name:'傳聞觀察'})).toHaveAttribute('aria-current','page');
  await expect(page.getByRole('region',{name:'傳聞觀察清單'})).toContainText('不會變成正式供應或客戶關係');await expect(page.locator('.rf-event-list')).toContainText('內容提及');
  await page.getByLabel('起始日期').fill('2026-10-01');await expect(page).toHaveURL(/period_from=2026-10-01/);await expect(page.getByText('日期篩選仍保留發布日未知的資訊，並逐筆明示。')).toBeVisible();
  await page.getByRole('button',{name:'下一頁資訊'}).click();await expect(page.getByText('此範圍尚未取得傳聞觀察。')).toBeVisible();
  await page.goBack();await expect(page.locator('.rf-event-list')).toContainText('合成未證實消息');
  expect(requests.filter(path=>path.startsWith('observations?')).every(path=>path.includes('source_nature=rumor')&&path.includes('release_id='+release))).toBe(true);
});


test('退場版本連到同一主題並清除舊網址狀態',async({page})=>{
  const retired='22222222-2222-4222-8222-222222222222';
  await fixtures(page);
  await page.route('**/api/v2/**',async route=>{
    const url=new URL(route.request().url());
    if(url.pathname.endsWith('/manifest'))return route.fulfill({json:{release_id:release,schema_version:'research-v1',
      data:{generation:2,reader_profile:'concept-v1'}}});
    if(url.searchParams.get('release_id')===retired)return route.fulfill({status:410,
      headers:{'Cache-Control':'no-store'},json:{code:'release-retired',message:'已退場'}});
    if(url.pathname.endsWith('/company-missing'))return route.fulfill({status:404,json:{code:'entity-not-found'}});
    return route.fallback();
  });
  await page.goto('/next?focus=company-a&release_id='+retired+'&cursor=old&edge=old#legacy-anchor');
  await expect(page.getByRole('complementary',{name:'研究版本已退場'})).toBeVisible();
  const link=page.getByRole('link',{name:'開啟新版研究'});
  await expect(link).toHaveAttribute('href','/next?focus=company-a&release_id='+release);
  await link.click();
  await expect(page.locator('.rs-detail h2')).toBeVisible();
  // A product shared from a retired release leads to the same entry of the new one.
  await page.goto('/next?focus=product-sample&release_id='+retired);
  await expect(page.getByRole('link',{name:'開啟新版研究'})).toHaveAttribute('href','/next?view=chains&entry=product-sample&release_id='+release);
  await page.goto('/next?focus=company-missing&release_id='+retired);
  await expect(page.getByRole('link',{name:'前往新版目錄'})).toHaveAttribute('href','/next?view=companies&release_id='+release);
});
