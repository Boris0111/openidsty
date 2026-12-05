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

test('the spatial rack and keyboard-accessible list select the same retained product',async({page})=>{
  test.skip(!pages().library.includes(article),'This snapshot predates the rack research');
  await page.goto('/rack');
  await page.getByRole('slider',{name:'旋轉角度'}).press('ArrowRight');
  await page.getByRole('button',{name:'拆解機櫃'}).click();
  await page.getByRole('button',{name:'HBM3E',exact:true}).click();
  const info=page.getByRole('region',{name:'選定組件'});
  await expect(info.getByRole('heading',{name:'HBM3E',exact:true})).toBeVisible();
  await expect(info.getByRole('link',{name:'閱讀產品與證據'})).toHaveAttribute('href',new RegExp('product-hbm-stack.*'+manifest.release_id));
  await page.getByRole('button',{name:'2D 清單'}).click();
  const row=page.getByRole('list',{name:'零件清單'}).getByRole('button',{name:/電源架/});
  await row.focus();
  await row.press('Enter');
  await expect(info.getByRole('heading',{name:'電源架',exact:true})).toBeVisible();
  await expect(info.getByRole('link',{name:'閱讀產品與證據'})).toHaveAttribute('href',new RegExp('product-power-shelf-psu.*'+manifest.release_id));
});
