// Every file the reader can reach must exist inside the snapshot, or the public site would show gaps.
import {existsSync,readFileSync,readdirSync} from 'node:fs';
import path from 'node:path';

// Single files a reader page always requests; a snapshot exported before a page existed lacks its file.
const REQUIRED=['v2/atlas.json'];

function jsonFiles(root){
  return readdirSync(root,{withFileTypes:true}).flatMap(entry=>entry.isDirectory()?jsonFiles(path.join(root,entry.name)):entry.name.endsWith('.json')?[path.join(root,entry.name)]:[]);
}

export function missingReferences(snapshot){
  const has=relative=>existsSync(path.join(snapshot,relative)),missing=REQUIRED.filter(relative=>!has(relative));
  for(const file of jsonFiles(snapshot)){
    const text=readFileSync(file,'utf8'),where=path.relative(snapshot,file).split(path.sep).join('/');
    for(const [,asset] of text.matchAll(/"\/snapshot\/[0-9a-f-]{36}\/(assets\/[0-9a-f]{64}\.[a-z]+)"/g))if(!has(asset))missing.push(`${where}: ${asset}`);
    if(where.startsWith('v2/')&&!where.startsWith('v2/documents/'))
      for(const [,document,revision] of text.matchAll(/"document_id":"([^"]+)","revision_id":"([^"]+)"/g))if(!has(`v2/documents/${document}/${revision}.json`))missing.push(`${where}: document ${document}/${revision}`);
    if(where.startsWith('legacy/'))for(const [,document] of text.matchAll(/"document-id":"([^"]+)"/g))if(!has(`legacy/technical-documents/${document}.json`))missing.push(`${where}: technical document ${document}`);
  }
  return [...new Set(missing)];
}
