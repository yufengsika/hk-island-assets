const fs=require('node:fs');
const validator=require('gltf-validator');
(async()=>{
  for (const file of process.argv.slice(2)) {
    const b=fs.readFileSync(file);
    if(b.toString("ascii",0,4)!=='glTF'||b.readUInt32LE(8)!==b.length) throw Error("Wrong GLB header");
    const root=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
    const totals=root.meshes.map(m=>m.primitives.reduce((s,p)=>s+root.accessors[p.indices].count/3,0));
    const unique=totals.reduce((a,b)=>a+b,0);
    const triangles=root.nodes.reduce((n,q)=>n+(q.mesh===undefined?0:totals[q.mesh]),0);
    const res=await validator.validateBytes(new Uint8Array(b.buffer,b.byteOffset,b.length),{format:'glb',maxIssues:50});
    const r=res.issues;
    console.log('VERIFY GLB',file,triangles,'triangles,',root.nodes.length,'nodes,',(root.cameras||[]).length,'cameras,',r.numErrors,'errors',r.numWarnings,'warnings',r.numInfos,'infos');
    if (r.numErrors||r.numWarnings) console.log('VALIDATOR',r.messages.filter(x=>x.severity<=1).slice(0,6));
    const stats={file:require('node:path').basename(file),geometry:root.meshes.length,unique_triangles:unique,nodes:root.nodes.length,
      cameras:(root.cameras||[]).length,triangles,validator:res.validatorVersion,errors:r.numErrors,warnings:r.numWarnings,infos:r.numInfos};
    fs.writeFileSync(file+'.json',JSON.stringify(stats,null,2));
    if (r.numErrors||r.numWarnings) process.exitCode=1;
  }
})().catch(error=>{console.error(error);process.exitCode=1;});
