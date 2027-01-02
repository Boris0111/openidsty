const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');

/** A build folder holding these files, each with its own path as content. */
function build(t,names){
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'segment-files-'));
  t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  for(const name of names){
    fs.mkdirSync(path.dirname(path.join(root,name)),{recursive:true});
    fs.writeFileSync(path.join(root,name),name);
  }
  return root;
}
const listing=root=>fs.readdirSync(root,{recursive:true,withFileTypes:true}).filter(entry=>entry.isFile())
  .map(entry=>path.relative(root,path.join(entry.parentPath,entry.name)).split(path.sep).join('/')).sort();
const load=()=>import('../scripts/segment-files.mjs');

test('files a Windows export nests get the names the browser requests',async t=>{
  const {flattenSegmentFiles}=await load();
  const root=build(t,['events/__next.events/__PAGE__.txt','events/__next._tree.txt','themes/__next.themes/__PAGE__.txt',
    'themes/hbm4/__next.themes/$d$id/__PAGE__.txt','themes/hbm4/__next.themes/$d$id.txt','events.html']);
  assert.equal(flattenSegmentFiles(root),4);
  assert.deepEqual(listing(root),['events.html','events/__next._tree.txt','events/__next.events.__PAGE__.txt','themes/__next.themes.__PAGE__.txt',
    'themes/hbm4/__next.themes.$d$id.__PAGE__.txt','themes/hbm4/__next.themes.$d$id.txt'].sort());
  assert.equal(fs.readFileSync(path.join(root,'themes/hbm4/__next.themes.$d$id.__PAGE__.txt'),'utf8'),'themes/hbm4/__next.themes/$d$id/__PAGE__.txt');
  assert.deepEqual(fs.readdirSync(path.join(root,'events')).sort(),['__next._tree.txt','__next.events.__PAGE__.txt']);
  assert.equal(flattenSegmentFiles(root),0);
});

test('an output that already has the right names stays as it is',async t=>{
  const {flattenSegmentFiles}=await load();
  const names=['__next.__PAGE__.txt','events/__next.events.__PAGE__.txt','_next/static/chunks/a.js','snapshot/r/v2/atlas.json'].sort();
  const root=build(t,names);
  assert.equal(flattenSegmentFiles(root),0);
  assert.deepEqual(listing(root),names);
});

test('an unknown file or a name already in use stops the build before anything moves',async t=>{
  const {flattenSegmentFiles}=await load();
  const unknown=['events/__next.events/__PAGE__.txt','next/__next.next/__PAGE__.json'];
  let root=build(t,unknown);
  assert.throws(()=>flattenSegmentFiles(root),/next\/__next\.next\/__PAGE__\.json/);
  assert.deepEqual(listing(root),unknown);
  const taken=['events/__next.events.__PAGE__.txt','events/__next.events/__PAGE__.txt'];
  root=build(t,taken);
  assert.throws(()=>flattenSegmentFiles(root),/already used: events\/__next\.events\.__PAGE__\.txt/);
  assert.deepEqual(listing(root),taken);
});
