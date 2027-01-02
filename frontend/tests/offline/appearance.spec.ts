import {test, expect, type Page} from '@playwright/test';
import {installOfflineApi} from './fixture-data';
import {atlasRoutes} from './atlas-fixture';
import {server} from './watchlist-fixture';
import {expectNoHorizontalOverflow, openSearch, openSections, readabilityProblems} from './layout';

// Appearance in both colour schemes. Every response is explicitly synthetic; nothing here reaches the application DB.
const release = '33333333-3333-4333-8333-333333333333';
const schemes = ['light', 'dark'] as const;
const kinds = ['classification', 'capability', 'named-supply', 'partnership', 'competition', 'segment-supply', 'demand-feedback'];
const item = (id: string, name: string) => ({id, kind: id.split('-')[0], name, summary: '明示合成的外觀樣本', reviewed: '2026-10-17'});
const nodes = [item('company-sample', '合成公司'), ...kinds.map((kind, index) => item('product-' + kind, '合成對象' + (index + 1)))];
const edges = kinds.map((kind, index) => ({id: kind + ':test', source: 'company-sample', target: 'product-' + kind, kind, mechanism: '合成關係' + (index + 1), conditions: ['僅供測試'], claims: []}));
const evidence = {document_id: 'document-sample', revision_id: 'fixed', title: '合成原始來源', url: 'https://example.invalid/official', locator: 'chapter-one', applicable_period: '合成 2025 年資料', stance: 'supporting'};
const claims = ['well-supported', 'inference', 'needs-verification'].map(confidence => ({id: confidence, statement: '合成測試主張', confidence, conditions: ['不代表已知客戶交易'], reviewed: '2026-10-17', evidence: [evidence]}));
const asset = (version: string) => ({id: 'asset-test-' + version, url: '/api/v2/assets/' + version, alt: '合成研究圖解', attribution: '合成原創資產'});
const complete = ['desktop', 'mobile', 'desktop-dark', 'mobile-dark'].map(asset), published = ['desktop', 'mobile'].map(asset);

/** Detail pages with every relation kind, every confidence level and one drawing; the rest comes from atlasRoutes. */
async function detailRoutes(page: Page, assets = complete) {
  await atlasRoutes(page);
  await page.route(/\/api\/v2\/(companies|roles|concepts|graphs|assets|events|observations)/, async route => {
    const url = new URL(route.request().url()), path = url.pathname.replace('/api/v2/', '');
    if (path.startsWith('assets/')) return route.fulfill({contentType: 'image/svg+xml', body: '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="180"/>'});
    if (path === 'companies') return route.fulfill({json: {release_id: release, schema_version: 'research-v1', data: {items: nodes.slice(0, 1), has_more: false, next_cursor: null}}});
    const data = path === 'graphs' ? {root: url.searchParams.get('root'), nodes, edges, truncated: false, continue_from: []}
      : path === 'events' || path === 'observations' ? {as_of: '2026-10-17T12:00:00Z', items: [], has_more: false, next_cursor: null}
      : {...item(path.split('/')[1], '合成詳情'), markdown: '## 供應角色\n\n合成角色說明。\n\n- 條列一\n- 條列二\n\n## 研究界線\n\n合成界線。', content: path.startsWith('companies/') ? {listings: [{market: 'US', ticker: 'SYNS'}]} : {}, claims, related: nodes.slice(1, 3), assets: path.startsWith('concepts/') ? assets : [],
        truncated: false, legacy_return: null, trail: [], chain: null, chains: []};
    await route.fulfill({json: {release_id: release, schema_version: 'research-v1', data}}).catch(() => {});
  });
}

/** Cytoscape keeps its instance on the container; canvas pixels alone cannot tell selection from zoom. */
const graphState = (page: Page, container: string) => page.locator(container).evaluate(element => {
  const cy = (element as unknown as {_cyreg: {cy: {zoom: () => number; pan: () => {x: number; y: number}; nodes: () => {id: () => string; position: () => {x: number; y: number}; hasClass: (name: string) => boolean; style: (name: string) => string}[];
    edges: () => {id: () => string; selected: () => boolean; style: (name: string) => string}[]}}})._cyreg.cy;
  return {view: {zoom: cy.zoom(), pan: {...cy.pan()}, places: cy.nodes().map(node => ({id: node.id(), ...node.position()})),
      selected: [...cy.nodes().filter(node => node.hasClass('selected')).map(node => node.id()), ...cy.edges().filter(edge => edge.selected()).map(edge => edge.id())]},
    text: cy.nodes()[0].style('color'), lines: cy.edges().map(edge => edge.style('line-color'))};
});
const graphOf = {map: '.industry .network', research: '.rs-canvas'};

