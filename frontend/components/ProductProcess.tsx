'use client';

import Link from 'next/link';
import {useRouter, useSearchParams} from 'next/navigation';
import {useEffect, useRef} from 'react';
import type {SpecDiagram, SpecGuide, SpecNode, SpecPart, SpecStep, SpecSupplier} from '@/lib/research-api';
import {processHref, SourceNotes, SpecDate, StatusBadge} from './ProductSpecDiagram';

type Reader = {diagram: SpecDiagram; productUrl: string; href: (id: string) => string};
type Entry = {part: SpecPart; node: SpecNode};

function Supplier({item, href}: {item: SpecSupplier; href: Reader['href']}) {
  const name = <>{item.name} <small>{item.code}{item.kind === 'text' && item.listed_as && '（母公司 ' + item.listed_as + '）'}</small>
    {item.taiwan && <span className="rs-sr">台廠</span>}</>;
  return item.kind === 'company'
    ? <Link className="rs-spec-chip" data-taiwan={item.taiwan} href={href(item.id)}>{name}</Link>
    : <span className="rs-spec-chip" data-taiwan={item.taiwan}>{name}</span>;
}

function stepParts(step: SpecStep, nodes: SpecNode[], nodeList: boolean) {
  const parts: Entry[] = [];
  for (const ref of step.parts) {
    const node = nodes.find(item => item.id === ref.node);
    if (!node) continue;
    if (ref.equipment) {
      const part = node.equipment.find(item => item.id === ref.equipment);
      if (part) parts.push({part, node});
    } else {
      parts.push({part: node, node});
      if (nodeList) for (const part of node.equipment) parts.push({part, node});
    }
  }
  return parts;
}

function groupNote(notes: Map<string, Set<string>>, text: string, subject: string) {
  const subjects = notes.get(text) || new Set<string>();
  subjects.add(subject);
  notes.set(text, subjects);
}

function StepDetail({step, nodeList, diagram, productUrl, href}: Reader & {step: SpecStep; nodeList: boolean}) {
  const entries = stepParts(step, diagram.nodes, nodeList);
  const sources = new Map<string, Set<string>>();
  const notes = new Map<string, Set<string>>();
  const gaps = new Map<string, Set<string>>();
  for (const label of step.sources) groupNote(sources, label, step.label);
  for (const {part} of entries) {
    for (const label of part.sources) groupNote(sources, label, part.label);
    for (const label of part.status?.sources || []) groupNote(sources, label, part.label + '的供應狀態');
    for (const supplier of part.suppliers) {
      for (const label of supplier.sources || []) groupNote(sources, label, part.label + '／' + supplier.name);
    }
    if (part.note) groupNote(notes, part.note, part.label);
    if (part.status) {
      const {normal_text, current_text, summary} = part.status;
      groupNote(notes, [normal_text && '正常 ' + normal_text + '／當期 ' + current_text, summary].filter(Boolean).join('。'), part.label);
    }
    for (const gap of part.gaps) groupNote(gaps, gap, part.label);
  }
  const linked = entries.filter(({part, node}) => part === node && (node.ref || node.feeds.length));
  // Old releases can use the selected node itself as the parent of several pieces of equipment.
  const rows = entries.filter(({part}) => part.label !== step.label || part.suppliers.length || part.status);
  function renderRows(items: Entry[]) {
    return <dl className="rs-part-rows">{items.map(({part, node}) =>
      <div key={node.id + ':' + part.label}>
        <dt>{part.label}{part.status && <StatusBadge status={part.status}/>}</dt>
        <dd>{part.suppliers.length ? part.suppliers.map((supplier, index) =>
          <Supplier key={index} item={supplier} href={href}/>) : '尚無候選資料'}</dd>
      </div>)}</dl>;
  }
  return <article className="rs-step-detail" id={'detail-' + step.id} aria-label={step.label}>
    <h2 tabIndex={-1}>{step.label}</h2>
    {step.purpose && <p className="rs-step-purpose">{step.purpose}</p>}
    {rows.length > 0 && <section aria-label="材料設備與候選供應商">
      <div className="rs-parts-head" aria-hidden="true"><span>材料與設備</span><span>候選供應商</span></div>
      {renderRows(rows.slice(0, 3))}
      {rows.length > 3 && <details><summary>其餘 {rows.length - 3} 項材料與設備</summary>{renderRows(rows.slice(3))}</details>}
    </section>}
    {(sources.size + notes.size + gaps.size + linked.length > 0) && <details className="rs-step-notes">
      <summary>來源與註記</summary>
      {sources.size > 0 && <section><h3>資料來源</h3>{Array.from(sources, ([label, subjects]) =>
        <SourceNotes key={label} diagram={diagram} labels={[label]} productUrl={productUrl} scope={[...subjects].join('、')} expanded/>)}</section>}
      {([[notes, '補充說明'], [gaps, '待核對']] as const).map(([items, title]) => items.size > 0 &&
        <section key={title}><h3>{title}</h3><dl className="rs-note-list">{Array.from(items, ([text, subjects]) =>
          <div key={text}><dt>{[...subjects].join('、')}</dt><dd>{text}</dd></div>)}</dl></section>)}
      {linked.length > 0 && <section><h3>材料流向</h3><dl className="rs-note-list">{linked.map(({node}) =>
        <div key={node.id}><dt>{node.label}</dt><dd>
          {node.feeds.length > 0 && '供給 ' + node.feeds.map(id => diagram.nodes.find(item => item.id === id)?.label || id).join('、')}
          {node.ref && <> <Link href={href(node.ref.id)}>看「{node.ref.name}」研究</Link></>}
        </dd></div>)}</dl></section>}
    </details>}
  </article>;
}

