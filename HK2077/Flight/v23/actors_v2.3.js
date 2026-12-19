
// Transport groups share the original scene, camera, materials, and metric datum.
function makeDistrict(T,ctx,data) {
 const {scene,items,renderer}=ctx, world=new T.Group(), docks=new Map(),blocks=[], hidden=new Set();
 world.name='2077 / TRANSIT 2.3';world.visible=false;scene.add(world);
 const basic=o=>new T.Basic({side:0,...o}),std=o=>new T.Std({side:0,vertexColors:true,roughness:.61,metalness:.035,...o});
 function makeTex(size,draw,srgb=false){
  const cv=document.createElement('canvas');cv.width=size;cv.height=size;
  draw(cv.getContext('2d'),size);
  const tx=new T.Canvas(cv);
  tx.wrapS=1000;tx.wrapT=1000;tx.anisotropy=4;
  if(srgb)tx.colorSpace='srgb';
  return tx
 }
 const hash=(x,y)=>{let h=Math.sin(x*127.1+y*311.7)*43758.5453;return h-Math.floor(h)};
 const stoneMap=makeTex(256,(c,s)=>{
  c.fillStyle='#f3f2ee';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=2)for(let x=0;x<s;x+=2){const v=230+Math.floor(hash(x,y)*22);c.fillStyle=`rgb(${v},${v},${v-2})`;c.fillRect(x,y,2,2)}
  c.strokeStyle='rgba(120,120,115,0.34)';c.lineWidth=2;
  for(let i=0;i<=4;i++){const p=i*s/4;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 },true);
 const stoneRough=makeTex(256,(c,s)=>{
  c.fillStyle='#b8b8b8';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=4)for(let x=0;x<s;x+=4){const v=152+Math.floor(hash(x+11,y+3)*58);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,4,4)}
  c.strokeStyle='#dedede';c.lineWidth=2;
  for(let i=0;i<=4;i++){const p=i*s/4;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 });
 const concMap=makeTex(256,(c,s)=>{
  c.fillStyle='#ecebe8';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=4)for(let x=0;x<s;x+=4){const v=216+Math.floor(hash(x+5,y+9)*32);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,4,4)}
  c.strokeStyle='rgba(110,112,115,0.22)';c.lineWidth=1;
  c.beginPath();c.moveTo(0,s/2);c.lineTo(s,s/2);c.moveTo(s/2,0);c.lineTo(s/2,s);c.stroke()
 },true);
 const metalBrush=makeTex(256,(c,s)=>{
  c.fillStyle='#555';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y++){const v=58+Math.floor(hash(1,y)*62);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(0,y,s,1)}
 });
 const curtainMap=makeTex(256,(c,s)=>{
  c.fillStyle='#f4f8fa';c.fillRect(0,0,s,s);
  for(let gy=0;gy<4;gy++)for(let gx=0;gx<4;gx++){const v=220+Math.floor(hash(gx+7,gy+13)*34);c.fillStyle=`rgb(${v-6},${v},${v+2})`;c.fillRect(gx*64+2,gy*64+2,60,60)}
  c.strokeStyle='rgba(55,68,78,0.68)';c.lineWidth=3;
  for(let i=0;i<=4;i++){const p=i*64;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 },true);
 const curtainRough=makeTex(256,(c,s)=>{
  c.fillStyle='#242424';c.fillRect(0,0,s,s);
  c.strokeStyle='#989898';c.lineWidth=4;
  for(let i=0;i<=4;i++){const p=i*64;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 });
 const officeMap=makeTex(256,(c,s)=>{
  c.fillStyle='#626a70';c.fillRect(0,0,s,s);
  for(let gy=0;gy<8;gy++)for(let gx=0;gx<4;gx++){
   const lit=hash(gx*3+2,gy*5+1);
   if(lit>.42){const w=210+Math.floor(lit*44);c.fillStyle=`rgb(${w},${Math.floor(w*.92)},${Math.floor(w*.78)})`}
   else c.fillStyle='#4f5c66';
   c.fillRect(gx*64+4,gy*32+4,56,24)
  }
 },true);
 const asphaltMap=makeTex(256,(c,s)=>{
  c.fillStyle='#dadadd';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=2)for(let x=0;x<s;x+=2){const v=196+Math.floor(hash(x+19,y+7)*56);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,2,2)}
 },true);
 const flakeRough=makeTex(256,(c,s)=>{
  c.fillStyle='#3c3c3c';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=2)for(let x=0;x<s;x+=2){const v=42+Math.floor(hash(x+31,y+17)*38);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,2,2)}
 });
 const materials=[
  std({map:concMap,roughnessMap:stoneRough,bumpMap:concMap,bumpScale:.018,roughness:1,metalness:.02,envMapIntensity:.75}),
  std({side:2,transparent:true,opacity:.22,depthWrite:false,roughness:.08,metalness:.15,envMapIntensity:1.6,forceSinglePass:true}),
  basic({side:2,vertexColors:true,toneMapped:false}),
  std({roughnessMap:metalBrush,bumpMap:metalBrush,bumpScale:.012,metalness:.82,roughness:.78,envMapIntensity:1.35}),
  std({map:curtainMap,roughnessMap:curtainRough,bumpMap:curtainRough,bumpScale:.024,metalness:.55,roughness:.65,envMapIntensity:1.55}),
  std({roughnessMap:flakeRough,metalness:.28,roughness:.9,envMapIntensity:1.3}),
  std({map:asphaltMap,bumpMap:asphaltMap,bumpScale:.025,roughness:.94,metalness:0,envMapIntensity:.45}),
  std({map:stoneMap,roughnessMap:stoneRough,bumpMap:stoneMap,bumpScale:.026,roughness:.88,metalness:.02,envMapIntensity:.85}),
  std({roughnessMap:concMap,roughness:.86,metalness:0,envMapIntensity:.65}),
  std({map:officeMap,roughnessMap:curtainRough,roughness:.8,metalness:.18,envMapIntensity:1.15})
 ];
 function group(k){
  if(!k)return world;
  if(!docks.has(k)){
   const g=new T.Group();docks.set(k,g);g.name=k;
   let parent=k.startsWith('R.')?k.slice(2,-2):k.endsWith('.Hatch')?k.split('.')[0]:'';
   group(parent).add(g)
  }
  return docks.get(k)
 }
 function mesh(row){
   let b=new T.Geo();b.setAttribute('position',new T.Attr(row.p,3));
   b.setAttribute('normal',new T.Attr(row.n,3,true));b.setAttribute('color',new T.Attr(row.c,3,true));
   if(row.uv)b.setAttribute('uv',new T.Attr(row.uv,2));
   b.computeBoundingSphere();
   const s=row.style,o=new T.Mesh(b,materials[s]);o.name=row.k||row.zone;o.receiveShadow=s!==1&&s!==2;
   o.castShadow=s!==1&&s!==2&&s!==4&&s!==9&&row.k!=='Hand'&&(!!row.k||row.zone==='IFC');
   o.matrixAutoUpdate=false;
   if(!row.k)blocks.push([o,b.boundingSphere,s]);group(row.k).add(o)
 }
 for(let a of data.all)mesh(a);
 // A shared atlas with bilingual signs at their authored positions.
 const labels=data.labels.filter(l=>l.w>0&&l.h>.065&&l.t.trim());
 for(let start=0;start<labels.length;start+=256){
  const batchCount=Math.min(256,labels.length-start),rows=Math.max(1,Math.ceil(batchCount/16));
  const sheet=document.createElement('canvas');sheet.width=2048;sheet.height=rows*48;
  const c=sheet.getContext('2d'),quads=new Map();
  c.textAlign='center';c.textBaseline='middle';
  for(let q=0;q<batchCount;q++){
    const l=labels[start+q],x=q%16,y=q>>4;
    c.font='bold 28px system-ui,sans-serif';c.fillStyle=l.m==='yellow'||l.m==='amber'?'#ffd67f':l.m==='dark'||l.m==='black'?'#1b2429':'#f7f7ed';c.fillText(l.t,64+128*x,24+y*48,122);
    let a=quads.get(l.k);if(!a){a={p:[],uv:[]};quads.set(l.k,a)}
    const u=Math.cos(l.a),v=Math.sin(l.a);
    for(let [f,h] of [[0,0],[1,0],[1,1],[1,1],[0,1],[0,0]]){
      a.p.push(l.p[0]+(f-.5)*l.w*u+v*.009,l.p[1]+(h-.5)*l.h,l.p[2]-(f-.5)*l.w*v+u*.009);a.uv.push((x+f)/16,1-(y+1-h)/rows)
    }
  }
  const tex=new T.Canvas(sheet);tex.colorSpace='srgb';tex.anisotropy=2;
  const mat=basic({side:2,map:tex,alphaTest:.13,polygonOffset:true,polygonOffsetFactor:-2});
  for(let [k,parts] of quads){
   const geom=new T.Geo();geom.setAttribute('position',new T.Attr(new Float32Array(parts.p),3));geom.setAttribute('uv',new T.Attr(new Float32Array(parts.uv),2));
   group(k).add(new T.Mesh(geom,mat))
  }
 }
 const base=items.cab,door=base.getObjectByName('Door_RL'),wheels=['FL','FR','RL','RR'].map(n=>base.getObjectByName('Wheel_'+n));
 base.traverse(o=>{
  if(o.isMesh&&o.material&&o.material.isMeshStandardMaterial){
   o.material.envMapIntensity=Math.max(o.material.envMapIntensity||1,1.25)
  }
 });
 const pose=(obj,p)=>{obj.position.set(p[0],p[2],-p[1]);obj.rotation.set(p[5]||0,p[3]||0,p[4]||0,'YZX')};
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 const span={Hand:[0,0],Pearl:[23,35],Pearl2:[44,52],'07A':[6,11],'07B':[48,51],'07C':[52,55],Shuttle04:[5,10],IS:[11,17],NB:[16,23],'09':[23,30],Star:[0,56],Waterbus:[0,56]};
 function evalPose(a,t){
  let j=0,r=a.length-1;
  while(j+1<r){let m=(j+r)>>1;if(a[m][0]<=t)j=m;else r=m}
  let A=a[j],B=a[r],u=clamp((t-A[0])/(B[0]-A[0]||1),0,1),p=[];
  for(let i=1;i<=6;i++){let d=B[i]-A[i];p.push(A[i]+u*(i>3&&Math.abs(d)>Math.PI?Math.atan2(Math.sin(d),Math.cos(d)):d))}
  return p
 }
 let old=null,overlay=null;
 function show(){
   old={p:base.position.clone(),q:base.quaternion.clone(),v:base.visible,driver:items.driver?.visible,door:door.rotation.y,w:wheels.map(x=>x.rotation.z)};
   maskKey='';cullX=1e9;world.visible=true
 }
 function hide(){
   unmask();list.length=0;maskKey='';world.visible=false;if(!old)return;
   base.position.copy(old.p);base.quaternion.copy(old.q);base.visible=old.v;door.rotation.y=old.door;
   if(items.driver)items.driver.visible=old.driver;
   wheels.forEach((x,i)=>x.rotation.z=old.w[i]);base.updateMatrixWorld(true);old=null
 }
 const stationary=['pier','vendor','office','hero','geo_interior','geo_ifc_mall','geo_hongkong_station','geo_two_office','geo_one_inside','geo_exchange_inside'];
 const list=[];
 let maskKey='',maskX=0,maskY=0,maskZ=0,cullX=1e9,cullY=1e9,cullZ=1e9;
 function unmask(){for(let o of list)o.visible=true}
 function maskBase(camera,ch){
   if(!world.visible)return;
   let underground=camera.y<1.1;
   let key=ch+'|'+(underground?1:0),moved=(camera.x-maskX)**2+(camera.y-maskY)**2+(camera.z-maskZ)**2>16;
   if(key!==maskKey||(underground&&moved)){
    unmask();list.length=0;maskKey=key;maskX=camera.x;maskY=camera.y;maskZ=camera.z;
    const seen=new Set(),add=o=>{if(!o?.visible||seen.has(o))return;seen.add(o);list.push(o)};
    for(let id of stationary)add(items[id]);
    if(ch>=4&&ch<=8||ch>=41&&ch<=44||ch>=54)add(items.geo_avenue);
    let district=scene.getObjectByName('2077 / District additions');
    if(district){
     for(const o of district.children)if(o.visible&&(/^unit\/(WK\.01\.Line09\.Inbound|WK\.03\.Taxi\.A|WK\.01\.SouthExpress\.Car|HK\.07\.Train\.)/.test(o.name)||
         /^(?:Elements|ELM)/i.test(o.name)&&ch>=21&&ch<=24||
         /^(?:near_|local_)/.test(o.name)&&camera.y<0&&o.geometry?.boundingBox?.distanceToPoint(camera)<15))add(o)
    }
    if(underground){add(items.geo_roads);add(items.geo_avenue);add(items.geo_flora)}
    if(ch>4&&(ch<34||ch>38))add(base);
   }
   for(let o of list)o.visible=false;
   if(ch>=34&&ch<=38||ch<=4)base.visible=true
 }
 function setTime(s){
   let t=s.t,C=s.ch,tracks=data.tracks;
   for(let [k,o] of docks){
    if(k.endsWith('.Stair')){
      let pre=k==='Pearl.Stair',v=tracks[pre?'Pearl':'Pearl2'][0];
      o.visible=pre||t<=37010;pose(o,v.slice(1));continue
    }
    let track=tracks[k],bounds=span[k];
    if(bounds){o.visible=C>=bounds[0]&&C<=bounds[1]&&(k!=='Hand'||t<=112);if(!o.visible)continue}
    if(!track)continue;
    let p=evalPose(track,t);
    if(k.endsWith('.Hatch')){
     let a=-1.95*clamp(-p[5]/1.99,0,1),y=1.272,z=2.717;
     p=[0,y-y*Math.cos(a)+z*Math.sin(a),z-y*Math.sin(a)-z*Math.cos(a),0,0,a]
    }
    pose(o,p)
   }
   let key=C>=34?'TaxiB':'TaxiA',tr=tracks[key],car=evalPose(tr,t),q=evalPose(tracks['cab.'+key+'.door'],t);
   pose(base,car);door.rotation.y=q[3];if(items.driver)items.driver.visible=true;
   let www=(s.dist[Math.min(Math.floor(t),tr.at(-1)[0])]-s.dist[Math.min(Math.floor(t),tr[0][0])])/.311;
   wheels.forEach((w,i)=>w.rotation.z=old.w[i]-www);
   base.updateMatrixWorld(true);
   const cp=ctx.cam.position;
   if((cp.x-cullX)**2+(cp.y-cullY)**2+(cp.z-cullZ)**2>64){
    cullX=cp.x;cullY=cp.y;cullZ=cp.z;
    for(let [o,b,style] of blocks){
     let range=(style===1?450:o.name==='IFC'?1300:900)+b.radius;
     o.visible=cp.distanceToSquared(b.center)<range*range
    }
   }
 }
 return {world,docks,show,hide,maskBase,unmask,setTime}
}
