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

test('the library and classification have distinct versioned public entry points',async({page})=>{
  test.skip(!pages().library.includes(article),'This snapshot predates the HBM editorial');
  const classification = '/next?focus=research-full-chain-classification';
  const nav = page.getByRole('navigation',{name:'主要導覽'});
  const release = manifest.release_id;
  await page.goto('/research-library');
  await expect(page.getByRole('region',{name:'研究專題'}).getByRole('link',{name:/哪些 HBM 供應/})).toBeVisible();
  await expect(page.locator('main')).not.toContainText('全鏈供應角色分類索引');
  await expect(nav.getByRole('link',{name:'每日簡報'})).toHaveCount(0);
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

test('the reader delivery excludes the brief and interactive rack routes',async({page})=>{
  expect((await page.goto('/research-briefs'))?.status()).toBe(404);
  expect((await page.goto('/rack'))?.status()).toBe(404);
  test.skip(!pages().product.includes('/next?focus=product-ai-rack-system'),'This snapshot has no rack product');
  await page.goto('/next?focus=product-ai-rack-system');
  await expect(page.locator('.rs-detail > h2')).toBeVisible();
  await expect(page.locator('main').getByRole('link',{name:/機櫃 3D/})).toHaveCount(0);
});
