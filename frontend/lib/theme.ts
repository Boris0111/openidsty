import type {Core,StylesheetJson} from 'cytoscape';

// Canvas cannot use CSS variables. Charts read the same tokens the pages use (app/tokens.css) and restyle when
// the reader's colour scheme changes, without rebuilding the graph.
const tokens=['bg','zone','card','ink','mut','link','brand','alert','focus','st','line'] as const;
export type Token=typeof tokens[number];
export type ThemeColors=Record<Token,string>;

export function themeColors():ThemeColors{
  const style=getComputedStyle(document.documentElement);
  return Object.fromEntries(tokens.map(name=>[name,style.getPropertyValue('--'+name).trim()])) as ThemeColors;
}

const systemFont='PingFang TC, Microsoft JhengHei, sans-serif',webFont='Inter Variable, Noto Sans TC Variable, '+systemFont;

type Stylesheet=(colors:ThemeColors,font:string)=>StylesheetJson;
/** The style to create a graph with: node sizes must be known before its first layout and fit. */
export const initialStyle=(stylesheet:Stylesheet)=>stylesheet(themeColors(),systemFont);

/** Keep a graph's colours and typeface in step with the page. Returns the function that stops listening. */
export function followTheme(cy:Core,labels:string[],stylesheet:Stylesheet,restyled?:()=>void){
  let font=systemFont,live=true;
  const apply=()=>{if(live){(cy.style() as unknown as {fromJson:(json:StylesheetJson)=>{update:()=>void}}).fromJson(stylesheet(themeColors(),font)).update();restyled?.()}};
  const scheme=window.matchMedia('(prefers-color-scheme: dark)');
  scheme.addEventListener('change',apply);
  // Canvas text does not wait for web fonts: draw with system fonts first, then switch once these labels can be drawn.
  void document.fonts?.load('600 16px "Inter Variable","Noto Sans TC Variable"',labels.join('')).then(faces=>{if(faces.length){font=webFont;apply()}},()=>{});
  return ()=>{live=false;scheme.removeEventListener('change',apply)};
}

/** One definition per relation for both the graph and its legend: kinds differ in dash and line ends, not only colour. */
type EdgeLine={color:'st'|'link'|'alert';width:number;dash?:number[];start?:EdgeEnd;end?:EdgeEnd};
type EdgeEnd='triangle'|'hollow'|'vee'|'circle'|'tee';
const feedback:EdgeLine={color:'alert',width:2,dash:[10,4,2,4],end:'hollow'};
export const edgeLines:Record<string,EdgeLine>={
  supply:{color:'st',width:1.8,end:'triangle'},
  unreviewed:{color:'st',width:1.8,dash:[2,4],end:'vee'},
  'named-supply':{color:'link',width:3,end:'triangle'},
  'segment-supply':{color:'st',width:1.8,end:'vee'},
  capability:{color:'link',width:2.4,dash:[9,5],end:'triangle'},
  classification:{color:'st',width:1.8,dash:[2,4]},
  partnership:{color:'st',width:1.8,start:'circle',end:'circle'},
  competition:{color:'st',width:1.8,dash:[5,4],start:'tee',end:'tee'},
  'demand-feedback':feedback,'segment-feedback':feedback
};

export function edgeStyles(colors:ThemeColors):StylesheetJson{
  const shape=(end?:EdgeEnd)=>end==='hollow'?'triangle':end||'none';
  return Object.entries(edgeLines).map(([kind,line])=>({selector:`edge[kind="${kind}"]`,style:{
    width:line.width,'line-color':colors[line.color],'line-style':line.dash?'dashed':'solid','line-dash-pattern':line.dash||[6,3],
    'source-arrow-color':colors[line.color],'source-arrow-shape':shape(line.start),
    'target-arrow-color':colors[line.color],'target-arrow-shape':shape(line.end),'target-arrow-fill':line.end==='hollow'?'hollow':'filled'
  }} as StylesheetJson[number]));
}
