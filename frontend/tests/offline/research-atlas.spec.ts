import {test,expect,type Page} from '@playwright/test';
import {expectNoHorizontalOverflow, openSearch} from './layout';
import {atlasRoutes,oldAtlas,release} from './atlas-fixture';

const nav=(page:Page)=>page.getByRole('navigation',{name:'供應鏈層級'});
const layer=(page:Page,name:string)=>page.getByRole('region',{name:new RegExp('^\\d+ '+name+'$')});
const row=(page:Page,id:string)=>page.locator('#entry-'+id+' > summary');
const mode=(page:Page,name:string)=>page.getByRole('group',{name:'檢視方式'}).getByRole('button',{name});
const cards=(page:Page)=>page.locator('.rs-map-companies');
const top=(page:Page,selector:string)=>page.locator(selector).evaluate(element=>element.getBoundingClientRect().top);

test('圖鑑依序列出十二層與全部產品，步驟外的產品仍在該層',async({page})=>{
  await atlasRoutes(page);await page.goto('/next');
  await expect(page.locator('h1')).toHaveText('供應鏈');
  await expect(page.locator('.rs-layer-heading h3')).toHaveText(['1算力需求','2整櫃與組裝','3運算晶片','4記憶體','5封裝與載板','6網路互連','7供電','8液冷','9氣冷','10晶片設計','11晶圓製造','12晶片測試']);
  await expect(page.locator('.rs-atlas-industry > h2')).toHaveText(['AI 伺服器','半導體']);
  await expect(page.locator('.rs-entry')).toHaveCount(25);await expect(page.getByText('共 12 層、25 個產品')).toBeVisible();
  const memory=layer(page,'記憶體');
  await expect(memory).toContainText('記憶體怎麼運作？');await expect(memory).toContainText('第一步 → 中間步驟 → 最後一步');
  await expect(memory.locator('h4')).toHaveText(['DRAM 堆疊多層堆疊','相關元件與材料']);
  await expect(memory.locator('.rs-layer-group').nth(1)).toContainText('SSD 控制器');
  await expect(memory.getByRole('link',{name:'圖解與研究：記憶體應用'})).toHaveAttribute('href',/focus=application-layer-4/);
  await expect(page.locator('body')).not.toContainText(/有產品證據|尚未核對/);
});

test('展開詞條依固定順序閱讀，重新整理、分享與返回都還原',async({page,context})=>{
  await atlasRoutes(page);await page.goto('/next');
  await row(page,'product-hbm').click();
  const entry=page.locator('#entry-product-hbm');
  await expect(entry).toHaveAttribute('open','');await expect(page).toHaveURL(/entry=product-hbm/);await expect(page).toHaveURL(/layer=application-layer-4/);
  await expect(entry.locator('.rs-entry-summary')).toHaveText('HBM 高頻寬記憶體的一句話重點');
  await expect(entry.locator('h5')).toHaveText(['白話解釋','定義','為什麼重要','觀察重點','代表公司']);
  await expect(entry.locator('.rs-entry-companies li')).toHaveText(['合成韓廠HBM 堆疊','台積電base die 代工']);
  // The entry is the whole reading of a product: its only links are companies.
  await expect(entry.getByRole('link')).toHaveCount(2);await expect(entry.locator('a:not(.company-button)')).toHaveCount(0);
  // Another entry replaces it without moving the row the reader clicked.
  await row(page,'product-ssd-controller').scrollIntoViewIfNeeded();
  const before=await top(page,'#entry-product-ssd-controller > summary');
  await row(page,'product-ssd-controller').click();
  await expect(entry).not.toHaveAttribute('open','');expect(Math.abs(await top(page,'#entry-product-ssd-controller > summary')-before)).toBeLessThan(2);
  await page.goBack();await expect(entry).toHaveAttribute('open','');
  await page.reload();await expect(entry).toHaveAttribute('open','');await expect(row(page,'product-hbm')).toBeInViewport();
  const shared=await context.newPage();await atlasRoutes(shared);await shared.goto(page.url());
  await expect(shared.locator('#entry-product-hbm')).toHaveAttribute('open','');await expect(row(shared,'product-hbm')).toBeInViewport();await shared.close();
  // The whole button leads to the company, its role included, and it is still a link for a new tab.
  await expect(entry.locator('.company-button').first()).toHaveAttribute('href',/focus=/);await entry.locator('.company-button span').first().click();await expect(page.locator('h1')).toHaveText('合成韓廠');
  await page.goBack();await expect(entry).toHaveAttribute('open','');await expect(row(page,'product-hbm')).toBeInViewport();
  await row(page,'product-hbm').click();await expect(entry).not.toHaveAttribute('open','');await expect(page).not.toHaveURL(/entry=/);
});

