import {test,expect} from '@playwright/test';
import {expectNoHorizontalOverflow} from './layout';

test('the private library opens the daily brief without mixing in the classification or fetching the feed early',async({page})=>{
  const release='11111111-1111-4111-8111-111111111111';
  const requests:string[]=[];
  const company={company_id:'company-tsmc',company:'台積電'};
  const article={id:'research-example',kind:'research',name:'專題樣本',summary:'專題摘要',reviewed:null};
  await page.route('**/api/v2/**',async route=>{
    const url=new URL(route.request().url());
    const resource=url.pathname.split('/').at(-1);
    requests.push(resource||'');
    let data:unknown;
    if(resource==='manifest')data={published_at:'2026-12-05',generation:1};
    else if(resource==='research'&&url.searchParams.get('edition')==='editorial')data={items:[article],next_cursor:null,has_more:false};
    else if(resource==='research-briefs'&&url.searchParams.get('release_id')===release)data={
      start:'2026-12-02',through:'2026-12-04',coverage:[{source:'sec-submissions',name:'SEC EDGAR',status:'gap'}],truncated:false,
      items:[
        {id:'policy',category:'macro',date:'2026-12-03',title:'貨幣政策樣本',summary:'政策利率區間維持。',watch:'追蹤資料中心融資條件。',publisher:'Federal Reserve',author:'FOMC',url:'https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm'},
        {id:'report',category:'institutional',date:'2026-12-04',title:'機構研究樣本',summary:'報告摘要。',watch:'追蹤研究範圍。',publisher:'BIS',author:'BIS Bulletin',url:'https://www.bis.org/publications/bulletin-142-ai-firms-fx-borrowing'},
        {...company,id:'two',date:'2026-12-04',title:'較新公告',url:'https://mops.twse.com.tw/mops/web/t05st01',locator:'較新查詢條件'},
        {...company,id:'one',date:'2026-12-03',title:'較早公告',url:'https://mops.twse.com.tw/mops/web/t05st01',locator:'較早查詢條件'},
      ],
    };
    else return route.fulfill({status:404,json:{message:'缺少離線樣本'}});
    await route.fulfill({json:{release_id:release,schema_version:'research-v1',data}});
  });
  await page.setViewportSize({width:390,height:844});
  await page.goto('/research-library');
  const main=page.locator('main');
  await expect(main.getByRole('link',{name:'專題樣本'})).toBeVisible();
  await expect(main.getByText('每日研究簡報')).toHaveCount(0);
  expect(requests).not.toContain('research-briefs');

  const nav=page.getByRole('navigation',{name:'主要導覽'});
  await nav.getByRole('link',{name:'每日簡報'}).click();
  await expect(nav.getByRole('link',{name:'每日簡報'})).toHaveAttribute('aria-current','page');
  await expect(main.getByRole('heading',{name:'每日研究簡報',level:1})).toBeVisible();
  await expect(main.getByRole('heading',{name:'貨幣政策樣本'})).toBeVisible();
  await expect(main.locator('.brief-research h2')).toHaveText(['機構研究','總體與政策']);
  await expect(main.getByText('追蹤資料中心融資條件。',{exact:false})).toBeVisible();
  await expect(main.getByRole('heading',{name:'較新公告'})).toHaveCount(0);
  await page.getByRole('button',{name:'公司公告'}).click();
  await expect(main.getByRole('heading',{name:'較新公告'})).toBeVisible();
  await page.getByLabel('公告日期').selectOption('2026-12-03');
  await expect(main.getByRole('heading',{name:'較早公告'})).toBeVisible();
  await expect(main.getByRole('link',{name:'台積電'})).toHaveAttribute('href','/next?focus=company-tsmc&release_id='+release);
  await expect(main.getByRole('link',{name:'官方來源'})).toBeVisible();
  await expect(main.getByText('全鏈供應角色分類索引')).toHaveCount(0);
  await expectNoHorizontalOverflow(page,0);
});
