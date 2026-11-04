import {test,expect} from '@playwright/test';
import {expectNoHorizontalOverflow} from '../offline/layout';
import {pages,visit} from './snapshot';

// The public build shows a product's spec diagram from snapshot files alone, on desktop and on a phone.
const product=pages().product.find(url=>url.includes('product-cold-plate'));

for(const [width,height] of [[1440,900],[390,844]] as const){
  test(`spec diagram reads from the snapshot at ${width}px`,async({page})=>{
    test.skip(!product,'this snapshot has no product with a spec diagram');
    await page.setViewportSize({width,height});
    await visit(page,product!);
    const spec=page.getByRole('region',{name:'產品規格圖解'});
    await expect(spec.locator(':scope > section > h3')).toHaveText(['① 供應鏈位置','② 實體結構','③ 製程與供應商','規格圖解來源']);
    await expect(spec.locator('#structure img')).toHaveJSProperty('complete',true);
    expect(await spec.locator('#structure img').evaluate(image=>(image as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
    await expect(spec.locator('#process .rs-spec-badge').first()).toContainText('≈1.5 倍');
    await expect(spec).toContainText('資料截至');
    await expectNoHorizontalOverflow(page);
  });
}

test('company page lists the spec diagram that names it',async({page})=>{
  test.skip(!product,'this snapshot has no product with a spec diagram');
  await visit(page,'/next?focus=company-avc');
  await expect(page.getByRole('region',{name:'出現在哪些規格圖解'})).toContainText('冷板');
});
