import {expect, test} from '@playwright/test';
import {read} from './snapshot';

// Next prefetches a page's data files when its link appears; a file the build named differently shows up only as a 404 here.
test('moving between the main sections requests no missing file', async ({page, baseURL}) => {
  const failed: string[] = [], segments: string[] = [];
  page.on('response', response => {
    const url = new URL(response.url());
    if (url.origin !== baseURL) return;
    if (response.status() >= 400) failed.push(`${response.status()} ${url.pathname}`);
    if (url.pathname.includes('__PAGE__')) segments.push(url.pathname);
  });
  const settled = async (section: RegExp) => {
    await expect(page).toHaveURL(section);
    await expect(page.getByText(/正在讀取|正在開啟/)).toHaveCount(0, {timeout: 15000});
    await page.waitForLoadState('networkidle');
  };
  const sections = page.getByRole('navigation', {name: '主要導覽'});

  await page.goto('/');
  await settled(/\/$/);
  for (const [name, url] of [['供應鏈', /\/next/], ['公司', /view=companies/], ['題材', /\/themes$/]] as const) {
    await sections.getByRole('link', {name, exact: true}).click();
    await settled(url);
  }
  const theme = '/themes/' + read<{theme: string}[]>('legacy/themes.json')[0].theme;
  await page.locator(`main a[href^="${theme}"]`).first().click();
  await settled(new RegExp(theme));
  await sections.getByRole('link', {name: '事件', exact: true}).click();
  await settled(/\/events/);

  expect([...new Set(failed)]).toEqual([]);
  // Without this, a build that stops prefetching would pass while checking nothing.
  expect(segments.length).toBeGreaterThan(0);
});
