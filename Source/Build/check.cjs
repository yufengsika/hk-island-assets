const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),V=require('gltf-validator');
const files=(d)=>fs.readdirSync(d,{withFileTypes:true}).flatMap(f=>f.isDirectory()?files(path.join(d,f.name)):[path.join(d,f.name)]);
(async()=>{
 let report=[],bad=0;
 for(let f of files('Dist').sort()){
  if(!f.endsWith('.glb'))continue;
  let b=fs.readFileSync(f),j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString('utf-8')),v=await V.validateBytes(new Uint8Array(b),{maxIssues:15,writeTimestamp:false,uri:f});
  if(b.readUInt32LE(8)!==b.length||!j.meshes.length||j.images?.some(s=>s.uri&&!s.uri.startsWith('data:')))throw Error(f);
  let info={file:f.slice(5),bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex'),meshes:j.meshes.length,materials:j.materials?.length||0,images:j.images?.length||0,triangles:j.meshes.reduce((a,m)=>a+m.primitives.reduce((s,p)=>s+(p.indices!=null?j.accessors[p.indices].count:j.accessors[p.attributes.POSITION].count)/3,0),0),skins:j.skins?.length||0,animations:j.animations?.map(a=>a.name)||[],errors:v.issues.numErrors,warnings:v.issues.numWarnings};
  console.log(info.file,info.triangles,'triangles',info.errors,'errors',info.warnings,'warnings');
  if(info.errors||info.warnings){console.log(v.issues.messages.slice(0,4));bad+=info.errors}
  report.push(info)
 }
 if(!report.length||bad)throw Error("Invalid GLB count "+bad);
 fs.writeFileSync('Dist/validation.json',JSON.stringify(report,null,2)+'\n')
})().catch(e=>{console.error(e);process.exitCode=1});