for (const colorScheme of schemes) for (const width of [1440, 390]) {
  test(`閱讀頁的字級、對比與配色：${colorScheme} ${width}`, async ({page}) => {
    test.setTimeout(90_000);
    await page.emulateMedia({colorScheme}); await page.setViewportSize({width, height: 844});
    const unexpected = await installOfflineApi(page); await detailRoutes(page);
    const pages: [string, string][] = [['/', '#segment-reading h2'], ['/themes', '.theme-list a'], ['/themes/liquid-cooling', '.confidence'], ['/events', '.event-title'],
      ['/next?view=chains', '.rs-entry'], ['/next?focus=company-sample', '.rs-claim,.rs-confidence'], ['/next?focus=role-sample', 'h1'], ['/next?focus=concept-sample', '.rs-illustration'],
      ['/next?view=watchlist', 'h1'], ['/nope', 'h1'], ['/coverage', 'tbody tr'], ['/sources', '.source-row']];
    for (const [url, ready] of pages) {
      await page.goto(url); await expect(page.locator(ready).first(), url).toBeVisible();
      expect(await readabilityProblems(page), url).toEqual([]); await test.step('overflow ' + url, () => expectNoHorizontalOverflow(page));
    }
    // Opened layers are read too, not only what a page starts with.
    await page.goto('/next?entry=product-hbm'); await expect(page.locator('#entry-product-hbm')).toHaveAttribute('open', '');
    await (await openSections(page)).getByRole('link', {name: '題材'}).waitFor();
    expect(await readabilityProblems(page), 'open entry and menu').toEqual([]);
    expect(await page.evaluate(() => getComputedStyle(document.documentElement).colorScheme)).toContain('dark');
    expect(unexpected).toEqual([]);
  });

  test(`空資料、載入中與讀取失敗都有文字：${colorScheme} ${width}`, async ({page}) => {
    await page.emulateMedia({colorScheme}); await page.setViewportSize({width, height: 844});
    await installOfflineApi(page);
    const check = async (text: string) => {await expect(page.getByText(text, {exact: false}).first()).toBeVisible(); expect(await readabilityProblems(page), text).toEqual([]); await expectNoHorizontalOverflow(page)};
    await page.goto('/events?date_from=2099-01-01'); await check('尚未取得直接相關事件');
    await page.route('**/api/themes', route => route.fulfill({status: 503, json: {detail: '離線測試服務失敗'}}));
    await page.goto('/themes'); await check('此區資料暫時無法取得');
    await page.unroute('**/api/themes'); let release = () => {}; const held = new Promise<void>(resolve => {release = resolve});
    await page.route('**/api/themes', async route => {await held; await route.fallback()});
    await page.goto('/themes'); await expect(page.locator('.loading-dot').first()).toBeVisible();
    await expect(page.getByRole('status').first()).not.toBeEmpty(); expect(await readabilityProblems(page)).toEqual([]); release();
    await expect(page.getByRole('link', {name: '液冷', exact: true})).toBeVisible();
    await page.goto('/next?focus=company-missing'); await check('研究目前無法讀取');
  });
}

test('收藏頁在深淺兩色都可閱讀', async ({page}) => {
  await server(page); await page.goto('/next?focus=company-sample'); await page.getByRole('button', {name: '加入收藏'}).click();
  for (const colorScheme of schemes) {
    await page.emulateMedia({colorScheme}); await page.goto('/next?view=watchlist'); await expect(page.locator('.rs-watch-card')).toContainText('研究無變更');
    expect(await readabilityProblems(page), colorScheme).toEqual([]);
  }
});