function guideFor(diagram: SpecDiagram): SpecGuide {
  // Snapshots published before the guide projection can still be read by node.
  return diagram.process_guide || {node_list: true, default: null, phases: diagram.stages.map(stage => ({...stage,
    steps: diagram.nodes.filter(node => node.stage === stage.id).map(node => ({
      id: node.id, label: node.label, purpose: '', parts: [{node: node.id}], sources: [],
    }))}))};
}

export function ProductProcess(reader: Reader) {
  const {diagram, productUrl} = reader;
  const params = useSearchParams(), router = useRouter();
  const guide = guideFor(diagram);
  const steps = guide.phases.flatMap(phase => phase.steps);
  const stepId = params.get('step');
  const direct = steps.find(step => step.id === stepId);
  // A shared step from a node-list release may now refer to a node in a curated operation.
  const node = direct ? null : stepId ?? params.get('node');
  const related = node ? steps.find(step => step.parts.some(ref => ref.node === node)) : null;
  const requested = direct?.id ?? related?.id ?? stepId ?? (node ? null : guide.default);
  const index = steps.findIndex(step => step.id === requested);
  const phase = guide.phases.find(group => group.steps.some(step => step.id === requested));
  const extra = node && !related ? diagram.nodes.find(item => item.id === node) : undefined;
  const selected = steps[index] || (extra ? {id: extra.id, label: extra.label, purpose: '', parts: [{node: extra.id}], sources: []} : null);
  const unit = guide.node_list ? '項目' : '工序';
  const previous = steps[index - 1], next = index >= 0 ? steps[index + 1] : undefined;
  const directory = useRef<HTMLDetailsElement>(null);
  const directoryButton = useRef<HTMLElement>(null);
  const navigating = useRef(false);
  useEffect(() => {
    if (navigating.current && selected) {
      const heading = document.getElementById('detail-' + selected.id)?.querySelector('h2');
      heading?.focus({preventScroll: true});
      heading?.scrollIntoView({block: 'nearest'});
      navigating.current = false;
    }
    if (directory.current) directory.current.open = !selected;
  }, [selected?.id]);
  function selectStep(id: string) {
    if (directory.current) directory.current.open = false;
    directoryButton.current?.focus({preventScroll: true});
    if (selected?.id !== id) {
      navigating.current = true;
      router.push(processHref(productUrl, {step: id}), {scroll: false});
    }
  }
  return <section className="rs-spec rs-process" aria-label="製程與供應商">
    <div className="rs-reader-toolbar">
      <details className="rs-process-directory" ref={directory} open={!selected}>
        <summary ref={directoryButton}>全部{unit}</summary>
        {guide.phases.map(group => <section key={group.id} className="rs-process-phase" aria-label={group.label}>
          <h3>{group.label}{group.note && <small>{group.note}</small>}</h3>
          <div className="rs-step-buttons">{group.steps.map(step =>
            <button key={step.id} type="button" aria-current={selected?.id === step.id ? 'step' : undefined}
              onClick={() => selectStep(step.id)}>{step.label}</button>)}</div>
        </section>)}
      </details>
      {selected && phase && <span className="rs-step-place">{phase.label}{phase.note && '（' + phase.note + '）'}　{index + 1} / {steps.length}</span>}
    </div>
    {(requested || node) && !selected && <p role="status">這個版本沒有指定的{unit}，請從目錄選取。</p>}
    {selected && <StepDetail key={selected.id} step={selected} nodeList={guide.node_list || Boolean(extra)} {...reader}/>}
    {(previous || next) && <nav className="rs-step-paging" aria-label={unit + '導覽'}>
      {previous && <Link href={processHref(productUrl, {step: previous.id})} scroll={false} onNavigate={() => {navigating.current = true;}}>上一項 <strong>{previous.label}</strong></Link>}
      {next && <Link rel="next" href={processHref(productUrl, {step: next.id})} scroll={false} onNavigate={() => {navigating.current = true;}}>下一項 <strong>{next.label}</strong></Link>}
    </nav>}
    <div className="rs-reader-foot"><SpecDate date={diagram.as_of}/>
      <details className="rs-process-legend"><summary>圖例</summary><p>越紅越卡。台廠以銅色標示。倍數＝目前交期 ÷ 正常交期。</p></details></div>
  </section>;
}
