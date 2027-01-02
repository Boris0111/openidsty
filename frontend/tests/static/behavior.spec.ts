import {test, expect} from '@playwright/test';
import {openSearch} from '../offline/layout';
import {FIXTURE_RELEASE, manifest, visit} from './snapshot';

// Behaviour of the public build on the synthetic snapshot; a real snapshot is covered by crawl.spec.ts and snapshot-parity.
test.skip(manifest.release_id !== FIXTURE_RELEASE, 'needs the synthetic fixture snapshot');

test('search, then open the company from the header', async ({page}) => {
  await visit(page, '/');
  await page.getByLabel('搜尋公司、產品、環節或題材').fill('台積');
  await expect(page.locator('#search-results a').first()).toContainText('台積電');
  await page.locator('#search-results a').first().click();
  await expect(page).toHaveURL(/focus=company-tsmc/);
  await expect(page.getByRole('heading', {level: 1})).toHaveText('台積電');
});

test('combined directory filters and an empty market read like the private service', async ({page}) => {
  await visit(page, '/next?view=companies&market=TW&role=role-cold-plate-maker&category=application-liquid-cooling');
  await expect(page.locator('.rs-directory ul li')).toHaveText([/奇鋐/]);
  await visit(page, '/next?view=companies&market=US');
  await expect(page.getByText('此範圍尚未列出研究')).toBeVisible();
});

test('the overview and the company map read one snapshot file and filter in the browser', async ({page}) => {
  await visit(page, '/next?entry=product-cold-plate');
  await expect(page.locator('#entry-product-cold-plate')).toContainText('合成白話解釋。');
  await page.getByRole('button', {name: '公司地圖'}).click();
  await page.getByLabel('搜尋公司', {exact: true}).fill('avc');
  await expect(page.locator('.rs-map-companies li')).toHaveText([/奇鋐3017\.TW冷板/]);
  await page.getByRole('button', {name: '美股', exact: true}).click();
  await expect(page.getByText('沒有符合條件的公司', {exact: false})).toBeVisible();
  await page.getByRole('button', {name: '清除搜尋與篩選'}).click();
  await page.locator('.rs-map-companies a').click();
  await expect(page.getByRole('heading', {level: 1})).toHaveText('奇鋐');
});

test('a shared entry link stays on the entry after the release is pinned in the address', async ({page}) => {
  await page.setViewportSize({width: 390, height: 420});
  const summary = page.locator('#entry-product-cold-plate > summary');
  // Next's own navigation scroll fired only on some loads of the static build, so one load proves nothing.
  for (let load = 0; load < 6; load++) {
    await page.goto('about:blank');
    await page.goto('/next?entry=product-cold-plate');
    await expect(page).toHaveURL(/release_id=/);
    await expect(summary).toBeInViewport();
    await page.waitForTimeout(700);
    await expect(summary).toBeInViewport();
  }
});

test('a product opens as an overview entry, from an old address and from a company, and Back returns', async ({page}) => {
  await page.setViewportSize({width: 390, height: 420});
  const entry = page.locator('#entry-product-cold-plate'), summary = entry.locator('summary');
  // As above: Next may scroll after the entry is shown, and only on some loads.
  for (let load = 0; load < 4; load++) {
    await page.goto('/next?focus=company-avc');
    await expect(page.getByRole('heading', {level: 1})).toHaveText('奇鋐');
    if (load % 2) await page.locator('.rs-prose').getByRole('link', {name: '冷板', exact: true}).click();
    else await page.goto('/next?focus=product-cold-plate');
    await expect(page).toHaveURL(/entry=product-cold-plate/);
    await expect(entry).toHaveAttribute('open', '');
    await page.waitForTimeout(700);
    await expect(summary).toBeInViewport();
    await page.goBack();
    await expect(page.getByRole('heading', {level: 1})).toHaveText('奇鋐');
  }
});

