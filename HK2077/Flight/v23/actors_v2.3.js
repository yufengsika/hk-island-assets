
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
 // Only build procedural maps that v2.1 stage.props does not provide (curtain wall & lit office bays)
 const curtainMap=makeTex(512,(c,s)=>{
  c.fillStyle='#c8d4dc';c.fillRect(0,0,s,s);
  for(let gy=0;gy<4;gy++){
   c.fillStyle='rgba(20,28,36,0.78)';c.fillRect(0,gy*128,s,24);
   for(let gx=0;gx<4;gx++){
    const v=152+Math.floor(hash(gx+7,gy+13)*52);
    c.fillStyle=`rgb(${v-16},${v-3},${v+8})`;c.fillRect(gx*128+5,gy*128+28,118,95);
    c.fillStyle='rgba(255,255,255,0.11)';c.fillRect(gx*128+8,gy*128+32,42,87);
   }
  }
  c.strokeStyle='rgba(22,30,38,0.88)';c.lineWidth=6;
  for(let i=0;i<=4;i++){const p=i*128;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 },true);
 const curtainRough=makeTex(512,(c,s)=>{
  c.fillStyle='#1f1f1f';c.fillRect(0,0,s,s);
  c.fillStyle='#6a6a6a';for(let gy=0;gy<4;gy++)c.fillRect(0,gy*128,s,24);
  c.strokeStyle='#b6b6b6';c.lineWidth=8;
  for(let i=0;i<=4;i++){const p=i*128;c.beginPath();c.moveTo(0,p);c.lineTo(s,p);c.stroke();c.beginPath();c.moveTo(p,0);c.lineTo(p,s);c.stroke()}
 });
 const officeMap=makeTex(512,(c,s)=>{
  c.fillStyle='#313a42';c.fillRect(0,0,s,s);
  for(let gy=0;gy<8;gy++)for(let gx=0;gx<4;gx++){
   const lit=hash(gx*3+2,gy*5+1);
   if(lit>.4){
    const w=178+Math.floor(lit*62);
    const cool=hash(gx+17,gy+29)>.62;
    c.fillStyle=cool?`rgb(${Math.floor(w*.8)},${Math.floor(w*.92)},${w})`:`rgb(${w},${Math.floor(w*.86)},${Math.floor(w*.66)})`;
    c.fillRect(gx*128+10,gy*64+10,108,44);
    c.fillStyle='rgba(24,30,36,0.28)';c.fillRect(gx*128+10,gy*64+10,108,14);
   } else {
    c.fillStyle='#2c3944';c.fillRect(gx*128+10,gy*64+10,108,44);
   }
  }
 },true);
 // Baked metric-space AO & bounce lightmap (same formula as Facade_v1.1/src/bake.mjs)
 function makeBakedAO(w,h,pitch,height){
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
   const ao=Math.min(255,Math.max(84,Math.round((open/16)*(.58+.42*edgeY)*255)));
   const lm=Math.min(255,Math.max(36,Math.round(Math.sqrt(bounce*3.2)*255)));
   d[at++]=ao;d[at++]=lm;d[at++]=ao;d[at++]=255;
  }
  cx.putImageData(img,0,0);
  const tx=new T.Canvas(cv);tx.wrapS=1000;tx.wrapT=1000;tx.channel=0;
  return tx;
 }
 const bakedAO=makeBakedAO(64,128,2.2,4.1);
 // Shared live uniform driving indoor/outdoor lookdev parity (Facade_v1.1/src/gate.frag style)
 const uIndoor={value:0};
 function patchArchMaterial(mat,mode){
  mat.customProgramCacheKey=()=>'hk2077-arch-'+mode;
  mat.onBeforeCompile=(sh)=>{
   sh.uniforms.uIndoor=uIndoor;
   sh.vertexShader=sh.vertexShader
    .replace('#include <common>','#include <common>\nvarying vec3 vArchWPos;\nvarying vec3 vArchWNor;')
    .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvArchWPos=(modelMatrix*vec4(transformed,1.0)).xyz;\nvArchWNor=normalize(mat3(modelMatrix)*objectNormal);');
   const head=`#include <common>
uniform float uIndoor;
varying vec3 vArchWPos;
varying vec3 vArchWNor;
float archRand(vec2 a){vec3 m=fract(vec3(a.xyx)*vec3(.1031,.11369,.13787));m+=dot(m,m.yzx+19.19);return fract((m.x+m.y)*m.z);}
float archStripe(float x,float w){float a=max(.0002,fwidth(x));return 1.-smoothstep(w-.45*a,w+.55*a,abs(x));}`;
   let fx='';
   if(mode==='stone'){
    // Two IFC granite joints (2.165m x 1.15m), luminous balanced contrast (never crushed black)
    fx=`
{
 vec2 sg=(abs(vArchWNor.y)>.62)?vArchWPos.xz:vec2(vArchWPos.x+vArchWPos.z,vArchWPos.y);
 vec2 sp=vec2(2.165,1.15);
 vec2 cell=floor(sg/sp);
 vec2 lf=fract(sg/sp)-.5;
 vec2 lm=lf*sp;
 float rc=archRand(cell*1.61);
 float gap=max(archStripe(lm.x,.010),archStripe(lm.y,.009));
 float bev=max(archStripe(lm.x-.016,.006),archStripe(lm.y+.016,.006));
 float aoH=1.-.28*exp(-abs(fract(vArchWPos.y/4.1)*4.1)*2.2);
 diffuseColor.rgb=pow(max(diffuseColor.rgb,vec3(0.)),vec3(1.18))*.94;
 diffuseColor.rgb*=(.88+.20*rc)*aoH;
 diffuseColor.rgb*=1.+bev*.26-gap*.55;
}`;
   }else if(mode==='conc'){
    // Precast architectural concrete module seams (2.4m x 1.6m) — balanced mid-grey, never pitch black
    fx=`
{
 vec2 sg=(abs(vArchWNor.y)>.62)?vArchWPos.xz:vec2(vArchWPos.x+vArchWPos.z,vArchWPos.y);
 vec2 sp=vec2(2.4,1.6);
 vec2 cell=floor(sg/sp);
 vec2 lm=(fract(sg/sp)-.5)*sp;
 float rc=archRand(cell*2.17);
 float gap=max(archStripe(lm.x,.009),archStripe(lm.y,.009));
 float aoH=1.-.25*exp(-abs(fract(vArchWPos.y/4.0)*4.0)*2.0);
 diffuseColor.rgb=pow(max(diffuseColor.rgb,vec3(0.)),vec3(1.15))*.92;
 diffuseColor.rgb*=(.90+.18*rc)*aoH*(1.-gap*.44);
}`;
   }else if(mode==='steel'){
    // Brushed titanium-steel flutes + subtle seam
    fx=`
{
 vec2 sg=(abs(vArchWNor.y)>.62)?vArchWPos.xz:vec2(vArchWPos.x+vArchWPos.z,vArchWPos.y);
 float flute=.5+.5*sin(sg.x*42.+sg.y*12.);
 vec2 lm=(fract(sg/vec2(1.8,2.2))-.5)*vec2(1.8,2.2);
 float seam=max(archStripe(lm.x,.008),archStripe(lm.y,.008));
 diffuseColor.rgb=pow(max(diffuseColor.rgb,vec3(0.)),vec3(1.1))*.96;
 diffuseColor.rgb*=(.86+.22*flute)*(1.-seam*.36);
}`;
   }else if(mode==='coach'||mode==='district'){
    // Balanced architectural facade/storefront/platform contrast (fixes washed-out pastel on streamed 2077 packs!)
    fx=`
{
 vec2 sg=(abs(vArchWNor.y)>.62)?vArchWPos.xz:vec2(vArchWPos.x+vArchWPos.z,vArchWPos.y);
 vec2 sp=vec2(2.2,1.4);
 vec2 cell=floor(sg/sp);
 vec2 lm=(fract(sg/sp)-.5)*sp;
 float rc=archRand(cell*1.73);
 float seam=max(archStripe(lm.x,.008),archStripe(lm.y,.008));
 float aoH=1.-.24*exp(-abs(fract(vArchWPos.y/3.8)*3.8)*2.0);
 diffuseColor.rgb=pow(max(diffuseColor.rgb,vec3(0.)),vec3(1.24))*.90*(.90+.16*rc)*aoH*(1.-seam*.38);
}`;
   }
   // Indoor blowout suppression WITHOUT crushing into black: warm luminous architectural balance
   if(mode!=='glass'){
    fx+=`
if(uIndoor>0.01){
 vec3 clamped=min(diffuseColor.rgb,vec3(.62,.60,.57));
 diffuseColor.rgb=mix(diffuseColor.rgb,clamped,uIndoor*.75);
 diffuseColor.rgb=max(diffuseColor.rgb,vec3(.11,.10,.095)*uIndoor);
 float upW=clamp(vArchWNor.y*.5+.5,0.,1.);
 vec3 iTint=mix(vec3(.82,.84,.88),vec3(1.04,.98,.90),upW);
 diffuseColor.rgb*=mix(vec3(1.),iTint,uIndoor*.45);
}`;
   }
   sh.fragmentShader=sh.fragmentShader
    .replace('#include <common>',head)
    .replace('#include <map_fragment>','#include <map_fragment>'+fx);
   if(mode==='glass'){
    sh.fragmentShader=sh.fragmentShader.replace(
     '#include <opaque_fragment>',
     `float fres=pow(clamp(1.-abs(dot(normalize(vNormal),normalize(vViewPosition))),0.,1.),3.2);
      outgoingLight=outgoingLight*vec3(.52,.68,.82)*(0.72+0.68*fres);
      outgoingLight*=mix(1.,.52,uIndoor);
      #include <opaque_fragment>`
    );
   }
  };
  return mat;
 }
 const materials=[
  // 0: Concrete / corridors / platforms — 4-map PBR + precast seams + polygonOffset against v2.1 street
  patchArchMaterial(std({map:realPaver||undefined,normalMap:realMinNorm||undefined,roughnessMap:realMinRough||undefined,aoMap:bakedAO,aoMapIntensity:.82,roughness:.92,metalness:.02,envMapIntensity:.32,polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:2}),'conc'),
  // 1: Clear transparent glass — deep architectural tint, crisp Fresnel, zero milky haze
  patchArchMaterial(std({side:2,transparent:true,opacity:.14,depthWrite:false,color:0x1b303d,roughness:.05,metalness:.2,envMapIntensity:.95,forceSinglePass:true}),'glass'),
  // 2: Emissive lamps / screens / dials
  basic({side:2,vertexColors:true,toneMapped:false}),
  // 3: Brushed / machined metal — hkSteel + baked AO + anisotropic flute sheen
  patchArchMaterial(std({map:realSteel||undefined,roughnessMap:realSteel||undefined,aoMap:bakedAO,aoMapIntensity:.55,bumpMap:realSteel||undefined,bumpScale:.022,metalness:.86,roughness:.52,envMapIntensity:.98}),'steel'),
  // 4: Building curtain wall spandrels — crisp mullion grid + mineral normal
  patchArchMaterial(std({map:curtainMap,roughnessMap:curtainRough,normalMap:realMinNorm||undefined,bumpMap:realMinNorm?undefined:curtainRough,bumpScale:.024,metalness:.55,roughness:.58,envMapIntensity:1.15}),'coach'),
  // 5: Vehicle coachwork / lift / storefront panels — rich saturated satin finish
  patchArchMaterial(std({roughnessMap:realSteel||undefined,aoMap:bakedAO,aoMapIntensity:.52,metalness:.22,roughness:.58,envMapIntensity:.68}),'coach'),
  // 6: Asphalt / rubber / dark matte — 4-map PBR + polygonOffset against v2.1 Man Cheung St asphalt
  patchArchMaterial(std({map:realAsphalt||undefined,normalMap:realRoadNorm||undefined,roughnessMap:realRoadRough||undefined,aoMap:bakedAO,aoMapIntensity:.65,roughness:.94,metalness:0,envMapIntensity:.22,polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:2}),'conc'),
  // 7: Stone / tile / IFC & station cladding — Two IFC granite joints + 4-map PBR + polygonOffset
  patchArchMaterial(std({map:realGranite||undefined,normalMap:realStoneNorm||realMinNorm||undefined,roughnessMap:realStoneRough||realMinRough||undefined,aoMap:bakedAO,aoMapIntensity:.85,roughness:.88,metalness:.02,envMapIntensity:.36,polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:2}),'stone'),
  // 8: Organic / fabric / POV arm
  patchArchMaterial(std({roughnessMap:realMinRough||undefined,roughness:.88,metalness:0,envMapIntensity:.28}),'coach'),
  // 9: Warm illuminated office towers
  std({map:officeMap,roughnessMap:curtainRough,roughness:.78,metalness:.2,envMapIntensity:.95}),
  // 10: Smooth reflective vehicle / aircraft / lift glass (deep tint + Fresnel, no skyscraper mullions)
  patchArchMaterial(std({side:2,color:0x1a2e3b,roughness:.06,metalness:.36,envMapIntensity:1.35}),'glass')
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
 // Replace raw procedural boxes for Shuttle04 & F2Lift with beveled architectural interiors (Concept #1 & #3)
 if(typeof buildInteriors23==='function'){
  const interiors=buildInteriors23(T,ctx,materials);
  const swapInterior=(key,node)=>{
   const host=docks.get(key);if(!host)return;
   for(const c of host.children)if(c.isMesh)c.visible=false;
   host.add(node);
  };
  swapInterior('Shuttle04',interiors.buildShuttle04());
  swapInterior('F2Lift',interiors.buildF2Lift());
 }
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
 // Upgrade all 19 streamed '2077 / District additions' packs (West Kowloon Sky Street, stations, towers)
 // so they share the exact same 4-map PBR + stone/concrete joints + crisp low-E glass as IFC!
 const upgradedGeos=new WeakSet(),upgradedMats=new WeakSet();
 let lastDistrictCount=-1;
 function upgradeStreamedDistricts(){
  const dist=scene.getObjectByName('2077 / District additions');
  if(!dist||dist.children.length===lastDistrictCount)return;
  lastDistrictCount=dist.children.length;
  dist.traverse(o=>{
   if(!o.isMesh)return;
   const g=o.geometry;
   if(g&&g.attributes?.position&&!g.attributes.uv&&!upgradedGeos.has(g)){
    upgradedGeos.add(g);
    const pos=g.attributes.position,nor=g.attributes.normal,uv=new Float32Array(pos.count*2);
    for(let i=0;i<pos.count;i++){
     const px=pos.getX(i),py=pos.getY(i),pz=pos.getZ(i);
     const ax=nor?Math.abs(nor.getX(i)):0,ay=nor?Math.abs(nor.getY(i)):1,az=nor?Math.abs(nor.getZ(i)):0;
     if(ay>=ax&&ay>=az){uv[2*i]=px*.32;uv[2*i+1]=pz*.32}
     else if(ax>=az){uv[2*i]=pz*.32;uv[2*i+1]=py*.32}
     else{uv[2*i]=px*.32;uv[2*i+1]=py*.32}
    }
    g.setAttribute('uv',new T.Attr(uv,2));
   }
   const mats=Array.isArray(o.material)?o.material:[o.material];
   for(const m of mats){
    if(!m||!m.isMeshStandardMaterial||upgradedMats.has(m))continue;
    upgradedMats.add(m);
    if(m.transparent){
     m.opacity=Math.min(m.opacity??.25,.18);
     m.roughness=.06;m.metalness=Math.max(m.metalness||0,.22);
     m.envMapIntensity=1.05;
     patchArchMaterial(m,'glass');
    }else if(!m.map){
     if(realGranite)m.map=realGranite;
     if(realMinNorm)m.normalMap=realMinNorm;
     if(realMinRough)m.roughnessMap=realMinRough;
     m.aoMap=bakedAO;m.aoMapIntensity=.65;
     m.roughness=Math.max(m.roughness??.7,.72);
     m.envMapIntensity=.52;
     patchArchMaterial(m,'district');
    }
    m.needsUpdate=true;
   }
  });
 }
 // Soft warm 3000K indoor camera fill light (prevents pitch-black rooms/corridors, zero shadow cost)
 const indoorFill=T.PL?new T.PL(0xffdca8,0,20,1.5):null;
 if(indoorFill)world.add(indoorFill);
 const showHand=typeof location!=='undefined'&&location.search.includes('hand=1');
 const indoorCh=new Set([4,5,6,7,8,9,10,11,13,14,15,16,17,18,19,20,21,22,25,26,27,28,37,38,39,40,41,42,50,51,52,53,54,55]);
 let lastIndoor=null;
 function setTime(s){
   let t=s.t,C=s.ch,tracks=data.tracks;
   upgradeStreamedDistricts();
   const indoor=indoorCh.has(C)||ctx.cam.position.y<1.1;
   if(indoorFill){
    indoorFill.position.copy(ctx.cam.position);
    indoorFill.position.y+=.65;
    indoorFill.intensity=indoor?2.8:0;
   }
   if(indoor!==lastIndoor){
    lastIndoor=indoor;
    uIndoor.value=indoor?1:0;
    const k=indoor?.48:1;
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
