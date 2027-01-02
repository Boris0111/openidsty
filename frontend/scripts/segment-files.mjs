// Next names a page's prefetch files /events/__next.events.__PAGE__.txt and the browser asks for that name. On Windows its
// export leaves the path's backslashes in, so the file lands in a folder: events/__next.events/__PAGE__.txt
// (vercel/next.js#85374). Nothing to move on Linux, or once Next fixes it.
import {existsSync,readdirSync,renameSync,rmSync} from 'node:fs';
import path from 'node:path';

const relative=(root,file)=>path.relative(root,file).split(path.sep).join('/');

function files(folder){
  return readdirSync(folder,{withFileTypes:true}).flatMap(entry=>{
    const full=path.join(folder,entry.name);
    return entry.isDirectory()?files(full):[full];
  });
}

function segmentFolders(folder){
  return readdirSync(folder,{withFileTypes:true}).filter(entry=>entry.isDirectory()).flatMap(entry=>{
    const full=path.join(folder,entry.name);
    return entry.name.startsWith('__next.')?[full]:segmentFolders(full);
  });
}

/** Move every prefetch file out of its __next.* folder to the dotted name; returns how many moved. Checks all before moving any. */
export function flattenSegmentFiles(root){
  const folders=segmentFolders(root),moves=[],targets=new Set();
  for(const folder of folders)for(const file of files(folder)){
    const target=path.join(path.dirname(folder),relative(path.dirname(folder),file).replaceAll('/','.'));
    if(!file.endsWith('.txt'))throw new Error(`Unexpected file in a prefetch folder: ${relative(root,file)}`);
    if(existsSync(target)||targets.has(target))throw new Error(`Prefetch file name is already used: ${relative(root,target)}`);
    targets.add(target);moves.push([file,target]);
  }
  for(const [file,target] of moves)renameSync(file,target);
  for(const folder of folders)rmSync(folder,{recursive:true});
  return moves.length;
}
