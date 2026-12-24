import type {Page} from '@playwright/test';

/** One product entry of the overview or a supply-chain page, found by its exact product name. */
export const entry=(page:Page,name:string)=>page.locator('.rs-entry').filter({has:page.locator('summary strong').getByText(name,{exact:true})});

export async function openProduct(page:Page,name:string){
  const row=entry(page,name);await row.locator('summary').click();
  await row.getByRole('link',{name:'閱讀產品頁：'+name}).click();
}
