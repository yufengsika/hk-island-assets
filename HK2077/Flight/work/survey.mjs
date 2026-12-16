import {gunzipSync} from 'node:zlib';
const origin='https://yufengsika.github.io/hk-island-assets/';
async function get(p,headersOnly=false){
 const res=await fetch(origin+p,{method:headersOnly?'HEAD':'GET',signal:AbortSignal.timeout(90000),headers:{Origin:'https://htmlpreview.github.io'}});
 if(!res.ok)throw Error(p+' '+res.status);
 const buf=headersOnly?null:Buffer.from(await res.arrayBuffer());
 console.log('[base]',p,buf?.length||res.headers.get('content-length'),res.headers.get('access-control-allow-origin'),res.headers.get('content-type'));
 return buf
}
const [index,interior]=await Promise.all(['models/index.json','geo/interior.json'].map(async p=>JSON.parse(await get(p))));
console.log('[index]',Object.keys(index),Object.fromEntries(Object.entries(index).map(([k,o])=>[k,o.src])));
const pack=['central','island','facades','avenue','skyline','flora','roads','interior',...new Set(Object.values(interior.rooms||{}).map(r=>r.pack).filter(Boolean))];
const all=['tex/sources.json','models/day.hdr','harbour.woff2','tex/hkSky.hdr','models/Ching_v1.2.glb','models/Commuters_v1.1.glb','models/Office_28_v1.3.glb','models/Pier7_v1.3.glb','geo/roads.json','geo/avenue.json','geo/coast.json','geo/footprints.json',...['taxi','traffic','vendor'].map(k=>index[k].src)];
for(const p of all)await get(p,true).catch(e=>console.log('[missing]',e.message));
for(const id of [...new Set(pack)]){
 let src=await get('geo/'+id+'.bin.gz');if(src[0]===31)src=gunzipSync(src);
 const doc=JSON.parse(src.subarray(4,4+src.readUInt32LE(0)).toString('utf8').replace(/\0+$/,''));
 let lo=[Infinity,Infinity,Infinity],hi=lo.map(v=>-v),faces=0,west=[],high=[],near=[],headers=[];
 for(const i of doc.objs){
  if(i.native||i.blenderOnly)continue;
  const x=(i.max[0]+i.min[0])*.5,y=(i.max[1]+i.min[1])*.5;
  faces+=i.nf;
  for(let j=0;j<3;j++){lo[j]=Math.min(lo[j],i.min[j]);hi[j]=Math.max(hi[j],i.max[j])}
  const d=[i.name,...i.min.map(Math.round),...i.max.map(Math.round)];
  if(y>1470&&y<2660&&x>=-500&&x<1150)west.push(d);
  if(i.max[2]>348)high.push(d);
  if(i.min[0]<40&&i.max[0]>-90&&i.min[1]<14&&i.max[1]>-140&&i.max[2]>95)near.push(d);
  if(headers.length<2)headers.push(d);
 }
 console.log('[atlas]',id,JSON.stringify({lo,hi,faces,west:west.length,heads:headers,sample:west.slice(0,3),tall:high.slice(0,5),near:near.slice(0,5)}));
}