test('開啟分享連結後停在該詞條，寫入研究版本不會捲回頂端',async({page})=>{
  await atlasRoutes(page);
  for(const width of [1440,390]){
    await page.setViewportSize({width,height:900});await page.goto('about:blank');await page.goto('/next?layer=application-layer-4&entry=product-hbm');
    await expect(page).toHaveURL(/release_id=/);await expect(row(page,'product-hbm')).toBeInViewport();
    // A scroll back to the top would be animated, so give it time to show.
    await page.waitForTimeout(700);await expect(row(page,'product-hbm')).toBeInViewport();await expect(nav(page).locator('[aria-current]')).toHaveText('4記憶體');
  }
});

test('層級導覽跳到所選層並隨捲動更新，最後一層也能標示',async({page})=>{
  await atlasRoutes(page);await page.goto('/next');
  await expect(nav(page).locator('[aria-current]')).toHaveText('1算力需求');
  await nav(page).getByRole('button',{name:'7 供電'}).click();
  await expect(page).toHaveURL(/layer=application-layer-7/);await expect(layer(page,'供電').locator('h3')).toBeInViewport();
  await expect(nav(page).locator('[aria-current]')).toHaveText('7供電');
  await nav(page).getByRole('button',{name:'12 晶片測試'}).click();await expect(nav(page).locator('[aria-current]')).toHaveText('12晶片測試');
  await page.reload();await expect(layer(page,'晶片測試').locator('h3')).toBeInViewport();
  await page.goBack();await expect(page).toHaveURL(/layer=application-layer-7/);
  await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));await expect(nav(page).locator('[aria-current]')).toHaveText('1算力需求');
});

test('沒有層級資料的版本仍列出全部供應鏈，缺少的段落省略',async({page})=>{
  await atlasRoutes(page,oldAtlas());await page.goto('/next');
  await expect(page.locator('.rs-layer-heading h3')).toHaveText(['舊版液冷','舊版晶圓製造']);
  await row(page,'product-plate').click();const entry=page.locator('#entry-product-plate');
  await expect(entry.locator('h5')).toHaveText(['定義']);
  await expect(page.getByRole('alert').filter({hasText:/./})).toHaveCount(0);
  await mode(page,'公司地圖').click();await expect(page.getByText('這個研究版本尚未列出代表公司。')).toBeVisible();
});

test('公司地圖以名稱、別名、代號、角色與層名搜尋',async({page})=>{
  await atlasRoutes(page);await page.goto('/next');await mode(page,'公司地圖').click();
  await expect(page).toHaveURL(/mode=companies/);await expect(mode(page,'公司地圖')).toHaveAttribute('aria-pressed','true');await expect(page.getByText('共 5 家公司')).toBeVisible();
  // One company once per group, with every role it plays there.
  await expect(layer(page,'記憶體').locator('.rs-layer-group').first().getByRole('listitem')).toHaveText(['合成韓廠000001.KSHBM 堆疊、次世代樣品','台積電2330.TW、TSMbase die 代工']);
  const search=page.getByLabel('搜尋公司',{exact:true});
  for(const [text,expected] of [['合成韓',['合成韓廠']],['hanguk',['合成韓廠']],['1234',['合成台廠']],['韌體',['合成未上市']],['臺積電',['台積電','台積電']]] as const){
    await search.fill(text);await expect(cards(page).locator('strong')).toHaveText([...expected]);
  }
  await expect(page.locator('.rs-layer-heading h3')).toHaveText(['4記憶體','11晶圓製造']);await expect(page.getByText('符合條件的公司 1 家')).toBeVisible();
  await expect(cards(page).getByRole('link')).toContainText(['base die 代工','先進製程代工']);
  for(const link of await cards(page).getByRole('link').all())await expect(link).toHaveAttribute('href',/focus=company-tsmc/);
  await expect(nav(page).getByRole('button')).toHaveText(['4記憶體','11晶圓製造']);
  await search.fill('記憶體');await expect(cards(page).locator('strong')).toHaveText(['合成韓廠','台積電','合成台廠','合成未上市']);
});

