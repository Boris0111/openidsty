import {readFileSync} from 'node:fs';
import path from 'node:path';
import {expect, test, type Page} from '@playwright/test';
import {expectNoHorizontalOverflow} from '../offline/layout';
import {FIXTURE_RELEASE, manifest, visit} from './snapshot';

// The public event page on the synthetic snapshot and the synthetic event file (served by --feed).
test.skip(manifest.release_id !== FIXTURE_RELEASE, 'needs the synthetic fixture snapshot');

type Feed = {as_of: string | null; release_id: string; paused: boolean; reported: {title: string}[]; observations: {title: string}[]};
const feed: Feed = JSON.parse(readFileSync(path.join(__dirname, 'feed/events.json'), 'utf8'));
const tabs = [
  {name: '官方與報導', url: '/events', filtered: '/events?entity=theme-liquid-cooling', word: '報導', events: feed.reported},
  {name: '傳聞觀察', url: '/events?view=observations', filtered: '/events?view=observations&entity=theme-liquid-cooling', word: '傳聞', events: feed.observations},
];
const rows = (page: Page) => page.locator('.event-list article');
const filter = (page: Page) => page.getByLabel('環節或題材', {exact: true});
/** The reader's clock, in hours after the last successful fetch. */
const readAfter = (page: Page, hours: number) => page.clock.setFixedTime(new Date(Date.parse(feed.as_of!) + hours * 3600000));
const serve = (page: Page, changes: Partial<Feed>) => page.route('**/feed/events.json', route => route.fulfill({json: {...feed, ...changes}}));

test.beforeEach(({page}) => readAfter(page, 1));