test('the header search and a link after an earlier visit both land on the entry', async ({page}) => {
  await page.setViewportSize({width: 390, height: 420});
  const entry = page.locator('#entry-product-cold-plate'), summary = entry.locator('summary');
  const landed = async () => {
    await expect(entry).toHaveAttribute('open', '');
    // Next's own scroll runs a moment later and used to pull the static build back to the top.
    await page.waitForTimeout(1000);
    await expect(summary).toBeInViewport();
  };
  await visit(page, '/next');
  await (await openSearch(page)).fill('冷板');
  await page.locator('#search-results a[href*="entry=product-cold-plate"]').click();
  await landed();
  await (await openSearch(page)).fill('奇鋐');
  await page.locator('#search-results a').first().click();
  await expect(page.getByRole('heading', {level: 1})).toHaveText('奇鋐');
  await page.locator('.rs-prose').getByRole('link', {name: '冷板', exact: true}).click();
  await landed();
});

test('company comparison page and view are retired', async ({page}) => {
  expect((await page.goto('/compare'))?.status()).toBe(404);
  await page.goto('/next?view=compare&company_ids=company-tsmc,company-avc');
  await expect(page.locator('.rs-error')).toContainText('公開版未收錄這個檢視');
});

test('research outside the snapshot says so and offers a way back', async ({page}) => {
  await page.goto('/next?focus=company-missing');
  await expect(page.locator('.rs-error')).toContainText('公開版未收錄');
  await expect(page.locator('.rs-error').getByRole('link', {name: '回產業地圖'})).toBeVisible();
  await page.goto('/next?view=watchlist');
  await expect(page.locator('.rs-error')).toContainText('公開版未收錄這個檢視');
});

test('a link to another release points back to the snapshot release', async ({page}) => {
  await page.goto('/next?focus=company-avc&release_id=11111111-1111-4111-8111-111111111111');
  await expect(page.getByText('此公開版只收錄')).toBeVisible();
  await page.getByRole('link', {name: '改看公開版本'}).click();
  await expect(page).toHaveURL(new RegExp('release_id=' + FIXTURE_RELEASE));
  await expect(page.getByRole('heading', {level: 1})).toHaveText('奇鋐');
});

test('research pages list no events, indicators, history or watchlist; milestones and citations remain', async ({page}) => {
  await visit(page, '/?layer=ai-server&segment=thermal');
  await expect(page.getByText('近期直接相關事件')).toHaveCount(0);
  await expect(page.getByRole('link', {name: '查看資料覆蓋'})).toHaveCount(0);
  await page.getByRole('tab', {name: '技術與限制'}).click();
  await page.getByText('查看這項說明的來源').click();
  await expect(page.getByRole('link', {name: /合成冷板規範/})).toBeVisible();
  await visit(page, '/themes/liquid-cooling');
  await expect(page.getByRole('button', {name: /收藏/})).toHaveCount(0);
  await expect(page.locator('#versions, #indicators, #events, #candidates')).toHaveCount(0);
  // 事件 is a site-wide page; research pages neither list events nor link to them.
  await expect(page.locator('main a[href*="/events"], main .event-list')).toHaveCount(0);
  await page.getByRole('tab', {name: '里程碑與追蹤'}).click();
  await expect(page.getByText('整櫃液冷交付')).toBeVisible();
  await visit(page, '/next?focus=company-avc');
  await expect(page.getByRole('link', {name: '比較這家公司'})).toHaveCount(0);
  await expect(page.getByText('近期資訊')).toHaveCount(0);
  await page.getByText('查閱這份引用').first().click();
  await expect(page.getByText('合成摘錄。').first()).toBeVisible();
});

test('the chain diagram loads from the snapshot and tickers open company research', async ({page}) => {
  await visit(page, '/next?focus=application-liquid-cooling');
  const diagram = page.locator('img[alt="液冷步驟圖"]').first();
  await expect.poll(() => diagram.evaluate((image: HTMLImageElement) => image.naturalWidth)).toBeGreaterThan(0);
  await page.goto('/companies?ticker=3017.TW');
  await expect(page).toHaveURL(/focus=company-avc/);
});

test('private routes and API paths do not exist in the public build', async ({page}) => {
  for (const path of ['/events/1', '/events/1.html', '/admin', '/coverage', '/sources', '/watchlist', '/api/v2/manifest', '/api/themes'])
    expect((await page.goto(path))?.status(), path).toBe(404);
});
