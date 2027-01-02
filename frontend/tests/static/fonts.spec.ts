import {expect, test, type Page} from '@playwright/test';
import {expectNoHorizontalOverflow} from '../offline/layout';
import {FIXTURE_RELEASE, manifest, pages, visit} from './snapshot';

test.skip(manifest.release_id !== FIXTURE_RELEASE, 'needs the fixture snapshot');

const KINDS = ['map', 'directories', 'application', 'company', 'concept', 'theme', 'events'];
const samples = () => {const all = pages(); return KINDS.flatMap(kind => all[kind].slice(-1))};

/** Every font the page asked for, by address. */
function fontRequests(page: Page) {
  const fonts: string[] = [];
  page.on('request', request => {if (request.resourceType() === 'font') fonts.push(request.url())});
  return fonts;
}

for (const width of [1440, 390]) test(`fonts come from this site only, at ${width}px`, async ({page}) => {
  await page.setViewportSize({width, height: 900});
  const fonts = fontRequests(page);
  for (const url of samples()) {await visit(page, url); await page.evaluate(() => document.fonts.ready.then(() => null))}
  expect(fonts.length).toBeGreaterThan(0);
  expect(fonts.filter(url => new URL(url).origin !== new URL(page.url()).origin)).toEqual([]);
  // Rare Latin and symbol subset of Noto Sans TC, 2.5 MB; Inter and Space Grotesk supply those characters instead.
  expect(fonts.filter(url => /noto-sans-tc-.*extra/.test(url))).toEqual([]);
  // Chinese text uses the phone's own font, because a page would otherwise start with more than 1 MB of type.
  if (width < 940) expect(fonts.filter(url => url.includes('noto-sans-tc'))).toEqual([]);
  else expect(fonts.some(url => url.includes('noto-sans-tc'))).toBe(true);
});

for (const width of [1440, 390]) test(`the layout holds without any web font, at ${width}px`, async ({page}) => {
  await page.setViewportSize({width, height: 900});
  await page.route('**/*.woff2', route => route.abort());
  for (const url of samples()) {
    await visit(page, url);
    expect(await page.evaluate(() => [...document.fonts].filter(font => font.status === 'loaded').length)).toBe(0);
    await expectNoHorizontalOverflow(page);
  }
});
