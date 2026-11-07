'use client';
import Link from 'next/link';
import {useRouter,useSearchParams} from 'next/navigation';
import type {SpecDiagram,SpecGuide,SpecNode,SpecPart,SpecStep,SpecSupplier} from '@/lib/research-api';
import {processHref,SourceNotes,SpecDate,StatusBadge} from './ProductSpecDiagram';

type Reader={diagram:SpecDiagram;productUrl:string;href:(id:string)=>string};

function Supplier({item,href}:{item:SpecSupplier;href:Reader['href']}){
  const name=<>{item.name} <small>{item.code}{item.kind==='text'&&item.listed_as&&'（母公司 '+item.listed_as+'）'}</small>
    {item.taiwan&&<span className="rs-sr">台廠</span>}</>;
  return item.kind==='company'?<Link className="rs-spec-chip" data-taiwan={item.taiwan} href={href(item.id)}>{name}</Link>:
    <span className="rs-spec-chip" data-taiwan={item.taiwan}>{name}</span>;
}

function StepDetail({step,nodeList,...reader}:Reader&{step:SpecStep;nodeList:boolean}){
  const {diagram,productUrl,href}=reader;
  const nodes=new Map(diagram.nodes.map(node=>[node.id,node]));
  const parts:{part:SpecPart;node:SpecNode}[]=[];
  for(const ref of step.parts){
    const node=nodes.get(ref.node);
    if(!node)continue;
    if(ref.equipment){
      const piece=node.equipment.find(item=>item.id===ref.equipment);
      if(piece)parts.push({part:piece,node});
    }else{
      parts.push({part:node,node});
      if(nodeList)for(const piece of node.equipment)parts.push({part:piece,node});
    }
  }
  return <div className="rs-step-detail" id={'detail-'+step.id} role="region" aria-label={step.label}>
    <h3>{step.label}</h3>
    {step.purpose&&<p>{step.purpose}</p>}
    {parts.length>0&&<p><strong>材料與設備　</strong>{parts.map(({part})=>part.label).join('、')}</p>}
    {(parts.length>0||step.sources.length>0)&&<details><summary>供應商與依據</summary>
      <SourceNotes diagram={diagram} labels={step.sources} productUrl={productUrl}/>
      {parts.map(({part,node},index)=><section key={index} className="rs-step-part">
        <h4>{part.label}</h4>
        {part.note&&<p>{part.note}</p>}
        {part.suppliers.length>0&&<div className="rs-step-suppliers"><small>候選</small>{part.suppliers.map((supplier,i)=>
          <div key={i}><Supplier item={supplier} href={href}/>
            <SourceNotes diagram={diagram} labels={supplier.sources||[]} productUrl={productUrl}/></div>)}</div>}
        {part.status&&<p><StatusBadge status={part.status}/> {part.status.normal_text&&'正常 '+part.status.normal_text+'／當期 '+part.status.current_text+'。'}{part.status.summary}</p>}
        <SourceNotes diagram={diagram} labels={[...part.sources,...(part.status?.sources||[])]
          .filter(label=>!part.suppliers.some(supplier=>supplier.sources?.includes(label)))} productUrl={productUrl}/>
        {part.gaps.map(gap=><p className="rs-spec-gap" key={gap}>{gap}</p>)}
        {part===node&&<>
          {node.ref&&<Link href={href(node.ref.id)}>看「{node.ref.name}」研究</Link>}
          {node.feeds.length>0&&<p>供給 → {node.feeds.map(id=>nodes.get(id)?.label||id).join('、')}</p>}
        </>}
      </section>)}
    </details>}
  </div>;
}

function guideFor(diagram:SpecDiagram):SpecGuide{
  // Previously exported snapshots predate the guide projection.
  return diagram.process_guide||{node_list:true,default:null,phases:diagram.stages.map(stage=>({...stage,
    steps:diagram.nodes.filter(node=>node.stage===stage.id).map(node=>({
      id:node.id,label:node.label,purpose:'',parts:[{node:node.id}],sources:[],
    }))}))};
}

export function ProductProcess({name,...reader}:Reader&{name:string}){
  const {diagram,productUrl}=reader;
  const params=useSearchParams(),router=useRouter();
  const guide=guideFor(diagram);
  const steps=guide.phases.flatMap(phase=>phase.steps);
  const node=params.get('node');
  const related=node&&steps.find(step=>step.parts.some(ref=>ref.node===node));
  const requested=params.get('step')??(node?(related?related.id:null):guide.default);
  const selected=steps.find(step=>step.id===requested);
  // A node URL from an older reader can name material outside the curated operations.
  const extra=node&&!related&&!params.has('step')?diagram.nodes.find(item=>item.id===node):undefined;
  function toggle(step:SpecStep){
    router.push(processHref(productUrl,{step:selected?.id===step.id?'':step.id}),{scroll:false});
  }
  return <section className="rs-spec rs-process" aria-label="製程與供應商">
    <Link href={productUrl}>← 返回{name}摘要</Link>
    <SpecDate date={diagram.as_of}/>
    {extra&&<StepDetail step={{id:extra.id,label:extra.label,purpose:'',parts:[{node:extra.id}],sources:[]}} nodeList {...reader}/>}
    {(requested||node)&&!selected&&!extra&&<p role="status">此版本沒有連結指定的工序，可由下方選取。</p>}
    {guide.phases.map(phase=><section className="rs-process-phase" key={phase.id} aria-label={phase.label}>
      <div><h2>{phase.label}</h2>{phase.note&&<small>{phase.note}</small>}</div>
      <div><div className="rs-step-buttons">{phase.steps.map(step=><button key={step.id} type="button"
        aria-expanded={selected?.id===step.id} aria-controls={selected?.id===step.id?'detail-'+step.id:undefined}
        onClick={()=>toggle(step)}>{step.label}</button>)}</div>
        {selected&&phase.steps.some(step=>step.id===selected.id)&&<StepDetail key={selected.id} step={selected} nodeList={guide.node_list} {...reader}/>}
      </div>
    </section>)}
    <details className="rs-process-legend"><summary>圖例</summary><p>越紅越卡。台廠以銅色標示。倍數＝目前交期 ÷ 正常交期。</p><p>候選表示待核對的供應角色，具名交易需另外查證。</p></details>
  </section>;
}