test('公司地圖四種市場篩選、無結果與一鍵清除',async({page})=>{
  await atlasRoutes(page);await page.goto('/next?mode=companies');
  const market=(name:string)=>page.getByRole('group',{name:'上市市場'}).getByRole('button',{name,exact:true});
  const names=async()=>[...new Set(await cards(page).locator('strong').allTextContents())].sort();
  await market('台股').click();await expect(page.getByText('符合條件的公司 2 家')).toBeVisible();await expect.poll(names).toEqual(['合成台廠','台積電'].sort());
  await market('美股').click();await expect(page.getByText('符合條件的公司 2 家')).toBeVisible();await expect.poll(names).toEqual(['合成美廠','台積電'].sort());
  await market('海外與未上市').click();await expect(market('海外與未上市')).toHaveAttribute('aria-pressed','true');
  await expect(cards(page).locator('strong')).toHaveText(['合成韓廠','合成未上市']);
  await page.getByLabel('搜尋公司',{exact:true}).fill('台積電');
  await expect(page.getByText('沒有符合條件的公司',{exact:false})).toBeVisible();await expect(page.locator('.rs-layer')).toHaveCount(0);
  await page.getByRole('button',{name:'清除搜尋與篩選'}).click();
  await expect(page.getByText('共 5 家公司')).toBeVisible();await expect(page.getByLabel('搜尋公司',{exact:true})).toHaveValue('');await expect(page).not.toHaveURL(/[?&](q|market)=/);
});

test('從公司頁返回公司地圖保留篩選與所在層，輸入搜尋字不堆疊瀏覽紀錄',async({page})=>{
  await atlasRoutes(page);await page.goto('/next?mode=companies');
  await page.getByRole('group',{name:'上市市場'}).getByRole('button',{name:'台股'}).click();
  await page.getByLabel('搜尋公司',{exact:true}).pressSequentially('台積電');await expect(page).toHaveURL(/q=/);
  await layer(page,'晶圓製造').getByRole('link',{name:/^台積電/}).click();await expect(page.locator('h1')).toHaveText('台積電');
  await page.goBack();
  await expect(page).toHaveURL(/layer=application-layer-11/);await expect(page.getByLabel('搜尋公司',{exact:true})).toHaveValue('台積電');
  await expect(page.getByRole('group',{name:'上市市場'}).getByRole('button',{name:'台股'})).toHaveAttribute('aria-pressed','true');
  await expect(layer(page,'晶圓製造').locator('h3')).toBeInViewport();
  // One step back leaves the whole typed query, not one letter of it.
  await page.goBack();await expect(page).not.toHaveURL(/market=/);await expect(page.getByLabel('搜尋公司',{exact:true})).toHaveValue('');
});

for(const [label,viewport] of [['桌機 1440px',{width:1440,height:900}],['手機 390px',{width:390,height:844}]] as const){
  test(label+'只用鍵盤切換檢視、層級與詞條，縮放與兩種檢視都沒有水平溢出',async({page})=>{
    await page.setViewportSize(viewport);await atlasRoutes(page);await page.goto('/next');
    await expectNoHorizontalOverflow(page,0);
    const button=nav(page).getByRole('button',{name:'4 記憶體'});await button.focus();await page.keyboard.press('Enter');
    await expect(layer(page,'記憶體').locator('h3')).toBeInViewport();await expect(nav(page).locator('[aria-current]')).toHaveText('4記憶體');
    await row(page,'product-hbm').focus();
    expect(await row(page,'product-hbm').evaluate(element=>getComputedStyle(element).outlineStyle)).toBe('solid');
    await page.keyboard.press('Enter');await expect(page.locator('#entry-product-hbm')).toHaveAttribute('open','');await expect(row(page,'product-hbm')).toBeFocused();
    await page.keyboard.press('Tab');await expect(page.locator('#entry-product-hbm').getByRole('link',{name:'合成韓廠'})).toBeFocused();
    await expectNoHorizontalOverflow(page,0);
    // 200% zoom halves the CSS viewport; the open entry must survive the reflow.
    await page.setViewportSize({width:Math.max(320,viewport.width/2),height:viewport.height});
    await expectNoHorizontalOverflow(page,0);await expect(page.locator('#entry-product-hbm')).toHaveAttribute('open','');
    await page.setViewportSize(viewport);
    await mode(page,'公司地圖').focus();await page.keyboard.press('Space');await expect(mode(page,'公司地圖')).toHaveAttribute('aria-pressed','true');
    await expect(cards(page).first()).toBeVisible();await expectNoHorizontalOverflow(page,0);
  });
}

