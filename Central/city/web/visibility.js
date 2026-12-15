import * as T from 'three';
import {ave,pier} from './mesh.js';
// Keep entire exterior masses in the skyline. Limit costly detail behind
// the podium and closed floor slabs with bounds from the actual mesh.
export function visibility(items,scene){
 const blocks=[],radius={flora:256,footbridges:322,ifc_mall:99,one_inside:79,exchange_inside:84,jardine_inside:80,interior:104,two_office:49,pier_links:204,avenue:370,facades:468};
 const floor=new Set(['ifc_mall','one_inside','exchange_inside','jardine_inside','two_office']);
 const bounds=scene.children.filter(n=>n.userData.radius);
 for(const [pack,d] of Object.entries(radius)){
   const parent=items['geo_'+pack];if(!parent)continue;
   for(const g of parent.children){
     const b=new T.Box3().setFromObject(g);
     if(!Number.isFinite(b.min.x+b.min.y+b.min.z))continue;
     const large=b.max.y-b.min.y>17;
     blocks.push({g,b,pack,d:d*d,room:floor.has(pack)&&!large});
   }
 }
 return (c)=>{
   const p=c.position,eye=p.y;
   for(const a of blocks){
      let {g,b,room}=a;
      if(room&&(eye<b.min.y-6.7||eye>b.max.y+8.3)){g.visible=false;continue}
      let dx=Math.max(0,b.min.x-p.x,p.x-b.max.x),dz=Math.max(0,b.min.z-p.z,p.z-b.max.z);
      g.visible=dx*dx+dz*dz<a.d;
   }
   let [x,y]=ave.local(p),[px,py]=pier.local(p);
   const inland=eye<33&&x<108&&y<114&&Math.hypot(px,py)>169;
   if(inland)items.pier.visible=false;
   if(eye<33&&y>-43){
      for(let e of bounds)if(e.name.startsWith('Exchange_'))e.visible=false;
   }
 }
}
export function hudTiming(renderer){
 let active=false,previous=0,next=0,history=[],frame=0;
 let el=document.createElement('output');el.hidden=true;
 el.style.cssText='position:fixed;z-index:60;top:15%;right:3.1%;padding:7px 12px;color:#e6fff8;background:rgba(7,22,26,.87);font:600 13px/1.5 monospace;border-left:2px solid #f6c34f;pointer-events:none;white-space:pre';
 document.body.append(el);
 addEventListener('keydown',e=>{if(e.code==='F3'&&!e.repeat){e.preventDefault();active=!active;el.hidden=!active;history=[];previous=0;next=0}});
 return t=>{
   if(!active||document.hidden)return;
   if(previous&&t>previous&&t-previous<1400)history.push(t-previous);
   previous=t;if(history.length>90)history.shift();
   if(t<next||!history.length)return;next=t+391;
   let mean=history.reduce((a,b)=>a+b,0)/history.length,tail=history.slice().sort((a,b)=>a-b)[Math.floor((history.length-1)*.95)];
   const r=renderer.info.render;
   el.textContent='CENTRAL  '+Math.round(1000/mean)+' FPS   '+mean.toFixed(1)+' ms   P95 '+tail.toFixed(1)+' ms\n'+r.calls+' calls   '+(r.triangles/1e6).toFixed(2)+' M tri   '+renderer.domElement.width+' × '+renderer.domElement.height
 }
}
