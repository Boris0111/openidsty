import {test,expect} from '@playwright/test';
import type {ResearchDetail,ResearchEnvelope} from '../../lib/research-api';
import {expectNoHorizontalOverflow} from '../offline/layout';
import {manifest,pages,read,visit} from './snapshot';

const products=pages().product.map(url=>{
  const id=new URL(url,'http://snapshot').searchParams.get('focus')!;
  return read<ResearchEnvelope<ResearchDetail>>('v2/products/'+id+'.json').data;
}).filter(product=>product.spec_diagram?.process_guide);

for(const product of products){
  const diagram=product.spec_diagram!,guide=diagram.process_guide!;
  const summary='/next?focus='+product.id+'&release_id='+manifest.release_id;
  const steps=guide.phases.flatMap(phase=>phase.steps);
  const target=steps.find(step=>step.id!==guide.default)||steps[0];
  for(const width of [320,390,1024,1440]){
    test(product.name+' 快照工序與返回 '+width+'px',async({page})=>{
      const failures:string[]=[];
      page.on('request',req=>{if(new URL(req.url()).pathname.startsWith('/api/'))failures.push(req.url())});
      page.on('response',res=>{if(res.status()>=400)failures.push(res.status()+' '+res.url())});
      page.on('pageerror',error=>failures.push(error.message));
      await page.setViewportSize({width,height:850});
      await visit(page,summary);
      await page.getByText('實體結構與接入方式',{exact:true}).click();
      for(const img of await page.locator('#structure img').all()){
        await img.scrollIntoViewIfNeeded();
        await expect.poll(()=>img.evaluate(el=>(el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
      }
      await page.getByRole('link',{name:/查看製程與供應商/}).click();
      if(guide.default)await expect(page.locator('#detail-'+guide.default)).toBeVisible();
      await visit(page,summary+'&panel=process&step='+target.id);
      await expect(page.locator('#detail-'+target.id)).toBeVisible();
      const notes=page.locator('#detail-'+target.id).getByText('來源與註記',{exact:true});
      if(await notes.count()) await notes.click();
      await expect(page.getByText(guide.node_list?'全部項目':'全部工序',{exact:true})).toBeVisible();
      await expectNoHorizontalOverflow(page);
      await page.getByRole('link',{name:'← 返回'+product.name+'摘要'}).click();
      await expect(page).toHaveURL(summary);
      await expect(page.getByRole('region',{name:'產品規格圖解'})).toBeVisible();
      expect(failures).toEqual([]);
    });
  }
}

test('公司反向連結進入同一快照的工序',async({page})=>{
  const company=pages().company.map(url=>{
    const id=new URL(url,'http://snapshot').searchParams.get('focus')!;
    return read<ResearchEnvelope<ResearchDetail>>('v2/companies/'+id+'.json').data;
  }).find(item=>item.spec_diagram_refs?.some(ref=>ref.step_id));
  test.skip(!company,'此版本無工序公司引用');
  await visit(page,'/next?focus='+company!.id+'&release_id='+manifest.release_id);
  const ref=company!.spec_diagram_refs!.find(ref=>ref.step_id)!;
  const link=page.getByRole('region',{name:'出現在哪些規格圖解'}).locator('a').filter({hasText:ref.product_name}).first();
  await link.click();await expect(page.locator('#detail-'+ref.step_id)).toBeVisible();
  expect(new URL(page.url()).searchParams.get('release_id')).toBe(manifest.release_id);
});
