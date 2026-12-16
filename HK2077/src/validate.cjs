const fs=require('node:fs');
const validator=require('gltf-validator');
const path=require('node:path');
const receipt=path.join(path.dirname(process.argv[2]),'_compare.json');
const expected=fs.existsSync(receipt)?JSON.parse(fs.readFileSync(receipt,'utf8')):null;
function check(ok,msg){if(!ok)throw Error(msg);}
function compare(root,totals,file){
  if(!expected)return null;
  const part=file.includes('_Setting_')?'Setting':'Districts';
  const names=new Set(),cams=new Set();
  let pos=0,angle=0,scale=0,optics=0;
  function linear(a){return [a[0],-a[2],a[1]]}
  function error(a,b){return Math.hypot(...a.map((x,k)=>x-b[k]))}
  for(const q of root.nodes){
    if(q.mesh!==undefined){
      const s=expected.objects[q.name];
      check(s&&s.file===part&&!names.has(q.name),'unmatched or duplicate '+q.name);
      names.add(q.name);
      check(q.extras?.part_id===q.name && (q.extras.source_csuid||'')===s.csuid,'missing source data '+q.name);
      check(root.meshes[q.mesh].name===s.prototype&&s.triangles===totals[q.mesh],'mesh mismatch '+q.name);
      const [x,y,z,w]=q.rotation||[0,0,0,1];
      angle=Math.max(angle,error([1-2*y*y,2*w*y,0],s.east));
      pos=Math.max(pos,error(linear(q.translation),s.pos));
      const r=q.scale||[1,1,1];
      scale=Math.max(scale,...r.map(t=>Math.abs(s.scale-t)));
    }
    if(q.camera!==undefined){
      const c=expected.cameras[q.name],d=root.cameras[q.camera].perspective,m=q.matrix;
      check(c&&part==='Districts'&&!cams.has(q.name),'camera mismatch '+q.name);
      cams.add(q.name);
      const eye=linear(m.slice(12,15)),dir=linear(m.slice(8,11)).map(x=>-x);
      const u=c.aim.map((x,i)=>x-eye[i]),len=Math.hypot(...u);
      pos=Math.max(pos,error(eye,c.pos));
      angle=Math.max(angle,error(dir,u.map(x=>x/len)));
      optics=Math.max(optics,Math.abs(c.lens-10.125/Math.tan(.5*d.yfov)));
    }
  }
  check(names.size===Object.values(expected.objects).filter(o=>o.file===part).length,'missing objects '+part);
  check(cams.size===(part==='Districts'?Object.keys(expected.cameras).length:0),'missing cameras '+part);
  console.log('MATCH',part,names.size,'objects',cams.size,'cameras','max error',pos,'m',angle,'axis',scale,'scale',optics,'mm');
  check(pos<=.003&&angle<=.0015&&scale<=.00001&&optics<=.0001,'transform mismatch '+part);
  return {models:names.size,cameras:cams.size,max_position_error_m:pos,max_axis_vector_error:angle,max_scale_error:scale,max_lens_error_mm:optics};
}
(async()=>{
  for (const file of process.argv.slice(2)) {
    const b=fs.readFileSync(file);
    if(b.toString("ascii",0,4)!=='glTF'||b.readUInt32LE(8)!==b.length) throw Error("Wrong GLB header");
    const root=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
    const totals=root.meshes.map(m=>m.primitives.reduce((s,p)=>s+root.accessors[p.indices].count/3,0));
    const unique=totals.reduce((a,b)=>a+b,0);
    const triangles=root.nodes.reduce((n,q)=>n+(q.mesh===undefined?0:totals[q.mesh]),0);
    const comparison=compare(root,totals,file);
    const res=await validator.validateBytes(new Uint8Array(b.buffer,b.byteOffset,b.length),{format:'glb',maxIssues:50});
    const r=res.issues;
    console.log('VERIFY GLB',file,triangles,'triangles,',root.nodes.length,'nodes,',(root.cameras||[]).length,'cameras,',r.numErrors,'errors',r.numWarnings,'warnings',r.numInfos,'infos');
    if (r.numErrors||r.numWarnings) console.log('VALIDATOR',r.messages.filter(x=>x.severity<=1).slice(0,6));
    const stats={comparison,file:require('node:path').basename(file),geometry:root.meshes.length,unique_triangles:unique,nodes:root.nodes.length,
      cameras:(root.cameras||[]).length,triangles,validator:res.validatorVersion,errors:r.numErrors,warnings:r.numWarnings,infos:r.numInfos};
    fs.writeFileSync(file+'.json',JSON.stringify(stats,null,2));
    if (r.numErrors||r.numWarnings) process.exitCode=1;
  }
})().catch(error=>{console.error(error);process.exitCode=1;});