test('手機選單列出全部分區與目前位置，點選後收合，Escape 後焦點回到按鈕', async ({page}) => {
  await installOfflineApi(page); await detailRoutes(page);
  await page.setViewportSize({width: 390, height: 844}); await page.goto('/next?focus=company-sample');
  const button = page.getByRole('button', {name: /^主要分區選單/}), nav = page.getByRole('navigation', {name: '主要導覽'}), search = page.getByRole('button', {name: '搜尋', exact: true});
  await expect(button).toHaveText(/公司$/); await expect(button).toHaveAttribute('aria-expanded', 'false'); await expect(nav).toBeHidden();
  const links = (await openSections(page)).getByRole('link');
  await expect(button).toHaveAttribute('aria-expanded', 'true'); await expect(links).toHaveCount(6);
  for (const link of await links.all()) {
    await expect(link).toBeInViewport({ratio: 1});
    expect((await link.boundingBox())!.height).toBeGreaterThanOrEqual(44);
    expect(await link.evaluate(element => element.scrollWidth <= element.clientWidth)).toBe(true);
  }
  await expect(nav.locator('[aria-current=page]')).toHaveText(/^公司/); await expect(nav.locator('[aria-current=page]')).toHaveCount(1);
  for (const control of [button, search]) {const box = (await control.boundingBox())!; expect(Math.min(box.width, box.height)).toBeGreaterThanOrEqual(44)}
  await page.keyboard.press('Tab'); await expect(links.first()).toBeFocused();
  await page.keyboard.press('Escape'); await expect(nav).toBeHidden(); await expect(button).toBeFocused();
  // Search and the menu share one place, so opening one closes the other.
  const input = await openSearch(page); await expect(input).toBeFocused(); await button.click(); await expect(input).toBeHidden(); await expect(nav).toBeVisible();
  await links.filter({hasText: '題材'}).click();
  await expect(page).toHaveURL('/themes'); await expect(nav).toBeHidden(); await expect(button).toHaveText(/題材$/);
});

test('導覽增加到八項時，桌機與手機都不溢出也不遮住', async ({page}) => {
  await installOfflineApi(page); await page.goto('/themes');
  for (const width of [1440, 1100, 941, 940, 390, 360]) {
    await page.setViewportSize({width, height: 740}); await page.goto('/themes'); const nav = await openSections(page);
    // The public site is planned to have seven sections; this build also lists the watchlist.
    await nav.evaluate(element => {for (const name of ['尺度', '原理']) {const link = element.querySelector('a')!.cloneNode(true) as HTMLElement; link.firstChild!.textContent = name; link.removeAttribute('aria-current'); element.append(link)}});
    await expect(nav.getByRole('link')).toHaveCount(8);
    for (const link of await nav.getByRole('link').all()) await expect(link, String(width)).toBeInViewport({ratio: 1});
    await expectNoHorizontalOverflow(page, 0);
    const clash = await page.evaluate(() => {const boxes = [...document.querySelectorAll('.brand,.site-nav a,.search,.nav-toggle,.search-toggle')].filter(e => e.checkVisibility()).map(e => e.getBoundingClientRect());
      return boxes.some((a, i) => boxes.slice(i + 1).some(b => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1))});
    expect(clash, String(width)).toBe(false);
  }
});

for (const width of [1440, 390]) test(`展開的詞條與公司代號下方留有間距，標題不貼著上一行（${width}px）`, async ({page}) => {
  await page.setViewportSize({width, height: 900}); await installOfflineApi(page); await detailRoutes(page);
  await page.goto('/next?view=chains'); const entry = page.locator('.rs-entry').first(); await entry.locator('summary').click();
  // The focus outline reaches 5px below the summary, so the first heading has to start clear of it.
  const gap = (above: string, below: string) => page.evaluate(([a, b]) => document.querySelector(b)!.getBoundingClientRect().top - document.querySelector(a)!.getBoundingClientRect().bottom, [above, below]);
  await expect(entry.locator('h5').first()).toBeVisible();
  expect(await gap('.rs-entry[open]>summary', '.rs-entry[open] h5')).toBeGreaterThanOrEqual(12);
  await page.goto('/next?focus=company-sample'); await expect(page.locator('.rs-listings')).toBeVisible();
  expect(await gap('.rs-listings', '.rs-detail-columns')).toBeGreaterThanOrEqual(20);
});

test('減少動態效果時，選單、展開詞條與跳層都立即完成', async ({page}) => {
  await page.emulateMedia({reducedMotion: 'reduce'}); await installOfflineApi(page); await detailRoutes(page);
  await page.setViewportSize({width: 390, height: 844});
  await page.addInitScript(() => {const moved: string[] = []; Object.assign(window, {moved});
    for (const name of ['transitionrun', 'animationstart']) document.addEventListener(name, event => moved.push(name + ' ' + (event.target as Element).className), true)});
  await page.goto('/next?view=chains'); await expect(page.locator('.rs-entry').first()).toBeVisible();
  await openSections(page); await page.keyboard.press('Escape');
  await page.locator('.rs-entry summary').first().click(); await expect(page.locator('.rs-entry').first()).toHaveAttribute('open', '');
  // Two frames after the jump the reader is already there.
  const settled = await page.evaluate(async () => {
    [...document.querySelectorAll<HTMLElement>('.rs-atlas-nav button')].at(-1)!.click();
    const frame = () => new Promise(resolve => requestAnimationFrame(resolve)); await frame(); await frame(); await frame();
    const arrived = scrollY; await new Promise(resolve => setTimeout(resolve, 600)); return {arrived, later: scrollY};
  });
  expect(settled.arrived).toBeGreaterThan(0); expect(Math.abs(settled.later - settled.arrived)).toBeLessThanOrEqual(2);
  expect(await page.evaluate(() => (window as unknown as {moved: string[]}).moved)).toEqual([]);
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});