test('平板寬度的層級導覽仍在內容左側',async({page})=>{
  await page.setViewportSize({width:1024,height:800});await atlasRoutes(page);await page.goto('/next');
  const bar=await nav(page).boundingBox(),content=await page.locator('.rs-atlas-layers').boundingBox();
  expect(bar!.x+bar!.width).toBeLessThanOrEqual(content!.x);await expectNoHorizontalOverflow(page,0);
});

test('快速輸入搜尋字不會漏字',async({page})=>{
  await atlasRoutes(page);await page.goto('/next?mode=companies');const search=page.getByLabel('搜尋公司',{exact:true});
  for(const text of ['先進製程代工','合成未上市','synthetic tw']){await search.fill('');await search.pressSequentially(text);await expect(search).toHaveValue(text);await expect(page.getByText('符合條件的公司 1 家')).toBeVisible();await expect(search).toHaveValue(text)}
});

test('手機只有層級列可以橫向捲動，且會把目前層帶進畫面',async({page})=>{
  await page.setViewportSize({width:390,height:844});await atlasRoutes(page);await page.goto('/next?layer=application-layer-9');
  await expect(layer(page,'氣冷').locator('h3')).toBeInViewport();
  const current=nav(page).locator('[aria-current]');await expect(current).toHaveText('9氣冷');await expect(current).toBeInViewport({ratio:1});
  // The sticky row must not cover the heading it jumped to.
  const bar=await nav(page).boundingBox(),heading=await layer(page,'氣冷').locator('h3').boundingBox();expect(heading!.y).toBeGreaterThanOrEqual(bar!.y+bar!.height);
  expect(await page.evaluate(()=>[...document.querySelectorAll('.rs-atlas *')].filter(element=>element.scrollWidth>element.clientWidth+1&&/auto|scroll/.test(getComputedStyle(element).overflowX)).map(element=>element.className))).toEqual(['rs-atlas-nav']);
});

test('舊產品網址、站內產品連結與頁首搜尋都開啟詞條，返回不會回到舊網址',async({page})=>{
  const requests:string[]=[];page.on('request',request=>requests.push(new URL(request.url()).pathname));
  await atlasRoutes(page);
  await page.route('**/api/v2/search?**',route=>route.fulfill({json:{release_id:release,schema_version:'research-v1',data:{has_more:false,next_cursor:null,
    items:[{id:'product-ssd-controller',kind:'product',name:'SSD 控制器',summary:'',reviewed:null}]}}}));
  const opened=async(id:string)=>{await expect(page.locator('#entry-'+id)).toHaveAttribute('open','');await expect(row(page,id)).toBeInViewport();await page.waitForTimeout(500);await expect(row(page,id)).toBeInViewport()};
  for(const width of [1440,390]){
    await page.setViewportSize({width,height:844});
    await page.goto('/next?focus=company-korea&release_id='+release);await expect(page.locator('h1')).toHaveText('合成韓廠');
    await page.goto('/next?focus=product-hbm&release_id='+release+'&edge=old#claim-old');
    await expect(page).toHaveURL('/next?entry=product-hbm&release_id='+release+'#entry-product-hbm');await opened('product-hbm');
    // From the overview itself, the header search moves to another entry.
    const search=await openSearch(page);await search.fill('SSD');await page.locator('#search-results a').click();
    await expect(page).toHaveURL(/entry=product-ssd-controller/);await opened('product-ssd-controller');await expect(await openSearch(page)).toHaveValue('');await page.keyboard.press('Escape');
    await page.goBack();await expect(page.locator('#entry-product-hbm')).toHaveAttribute('open','');
    await page.goBack();await expect(page.locator('h1')).toHaveText('合成韓廠');
  }
  expect(requests.filter(path=>path.startsWith('/api/v2/products/'))).toEqual([]);
});

test('版本中沒有的產品說明找不到，總覽仍可閱讀',async({page})=>{
  await atlasRoutes(page);await page.goto('/next?focus=product-gone&release_id='+release);
  await expect(page.getByText('找不到這項產品',{exact:false})).toBeVisible();await expect(page.locator('.rs-entry')).toHaveCount(25);
  await row(page,'product-hbm').click();await expect(page.getByText('找不到這項產品',{exact:false})).toHaveCount(0);
});
