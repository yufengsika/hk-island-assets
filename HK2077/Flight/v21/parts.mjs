// Architecture additions in E,N,mPD. Batch by spatial neighbourhood, opacity and detail distance.
import {icc} from './icc.mjs';
import {igc} from './igc.mjs';
import {elements} from './elements.mjs';
import assert from 'node:assert/strict';
const delta=(a,b)=>a.map((x,i)=>x-b[i]),cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a],unit=v=>v.map(x=>x/Math.hypot(...v));
export function additions({manifest,cell,bounding}){
 const mats=new Map(),count={},stats=manifest.counts;
 const linear=u=>(u/=255)<=.04045?u/12.92:((u+.055)/1.055)**2.4;
 let prefix;
 function material(id,color,metal,rough,alpha=1,light=0){
  const rgb=[16,8,0].map(n=>linear(color>>n&255));
  mats.set(id,manifest.materials.length);
  manifest.materials.push([id,...rgb,alpha,metal,rough,...rgb.map(x=>light*x)]);
 }
 function poly(id,m,p,t){
  const mat=mats.get(m);assert.notEqual(mat,undefined,id+': '+m);
  const [x,y,z]=p[0],span=Math.max(...p.map(a=>Math.hypot(a[0]-x,a[1]-y,a[2]-z)));
  const band=prefix==='Elements'?(span<2?115:480):span>15?9500:span>=3?2150:span>.65?640:210;
  const zone=band>1000?'wide':Math.floor(z/70)+'_'+Math.floor(y/90);
  const c=cell(prefix==='IGC'?'igc':'icc',prefix+'_'+band+'_'+zone,manifest.materials[mat][4]<.999,band,null);
  const start=c.v.length>>2;
  for(const [e,n,h] of p){if(!Number.isFinite(e+n+h))throw Error('NaN '+id); c.v.push(e,h,-n,mat);bounding(c,e,h,-n)}
  for(const i of t)c.t.push(i+start);
  const f=t.length/3;count[prefix].triangles+=f;count[prefix].parts++;
  stats.originals+=f;stats.visible+=f;
 }
 function quad(id,m,a,b,c,d){poly(id,m,[a,b,c,d],[0,1,2,0,2,3])}
 function box(id,m,x,y,z,w,d,h,r=0){
  const cs=Math.cos(r),sn=Math.sin(r),p=[];
  for(let a of [-1,1])for(const [u,v] of [[-1,-1],[1,-1],[1,1],[-1,1]])p.push([x+(u*w*cs-v*d*sn)/2,y+(u*w*sn+v*d*cs)/2,z+a*h/2]);
  poly(id,m,p,[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7])
 }
 function tube(id,m,a,b,r,N=8){
  const ds=delta(b,a);if(Math.hypot(...ds)<1e-7)return;
  const z=unit(ds),x=unit(cross(z,Math.abs(z[2])>.93?[0,1,0]:[0,0,1])),y=cross(z,x),p=[],t=[];
  for(const q of [a,b])for(let i=0;i<N;i++){
   const ang=i*2*Math.PI/N;
   p.push(q.map((v,k)=>v+r*(Math.cos(ang)*x[k]+Math.sin(ang)*y[k])));
  }
  for(let i=0;i<N;i++){
   const j=(i+1)%N;t.push(i,j,N+j,i,N+j,N+i);
   if(i>0&&i<N-1)t.push(0,j,i,N,N+i,N+j);
  }
  poly(id,m,p,t);
 }
 const api={material,quad,box,tube};
 for(const [k,build] of Object.entries({ICC:icc,IGC:igc,Elements:elements})){
   prefix=k;count[k]={triangles:0,parts:0};build(api);assert(count[k].parts>10);
 }
 stats.additions=count;console.log('[layer] architecture',JSON.stringify(count));
}
