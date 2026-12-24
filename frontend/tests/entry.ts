import type {Page} from '@playwright/test';

/** One product entry of the overview or a supply-chain page, found by its exact product name. */
export const entry=(page:Page,name:string)=>page.locator('.rs-entry').filter({has:page.locator('summary strong').getByText(name,{exact:true})});

/** Expand a product and open one of its representative companies. */
export async function openCompany(page:Page,product:string,company:string){
  const row=entry(page,product);await row.locator('summary').click();
  await row.locator('.company-button').filter({hasText:company}).click();
}
