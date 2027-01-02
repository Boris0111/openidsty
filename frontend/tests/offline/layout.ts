// Layout checks shared by offline specs. Wait for a settled layout instead of measuring one frame.
import {expect, type Page} from '@playwright/test';

// tolerance keeps each spec's original allowance in CSS pixels.
export async function expectNoHorizontalOverflow(page: Page, tolerance = 1) {
  await expect.poll(() => page.evaluate(slack => document.documentElement.scrollWidth <= innerWidth + slack, tolerance)).toBe(true);
}

/** Below 940px the sections sit in a menu. Opens it when the button is shown, then returns the navigation. */
export async function openSections(page: Page) {
  const button = page.getByRole('button', {name: /^主要分區選單/});
  if (await button.isVisible() && await button.getAttribute('aria-expanded') === 'false') await button.click();
  return page.getByRole('navigation', {name: '主要導覽'});
}

/** The same for header search. */
export async function openSearch(page: Page) {
  const button = page.getByRole('button', {name: '搜尋', exact: true});
  if (await button.isVisible() && await button.getAttribute('aria-expanded') === 'false') await button.click();
  return page.getByRole('textbox', {name: '搜尋公司、產品、環節或題材'});
}

/**
 * Reads what the browser actually painted: every visible text is at least 13px (16px in research prose) with 4.5:1
 * contrast, and every text, background and border colour is one of the current scheme's tokens (app/tokens.css).
 */
export async function readabilityProblems(page: Page) {
  return page.evaluate(() => {
    type Rgba = [number, number, number, number];
    const parse = (value: string): Rgba => { const n = (value.match(/[\d.]+/g) || []).map(Number); return [n[0] || 0, n[1] || 0, n[2] || 0, n[3] ?? 1]; };
    const over = (top: Rgba, under: Rgba): Rgba => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3])).concat(1) as Rgba;
    const light = (c: Rgba) => { const [r, g, b] = c.map(v => { const s = v / 255; return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
    const contrast = (a: Rgba, b: Rgba) => { const [x, y] = [light(a), light(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
    const probe = document.body.appendChild(document.createElement('i')), tokens = new Set(['rgba(0, 0, 0, 0)']);
    for (const name of ['bg', 'zone', 'card', 'ink', 'mut', 'link', 'brand', 'on-brand', 'alert', 'focus', 'st', 'line', 'shadow', 'backdrop']) {
      probe.style.color = `var(--${name})`; tokens.add(getComputedStyle(probe).color);
    }
    probe.remove();
    const problems = new Set<string>();
    for (const element of document.body.querySelectorAll<HTMLElement>('*')) {
      if (!element.checkVisibility({visibilityProperty: true}) || element.closest('svg,canvas,.network,.rs-canvas,.sr-only,script,next-route-announcer,nextjs-portal')) continue;
      const style = getComputedStyle(element), name = element.tagName.toLowerCase() + (element.className ? '.' + String(element.className).split(' ').join('.') : '');
      if (!tokens.has(style.backgroundColor)) problems.add(`${name} background ${style.backgroundColor}`);
      for (const side of ['Top', 'Right', 'Bottom', 'Left'] as const)
        if (parseFloat(style[`border${side}Width`]) && !tokens.has(style[`border${side}Color`])) problems.add(`${name} border ${style[`border${side}Color`]}`);
      if (style.backgroundImage.includes('gradient')) problems.add(`${name} gradient`);
      const text = [...element.childNodes].filter(node => node.nodeType === 3).map(node => node.textContent!.trim()).join('');
      if (!text && !(element instanceof HTMLInputElement || element instanceof HTMLTextAreaElement)) continue;
      const size = parseFloat(style.fontSize), least = element.matches('.prose p,.prose li,.rs-prose p,.rs-prose li') ? 16 : 13;
      if (size < least) problems.add(`${name} ${size}px「${text.slice(0, 12)}」`);
      if (!tokens.has(style.color)) problems.add(`${name} color ${style.color}`);
      const layers: Rgba[] = []; let opacity = 1;
      for (let node: HTMLElement | null = element; node; node = node.parentElement) { layers.push(parse(getComputedStyle(node).backgroundColor)); opacity *= Number(getComputedStyle(node).opacity); }
      const under = layers.reverse().reduce((base, layer) => over(layer, base), [255, 255, 255, 1] as Rgba), ink = parse(style.color);
      const ratio = contrast(over([ink[0], ink[1], ink[2], ink[3] * opacity], under), under);
      if (ratio < 4.5 && !element.matches(':disabled,:disabled *')) problems.add(`${name} contrast ${ratio.toFixed(2)}「${text.slice(0, 12)}」`);
    }
    return [...problems];
  });
}
