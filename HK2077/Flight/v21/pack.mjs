import {decode} from '../src/codec.mjs';
// Only district additions. The original game supplies Central, IFC, the shoreline, ferry, sky and avatar.
import {adjustD} from './igc.mjs';
import {elementCut} from './elements.mjs';
import {additions} from './parts.mjs';
const cuts={core:0,slab:0,eastBay:0},rigs=new Map();
const rigPattern=/^(HK\.05\.Gondola\.\d+|HK\.06\.Line_(?:East|West)\.Unit\d+|HK\.07\.Train\.\d+|VH\.08\.Train\.Car_\d+|VH\.10\.Express\.Car_\d+|WK\.03\.(?:Taxi|Cargo)\.[ABC]|WK\.01\.Line09\.(?:Eastbound|Inbound|Local\.Coach)\.\d+|WK\.01\.SouthExpress\.Car)(?:\.|$)/;
import fs from 'node:fs';
import path from 'node:path';
import {gzipSync,gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {strict as assert} from 'node:assert';
const base=path.resolve('HK2077'),out=path.join(base,'Flight','data_v2.1');
fs.mkdirSync(out,{recursive:true});
const sha=b=>createHash('sha256').update(b).digest('hex'),pad=x=>String(x).padStart(2,'0');
const manifest={version:'2.1',origin:[834450,816250,0],units:'metre',axes:'East, mPD, -North',materials:[],files:[],cameras:[],counts:{originals:0,visible:0,meshes:0,objects:0},sources:{}};
const counts=manifest.counts,cells=new Map(),details=new Map(),anchors=new Set();
const keyOf=(x,y,z,step)=>[Math.floor(x/step),Math.floor(y/step),Math.floor(z/step)];
const ri32=b=>new Int32Array(b.buffer,b.byteOffset,b.byteLength>>2);
function cell(region,id,alpha,range,instances){
 const key=region+'/'+id+'/'+Number(alpha);
 let c=cells.get(key);
 if(!c){c={region,id,alpha,range,instances,v:[],t:[],lo:[Infinity,Infinity,Infinity],hi:[-Infinity,-Infinity,-Infinity],lut:new Map()};cells.set(key,c)}
 return c;
}
const bounding=(c,x,y,z)=>{c.lo[0]=Math.min(c.lo[0],x);c.lo[1]=Math.min(c.lo[1],y);c.lo[2]=Math.min(c.lo[2],z);c.hi[0]=Math.max(c.hi[0],x);c.hi[1]=Math.max(c.hi[1],y);c.hi[2]=Math.max(c.hi[2],z)};
function face(c,v,i,m){
 let n=c.lut.get(i);
 if(n===undefined){
  n=c.v.length/4;c.lut.set(i,n);c.v.push(v[i],v[i+1],v[i+2],m);bounding(c,v[i],v[i+1],v[i+2]);
 }
 c.t.push(n);
}
const tierNames=['sky','city','near','local'],tiers=[11800,3500,950,205],step=[800,352,172,80];
function compile(which){
 const file='HK2077_'+which+'_v2.0.glb',b=fs.readFileSync(path.join(base,'Models',file));
 assert.equal(b.toString('ascii',0,4),'glTF');assert.equal(b.readUInt32LE(8),b.length);
 manifest.sources[file]=sha(b);
 const n=b.readUInt32LE(12),g=JSON.parse(b.toString('utf8',20,n+20)),ofs=n+28;
 function data(idx){
   const a=g.accessors[idx],vw=g.bufferViews[a.bufferView],Type=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType];
   assert(!vw.byteStride);return new Type(b.buffer,b.byteOffset+ofs+(vw.byteOffset||0)+(a.byteOffset||0),a.count*(a.type==='VEC3'?3:1));
 }
 const refs=g.meshes.map(()=>[]),m0=manifest.materials.length;
 for(const n of g.nodes)if(n.mesh!=null){refs[n.mesh].push(n);}
 for(const m of g.materials){
   const r=m.pbrMetallicRoughness,e=m.emissiveFactor||[0,0,0],power=m.extensions?.KHR_materials_emissive_strength?.emissiveStrength||1;
   manifest.materials.push([m.name,...r.baseColorFactor,r.metallicFactor,r.roughnessFactor,...e.map(x=>x*power)])
 }
 for(const [mid,mesh] of g.meshes.entries()){
  const name=mesh.name,list=refs[mid];assert(list.length);
  if(/^VH\.08\.(?:Hall|Berth|Ferry|P7)\./.test(name))continue;
  counts.objects+=list.length;counts.meshes++;
  const rig=rigPattern.exec(name)?.[1];
  if(rig)rigs.set(rig,(rigs.get(rig)||0)+1);
  const shared=list.length>1||list[0].rotation||list[0].scale;
  const isTree=name.includes('.Arbor.'),water=/^MAP\.00\.Harbour\.(Tidal|Swell)/.test(name);
  const instances=shared?list.map(node=>[...node.translation,...(node.rotation||[0,0,0,1]),...(node.scale||[1,1,1])]):null;
  const region=/^WK\.01\.ICC\./.test(name)?'icc':/^WK/.test(name)?'west':/^VH\.10\./.test(name)?'tunnel':/^VH/.test(name)?'ferry':/^ROOMS/.test(name)?'rooms':/^HK\.0[67]/.test(name)?'east':/^HK/.test(name)?'exchange':null;
  const p=data(mesh.primitives[0].attributes.POSITION),pos=new Float32Array(p.length);
  if(shared)pos.set(p);else for(let h=0;h<p.length;h++)pos[h]=p[h]+list[0].translation[h%3];
  adjustD(name,pos);
  if(rig)assert(!shared,'Unexpected instancing: '+name);
  for(const prim of mesh.primitives){
   assert.equal(prim.attributes.POSITION,mesh.primitives[0].attributes.POSITION);
   const ix=data(prim.indices),mat=prim.material+m0,glass=manifest.materials[mat][4]<.999&&!water;
   counts.originals+=ix.length/3;counts.visible+=ix.length*list.length/3;
   const touched=new Set(),isGround=name.startsWith('MAP.00.')&&!name.includes('.Swell');
   const inst=shared?cell(isTree?'arbor':'motors',name,glass,isTree?295:585,instances):null;
   for(let i=0;i<ix.length;i+=3){
    const a=ix[i]*3,b=ix[i+1]*3,d=ix[i+2]*3;
    if(name.startsWith('WK.01.ICC.Elements.')){
      const hit=elementCut(name,manifest.materials[mat][0],pos,a,b,d);
      if(hit){cuts[hit]++;counts.originals--;counts.visible-=list.length;continue}
    }
    let c=inst;
    if(rig)c=cell('units','unit/'+rig,glass,1540,null);
    if(!c){
     const x=pos[a],y=pos[a+1],z=pos[a+2],x1=pos[b],y1=pos[b+1],z1=pos[b+2],x2=pos[d],y2=pos[d+1],z2=pos[d+2];
     const span=Math.max(Math.max(x,x1,x2)-Math.min(x,x1,x2),Math.max(y,y1,y2)-Math.min(y,y1,y2),Math.max(z,z1,z2)-Math.min(z,z1,z2));
     const X=(x+x1+x2)/3,Y=(y+y1+y2)/3,Z=(z+z1+z2)/3;
     const level=isGround||span>12?0:span>2.25?1:span>.375?2:3;
     const s=step[level],tile=keyOf(X,Y,Z,s),side=Z< -1160?'k':'h';
     let group=level===0?'coast':level===1?(region==='icc'||region==='west'?'sw':side+'grid'):(region||side+'grid'+(level===2?'2':'3'));
     if(level>=2&&group==='west')group=Y>=72?'deck':'ground';
     if(level>=2&&/Swell/.test(name))group='ferry';
     const id=tierNames[level]+'_'+tile.join('_')+(water?'_w':'');
     c=cell(group,id,glass,tiers[level],null);
     if(water)c.water=true;
    }
    touched.add(c);face(c,pos,a,mat);face(c,pos,b,mat);face(c,pos,d,mat);
   }
   for(const c of touched)c.lut.clear();
  }
 }
 console.log('[flight] glTF',which,JSON.stringify(counts),cells.size);
}
compile('Districts');
counts.cuts=cuts;
console.log('[layer] selected',JSON.stringify(cuts),'movable groups',rigs.size);
assert.equal(cuts.core,48);assert.equal(cuts.slab,36);assert(cuts.eastBay>=2&&cuts.eastBay<=4);
assert(rigs.size>35);
manifest.unitsReady=Object.fromEntries(rigs);
additions({manifest,cell,bounding});
const sourceCam=fs.readFileSync(path.join(base,'Records/HK2077_Cameras_v2.0.csv'),'utf8').trim().split(/\r?\n/).slice(1);
for(const ln of sourceCam){
 const [name,x,n,y,tx,tn,ty,fov,h]=ln.split(',');
 manifest.cameras.push([name,+x,+y,-n,+tx,+ty,-tn,+h]);
}
assert.equal(manifest.cameras.length,112);
manifest.cameras.push(
 ['01.IGC_Overview',697,158,-2150,555,67,-2196,84],
 ['01.IGC_Garden',593,23.7,-2184,571,29.2,-2199,81],
 ['01.Elements_East',131.4,13,-2027.39,149,17.4,-2027.39,82],
 ['01.Elements_Oculus',149,8,-2027.39,149,27,-2026.39,75],
 ['01.Elements_Entry',180.6,6.76,-2029.9,155,7.15,-2029.9,80]);
