import {edgeLines} from '@/lib/theme';

const ends={triangle:'M33 1 43 6 33 11Z',hollow:'M33 1 43 6 33 11Z',vee:'M33 1 43 6 33 11',circle:'M35 6a4 4 0 1 0 8 0 4 4 0 1 0-8 0',tee:'M42 1V11'};

/** The line a relation is drawn with, for legends beside a graph. The name next to it carries the meaning. */
export function EdgeSample({kind}:{kind:string}){
  const line=edgeLines[kind]||edgeLines.supply,color=`var(--${line.color})`;
  const cap=(end?:keyof typeof ends)=>end&&<path d={ends[end]} fill={end==='hollow'?'var(--bg)':end==='vee'||end==='tee'?'none':color} strokeWidth="2"/>;
  return <svg className="edge-sample" viewBox="0 0 44 12" width="44" height="12" aria-hidden="true" stroke={color}>
    <path d={line.start?'M2 6H42':'M1 6H35'} fill="none" strokeWidth={line.width} strokeDasharray={line.dash?.join(' ')}/>
    {line.start&&<g transform="matrix(-1 0 0 1 44 0)">{cap(line.start)}</g>}{cap(line.end)}
  </svg>;
}
