import Link from 'next/link';

/**
 * A company and what it does here, drawn as one button wherever companies are listed.
 * It stays a link underneath: opening a new tab, copying the address and Back all keep working.
 */
export function CompanyButton({href,name,tickers=[],role,onSelect}:{href:string;name:string;tickers?:string[];role?:string|null;onSelect?:()=>void}){
  const label=<><strong>{name}</strong>{tickers.length>0&&<small>{tickers.join('、')}</small>}{role&&<span>{role}</span>}</>;
  return onSelect?<button type="button" className="company-button" onClick={onSelect}>{label}</button>:<Link className="company-button" href={href}>{label}</Link>;
}