const ticket=manifest.cameras.find(c=>c[0]==='08e.P7_Ticket_Hall');
ticket.splice(1,6,192.92,5.72,-189.37,201.75,5.72,-210.61);

// Encode exact float words, transposed and XOR differenced. Index deltas are signed varints.
function encode(c){
 const v=new Float32Array(c.v),bits=new Uint32Array(v.buffer),q=Buffer.allocUnsafe(v.byteLength+c.t.length*5);
 const nv=v.length>>2;
 for(let j=0;j<4;j++){let last=0;
  for(let i=0;i<nv;i++){const w=bits[i*4+j],d=w^last;last=w;
   const k=j*nv*4+i;q[k]=d;q[k+nv]=d>>>8;q[k+nv*2]=d>>>16;q[k+nv*3]=d>>>24;
  }
 }
 let start=v.byteLength,prev=0;
 for(let j=0;j<c.t.length;j++){const ix=c.t[j],d=ix-prev;prev=ix;let z=(d<<1)^(d>>31);
   while(z>127){q[start++]=(z&127)|128;z>>>=7}q[start++]=z;
 }
 // Round-trip every stream with the browser decoder.
 const packed=q.subarray(0,start),[positions,indices,end]=decode(packed,0,nv,c.t.length);
 assert.equal(end,start);assert(Buffer.from(positions.buffer).equals(Buffer.from(v.buffer)));
 for(let i=0;i<c.t.length;i++)if(indices[i]!==c.t[i])throw Error('Index round trip');
 const desc=[nv,c.t.length,c.lo,c.hi,c.range,+c.alpha,+!!c.water,c.instances||null,c.id];
 c.v=c.t=c.lut=null;
 return {packed,desc};
}
function publish(tag,entries){
 const desc=entries.map(e=>e.desc),raw=Buffer.concat(entries.map(e=>e.packed)),file=gzipSync(raw,{level:7});
 if(file.length>6000000&&entries.length>1){let n=Math.floor(entries.length/2);publish(tag,entries.slice(0,n));publish(tag,entries.slice(n));return}
 const id=pad(manifest.files.length)+'_'+tag+'_v2.1.bin',meta={id,tag,bytes:file.length,sha:sha(file),draws:desc};
 fs.writeFileSync(path.join(out,id),file);assert(gunzipSync(file).equals(raw));
 manifest.files.push(meta);console.log('[flight] packet',id,desc.length,file.length);
}
let total=0,renderCount=0;
for(const c of cells.values()){
 if(!details.has(c.region))details.set(c.region,[]);
 details.get(c.region).push(c);
 total+=c.t.length/3;renderCount+=c.t.length/3*(c.instances?.length||1);
}
assert.equal(total,counts.originals);assert.equal(renderCount,counts.visible);
for(const tag of ['coast','sw','icc','igc','units','kgrid','hgrid','deck','ground','motors','arbor','exchange','ferry','rooms','east','tunnel','kgrid2','hgrid2','kgrid3','hgrid3']){
 const a=details.get(tag);if(!a)continue;details.delete(tag);
 let bytes=0,entries=[];
 for(const c of a.sort((a,b)=>b.range-a.range||a.id.localeCompare(b.id))){
  const x=encode(c);entries.push(x);bytes+=x.packed.length;
  if(bytes>7100000){publish(tag,entries);entries=[];bytes=0}
 }
 if(bytes)publish(tag,entries);
}
assert.equal(details.size,0);
const file='Harbour_v2.1.json';fs.writeFileSync(path.join(out,file),JSON.stringify(manifest));
console.log('[layer] VERIFIED',manifest.files.length,'packets',manifest.files.reduce((a,b)=>a+b.bytes,0),'bytes',cells.size,'cells',JSON.stringify(counts));
