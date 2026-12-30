import Link from 'next/link';

/** Official and reported events and the separate rumor watch share one 事件 entry, kept as distinct tabs. */
export function EventTabs({current,official='/events',rumors='/next?view=observations',open}:{current:'official'|'rumors';official?:string;rumors?:string;open?:(tab:'official'|'rumors')=>void}){
  // With `open`, a plain click or Enter is handled by the page; a new tab or window still follows the link.
  const follow=(tab:'official'|'rumors')=>open&&((event:{preventDefault:()=>void})=>{event.preventDefault();open(tab)});
  return <nav className="event-tabs" aria-label="事件類型"><Link href={official} onNavigate={follow('official')} aria-current={current==='official'?'page':undefined}>官方與報導</Link><Link href={rumors} onNavigate={follow('rumors')} aria-current={current==='rumors'?'page':undefined}>傳聞觀察</Link></nav>;
}
