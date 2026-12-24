/** Where a research object is read. Products have no page of their own: they open as an entry of the supply-chain overview. */
export function researchUrl(id:string,query:Record<string,string|undefined|null>={}){
  const {index,...rest}=query,product=id.startsWith('product-');
  const params=new URLSearchParams(product?{entry:id}:{focus:id});
  // The overview has no way back to a directory, so only object pages remember one.
  for(const [key,value] of Object.entries(product?rest:{...rest,index}))if(value)params.set(key,value);
  // Next scrolls after a navigation, in the static build even with scroll={false}; the anchor makes it land on the entry too.
  return '/next?'+params+(product?'#entry-'+encodeURIComponent(id):'');
}

// Only the existing map's bounded selection is allowed as a return location.
export function mapReturn(value:string|null):string|undefined{
  if(!value||!value.startsWith('/?')||value.length>600)return;
  const url=new URL(value,'https://industryflow.invalid');
  if(url.origin!=='https://industryflow.invalid'||url.pathname!=='/')return;
  const layer=url.searchParams.get('layer'),segment=url.searchParams.get('segment'),relation=url.searchParams.get('relation');
  if(!layer||!['ai-server','semiconductor'].includes(layer)||!segment||!/^[-a-z0-9]{1,100}$/.test(segment))return;
  const query=new URLSearchParams({layer,segment});
  if(relation&&/^[-a-z0-9]{1,200}$/.test(relation))query.set('relation',relation);
  return '/?'+query;
}

// Rebuild a directory URL instead of accepting an arbitrary redirect destination.
export function directoryReturn(value:string|null,release?:string,from?:string):string|undefined{
  if(!value||!value.startsWith('/next?')||value.length>2400)return;
  const params=new URL(value,'https://industryflow.invalid').searchParams;
  const view=params.get('view');
  if(!view||!['segments','applications','roles','products','companies','themes','concepts'].includes(view))return;
  const result=new URLSearchParams({view,...(release?{release_id:release}:{}),...(from?{from}:{})});
  for(const key of ['market','role','category','cursor']){const item=params.get(key);if(item&&item.length<=1024)result.set(key,item)}
  return '/next?'+result;
}
