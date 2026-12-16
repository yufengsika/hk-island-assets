// Extract metre-scale study pieces from the Districts interchange model without a decimator.
// Source positions and indices are copied byte-for-byte. The only scene change is a
// constant translation, recorded both in scene.extras and in the placement register.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const validate=require('gltf-validator');
const hk=path.resolve(__dirname,'..'),dest=path.join(hk,'Assets');
const master='HK2077_Districts_v2.0.glb';
const input=fs.readFileSync(path.join(hk,'Models',master));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const round=x=>Number(x.toFixed(6));
const check=(c,m)=>{if(!c)throw new Error(m)};
const digest=hash(input);
const validation=JSON.parse(fs.readFileSync(path.join(hk,'Records/HK2077_Validation_v2.0.json')));
check(validation.models.find(a=>a.file===master).sha256===digest,'Incorrect source model');
const parse=raw=>{
  check(raw.readUInt32LE(0)===0x46546c67&&raw.readUInt32LE(4)===2&&raw.readUInt32LE(8)===raw.length,'not glTF 2');
  const last=20+raw.readUInt32LE(12);
  check(raw.readUInt32LE(last+4)===0x004e4942&&last+8+raw.readUInt32LE(last)===raw.length,'BIN size');
  return [JSON.parse(raw.toString('utf8',20,last)),raw.subarray(last+8)];
};
const [g,bin]=parse(input),parts=g.nodes.filter(o=>o.mesh!==undefined);
const unsigned=n=>{const b=Buffer.alloc(4);b.writeUInt32LE(n);return b};
const align=n=>(-n)&3;
const read=(data,binary,idx)=>{
  const a=data.accessors[idx],q=data.bufferViews[a.bufferView],k=(q.byteOffset||0)+(a.byteOffset||0);
  check(!q.byteStride&&!a.sparse,'expected packed source');
  const size=(a.componentType===5123?2:4)*a.count*(a.type==='VEC3'?3:1);
  check(q.byteLength===size&&k+size<=binary.length,'source length');
  return binary.subarray(k,k+size);
};
const has=(name)=>n=>n.name.startsWith(name),equal=name=>n=>n.name===name;
const list=[
  ['01_Line09','西九龍 09 線七節列車',n=>/^WK\.01\.Line09\.Local\.(Coach|Gangway)\./.test(n.name),38],
  ['02_Crown','紅的士 HK 0729',n=>/\.Taxi00\./.test(n.name),9],
  ['03_Pearl','空中的士 A 機',has('WK.03.Taxi.A.'),18],
  ['04_Transfer','國金二期 140 米層橫移轎廂',equal('HK.04.Interiors.F2.140m.DockedCar'),1],
  ['05_Cable','中環高空纜車 14 號',has('HK.05.Gondola.14.'),4],
  ['06_B5','皇后像廣場 B5 西側六節列車',has('HK.06.Line_West.'),24],
  ['07_Bus','金鐘雙層巴士',n=>/^HK\.07\.Admiralty\.Stand\d+\.Bus\d+\./.test(n.name),10],
  ['08_Ferry','七號碼頭雙頭渡輪',has('VH.08.Ferry.'),4,'tide'],
  ['09_Wave','西區浮式波能單元',equal('VH.09.Energy.Wave_01'),1,'tide'],
  ['10_ROV','海底管段檢修潛航器',equal('VH.10.B9.05_Inspection_ROV'),1],
  ['11_Vending','柯士甸港式奶茶售賣機',equal('WK.02.Hall.Vending.1'),1],
  ['12_Gate','柯士甸入閘機',equal('WK.02.Hall.Fare02'),1]
];
function bounds(nodes){
  const low=[Infinity,Infinity,Infinity],hi=low.map(v=>-v);
  for(const n of nodes){
    const s=n.scale||[1,1,1],r=n.rotation||[0,0,0,1];
    check(!n.matrix&&r[0]===0&&r[2]===0,'unexpected rotation');
    const c=1-2*r[1]*r[1],d=2*r[1]*r[3];
    const ids=new Set(g.meshes[n.mesh].primitives.map(p=>p.attributes.POSITION));
    for(const i of ids){
      const v=read(g,bin,i);
      for(let p=0;p<v.length;p+=12){
        const x=v.readFloatLE(p)*s[0],y=v.readFloatLE(p+4)*s[1],z=v.readFloatLE(p+8)*s[2];
        const pt=[x*c+z*d,y,-x*d+z*c];
        for(let j=0;j<3;j++){
          const t=pt[j]+n.translation[j];
          low[j]=Math.min(low[j],t);hi[j]=Math.max(hi[j],t);
        }
      }
    }
  }
  return [low,hi];
}
async function extract([key,title,match,minimum,pivot='sole']){
  const chosen=parts.filter(match);
  check(chosen.length>=minimum,key+' incomplete '+chosen.length);
  if(key==='07_Bus'||key==='02_Crown')check(chosen.length===minimum,'expected one complete vehicle');
  const [low,hi]=bounds(chosen);
  const xyz=low.map((x,i)=>(x+hi[i])/2);
  xyz[1]=pivot==='tide'?0:low[1];
  const location=[xyz[0],-xyz[2],xyz[1]];
  const extent=[hi[0]-low[0],hi[2]-low[2],hi[1]-low[1]];
  const scene={name:title,nodes:[],extras:{source:master,source_sha256:digest,anchor_local_east_north_mPD:location,anchor_glTF:xyz,units:'metres',pivot}};
  const doc={asset:g.asset,scene:0,scenes:[scene],nodes:[],meshes:[],bufferViews:[],accessors:[],materials:[],buffers:[]};
  const mmap=new Map(),amap=new Map(),mats=new Map();
  const chunks=[];let offset=0,count=0;
  function attr(i){
    if(amap.has(i))return amap.get(i);
    const a=g.accessors[i],v=read(g,bin,i),padding=align(offset);
    if(padding)chunks.push(Buffer.alloc(padding));
    offset+=padding;
    const b=doc.bufferViews.push({...g.bufferViews[a.bufferView],buffer:0,byteOffset:offset,byteLength:v.length})-1;
    const idx=doc.accessors.push({...a,byteOffset:0,bufferView:b})-1;
    amap.set(i,idx);chunks.push(v);offset+=v.length;
    return idx;
  }
  for(const n of chosen){
    const old=g.meshes[n.mesh];
    if(!mmap.has(n.mesh)){
      const primitives=old.primitives.map(p=>{
        if(!mats.has(p.material))mats.set(p.material,doc.materials.push(g.materials[p.material])-1);
        check(Object.keys(p.attributes).length===1&&'POSITION' in p.attributes,'unexpected attributes');
        return {...p,attributes:{POSITION:attr(p.attributes.POSITION)},indices:attr(p.indices),material:mats.get(p.material)};
      });
      mmap.set(n.mesh,doc.meshes.push({...old,primitives})-1);
    }
    count+=old.primitives.reduce((t,p)=>t+g.accessors[p.indices].count/3,0);
    scene.nodes.push(doc.nodes.push({...n,mesh:mmap.get(n.mesh),translation:n.translation.map((x,i)=>x-xyz[i])})-1);
  }
  const ext=[...new Set(doc.materials.flatMap(m=>Object.keys(m.extensions||{})))];
  if(ext.length)doc.extensionsUsed=ext;
  chunks.push(Buffer.alloc(align(offset)));
  const b=Buffer.concat(chunks);doc.buffers.push({byteLength:b.length});
  let js=Buffer.from(JSON.stringify(doc));
  js=Buffer.concat([js,Buffer.alloc(align(js.length),32)]);
  const raw=Buffer.concat([Buffer.from('glTF'),unsigned(2),unsigned(28+js.length+b.length),unsigned(js.length),Buffer.from('JSON'),js,unsigned(b.length),unsigned(0x004e4942),b]);
  const [written,geometry]=parse(raw);
  for(const [orig,copy] of amap)check(read(g,bin,orig).equals(read(written,geometry,copy)),'array changed');
  for(const [orig,copy] of mats)check(JSON.stringify(g.materials[orig])===JSON.stringify(written.materials[copy]),'material changed');
  let err=0;
  written.nodes.forEach((n,i)=>{
    const source=chosen[i];
    check(n.name===source.name&&JSON.stringify(n.rotation)===JSON.stringify(source.rotation)&&JSON.stringify(n.scale)===JSON.stringify(source.scale),'node changed');
    err=Math.max(err,Math.hypot(...n.translation.map((v,k)=>v+xyz[k]-source.translation[k])));
  });
  check(err<1e-7,'origin round trip');
  const report=await validate.validateBytes(new Uint8Array(raw.buffer,raw.byteOffset,raw.length),{format:'glb',maxIssues:10});
  check(!report.issues.numErrors&&!report.issues.numWarnings,JSON.stringify(report.issues));
  const file='HK2077_'+key+'_v2.0.glb';
  fs.writeFileSync(path.join(dest,file),raw,{flag:'wx'});
  console.log('EXTRACT',file,count,'triangles',chosen.length,'parts',raw.length,'bytes',extent.map(round));
  return {key,title,file,bytes:raw.length,sha256:hash(raw),triangles:count,materials:mats.size,parts:chosen.length,pivot,
          anchor_local_EN_mPD:location,world_axis_extent_ENZ_m:extent.map(round),byte_verified_buffers:amap.size,
          errors:report.issues.numErrors,warnings:report.issues.numWarnings,origin_error_m:err,source_objects:chosen.map(n=>n.name)};
}
(async()=>{
  fs.mkdirSync(dest,{recursive:true});
  console.log('SOURCES',list.map(([k,_,filter])=>k+' '+parts.filter(filter).length).join(' / '));
  const assets=[];
  for(const entry of list)assets.push(await extract(entry));
  const report={edition:'2.0',source:master,source_sha256:digest,coord_system:'HK1980 EPSG:2326, +E 834450 and +N 816250',
    placement:'Keep original heading. Add anchor_local_EN_mPD after glTF Y-up to Blender Z-up conversion. In glTF add [E,Z,-N].',
    size_note:'World-aligned bounding extents in metres, including protrusions. Not manufacturer dimensions.',assets};
  fs.writeFileSync(path.join(dest,'HK2077_Placement_v2.0.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});
})().catch(e=>{console.error(e);process.exitCode=1});
