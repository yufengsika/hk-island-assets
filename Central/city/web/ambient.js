import * as T from 'three';
import {ave,pier,zone,vec,RAD,A,H} from './mesh.js';
export function occlusion(world){
 const {scene,items,folks,zones}=world;
 const data=new Uint8Array(128*128*4);
 for(let j=0;j<128;j++)for(let i=0;i<128;i++){
  const x=(i-63.5)/63.5,y=(j-63.5)/63.5;
  let d=Math.pow(x,4)+Math.pow(y,4);
  const n=4*(i+128*j);
  data[n]=data[n+1]=data[n+2]=0;
  data[n+3]=Math.round(241*Math.max(0,1-Math.min(1,d)**.47)**1.4)
 }
 const tex=new T.DataTexture(data,128,128);tex.needsUpdate=true;
 tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearFilter;
 const geo=new T.PlaneGeometry(1,1);geo.rotateX(-Math.PI/2);
 function shade(obj,sx,sz,x,y,z,k,ang=0){
  const m=new T.Mesh(geo,new T.MeshBasicMaterial({color:0x0a0d0f,transparent:true,map:tex,opacity:k,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1,toneMapped:false}));
  m.position.set(x,y,z);m.scale.set(sx,1,sz);m.rotation.y=ang;m.renderOrder=1;
  m.name='Contact';obj.add(m);return m
 }
 for(let o of [items.cab,items.trafficTaxi,items.standTaxi]){
  shade(o,6.11,2.49,0,.012,0,.89);shade(o,5.15,2.015,0,.011,0,.64);
  for(let x of [-1.326,1.336])for(let z of [-.724,.724])shade(o,.921,.622,x,.009,z,.914)
 }
 if(items.bus)shade(items.bus,14.,3.68,0,.012,0,.913);
 if(items.van)shade(items.van,5.733,2.65,0,.013,0,.867);
 for(let x of [items.hero,...folks.map(f=>f.obj)]){
  shade(x,.994,.74,0,.013,0,.495);shade(x,.581,.449,0,.014,0,.295);
 }
 for(let [x,y,w,d,z,h]of zones.avenue.bushes){
   let at=ave(x,y,4.124);
   shade(scene,w*1.35+1.97,d+2.,...at.toArray(),.391,A)
 }
 for(let [x,y]of zones.avenue.trees){
   shade(scene,3.85,2.511,...ave(x,y,4.127).toArray(),.243,A)
 }
 for(let y of [21.2,-34.14]){
    for(let x=-128;x<105;x+=12.171)shade(scene,32.,2.99,...ave(x,y,4.126).toArray(),.211,A)
 }
 for(let x of [3.208,4.154,5.391])shade(scene,1.675,1.49,...pier(x,-21.864,.099).toArray(),.717,H);
 for(let x of zones.marine.pier_posts.x)for(let y of zones.marine.pier_posts.y)shade(scene,1.27,1.27,...pier(x,y,.098).toArray(),.32,H)
 const office=items.room;
 for(let hull of zones.office.collision_boxes){
   if(hull.kind==='wall')continue;
   let [x,,z]=hull.center.three,[sx,,sz]=hull.size_three;
   shade(office,sx*1.69+.255,sz*1.64+.288,x,.018,z,hull.kind==='seat'?.253:.417,hull.yaw);
 }
}
