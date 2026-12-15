import {captureGrade} from './ground.js';
import * as T from 'three';
export const vec=(...p)=>new T.Vector3(...p), RAD=Math.PI/180, A=-Math.atan2(.52385,.8518), H=-22.578291*RAD;
export function frame(X,Y,h,a){
 const C=Math.cos(a),S=Math.sin(a);
 let to=(u,v,z=0)=>vec(X+u*C-v*S,h+z,-(Y+u*S+v*C));
 to.local=p=>[(p.x-X)*C+(-p.z-Y)*S,-(p.x-X)*S+(-p.z-Y)*C,p.y-h];
 to.yaw=a;
 return to
}
export const ave=frame(-85,-10,0,A),pier=frame(203.67,215.22,4.10,H),zone=frame(0,0,0,0);
export const readJSON=async p=>{let r=await fetch(p);if(!r.ok)throw Error(p+' '+r.status);return r.json()};
export const getTown=k=>readJSON('geo/'+k+'.json?v=1.3.2');
export async function rawTown(k){
 const r=await fetch('geo/'+k+'.bin.gz?v=1.3.2');if(!r.ok)throw Error('geo/'+k+' missing');
 let src=await r.arrayBuffer();if(new Uint8Array(src,0,2)[0]===31&&new Uint8Array(src,0,2)[1]===139){
 const ds=new DecompressionStream('gzip');src=await new Response(new Blob([src]).stream().pipeThrough(ds)).arrayBuffer()}
 const n=new DataView(src).getUint32(0,true);
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(src,4,n)).replace(/\u0000+$/,''));
 return [doc,src,4+n]
}
const ids={office:1,apart:2,ifc:3,exchange:4,curtain:5,tiles:6,asphalt:7,stone:8,leaf:9,earth:10,wood:11,water:12,glass:13,roadpaint:14,mirror:15,foam:16,granite:17,bark:18};
const bucket=cls=>cls==='water'?'sea':cls==='glass'?'glass':(cls==='asphalt'||cls==='tiles'||cls==='roadpaint')?'street':'wall';
export async function loadTown(root,k,material,props={}){
 const [doc,src,base]=await rawTown(k);
 const mats={};
 for(const [tag,[color,r,m,e,alpha,cat]] of Object.entries(doc.mats)){
   const col=new T.Color('#'+color);
   mats[tag]={id:tag,b:bucket(cat),color:col.toArray().map(x=>Math.round(255*x)),props:[Math.round(255*r),Math.round(m*255),Math.min(255,Math.round(e*55)),(tag==='Basalt'||tag==='BaseStone'||tag==='PaleKerb'?17:ids[cat]||0)],alpha:Math.round(alpha*255)}
 }
 const bins=new Map(),batch=new T.Group();batch.name=k;
 const align=n=>(n+3)&~3;
 let triangles=0;const rigs={};
 for(const item of doc.objs){
  if(item.native||item.blenderOnly)continue;
  const tags=item.tags.map(t=>mats[t]),len=item.nv,ct=item.nf,Index=len<65536?Uint16Array:Uint32Array;
  let q=base+item.off;
  const v=new Float32Array(src,q,len*3);
  q+=len*12;const ix=new Index(src,q,ct*3);q+=align(ct*3*Index.BYTES_PER_ELEMENT);
  const ti=new Uint16Array(src,q,ct),[x,y,z]=item.o;
  if(k==='island'||k==='roads')captureGrade(k,item,v,ix);
  const ext=Math.max(item.max[0]-item.min[0],item.max[1]-item.min[1]);
  const inner=['ifc_mall','one_inside','exchange_inside','jardine_inside','two_office'].includes(k);
  const cell=k==='skyline'?415:k==='central'?108:inner?32:58;
  const c=item.min.map((v,i)=>(v+item.max[i])*.5);
  const id=(item.rig||Math.floor(c[0]/cell)+'/'+Math.floor(c[1]/cell)+'/'+(ext>255?'global':'i')+(inner?'/'+Math.floor(c[2]/4.49):''));
  let alpha=tags.map(t=>t.b);let tab=tags.map(t=>{
   let name=t.b+'|'+id;
   if(!bins.has(name))bins.set(name,{list:[],n:0,kind:t.b,rig:item.rig,pivot:item.pivot});
   return bins.get(name)
  });
  let seen=new Set();for(let bin of tab)if(!seen.has(bin)){
   bin.list.push({v,ix,ti,tags,x,y,z});seen.add(bin)
  }
  for(let j=0;j<ct;j++)tab[ti[j]].n++;
  triangles+=ct
 }
 for(let [id,bin] of bins){
  if(bin.n===0)continue;
  const n=bin.n*3,p=new Float32Array(n*3),normal=new Int16Array(n*3),cr=new Uint8Array(n*3),properties=new Uint8Array(n*4),opacity=new Uint8Array(n);
  const pivot=bin.pivot||[0,0,0];let n0=0;
  for(const {v,ix,ti,tags,x,y,z} of bin.list){
    const X=x-pivot[0],Y=y-pivot[1],Z=z-pivot[2];
    for(let j=0;j<ti.length;j++){
      const t=tags[ti[j]];if(t.b!==bin.kind)continue;
      const i=ix[j*3]*3,b=ix[j*3+1]*3,c=ix[j*3+2]*3;
      let x0=v[i],y0=v[i+1],z0=v[i+2],x1=v[b]-x0,y1=v[b+1]-y0,z1=v[b+2]-z0,x2=v[c]-x0,y2=v[c+1]-y0,z2=v[c+2]-z0;
      let nx=y1*z2-z1*y2,ny=z1*x2-x1*z2,nz=x1*y2-y1*x2;
      const f=32767/Math.max(1e-12,Math.sqrt(nx*nx+ny*ny+nz*nz));
      nx*=f;ny*=f;nz*=f;
      for(let a=0;a<3;a++){
        const m=ix[j*3+a]*3,q=n0*3;
        p[q]=X+v[m];p[q+1]=Z+v[m+2];p[q+2]=-Y-v[m+1];
        normal[q]=nx;normal[q+1]=nz;normal[q+2]=-ny;
        cr[q]=t.color[0];cr[q+1]=t.color[1];cr[q+2]=t.color[2];
        properties[n0*4]=t.props[0];properties[n0*4+1]=t.props[1];properties[n0*4+2]=t.props[2];properties[n0*4+3]=t.props[3];opacity[n0]=t.alpha;n0++
      }
    }
  }
  const geo=new T.BufferGeometry();
  for(let [name,arr,sz,norm] of [['position',p,3,false],['normal',normal,3,true],['color',cr,3,true],['sliceInfo',properties,4,true],['sliceAlpha',opacity,1,true]])geo.setAttribute(name,new T.BufferAttribute(arr,sz,norm));
  geo.computeBoundingSphere();
  const mesh=new T.Mesh(geo,material[bin.kind]);mesh.name=k+' '+id;
  mesh.receiveShadow=k!=='skyline';mesh.castShadow=bin.kind==='wall'&&k!=='skyline'&&k!=='island';mesh.position.set(pivot[0],pivot[2],-pivot[1]);
  if(bin.kind==='glass')mesh.renderOrder=2;
  if(bin.rig){if(!rigs[bin.rig]){const group=new T.Group();group.position.copy(mesh.position);group.name=bin.rig;rigs[bin.rig]=group;batch.add(group)}
    mesh.position.set(0,0,0);rigs[bin.rig].add(mesh)
  }else batch.add(mesh);
  bin.list.length=0
 }
 root.add(batch);Object.assign(props,rigs);
 console.log('town',k,triangles,'triangles',bins.size,'draws');
 return batch
}