test('產業地圖切換深淺時換色，選取、位置與縮放不變', async ({page}) => {
  await installOfflineApi(page); await page.emulateMedia({colorScheme: 'light'}); await page.goto('/?layer=ai-server&segment=thermal');
  await expect.poll(async () => (await graphState(page, graphOf.map)).view.selected).toEqual(['thermal']);
  await page.evaluate(() => document.fonts.ready); await page.getByRole('button', {name: /放大/}).first().click();
  const before = await graphState(page, graphOf.map), url = page.url();
  await page.emulateMedia({colorScheme: 'dark'});
  await expect.poll(async () => (await graphState(page, graphOf.map)).text).not.toBe(before.text);
  const after = await graphState(page, graphOf.map);
  expect(after.view).toEqual(before.view); expect(after.lines).not.toEqual(before.lines); expect(page.url()).toBe(url);
});

test('研究關係圖切換深淺時保留選取與返回，且各種關係不只靠顏色區分', async ({page}) => {
  await installOfflineApi(page); await detailRoutes(page); await page.emulateMedia({colorScheme: 'light'}); await page.goto('/next?focus=company-sample');
  await page.getByLabel('閱讀連線').selectOption('partnership:test'); await page.getByLabel('閱讀連線').selectOption('competition:test');
  await page.evaluate(() => document.fonts.ready); await page.getByRole('button', {name: '放大關係圖'}).click();
  const before = await graphState(page, graphOf.research); expect(before.view.selected).toEqual(['competition:test']);
  await page.emulateMedia({colorScheme: 'dark'});
  await expect.poll(async () => (await graphState(page, graphOf.research)).text).not.toBe(before.text);
  expect((await graphState(page, graphOf.research)).view).toEqual(before.view);
  await page.goBack(); await expect(page.getByLabel('閱讀連線')).toHaveValue('partnership:test');
  // Dash, width and line ends must already differ with every colour removed.
  const shapes = await page.locator(graphOf.research).evaluate(element => (element as unknown as {_cyreg: {cy: {edges: () => {unselect: () => void; map: (read: (edge: {style: (name: string) => string}) => string) => string[]}}}})._cyreg.cy.edges().map(edge =>
    ['line-style', 'line-dash-pattern', 'source-arrow-shape', 'target-arrow-shape', 'target-arrow-fill'].map(name => edge.style(name)).join('|')));
  expect(new Set(shapes).size).toBe(kinds.length);
  const samples = await page.locator('.edge-sample').evaluateAll(svgs => svgs.map(svg => svg.innerHTML.replace(/var\(--\w+\)/g, '')));
  expect(new Set(samples).size).toBe(samples.length); expect(samples.length).toBe(kinds.length);
});

for (const colorScheme of schemes) for (const width of [1440, 390]) {
  test(`圖解只顯示一張，並符合螢幕寬度與深淺：${colorScheme} ${width}`, async ({page}) => {
    await page.emulateMedia({colorScheme}); await page.setViewportSize({width, height: 844});
    await installOfflineApi(page); const requested: string[] = [];
    page.on('request', request => {const path = new URL(request.url()).pathname; if (path.includes('/assets/')) requested.push(path.split('/').at(-1)!)});
    const shape = width === 390 ? 'mobile' : 'desktop', image = page.getByRole('img', {name: '合成研究圖解'});
    const shown = async (version: string) => {await image.scrollIntoViewIfNeeded(); await expect.poll(() => image.evaluate((element: HTMLImageElement) => element.currentSrc)).toContain('/assets/' + version)};
    await detailRoutes(page); await page.goto('/next?focus=concept-sample'); await expect(image).toHaveCount(1);
    await shown(colorScheme === 'dark' ? shape + '-dark' : shape); expect(new Set(requested).size).toBe(1);
    // A release published before dark versions existed keeps its original drawing.
    await detailRoutes(page, published); requested.length = 0; await page.goto('/next?focus=concept-sample'); await expect(image).toHaveCount(1);
    await shown(shape); expect(new Set(requested)).toEqual(new Set([shape])); await expect(page.getByText('圖解目前無法讀取', {exact: false})).toHaveCount(0);
  });
}
