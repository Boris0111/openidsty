import {test, expect, type Page} from '@playwright/test';
import {installOfflineApi} from './fixture-data';
import {atlasRoutes} from './atlas-fixture';

// Walking back up a page scrolls each stop to the top edge, where the sticky header (and on phones the layer bar) sits.
async function coveredStops(page: Page, selector: string) {
  await page.locator(selector).last().focus();
  const covered: string[] = [];
  for (let step = 0; step < 120; step++) {
    await page.keyboard.press('Shift+Tab');
    const stop = await page.evaluate(() => {
      const element = document.activeElement as HTMLElement, header = document.querySelector('.site-header')!;
      if (header.contains(element) || element === document.body) return null;
      const bar = document.querySelector('.rs-atlas-nav'), box = element.getBoundingClientRect();
      let edge = header.getBoundingClientRect().bottom;
      if (bar && !bar.contains(element) && innerWidth <= 800 && bar.parentElement!.contains(element)) edge = Math.max(edge, bar.getBoundingClientRect().bottom);
      const tall = box.height > innerHeight - edge - 40;
      return {name: (element.getAttribute('aria-label') || element.textContent || '').trim().slice(0, 20), covered: tall ? box.bottom <= edge : box.top < edge};
    });
    if (!stop) return {covered, steps: step};
    if (stop.covered) covered.push(stop.name);
  }
  throw new Error('沒有回到頁首');
}

for (const width of [1440, 390]) test(`往回按 Tab 時，焦點不會停在固定列底下（${width}px）`, async ({page}) => {
  // Instant scrolling, so every position is final when it is measured.
  await page.emulateMedia({reducedMotion: 'reduce'}); await page.setViewportSize({width, height: 700});
  await atlasRoutes(page); await page.goto('/next'); await expect(page.locator('.rs-entry')).toHaveCount(25);
  const atlas = await coveredStops(page, '.rs-entry > summary');
  expect(atlas.steps).toBeGreaterThan(25); expect(atlas.covered).toEqual([]);
});

test('操作頁首不會移動頁面，分頁內容的焦點框使用焦點色', async ({page}) => {
  await page.emulateMedia({reducedMotion: 'reduce'}); await page.setViewportSize({width: 1440, height: 500});
  await installOfflineApi(page); await page.goto('/');
  const tab = page.getByRole('tab', {selected: true}).first(); await tab.focus(); await page.keyboard.press('Tab');
  const panel = page.locator('[role=tabpanel]:focus'); await expect(panel).toHaveCount(1);
  expect(await panel.evaluate(element => {
    const probe = document.createElement('i'); probe.style.color = 'var(--focus)'; document.body.append(probe);
    const style = getComputedStyle(element), focus = getComputedStyle(probe).color; probe.remove();
    return style.outlineStyle === 'solid' && parseFloat(style.outlineWidth) >= 2 && style.outlineColor === focus;
  })).toBe(true);
  await page.evaluate(() => scrollTo(0, 300)); const before = await page.evaluate(() => scrollY); expect(before).toBeGreaterThan(0);
  const search = page.locator('.site-header input').first(); await search.focus(); await page.keyboard.type('HBM');
  for (const link of await page.locator('.site-header a:visible').all()) await link.focus();
  expect(await page.evaluate(() => scrollY)).toBe(before);
});

test('關係文字清單取得焦點時會捲進畫面，不被固定的地圖面板留在畫面外', async ({page}) => {
  await page.emulateMedia({reducedMotion: 'reduce'}); await page.setViewportSize({width: 1440, height: 900});
  await installOfflineApi(page); await page.goto('/');
  const summary = page.locator('.relation-index > summary'); await expect(summary).toBeVisible();
  // Long research text beside the map keeps the panel pinned; the fixture text is short.
  await page.addStyleTag({content: '.segment-panel{min-height:1900px}.map-panel .network{height:600px}'});
  for (let step = 0; step < 90 && !await summary.evaluate(element => element === document.activeElement); step++) await page.keyboard.press('Tab');
  await expect(summary).toBeFocused(); await expect(summary).toBeInViewport({ratio: 1});
  await page.keyboard.press('Enter'); await page.keyboard.press('Tab');
  await expect(page.locator('.relation-index button').first()).toBeFocused();
  await expect(page.locator('.relation-index button').first()).toBeInViewport({ratio: 1});
});
