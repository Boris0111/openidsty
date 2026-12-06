import {expect,test} from '@playwright/test';
import {manifest,pages} from './snapshot';
import {expectNoHorizontalOverflow} from '../offline/layout';

const article = '/research-library?article=research-hbm4-platform-adoption';

test('the HBM editorial leads with evidence and compares milestones on a phone', async ({page})=>{
  test.skip(!pages().library.includes(article),'This snapshot predates the HBM editorial');
  await page.setViewportSize({width:390,height:844});
  await page.goto(article);
  await expect(page.getByRole('heading',{level:1})).toContainText('哪些 HBM 供應');
  await expect(page.getByRole('table').nth(1)).toContainText('開始大量出貨');
  await page.getByText('查看判斷與來源',{exact:true}).click();
  await expect(page.getByText(/2026-03-16 公告所涵蓋|2026-03-16 公告/).first()).toBeVisible();
  await expectNoHorizontalOverflow(page);
  await page.getByRole('table').nth(1).getByRole('link',{name:'Micron',exact:true}).click();
  await expect(page).toHaveURL(new RegExp(manifest.release_id));
  await expect(page.getByRole('heading',{name:'AI 機櫃研究'})).toBeVisible();
});

test('the library, classification, and daily brief have distinct public entry points',async({page})=>{
  test.skip(!pages().library.includes(article),'This snapshot predates the HBM editorial');
  const classification = '/next?focus=research-full-chain-classification';
  const nav = page.getByRole('navigation',{name:'主要導覽'});
  const release = manifest.release_id;
  await page.goto('/research-library');
  await expect(page.getByRole('region',{name:'研究專題'}).getByRole('link',{name:/哪些 HBM 供應/})).toBeVisible();
  await expect(page.locator('main')).not.toContainText('全鏈供應角色分類索引');
  await expect(page.locator('main')).not.toContainText('每日研究簡報');
  await nav.getByRole('link',{name:'供應鏈',exact:true}).click();
  await page.locator('main').getByRole('link',{name:'全鏈供應角色分類索引'}).click();
  await expect(page).toHaveURL(classification+'&release_id='+release);
  await expect(nav.getByRole('link',{name:'供應鏈',exact:true})).toHaveAttribute('aria-current','page');

  await page.goto('/research-library?article=research-full-chain-classification&release_id='+release);
  await expect(page).toHaveURL(classification+'&release_id='+release);
  await page.goto('/next?focus=research-hbm4-platform-adoption&release_id='+release);
  await expect(page).toHaveURL(article+'&release_id='+release);
  await expect(nav.getByRole('link',{name:'研究圖書館'})).toHaveAttribute('aria-current','page');
});

test('the independent brief reads only the selected month and links to the official source',async({page})=>{
  const release=manifest.release_id;
  const requests:string[]=[];
  const highlight={id:'policy-sample',date:'2026-12-01',category:'macro',title:'貨幣政策樣本',summary:'政策利率區間維持。',
    watch:'追蹤下一次公告。',publisher:'Federal Reserve',author:'FOMC',url:'https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm'};
  const note={id:'sample',date:'2026-11-30',company_id:'company-tsmc',company:'台積電',title:'隔離簡報樣本',
              url:'https://mops.twse.com.tw/mops/web/t05st01',locator:'2330 2026-11-30 隔離簡報樣本'};
  await page.route('**/data/research/*.json',async route=>{
    const filename=new URL(route.request().url()).pathname.split('/').pop();
    if (filename==='latest.json') return route.fulfill({json:{release_id:release,start:'2026-11-30',through:'2026-12-01',
      published_at:'2026-12-02T00:00:00Z',coverage:[{source:'sec-submissions',name:'SEC EDGAR',status:'gap'}],months:['2026-12','2026-11'],research_months:['2026-12'],highlights:[highlight]}});
    requests.push(filename!);
    await route.fulfill({json:{release_id:release,items:filename==='2026-11.json'?[note]:[highlight,{...note,date:'2026-12-01'}]}});
  });
  await page.setViewportSize({width:390,height:844});
  await page.goto('/research-library');
  await page.getByRole('navigation',{name:'主要導覽'}).getByRole('link',{name:'每日簡報'}).click();
  await expect(page.getByRole('heading',{name:'每日研究簡報',level:1})).toBeVisible();
  await expect(page.getByRole('heading',{name:'貨幣政策樣本'})).toBeVisible();
  await expect(page.getByRole('link',{name:/閱讀原文/})).toHaveAttribute('href',highlight.url);
  expect(requests).toEqual([]);
  await page.getByRole('button',{name:'公司公告'}).click();
  await expect(page.getByLabel('公告日期')).toHaveValue('2026-12-01');
  expect(requests).toEqual(['2026-12.json']);
  await page.getByLabel('月份').selectOption('2026-11');
  await expect(page.getByLabel('公告日期')).toHaveValue('2026-11-30');
  await expect(page.getByRole('link',{name:'官方來源'})).toHaveAttribute('href',note.url);
  await expect(page.getByRole('link',{name:'台積電',exact:true})).toHaveAttribute('href',new RegExp('focus=company-tsmc.*'+release));
  await expect(page.getByText('SEC EDGAR 的資料涵蓋有缺口。')).toBeVisible();
  await expect(page.locator('main')).not.toContainText('全鏈供應角色分類索引');
  await expectNoHorizontalOverflow(page,0);
});

test('the 3D route and product entry are retired',async({page})=>{
  expect((await page.goto('/rack'))?.status()).toBe(404);
  test.skip(!pages().product.includes('/next?focus=product-ai-rack-system'),'This snapshot has no rack product');
  await page.goto('/next?focus=product-ai-rack-system');
  await expect(page.locator('.rs-detail > h2')).toBeVisible();
  await expect(page.locator('main').getByRole('link',{name:/機櫃 3D/})).toHaveCount(0);
});
