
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
 const stoneMap=makeTex(512,(c,s)=>{
  c.fillStyle='#bebcb6';c.fillRect(0,0,s,s);
  const rows=4,cols=2,rh=s/rows,cw=s/cols;
  for(let r=0;r<rows;r++){
   const off=(r%2)*cw*.5;
   for(let col=-1;col<=cols;col++){
    const x=col*cw+off,y=r*rh,tone=168+Math.floor(hash(col+r*7,r*3)*34);
    c.fillStyle=`rgb(${tone},${tone-1},${tone-4})`;c.fillRect(x+3,y+3,cw-6,rh-6);
    c.strokeStyle='rgba(255,255,255,0.16)';c.lineWidth=2;c.strokeRect(x+4,y+4,cw-8,rh-8);
   }
  }
  for(let i=0;i<1800;i++){const x=hash(i,1)*s,y=hash(i,2)*s,v=140+Math.floor(hash(i,3)*60);c.fillStyle=`rgba(${v},${v},${v-3},0.22)`;c.fillRect(x,y,3,2)}
  c.strokeStyle='rgba(46,48,50,0.62)';c.lineWidth=4;
  for(let r=0;r<=rows;r++){c.beginPath();c.moveTo(0,r*rh);c.lineTo(s,r*rh);c.stroke()}
  for(let r=0;r<rows;r++){const off=(r%2)*cw*.5;for(let col=0;col<=cols;col++){const x=col*cw+off;c.beginPath();c.moveTo(x,r*rh);c.lineTo(x,(r+1)*rh);c.stroke()}}
 },true);
 const stoneRough=makeTex(512,(c,s)=>{
  c.fillStyle='#b2b2b2';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=8)for(let x=0;x<s;x+=8){const v=128+Math.floor(hash(x+11,y+3)*76);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,8,8)}
  c.strokeStyle='#ececec';c.lineWidth=5;
  for(let r=0;r<=4;r++){c.beginPath();c.moveTo(0,r*s/4);c.lineTo(s,r*s/4);c.stroke()}
 });
 const concMap=makeTex(512,(c,s)=>{
  c.fillStyle='#dcdbd7';c.fillRect(0,0,s,s);
  for(let gy=0;gy<2;gy++)for(let gx=0;gx<2;gx++){
   const t=196+Math.floor(hash(gx+5,gy+9)*36);c.fillStyle=`rgb(${t},${t},${t-2})`;c.fillRect(gx*256+3,gy*256+3,250,250);
   c.fillStyle='rgba(70,74,78,0.38)';
   for(let tx of [36,220])for(let ty of [36,220]){c.beginPath();c.arc(gx*256+tx,gy*256+ty,4,0,6.28);c.fill()}
  }
  const g=c.createLinearGradient(0,0,0,s);g.addColorStop(0,'rgba(255,255,255,0.08)');g.addColorStop(1,'rgba(40,44,48,0.16)');
  c.fillStyle=g;c.fillRect(0,0,s,s);
  for(let i=0;i<2200;i++){const x=hash(i,4)*s,y=hash(i,5)*s,v=150+Math.floor(hash(i,6)*85);c.fillStyle=`rgba(${v},${v},${v},0.16)`;c.fillRect(x,y,4,3)}
  c.strokeStyle='rgba(52,55,58,0.48)';c.lineWidth=4;
  c.beginPath();c.moveTo(0,256);c.lineTo(s,256);c.moveTo(256,0);c.lineTo(256,s);c.moveTo(0,0);c.lineTo(s,0);c.moveTo(0,0);c.lineTo(0,s);c.stroke()
 },true);
 const metalMap=makeTex(512,(c,s)=>{
  c.fillStyle='#e4e8ec';c.fillRect(0,0,s,s);
  for(let gy=0;gy<2;gy++)for(let gx=0;gx<2;gx++){
   const t=205+Math.floor(hash(gx+2,gy+7)*32);c.fillStyle=`rgb(${t-2},${t},${t+3})`;c.fillRect(gx*256+2,gy*256+2,252,252);
  }
  for(let y=0;y<s;y++){const v=hash(3,y);c.fillStyle=v>.5?'rgba(255,255,255,0.12)':'rgba(40,50,60,0.12)';c.fillRect(0,y,s,1)}
  c.strokeStyle='rgba(28,34,40,0.58)';c.lineWidth=4;
  c.strokeRect(2,2,252,252);c.strokeRect(258,2,252,252);c.strokeRect(2,258,252,252);c.strokeRect(258,258,252,252);
  c.strokeStyle='rgba(255,255,255,0.34)';c.lineWidth=2;
  c.strokeRect(6,6,244,244);c.strokeRect(262,6,244,244);c.strokeRect(6,262,244,244);c.strokeRect(262,262,244,244);
  c.fillStyle='rgba(35,42,48,0.52)';
  for(let px of [0,256])for(let py of [0,256])for(let rx of [16,240])for(let ry of [16,240]){c.beginPath();c.arc(px+rx,py+ry,3.2,0,6.28);c.fill()}
 },true);
 const metalBrush=makeTex(512,(c,s)=>{
  c.fillStyle='#5c5c5c';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y++){const v=54+Math.floor(hash(1,y)*84);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(0,y,s,1)}
  c.strokeStyle='#cfcfcf';c.lineWidth=5;
  c.strokeRect(2,2,252,252);c.strokeRect(258,2,252,252);c.strokeRect(2,258,252,252);c.strokeRect(258,258,252,252);
 });
 const coachMap=makeTex(512,(c,s)=>{
  c.fillStyle='#cfd3d6';c.fillRect(0,0,s,s);
  for(let i=0;i<1600;i++){const x=hash(i,9)*s,y=hash(i,10)*s,v=190+Math.floor(hash(i,11)*30);c.fillStyle=`rgba(${v},${v},${v},0.26)`;c.fillRect(x,y,2,2)}
  c.strokeStyle='rgba(28,34,40,0.46)';c.lineWidth=3;
  c.strokeRect(2,2,252,252);c.strokeRect(258,2,252,252);c.strokeRect(2,258,252,252);c.strokeRect(258,258,252,252);
  c.strokeStyle='rgba(255,255,255,0.18)';c.lineWidth=1.5;
  c.strokeRect(5,5,246,246);c.strokeRect(261,5,246,246);c.strokeRect(5,261,246,246);c.strokeRect(261,261,246,246);
 },true);
 const curtainMap=makeTex(512,(c,s)=>{
  c.fillStyle='#e2ebf0';c.fillRect(0,0,s,s);
  for(let gy=0;gy<4;gy++){
   c.fillStyle='rgba(26,34,42,0.72)';c.fillRect(0,gy*128,s,24);
   for(let gx=0;gx<4;gx++){
    const v=182+Math.floor(hash(gx+7,gy+13)*62);
    c.fillStyle=`rgb(${v-14},${v-2},${v+8})`;c.fillRect(gx*128+5,gy*128+28,118,95);
    c.fillStyle='rgba(255,255,255,0.14)';c.fillRect(gx*128+8,gy*128+32,42,87);
   }
  }
  c.strokeStyle='rgba(28,38,48,0.82)';c.lineWidth=6;
  for(let i=0;i<=4;i++){const p=i*128;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 },true);
 const curtainRough=makeTex(512,(c,s)=>{
  c.fillStyle='#1f1f1f';c.fillRect(0,0,s,s);
  c.fillStyle='#6a6a6a';for(let gy=0;gy<4;gy++)c.fillRect(0,gy*128,s,24);
  c.strokeStyle='#b6b6b6';c.lineWidth=8;
  for(let i=0;i<=4;i++){const p=i*128;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 });
 const officeMap=makeTex(512,(c,s)=>{
  c.fillStyle='#3d464d';c.fillRect(0,0,s,s);
  for(let gy=0;gy<8;gy++)for(let gx=0;gx<4;gx++){
   const lit=hash(gx*3+2,gy*5+1);
   if(lit>.38){
    const w=190+Math.floor(lit*62);
    const cool=hash(gx+17,gy+29)>.62;
    c.fillStyle=cool?`rgb(${Math.floor(w*.82)},${Math.floor(w*.94)},${w})`:`rgb(${w},${Math.floor(w*.88)},${Math.floor(w*.68)})`;
    c.fillRect(gx*128+10,gy*64+10,108,44);
    c.fillStyle='rgba(30,36,42,0.22)';c.fillRect(gx*128+10,gy*64+10,108,14);
   } else {
    c.fillStyle='#3a4854';c.fillRect(gx*128+10,gy*64+10,108,44);
   }
  }
 },true);
 const asphaltMap=makeTex(512,(c,s)=>{
  c.fillStyle='#c4c6ca';c.fillRect(0,0,s,s);
  for(let i=0;i<3600;i++){const x=hash(i,14)*s,y=hash(i,15)*s,v=130+Math.floor(hash(i,16)*105);c.fillStyle=`rgba(${v},${v},${v+2},0.45)`;c.fillRect(x,y,3,3)}
  c.fillStyle='rgba(40,42,46,0.14)';c.fillRect(96,0,64,s);c.fillRect(352,0,64,s);
 },true);
 const flakeRough=makeTex(512,(c,s)=>{
  c.fillStyle='#3c3c3c';c.fillRect(0,0,s,s);
  for(let i=0;i<2400;i++){const x=hash(i,31)*s,y=hash(i,17)*s,v=38+Math.floor(hash(i,23)*46);c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,2,2)}
  c.strokeStyle='#b0b0b0';c.lineWidth=4;
  c.strokeRect(2,2,252,252);c.strokeRect(258,2,252,252);c.strokeRect(2,258,252,252);c.strokeRect(258,258,252,252);
 });
 const fabricMap=makeTex(256,(c,s)=>{
  c.fillStyle='#e2e4e6';c.fillRect(0,0,s,s);
  for(let y=0;y<s;y+=4)for(let x=0;x<s;x+=4){const v=((x+y)&4)?215:238;c.fillStyle=`rgb(${v},${v},${v})`;c.fillRect(x,y,4,4)}
 },true);
 const pbr=ctx.stage?.props||{};
 const usePbr=(k)=>{const t=pbr[k]?.value;if(t){t.wrapS=1000;t.wrapT=1000;}return t||null};
 const realGranite=usePbr('hkGranite');
 const realMinNorm=usePbr('hkMineralNormal');
 const realMinRough=usePbr('hkMineralRough');
 const realStoneNorm=usePbr('hkStoneNormal');
 const realStoneRough=usePbr('hkStoneRough');
 const realPaver=usePbr('hkPaver');
 const realAsphalt=usePbr('hkAsphalt');
 const realRoadNorm=usePbr('hkNormal');
 const realRoadRough=usePbr('hkRough');
 const realSteel=usePbr('hkSteel');
 // Baked metric-space AO & bounce lightmap (same formula as Facade_v1.1/src/bake.mjs)
 function makeBakedAO(w,h,pitch,height,depth){
  const cv=document.createElement('canvas');cv.width=w;cv.height=h;
  const cx=cv.getContext('2d'),img=cx.createImageData(w,h),d=img.data;
  let at=0;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
   const x=((i+.5)/w-.5)*pitch,y=((j+.5)/h)*height;
   let bounce=0,open=0;
   for(let a=-1;a<=1;a++){
    const u=Math.abs(x-a*pitch),v=Math.max(.04,height-y);
    const side=a===0?1:.08;
    bounce+=side*(.045/(.3+u*u+.35*v*v)+.018/(.5+u*u+y*y));
   }
   for(let k=0;k<16;k++){
    const ang=2*Math.PI*k*.61803398875,r=Math.sqrt((k+.5)/16),z=Math.sqrt(1-r*r);
    const dx=Math.cos(ang)*r/z,dy=Math.sin(ang)*r/z;
    const side=(pitch*.5-.08-Math.sign(dx)*x)/Math.max(.0001,Math.abs(dx));
    let vis=side<.32?.22:1;
    if(dy>0&&y+dy*4.2>height)vis*=.32;
    if(dy<0&&y+dy*2.4<0)vis*=.42;
    open+=vis;
   }
   const edgeY=Math.min(y/.45,(height-y)/.45,1);
   const ao=Math.min(255,Math.max(90,Math.round((open/16)*(.62+.38*edgeY)*255)));
   const lm=Math.min(255,Math.max(40,Math.round(Math.sqrt(bounce*3.2)*255)));
   d[at++]=ao;d[at++]=lm;d[at++]=ao;d[at++]=255;
  }
  cx.putImageData(img,0,0);
  const tx=new T.Canvas(cv);tx.wrapS=1000;tx.wrapT=1000;tx.channel=0;
  return tx;
 }
 const bakedAO=makeBakedAO(64,128,2.2,4.1,.54);
 const materials=[
  // 0: Concrete / architectural matte — 4-map PBR (hkPaver + hkMineralNormal + hkMineralRough + baked AO)
  std({map:realPaver||concMap,normalMap:realMinNorm||undefined,roughnessMap:realMinRough||stoneRough,aoMap:bakedAO,aoMapIntensity:.65,bumpMap:realMinNorm?undefined:concMap,bumpScale:.03,roughness:.92,metalness:.02,envMapIntensity:.45}),
  // 1: Clear transparent glass — clean low-roughness architectural glazing
  std({side:2,transparent:true,opacity:.2,depthWrite:false,roughness:.05,metalness:.14,envMapIntensity:1.35,forceSinglePass:true}),
  // 2: Emissive lamps / screens / dials
  basic({side:2,vertexColors:true,toneMapped:false}),
  // 3: Brushed / machined metal — hkSteel + baked AO
  std({map:realSteel||metalMap,roughnessMap:realSteel||metalBrush,aoMap:bakedAO,aoMapIntensity:.45,bumpMap:realSteel||metalBrush,bumpScale:.018,metalness:.84,roughness:.58,envMapIntensity:1.15}),
  // 4: Building curtain wall spandrels — crisp mullion grid + mineral normal
  std({map:curtainMap,roughnessMap:curtainRough,normalMap:realMinNorm||undefined,bumpMap:realMinNorm?undefined:curtainRough,bumpScale:.02,metalness:.52,roughness:.6,envMapIntensity:1.3}),
  // 5: Vehicle coachwork / lift painted panels — sleek satin finish + subtle real steel micro-roughness + AO
  std({roughnessMap:realSteel||flakeRough,aoMap:bakedAO,aoMapIntensity:.4,metalness:.26,roughness:.52,envMapIntensity:.92}),
  // 6: Asphalt / rubber / dark matte — 4-map PBR (hkAsphalt + hkNormal + hkRough + AO)
  std({map:realAsphalt||asphaltMap,normalMap:realRoadNorm||undefined,roughnessMap:realRoadRough||undefined,aoMap:bakedAO,aoMapIntensity:.55,bumpMap:realRoadNorm?undefined:asphaltMap,bumpScale:.03,roughness:.94,metalness:0,envMapIntensity:.3}),
  // 7: Stone / tile / IFC & station cladding — 4-map PBR (hkGranite + hkStoneNormal + hkStoneRough + baked AO)
  std({map:realGranite||stoneMap,normalMap:realStoneNorm||realMinNorm||undefined,roughnessMap:realStoneRough||realMinRough||stoneRough,aoMap:bakedAO,aoMapIntensity:.7,bumpMap:(realStoneNorm||realMinNorm)?undefined:stoneMap,bumpScale:.03,roughness:.88,metalness:.02,envMapIntensity:.5}),
  // 8: Organic / fabric / POV arm
  std({roughnessMap:realMinRough||concMap,roughness:.88,metalness:0,envMapIntensity:.38}),
  // 9: Warm illuminated office towers
  std({map:officeMap,roughnessMap:curtainRough,roughness:.78,metalness:.2,envMapIntensity:1.05}),
  // 10: Smooth reflective vehicle / aircraft / lift glass (no skyscraper mullions)
  std({side:2,roughness:.07,metalness:.3,envMapIntensity:1.45})
 ];
 const baseEnvIntensity=materials.map(m=>m.envMapIntensity??1);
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
   if(row.idx)b.setIndex(new T.Attr(row.idx,1));
   b.computeBoundingSphere();
   const s=row.style,o=new T.Mesh(b,materials[s]);o.name=row.k||row.zone;o.receiveShadow=s!==1&&s!==2;
   o.castShadow=s!==1&&s!==2&&s!==4&&s!==9&&s!==10&&row.k!=='Hand'&&(!!row.k||row.zone==='IFC');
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
  const mat=basic({side:2,map:tex,alphaTest:.13,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4});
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
 const showHand=typeof location!=='undefined'&&location.search.includes('hand=1');
 const indoorCh=new Set([4,5,6,7,8,10,11,12,13,14,15,16,17,18,19,20,21,22,25,26,27,28,39,40,41,42,50,51,52,53,54,55]);
 let lastIndoor=null;
 function setTime(s){
   let t=s.t,C=s.ch,tracks=data.tracks;
   const indoor=indoorCh.has(C)||ctx.cam.position.y<1.1;
   if(indoor!==lastIndoor){
    lastIndoor=indoor;
    const k=indoor?.42:1;
    for(let i=0;i<materials.length;i++)if(materials[i].isMeshStandardMaterial)materials[i].envMapIntensity=baseEnvIntensity[i]*k;
   }
   for(let [k,o] of docks){
    if(k==='Hand'&&!showHand){o.visible=false;continue}
    if(k.endsWith('.Stair')){
      if(heroGLBs[k.split('.')[0]]==='ready'){o.visible=false;continue}
      let pre=k==='Pearl.Stair',v=tracks[pre?'Pearl':'Pearl2'][0];
      o.visible=pre||t<=37010;pose(o,v.slice(1));continue
    }
    if(k.endsWith('.Hatch')&&heroGLBs[k.split('.')[0]]==='ready'){o.visible=false;continue}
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
 // Optional drop-in GLB replacement for hero actors (Route B).
 // Reuses verified assets in HK2077/Assets/, aligning scale/center to each procedural dock group.
 const heroAssetBase='https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Assets/';
 const heroGLBs={},heroLoaded=new Set();
 const defaultHeroURLs={
  Pearl:heroAssetBase+'HK2077_03_Pearl_v2.0.glb',
  Pearl2:heroAssetBase+'HK2077_03_Pearl_v2.0.glb',
  Star:heroAssetBase+'HK2077_08_Ferry_v2.0.glb'
 };
 function localBounds(root,skip){
  let min=[1e9,1e9,1e9],max=[-1e9,-1e9,-1e9],found=false;
  root.updateMatrixWorld(true);
  root.traverse(o=>{
   if(!o.isMesh||!o.geometry?.attributes?.position)return;
   if(skip&&skip(o))return;
   const p=o.geometry.attributes.position,m=o.matrixWorld.elements;
   for(let i=0;i<p.count;i++){
    const lx=p.getX(i),ly=p.getY(i),lz=p.getZ(i);
    const x=m[0]*lx+m[4]*ly+m[8]*lz+m[12];
    const y=m[1]*lx+m[5]*ly+m[9]*lz+m[13];
    const z=m[2]*lx+m[6]*ly+m[10]*lz+m[14];
    if(x<min[0])min[0]=x;if(x>max[0])max[0]=x;
    if(y<min[1])min[1]=y;if(y>max[1])max[1]=y;
    if(z<min[2])min[2]=z;if(z>max[2])max[2]=z;
    found=true;
   }
  });
  if(!found)return null;
  return {min,max,cx:(min[0]+max[0])/2,cy:(min[1]+max[1])/2,cz:(min[2]+max[2])/2,sx:max[0]-min[0],sy:max[1]-min[1],sz:max[2]-min[2]};
 }
 function tuneGLBMaterials(root,isShuttle){
  root.traverse(o=>{
   if(!o.isMesh||!o.material)return;
   const mats=Array.isArray(o.material)?o.material:[o.material];
   for(const mat of mats){
    if(!mat.isMeshStandardMaterial)continue;
    const nm=(mat.name||'').toLowerCase();
    if(mat.transparent||/glass|wind|clear|smoke|ice/.test(nm)){
     mat.envMapIntensity=Math.max(mat.envMapIntensity||1,1.9);
     mat.roughness=Math.min(mat.roughness??.2,.1);
     if(mat.transparent){mat.depthWrite=false;mat.opacity=Math.max(mat.opacity??.25,.24)}
    }else if(/metal|steel|chrome|silver|titanium|brass|rail|alum/.test(nm)){
     mat.metalness=Math.max(mat.metalness??0,.78);
     mat.roughness=Math.min(mat.roughness??.5,.3);
     mat.envMapIntensity=Math.max(mat.envMapIntensity||1,1.5);
    }else if(/lamp|emiss|light|led|cyan|amber/.test(nm)){
     mat.envMapIntensity=1;
    }else{
     mat.envMapIntensity=Math.max(mat.envMapIntensity||1,isShuttle?1.25:1.35);
    }
   }
   o.castShadow=!isShuttle||!o.material?.transparent;
   o.receiveShadow=true;
  });
 }
 async function loadHeroGLB(key,url){
  if(!T.GLTF||!docks.has(key)||heroLoaded.has(key))return false;
  heroLoaded.add(key);heroGLBs[key]='loading';
  try{
   const gltf=await T.GLTF.loadAsync(url);
   const host=docks.get(key);
   const fallbackMeshes=host.children.filter(c=>c.isMesh);
   const savedPos=host.position.clone(),savedRot=host.rotation.clone();
   host.position.set(0,0,0);host.rotation.set(0,0,0);
   const target=localBounds(host,o=>!o.isMesh||o.parent!==host);
   const wrap=new T.Group();wrap.name=key+'.GLB';wrap.add(gltf.scene);
   tuneGLBMaterials(gltf.scene,key==='Shuttle04');
   const src=localBounds(wrap);
   if(target&&src&&src.sx>0&&src.sy>0&&src.sz>0){
    const s=Math.min(target.sx/Math.max(src.sx,.01),target.sy/Math.max(src.sy,.01),target.sz/Math.max(src.sz,.01));
    // If rotated ~90deg on XZ relative to target, orient to match length axis
    if((target.sx>target.sz*1.35&&src.sz>src.sx*1.35)||(target.sz>target.sx*1.35&&src.sx>src.sz*1.35)){
     gltf.scene.rotation.y=Math.PI/2;
     const srcR=localBounds(wrap);
     if(srcR){
      const sr=Math.min(target.sx/Math.max(srcR.sx,.01),target.sy/Math.max(srcR.sy,.01),target.sz/Math.max(srcR.sz,.01));
      wrap.scale.setScalar(sr);
      const aligned=localBounds(wrap);
      if(aligned)wrap.position.set(target.cx-aligned.cx,target.min[1]-aligned.min[1],target.cz-aligned.cz);
     }
    }else{
     wrap.scale.setScalar(s);
     const aligned=localBounds(wrap);
     if(aligned)wrap.position.set(target.cx-aligned.cx,target.min[1]-aligned.min[1],target.cz-aligned.cz);
    }
   }
   host.position.copy(savedPos);host.rotation.copy(savedRot);
   for(const m of fallbackMeshes)m.visible=false;
   if(docks.has(key+'.Hatch'))docks.get(key+'.Hatch').visible=false;
   if(docks.has(key+'.Stair'))docks.get(key+'.Stair').visible=false;
   host.add(wrap);
   heroGLBs[key]='ready';
   return true;
  }catch(err){
   heroGLBs[key]='fallback';
   console.warn('[v2.3 GLB fallback]',key,err?.message||err);
   return false;
  }
 }
 function preloadHeroes(){
  for(const [k,u] of Object.entries(defaultHeroURLs))loadHeroGLB(k,u);
 }
 return {world,docks,show,hide,maskBase,unmask,setTime,loadHeroGLB,preloadHeroes,heroGLBs}
}
