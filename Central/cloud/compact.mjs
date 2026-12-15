import { NodeIO, Logger } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import {simplify, weld, textureCompress } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';
import {gzipSync} from 'node:zlib';
await MeshoptSimplifier.ready;
fs.mkdirSync('site/lite',{recursive:true});
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
const model=JSON.parse(fs.readFileSync('site/models/index.json'));
const audit={};
for(const [id,r,t,e]of [['taxi',.18,512,.015],['traffic',.1,384,.018],['hero',.68,768,.002],['crowd',.52,320,.008],['pier',.12,512,.016],['vendor',.12,512,.014],['office',.47,512,.008]]){
 const doc=await io.read('site/'+model[id].src);
 doc.setLogger(new Logger(Logger.Verbosity.WARN));
 const root=doc.getRoot();
 const count=()=>root.listMeshes().reduce((n,m)=>n+m.listPrimitives().reduce((sum,p)=>sum+(p.getIndices()||p.getAttribute('POSITION')).getCount()/3,0),0);
 let before=count(),names=root.listNodes().map(o=>o.getName()).filter(Boolean);
 await doc.transform(weld(),simplify({simplifier:MeshoptSimplifier,ratio:r,error:e}),textureCompress({encoder:sharp,resize:[t,t],quality:84}));
 let data=await io.writeBinary(doc),gz=gzipSync(data,{level:8});
 const kept=new Set(root.listNodes().map(o=>o.getName())),diff=names.filter(n=>!kept.has(n));
 if(diff.length){console.log('NODE DIFF',diff.slice(0,24));throw Error('lost nodes for '+id)}
 fs.writeFileSync('site/lite/'+id+'.glb.gz',gz);
 audit[id]={before,faces:count(),bytes:gz.length,source:model[id].bytes,nodes:names.length};
 console.log('COMPACT',id,JSON.stringify(audit[id]));
}
fs.writeFileSync('site/lite/sizes.json',JSON.stringify(audit));