for (const tab of tabs) {
  test(`${tab.name}: newest first, thirty at a time, titles open the original`, async ({page}) => {
    await visit(page, tab.url);
    await expect(page.getByRole('navigation', {name: '事件類型'}).getByRole('link', {name: tab.name})).toHaveAttribute('aria-current', 'page');
    await expect(rows(page)).toHaveCount(30);
    await expect(rows(page).locator('.event-title')).toHaveText(tab.events.slice(0, 30).map(event => event.title + ' ↗'));
    await expect(page.getByText(`已顯示 30／${tab.events.length} 則`)).toBeVisible();
    await page.getByRole('button', {name: '載入更多'}).press('Enter');
    await expect(rows(page)).toHaveCount(tab.events.length);
    await expect(rows(page).nth(30).locator('.event-title')).toBeFocused();
    await expect(page.getByRole('button', {name: '載入更多'})).toHaveCount(0);
    const title = rows(page).first().locator('.event-title');
    await expect(title).toHaveAttribute('href', /^https:\/\/example\.org\//);
    await expect(title).toHaveAttribute('target', '_blank');
    await expect(page.getByText('分類由規則自動產生，可能誤判，不代表供應關係或已確認的影響。', {exact: false})).toBeVisible();
    await expect(page.getByText('事件更新時間（台北）：2026/12/25')).toBeVisible();
  });

  test(`${tab.name}: classifications open research here and Back keeps the tab and filter`, async ({page}) => {
    await visit(page, tab.url);
    await filter(page).selectOption({label: '液冷'});
    await expect(page).toHaveURL(tab.filtered);
    await expect(rows(page)).toHaveCount(1);
    await expect(rows(page).locator('.event-links').nth(0)).toHaveText('直接相關環節散熱題材液冷公司奇鋐');
    await expect(rows(page).locator('.event-links').nth(1)).toHaveText('內容提及公司台積電');
    // Not through /next: its redirect could overtake a reader who goes back at once.
    await expect(rows(page).locator('.event-links').getByRole('link', {name: '散熱'})).toHaveAttribute('href', '/?layer=ai-server&segment=thermal');
    for (const [name, url] of [['散熱', /segment=thermal/], ['液冷', /\/themes\/liquid-cooling/], ['奇鋐', /focus=company-avc/], ['台積電', /focus=company-tsmc/]] as const) {
      await rows(page).locator('.event-links').getByRole('link', {name}).click();
      await expect(page).toHaveURL(url);
      await page.goBack();
      await expect(page).toHaveURL(tab.filtered);
      await expect(filter(page)).toHaveValue('theme-liquid-cooling');
      await expect(rows(page)).toHaveCount(1);
    }
  });

  test(`${tab.name}: Back returns to the event that was being read`, async ({page}) => {
    await visit(page, tab.url);
    await page.getByRole('button', {name: '載入更多'}).click();
    await expect(rows(page)).toHaveCount(tab.events.length);
    const link = rows(page).last().locator('.event-links a').first();
    await link.scrollIntoViewIfNeeded();
    const before = await page.evaluate(() => window.scrollY);
    expect(before).toBeGreaterThan(1000);
    await link.click();
    await expect(page).not.toHaveURL(/\/events/);
    await page.goBack();
    await expect(rows(page)).toHaveCount(tab.events.length);
    await expect.poll(async () => Math.abs(await page.evaluate(() => window.scrollY) - before)).toBeLessThan(5);
    await filter(page).selectOption({label: '液冷'});
    await expect(page).toHaveURL(tab.filtered);
  });

  test(`${tab.name}: a shared filter address reads the same, and other dates are named`, async ({page}) => {
    await visit(page, tab.url + (tab.url.includes('?') ? '&' : '?') + 'entity=segment-foundry');
    await expect(filter(page)).toHaveValue('segment-foundry');
    await expect(rows(page).first()).toContainText('發布 2026-12-24');
    await expect(rows(page).filter({hasText: `合成${tab.word} 10`})).toContainText('性質未明');
    await filter(page).selectOption('segment-thermal');
    await expect(rows(page).filter({hasText: `合成${tab.word} 03`})).toContainText('申報 2026-12-23');
  });
}

test('every rumor is marked as unconfirmed and no report is', async ({page}) => {
  await visit(page, '/events?view=observations');
  await page.getByRole('button', {name: '載入更多'}).click();
  await expect(rows(page).getByText('未證實傳聞', {exact: true})).toHaveCount(feed.observations.length);
  await page.getByRole('link', {name: '官方與報導'}).click();
  await expect(page).toHaveURL('/events');
  await expect(rows(page)).toHaveCount(30);
  await expect(rows(page).getByText('未證實傳聞')).toHaveCount(0);
  await expect(rows(page).getByText('官方發布', {exact: true})).toHaveCount(1);
});

test('the filter stays on when the tab changes, by keyboard too', async ({page}) => {
  await visit(page, '/events');
  await filter(page).focus();
  await page.keyboard.press('End');
  await expect(page).toHaveURL('/events?entity=theme-liquid-cooling');
  await page.keyboard.press('Shift+Tab');
  await expect(page.getByRole('link', {name: '傳聞觀察'})).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL('/events?view=observations&entity=theme-liquid-cooling');
  await expect(filter(page)).toHaveValue('theme-liquid-cooling');
  await expect(rows(page).locator('.event-title')).toHaveText(['合成傳聞 01：液冷機櫃開始交付 ↗']);
});

test('choosing a filter and a tab at once keeps both, in either order', async ({page}) => {
  // Both happen before the page is redrawn, as on a slow phone.
  const atOnce = (order: ('filter' | 'tab')[], tab: string) => page.evaluate(([order, tab]) => {
    const select = document.querySelector<HTMLSelectElement>('select[aria-label="環節或題材"]')!;
    const link = [...document.querySelectorAll<HTMLAnchorElement>('.event-tabs a')].find(item => item.textContent === tab)!;
    for (const step of order) {
      if (step === 'tab') link.click();
      else {
        select.value = 'theme-liquid-cooling';
        select.dispatchEvent(new Event('change', {bubbles: true}));
      }
    }
  }, [order, tab] as const);
  await visit(page, '/events');
  await expect(rows(page)).toHaveCount(30);
  await atOnce(['filter', 'tab'], '傳聞觀察');
  await expect(page).toHaveURL('/events?view=observations&entity=theme-liquid-cooling');
  await expect(filter(page)).toHaveValue('theme-liquid-cooling');
  await expect(rows(page).locator('.event-title')).toHaveText(['合成傳聞 01：液冷機櫃開始交付 ↗']);
  await page.goBack();
  await expect(page).toHaveURL('/events?entity=theme-liquid-cooling');
  await expect(page.getByRole('link', {name: '官方與報導'})).toHaveAttribute('aria-current', 'page');
  await visit(page, '/events');
  await expect(rows(page)).toHaveCount(30);
  await atOnce(['tab', 'filter'], '傳聞觀察');
  await expect(page).toHaveURL('/events?view=observations&entity=theme-liquid-cooling');
  await expect(filter(page)).toHaveValue('theme-liquid-cooling');
});

test('the private rumor address opens the rumor tab, and Back leaves it', async ({page}) => {
  await visit(page, '/themes');
  await page.goto('/next?view=observations');
  await expect(page).toHaveURL('/events?view=observations');
  await expect(rows(page).first()).toContainText('未證實傳聞');
  await page.goBack();
  await expect(page).toHaveURL('/themes');
});

test('an unreadable event file is not shown as no events, and can be read again', async ({page}) => {
  let broken = true;
  await page.route('**/feed/events.json', route => broken ? route.fulfill({status: 503, body: ''}) : route.continue());
  await page.goto('/events');
  await expect(page.getByRole('alert').filter({hasText: '事件暫時無法讀取'})).toBeVisible();
  await expect(page.getByText(/沒有收錄|共 0 則|暫停提供/)).toHaveCount(0);
  await expect(filter(page)).toHaveCount(0);
  broken = false;
  await page.getByRole('button', {name: '重新讀取'}).click();
  await expect(rows(page)).toHaveCount(30);
});

for (const [name, response] of [['a missing file', {status: 404, contentType: 'text/html', body: '<p>404</p>'}],
  ['a page instead of JSON', {status: 200, contentType: 'text/html', body: '<p>login</p>'}],
  ['a newer format', {status: 200, contentType: 'application/json', body: JSON.stringify({...feed, schema_version: 2})}]] as const)
  test(`${name} also reads as a failure`, async ({page}) => {
    await page.route('**/feed/events.json', route => route.fulfill(response));
    await page.goto('/events');
    await expect(page.getByRole('alert').filter({hasText: '事件暫時無法讀取'})).toBeVisible();
  });

test('paused events say so, and other pages still read', async ({page}) => {
  await serve(page, {paused: true, as_of: null, reported: [], observations: []});
  for (const url of ['/events', '/events?view=observations']) {
    await visit(page, url);
    await expect(page.getByText('事件目前暫停提供')).toBeVisible();
    await expect(page.getByText(/暫時無法讀取|沒有收錄|可能過時/)).toHaveCount(0);
  }
  await page.getByRole('navigation', {name: '主要導覽'}).getByRole('link', {name: '題材'}).click();
  await expect(page.getByRole('link', {name: /液冷/}).first()).toBeVisible();
});

test('returning to the page reads the file again: withdrawn events go, a failed read keeps what was read', async ({page}) => {
  const themes = page.getByRole('navigation', {name: '主要導覽'}).getByRole('link', {name: '題材'});
  await visit(page, '/events');
  await themes.click();
  await expect(page).toHaveURL('/themes');
  await page.route('**/feed/events.json', route => route.fulfill({status: 503, body: ''}));
  const failed = page.waitForResponse('**/feed/events.json');
  await page.goBack();
  await failed;
  await expect(rows(page)).toHaveCount(30);
  await expect(page.getByText('事件暫時無法讀取')).toHaveCount(0);
  await themes.click();
  await expect(page).toHaveURL('/themes');
  await serve(page, {paused: true, as_of: null, reported: [], observations: []});
  await page.goBack();
  await expect(page.getByText('事件目前暫停提供')).toBeVisible();
  await expect(rows(page)).toHaveCount(0);
});

test('a filter without events, and a group without events, are different messages', async ({page}) => {
  await visit(page, '/events?entity=segment-odm');
  await expect(page.getByText('這個篩選在近 60 天沒有「官方與報導」的事件。')).toBeVisible();
  await page.getByRole('button', {name: '清除篩選'}).click();
  await expect(page).toHaveURL('/events');
  await expect(rows(page)).toHaveCount(30);
  await serve(page, {observations: []});
  await visit(page, '/events?view=observations');
  await expect(page.getByText('近 60 天沒有收錄「傳聞觀察」的事件。')).toBeVisible();
  await expect(page.getByRole('button', {name: '清除篩選'})).toHaveCount(0);
});

test('events older than two days are readable with a notice', async ({page}) => {
  const notice = page.getByText('事件已超過 48 小時沒有更新，以下內容可能過時。');
  await readAfter(page, 47);
  await visit(page, '/events');
  await expect(notice).toHaveCount(0);
  await readAfter(page, 72);
  await visit(page, '/events');
  await expect(notice).toBeVisible();
  await expect(rows(page)).toHaveCount(30);
});

test('events classified by another release show names without links', async ({page}) => {
  await serve(page, {release_id: '11111111-1111-4111-8111-111111111111'});
  await visit(page, '/events');
  await expect(page.getByText('事件的分類與本站目前的研究版本不同')).toBeVisible();
  await expect(rows(page).first().locator('.event-links').first()).toContainText('散熱');
  await expect(rows(page).locator('.event-links a')).toHaveCount(0);
  await expect(rows(page).first().locator('.event-title')).toHaveAttribute('href', /^https:/);
});

test('the event file is cached for at most five minutes', async ({request}) => {
  const response = await request.get('/feed/events.json');
  expect(response.status()).toBe(200);
  expect(response.headers()['cache-control']).toBe('public, max-age=300');
  expect((await request.get('/feed/export.json')).status()).toBe(404);
});

test('events read on a phone without horizontal overflow', async ({page}) => {
  await page.setViewportSize({width: 390, height: 844});
  for (const url of ['/events', '/events?view=observations', '/events?entity=segment-odm']) {
    await visit(page, url);
    await expectNoHorizontalOverflow(page);
  }
});
