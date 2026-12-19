
// Transport groups share the original scene, camera, materials, and metric datum.
function makeDistrict(T,ctx,data) {
 const {scene,items,renderer}=ctx, world=new T.Group(), docks=new Map(),blocks=[], hidden=new Set();
 world.name='2077 / TRANSIT 2.2';world.visible=false;scene.add(world);
 const basic=o=>new T.Basic({side:0,...o}),std=o=>new T.Std({side:0,vertexColors:true,roughness:.61,metalness:.035,...o});
 const materials=[std({}),std({side:2,transparent:true,opacity:.16,depthWrite:false,roughness:.14,metalness:.14,forceSinglePass:true}),basic({side:2,vertexColors:true,toneMapped:false}),std({metalness:.59,roughness:.31}),std({metalness:.41,roughness:.235})];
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
   b.setAttribute('normal',new T.Attr(row.n,3,true));b.setAttribute('color',new T.Attr(row.c,3,true));b.computeBoundingSphere();
   const o=new T.Mesh(b,materials[row.style]);o.name=row.k||row.zone;o.receiveShadow=row.style!==1&&row.style!==2;
   o.castShadow=(row.style===0||row.style===3)&&row.k!=='Hand'&&(!!row.k||row.zone==='IFC');
   o.matrixAutoUpdate=false;
   if(!row.k)blocks.push([o,b.boundingSphere,row.style]);group(row.k).add(o)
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
