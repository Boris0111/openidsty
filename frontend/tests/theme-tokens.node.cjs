// Colours live in app/tokens.css only, and every pairing the pages use stays readable in both colour schemes.
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.join(__dirname,'..');

// CSS named colours; transparent, currentColor and inherit are not colours of their own.
const named='aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen'.split(' ').join('|');
const functions='(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark)\\(';
const properties='(?:color|background(?:-color|-image)?|border(?:-[a-z]+)*|outline(?:-color)?|fill|stroke|stop-color|flood-color|box-shadow|text-shadow|text-decoration(?:-color)?|caret-color|accent-color|column-rule(?:-color)?|scrollbar-color|filter)';
const hex=/#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![\w-])/gi;

function colours(text,file){
  const css=file.endsWith('.css'),found=[];
  const body=text.replace(/\/\*[\s\S]*?\*\//g,'').replace(css?/$^/:/(^|[^:])\/\/.*$/gm,'$1');
  // In TSX a hex-like "#abc" may be a link target or a selector, so only quoted values that are nothing but a colour count.
  found.push(...(css?body.match(hex)||[]:[...body.matchAll(/['"`]\s*(#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4}))\s*['"`]/gi)].map(match=>match[1])));
  found.push(...(body.match(new RegExp('(?<![\\w-])'+functions,css?'gi':'g'))||[]).filter(value=>css||!/^(?:lab|color)\($/.test(value)));
  if(css)found.push(...[...body.matchAll(new RegExp('(?<![\\w-])(?:'+properties+'|--[\\w-]+)\\s*:[^;{}]*?(?<![\\w-])('+named+')(?![\\w-])','gi'))].map(match=>match[1]));
  else found.push(...[...body.matchAll(new RegExp('(?:color|fill|stroke|background|border)[\\w-]*[\'"]?\\s*[:=]\\s*\\{?[\'"]('+named+')[\'"]','gi'))].map(match=>match[1]));
  return found;
}
function sources(directory){
  return fs.readdirSync(directory,{withFileTypes:true}).flatMap(entry=>{
    const full=path.join(directory,entry.name);
    return entry.isDirectory()?sources(full):/\.(?:css|tsx?|mjs|js)$/.test(entry.name)?[full]:[];
  });
}

test('colour values appear only in app/tokens.css',()=>{
  const files=['app','components','lib','public-app'].map(name=>path.join(root,name)).filter(fs.existsSync).flatMap(sources);
  assert.ok(files.length>40);
  const offenders=files.filter(file=>path.relative(root,file)!==path.join('app','tokens.css')).flatMap(file=>colours(fs.readFileSync(file,'utf8'),file).map(value=>path.relative(root,file)+': '+value));
  assert.deepEqual(offenders,[]);
});

test('the colour scan recognises each way of writing one',()=>{
  for(const line of ['a{color:#fff}','a{background:#12345678}','a{color:rgb(1 2 3)}','a{border:1px solid white}','a{background:linear-gradient(red,var(--bg))}','a{--x:hsla(1,2%,3%,.4)}','a{color:color-mix(in srgb,var(--ink),var(--bg))}'])assert.equal(colours(line,'x.css').length,1,line);
  for(const line of ["const c='#2563EB';",'<path stroke="#fff"/>','<path fill="white"/>',"({color:'red'})","({background:'rgba(0,0,0,.1)'})"])assert.equal(colours(line,'x.tsx').length,1,line);
  for(const line of ['a{color:var(--ink);white-space:nowrap}','.red{display:none}','/* #fff */a{color:inherit;border-color:transparent}'])assert.equal(colours(line,'x.css').length,0,line);
  for(const line of ["href='#main'","// was #fff","<a href={'#claim-'+id}/>"])assert.equal(colours(line,'x.tsx').length,0,line);
});

const tokens=fs.readFileSync(path.join(root,'app/tokens.css'),'utf8').replace(/\/\*[\s\S]*?\*\//g,'');
const declared=text=>Object.fromEntries([...text.matchAll(/--([\w-]+)\s*:\s*(#[0-9a-f]{6}(?:[0-9a-f]{2})?)\s*[;}]/gi)].map(match=>[match[1],match[2]]));
const split=tokens.search(/@media\s*\(prefers-color-scheme:\s*dark\)/);
const schemes={light:declared(tokens.slice(0,split)),dark:declared(tokens.slice(split))};
function contrast(a,b){
  const luminance=value=>{const [r,g,blue]=[1,3,5].map(at=>parseInt(value.slice(at,at+2),16)/255).map(channel=>channel<=.04045?channel/12.92:((channel+.055)/1.055)**2.4);return .2126*r+.7152*g+.0722*blue};
  const [high,low]=[luminance(a),luminance(b)].sort((x,y)=>y-x);return (high+.05)/(low+.05);
}

test('both colour schemes define the same tokens',()=>{
  assert.ok(split>0);assert.ok(Object.keys(schemes.light).length>=10);
  assert.deepEqual(Object.keys(schemes.dark).sort(),Object.keys(schemes.light).sort());
  // Form controls and scrollbars follow the scheme only when the page declares it supports both.
  assert.match(tokens.slice(0,split),/[{;]\s*color-scheme:\s*light dark\s*;/);
});

for(const [scheme,value] of Object.entries(schemes))test(`${scheme} text reaches 4.5:1 and borders that carry state reach 3:1`,()=>{
  const pairs=[...['ink','mut','link','alert'].flatMap(text=>['bg','zone','card'].map(ground=>[text,ground,4.5])),['on-brand','brand',4.5],['bg','ink',4.5],...['st','focus'].flatMap(line=>['bg','zone','card'].map(ground=>[line,ground,3]))];
  for(const [front,ground,least] of pairs){const ratio=contrast(value[front],value[ground]);assert.ok(ratio>=least,`--${front} on --${ground}: ${ratio.toFixed(2)}`)}
});
