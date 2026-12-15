// Streets are authored in metres in the same Man Cheung frame as avenue.py.
// Vehicles look along local +X. Crowd rigs look along -Z in Three.js.
import * as T from 'three';
import {clone as cloneSkin} from 'three/addons/utils/SkeletonUtils.js';
import {ave,pier,zone,A,H} from './mesh.js';
import {clamp,angular} from './nav.js';

const PI=Math.PI, {sin,cos,hypot,sqrt,abs,min,max}=Math;
const shape={
  car:{length:2.36,width:.94,r:.311,wheel:/^Wheel_[FR][LR]$/,front:/^Wheel_F/,wheelbase:2.785},
  bus:{length:6.06,width:1.34,r:.49925,wheel:/^B_(Steer|Drive|Tag)_[LR]$/,front:/^B_Steer/,wheelbase:5.6},
  van:{length:2.37,width:.93,r:.3465,wheel:/^V_(Front|Aft)_[LR]$/,front:/^V_Front/,wheelbase:2.57}
};

// Survey alignments in the avenue frame. Entry and exit match lanes instead
// of the centre of the OSM way. The player uses a separate lane throughout.
// 675837667, 771254499, 180200633, 837526458, 1177805161, 1177805160.
const east=[[-137,5.94],[-102,5.94],[-66,5.94],[-24,5.94],[32,5.94],[79,5.94],
  [101,6.02],[107.6,6.1],[116.9,5.79],[123.7,5.1],[135.13,3.6],[153.18,2.65],
  [161.85,2.32],[188.02,2.68],[224.28,4.28],[260.7,6.54],[301.78,10.99]];
// 960155315, 779579412 on the south side of the clockwise roundabout,
// 253369762, 800839974–976, 301503362, 428478102, 253372658,
// 837526460, 295601844, 46870357. Continue west in the leftmost lane.
const inbound=[[235.7,244.3],[199.3,240.66],[195.1,240.61],[191.11,240.9],[185.62,241.63],
  [174.15,244.29],[169.51,245.05],[163.29,245.13],[157.39,244.10],[149.78,240.72],
  [144.52,237.48],[139.07,233.2],[136.04,230.31],[133.57,224.53],[131.99,218.54],
  [130.75,212.43],[129.44,204.93],[128.96,198.74],[129.07,192.39],[130.46,178.55],
  [132.27,161.79],[133.48,148.04],[134.08,130.29],[134.24,117.67],[134.72,106.96],
  [135.06,102.92],[135.77,91.95],[136.60,53.19],[135.93,29.46],[135.46,14.8],
  [135.13,3.62],[134.25,-1.73],[131.97,-5.63],[128.55,-8.45],[124.03,-9.8],
  [116.63,-10.36],[104.5,-10.43],[50,-10.43],[9,-10.43],[-61,-10.43],
  [-92,-10.43],[-114,-10.43],[-137,-10.43]];

// Resample only once; arc length drives wheel rotation, braking and headway.
function route(nodes){
  const points=nodes.map(([x,y])=>ave(x,y,x>114||y>24?3.959:3.969));
  const spline=new T.CatmullRomCurve3(points,false,'centripetal');
  spline.arcLengthDivisions=1024;
  const length=spline.getLength(),n=Math.ceil(length*1.4),step=length/n;
  const path=spline.getSpacedPoints(n);
  const yaw=path.map((p,i)=>{
    const a=path[max(0,i-1)],b=path[min(n,i+1)];
    return Math.atan2(a.z-b.z,b.x-a.x)
  });
  function station(x,y){
    const p=ave(x,y,3.97);let k=0,best=Infinity;
    for(let i=0;i<=n;i++){const d=p.distanceToSquared(path[i]);if(d<best){k=i;best=d}}
    return k*step
  }
  function sample(s,target){
    const u=clamp(s/step,0,n),i=min(n-1,Math.floor(u));
    if(target)target.lerpVectors(path[i],path[i+1],u-i);
    return angular(yaw[i],yaw[i+1],u-i)
  }
  return {length,station,sample,lights:[]}
}

function signalCycle(scene,eastbound,southbound){
  // Individual crossing clusters, grouped by station. Do not recolour the
  // prototype materials, which are shared across signs and optical heads.
  const crossings=[
    {x:35.7,v:0,offset:1},{x:131,v:24.7,offset:6},
    {x:131,v:110,offset:15},{x:129,v:143,offset:11}
  ];
  for(const q of crossings)q.lenses=[];
  for(const o of scene.children){
    const p=o.children?.[0];
    if(!['TR_PedSignal','TR_TrafficLight'].includes(p?.name))continue;
    const [u,v]=ave.local(o.position);
    const q=crossings.find((r,i)=>i===0?abs(u-r.x)<6:abs(u-r.x)<16&&abs(v-r.v)<5);
    if(!q)continue;
    // The traffic lens faces local -X. North kerb welcomes eastbound traffic.
    if(q===crossings[0]&&p.name==='TR_TrafficLight')o.rotation.y=A+(v<0?PI:0);
    p.traverse(m=>{
      if(!m.isMesh||!/^TR_(Go|Stop|Wait|PedWalk|PedStop)$/.test(m.material?.name))return;
      m.material=m.material.clone();q.lenses.push(m.material)
    })
  }
  eastbound.lights.push([eastbound.station(30.16,5.94),crossings[0]]);
  southbound.lights.push([southbound.station(133.8,146.6),crossings[3]],
    [southbound.station(134.4,113.4),crossings[2]],[southbound.station(135.9,28.25),crossings[1]],
    [southbound.station(40.56,-10.4),crossings[0]]);
  return seconds=>{
    for(const q of crossings){
      const t=(seconds+q.offset)%34,phase=t<23?0:t<25?1:t<26?2:t<32?3:2;
      if(q.phase===phase)continue;
      q.phase=phase;
      const on={TR_Go:phase===0,TR_Wait:phase===1,TR_Stop:phase>=2,TR_PedStop:phase!==3,TR_PedWalk:phase===3};
      for(const m of q.lenses)m.emissiveIntensity=on[m.name]?4.7:0
    }
  }
}

function inside(p,o,l,w,r){
  const dx=p.x-o.position.x,dz=p.z-o.position.z;
  if(abs(dx)>l+w+r||abs(dz)>l+w+r||abs(p.y-o.position.y)>2.24)return false;
  const c=cos(o.rotation.y),s=sin(o.rotation.y);
  const u=max(0,abs(dx*c-dz*s)-l),v=max(0,abs(dx*s+dz*c)-w);
  return u*u+v*v<=r*r
}

function motorpool(ctx,parent){
  const {items:I,scene,cam,streetObject}=ctx;
  const e=route(east),w=route(inbound),lights=signalCycle(scene,e,w);
  lights(0);
  // Keep the last section of the Man Cheung/Man Yiu junction clear.
  e.junction=e.station(135.1,3.6);e.halt=e.station(110.58,6.04);
  w.junction=w.station(135.1,3.6);w.halt=w.station(135.4,15.9);
  const fleet=[],testPoint=new T.Vector3();
  function service(kind,path,x,y,cruise,initial){
    const spec=shape[kind];
    const o=kind==='car'?I.trafficTaxi:streetObject(kind==='bus'?'TR_Bus12M':'TR_Van',ave(x,y,3.96));
    if(!o)return;
    parent.add(o);o.name='Service_'+kind+'_'+fleet.length;
    const wheels=[],front=[],seats=[];
    o.traverse(m=>{
      if(spec.wheel.test(m.name)){wheels.push(m);if(spec.front.test(m.name))front.push(m)}
      if(m.isInstancedMesh)seats.push(m)
    });
    const contact=(kind==='bus'?I.bus:I.van)?.getObjectByName('Contact');
    if(kind!=='car'&&contact)o.add(contact.clone());
    const d=path.station(x,y);
    o.rotation.y=path.sample(d,o.position);
    fleet.push({o,spec,path,d,wheels,front,seats,cruise,speed:initial,spin:0,steer:0});
  }
  // Reuse the non-player cab. The interactive bus stays by the crossing.
  service('car',e,23.8,5.94,10.41,7.58);
  service('van',e,-65.6,5.94,8.67,7.1);
  service('bus',w,136.60,53.19,8.39,6.91);
  service('van',w,9,-10.43,9.34,8.3);
  service('van',w,169.51,245.05,9.13,7.23);
  let permit=null;
  function priority(){
    if(permit&&permit.d>permit.path.junction+permit.spec.length+4.3)permit=null;
    if(permit)return;
    let best=Infinity;
    for(const car of fleet){
      const d=car.path.halt-car.d-car.spec.length;
      if(d< -2||d>29)continue;
      const eta=d/max(1.5,car.speed);
      if(eta<best){permit=car;best=eta}
    }
  }
  function checkRoad(a){
    let gap=Infinity;
    const {d,path,spec:o,speed}=a;
    if(permit&&permit.path!==path&&d<path.halt-o.length+.15)gap=path.halt-d-o.length-.22;
    for(const [s,q] of path.lights){
      const left=s-d-o.length;
      if(left>-.04&&q.phase>0&&(q.phase!==1||left>speed*speed/7.7+.34))gap=min(gap,left-.17)
    }
    for(const b of fleet){
      if(a===b||path!==b.path)continue;
      const r=b.d-d;
      if(r>0)gap=min(gap,r-o.length-b.spec.length-2.31);
    }
    // Sample the actual bend against the oriented box of the taxi, allowing
    // vehicles in adjacent lanes to advance even at a staggered stop.
    const horizon=3.5+speed*.44+speed*speed/6.4;
    const cab=I.cab,hero=I.hero;
    const range=horizon+o.length+4.5;
    const checkCab=cab.position.distanceToSquared(a.o.position)<range*range;
    const checkFoot=hero.position.distanceToSquared(a.o.position)<range*range;
    if(checkCab||checkFoot){
      for(let k=-o.length;k<horizon+.41;k+=.48){
        path.sample(d+o.length+k,testPoint);
        if((checkCab&&inside(testPoint,cab,2.4,.978,o.width+.28))||
           (checkFoot&&testPoint.distanceToSquared(hero.position)<(o.width+.5)**2)){
          gap=min(gap,k-.66);break
        }
      }
    }
    return max(0,gap)
  }
  function move(a,dt){
    const {o,path,spec}=a;
    const bend=angular(0,path.sample(a.d+6)-path.sample(a.d-3),1);
    const limit=min(a.cruise,sqrt(17.8/max(.012,abs(bend))));
    const space=checkRoad(a);
    const speed=min(limit,sqrt(5.55*space));
    a.speed=clamp(speed,a.speed-4.7*dt,a.speed+1.83*dt);
    const step=min(a.speed*dt,space);
    if(step<a.speed*dt)a.speed=0;
    a.d+=step;
    a.spin=(a.spin-step/spec.r)%(2*PI);
    if(a.d>=path.length){
      path.sample(0,testPoint);
      // Entrances lie beyond the built block. Nobody appears beside a player
      // who has driven to an edge, nor into a tailback on the same route.
      if(cam.position.distanceToSquared(testPoint)>82**2&&
         cam.position.distanceToSquared(o.position)>82**2&&
         I.cab.position.distanceToSquared(testPoint)>20**2&&
         !fleet.some(b=>b!==a&&b.path===path&&b.d<24)){
        a.d=0;a.speed=a.cruise*.76
      }else{a.d=path.length;a.speed=0}
    }
    o.rotation.y=path.sample(a.d,o.position);
    const distance=cam.position.distanceToSquared(o.position);
    o.visible=distance<(spec===shape.bus?143:119)**2;
    if(!o.visible)return;
    for(const s of a.seats)s.visible=distance<42**2;
    for(const j of a.wheels)j.rotation.z=a.spin;
    const turn=Math.atan(spec.wheelbase*bend/9);
    a.steer=angular(a.steer,turn,1-Math.exp(-8*dt));
    for(const j of a.front)j.rotation.y=a.steer;
  }
  return {
    step(time,dt){
      lights(time);priority();
      for(const a of fleet)move(a,dt)
    },
    collides(p,r){
      for(const a of fleet)if(inside(p,a.o,a.spec.length,a.spec.width,r))return true;
      return false
    }
  }
}

// The polygon lists are [exterior, ...holes]. Obstacles and shop footprints
// use city east/north, the older avenue furniture uses local u/v.
function polygon(ring){
  let l=Infinity,b=Infinity,r=-Infinity,t=-Infinity;
  for(const [x,y] of ring){l=min(l,x);b=min(b,y);r=max(r,x);t=max(t,y)}
  return (x,y,pad=0)=>{
    if(x<l-pad||x>r+pad||y<b-pad||y>t+pad)return false;
    let odd=false;
    for(let j=ring.length-1,i=0;i<ring.length;j=i++){
      const a=ring[j],c=ring[i],dx=c[0]-a[0],dy=c[1]-a[1];
      if((a[1]>y)!==(c[1]>y)&&x<a[0]+(y-a[1])*dx/dy)odd=!odd;
      if(pad&&min(a[0],c[0])-pad<x&&max(a[0],c[0])+pad>x&&min(a[1],c[1])-pad<y&&max(a[1],c[1])+pad>y){
        const u=clamp(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy||1),0,1);
        if((x-a[0]-dx*u)**2+(y-a[1]-dy*u)**2<pad*pad)return true
      }
    }
    return odd
  }
}

function pavements(zones){
  const g=zones.avenue,paths=(g.paths||[]).map(poly=>poly.map(polygon));
  const walls=[],blocks=(g.newWalls||[]).map(polygon),fixtures=g.obstacles||[];
  const open=new Set(g.porous||[]);
  for(const [name,lo,hi,p] of zones.footprints||[]){
    if(lo>5.88||hi<4.1||open.has(String(name))||name==='P7'||!p?.length)continue;
    if(p.some(([x,y])=>x>-64&&x<245&&y>-99&&y<186))walls.push(polygon(p))
  }
  const nearSigns=(g.objects||[]).filter(v=>/Sign|StreetName|Light|PedSignal/.test(v[0]));
  function clear(p,region){
    const x=p.x,y=-p.z,[u,v]=ave.local(p);
    if(region==='ave'){
      if(v<13.81&&v> -28.91||v>20.35||v< -33.01)return false;
      if((g.bounds||[]).some(([a,b,c,d])=>u>a-.43&&u<c+.43&&v>b-.43&&v<d+.43))return false;
      if((abs(u-79.2)<1.19||abs(u-94.14)<1.19)&&(abs(v-17.74)<1.14||abs(v+31.38)<1.14))return false
    }
    if(region==='road'){
      // Require the body and both footsteps to remain inside the actual paving.
      if(!paths.some(([outer,...cutouts])=>outer(x,y)&&outer(x-.48,y)&&outer(x+.48,y)&&
        outer(x,y-.48)&&outer(x,y+.48)&&!cutouts.some(h=>h(x,y,.52))))return false
    }
    if(region==='pier'){
      const [a,b]=pier.local(p);
      if(abs(a)>12.64||b> -40.12||b< -57.39)return false
    }
    if(blocks.some(fn=>fn(x,y,.46))||(region!=='ave'&&walls.some(fn=>fn(x,y,.42))))return false;
    for(const [x0,y0,w,h,r,type] of fixtures){
      const dx=x-x0,dy=y-y0;
      if(abs(dx)>w+h+1||abs(dy)>w+h+1)continue;
      if(type==='circle'){if(dx*dx+dy*dy<(w+.46)**2)return false}
      else if(abs(dx*cos(r)+dy*sin(r))<w+.46&&abs(dy*cos(r)-dx*sin(r))<h+.46)return false
    }
    return !nearSigns.some(([,sx,sy])=>(sx-u)**2+(sy-v)**2<.88**2)
  }
  // Scan several offsets once at startup. Choose a single uninterrupted part
  // instead of stepping across a driveway, planter, column or retaining wall.
  function corridor(region,layout,lo,hi,offsets){
    let best=null,score=6.3;
    const n=Math.ceil((hi-lo)*2.3);
    for(const offset of offsets){
      let first=null;
      for(let i=0;i<=n;i++){
        const q=layout(lo+(hi-lo)*i/n,offset);
        if(!clear(q,region)){first=null;continue}
        if(!first)first=q;
        const d=first.distanceTo(q);
        if(d>score){best=[first,q];score=d}
      }
      if(score>.86*(hi-lo))break
    }
    return best
  }
  return {clear,corridor}
}

// The Blender crowd uses an 8×8 swatch atlas. Redirect only the fabric
// swatch, leaving skin, hair, props, normals and the original material intact.
function wardrobe(){
  const cache=new WeakMap();
  return (copy,style,tone)=>{
    const src={OfficeWalk:41,FerryWait:11,SatchelWalk:53,Umbrella:34,Driver:18}[style];
    if(src===tone||tone==null)return;
    copy.traverse(mesh=>{
      const geom=mesh.geometry;
      if(!mesh.isSkinnedMesh||!geom?.attributes.uv||!mesh.material?.name?.includes('Commuters'))return;
      let variants=cache.get(geom);
      if(!variants)cache.set(geom,variants=new Map());
      if(!variants.has(tone)){
        const g=new T.BufferGeometry(),uv=geom.attributes.uv.clone();
        for(const key in geom.attributes)g.setAttribute(key,geom.attributes[key]);
        g.setIndex(geom.index);g.setAttribute('uv',uv);
        g.groups=geom.groups.map(k=>({...k}));
        const a=(src%8+.5)/8,b=1-((src>>3)+.5)/8;
        for(let i=0;i<uv.count;i++)if(abs(uv.getX(i)-a)<.002&&abs(uv.getY(i)-b)<.002)
          uv.setXY(i,(tone%8+.5)/8,1-((tone>>3)+.5)/8);
        variants.set(tone,g)
      }
      mesh.geometry=variants.get(tone)
    })
  }
}

function commuters(ctx,parent){
  const {model,items:I,cam,place,paint}=ctx,g=model.crowd;
  const paths=pavements(ctx.zones),people=[],drivers=[],tint=wardrobe();
  const shadow=I.hero.getObjectByName('Contact');
  const clips={OfficeWalk:'Office_Walk',FerryWait:'Ferry_Wait',SatchelWalk:'Satchel_Walk',Umbrella:'Rain_Walk',Driver:'Driver_Idle'};
  function body(type,tone,owner,pos,angle,scale){
    const template=g.scene.getObjectByName('Crowd_'+type),clip=g.animations.find(c=>c.name===clips[type]);
    if(!template||!clip)return;
    const copy=cloneSkin(template),o=new T.Group();
    tint(copy,type,tone);o.name='Central_'+type+'_'+owner.children.length;o.add(copy);
    place(o,pos,angle,scale,owner);paint(o,type!=='Driver');
    const driver=type==='Driver';
    if(!driver&&shadow)o.add(shadow.clone());
    const mixer=new T.AnimationMixer(copy),action=mixer.clipAction(clip).play();
    const start=((people.length+drivers.length+1)*.61803398875)%1;
    mixer.setTime(start*clip.duration);
    return {o,mixer,action,clip,scale,delay:0,start}
  }
  function wait(region,pos,yaw,tone,scale=1){
    if(!paths.clear(pos,region))return;
    const a=body('FerryWait',tone,parent,pos,yaw,scale);
    if(a)people.push({...a,station:true})
  }
  function walk(type,line,fraction,reverse,speed,tone,scale=1){
    if(!line)return;
    const [p,q]=line,length=p.distanceTo(q);
    const pos=p.clone().lerp(q,fraction),yaw=Math.atan2(p.x-q.x,p.z-q.z);
    const a=body(type,tone,parent,pos,yaw+(reverse?PI:0),scale);
    if(!a)return;
    const stride=1.4*(type==='SatchelWalk'?.982:type==='Umbrella'?.962:1)*scale;
    people.push({...a,p,q,yaw,length,dir:reverse?-1:1,u:fraction*length,speed,
      pause:0,rate:a.clip.duration/stride,vel:speed})
  }
  // A short queue at the station kerb, commuters walking under the awnings.
  const avenue=(y,lo,hi)=>paths.corridor('ave',x=>ave(x,y,4.117),lo,hi,[0]);
  wait('ave',ave(-9.2,-29.75,4.117),A+.47,28,.991);
  walk('SatchelWalk',avenue(19.41,-42,21),.534,false,1.16,16,.991);
  walk('OfficeWalk',avenue(-30.8,-24,57),.52,true,1.27,11,1.017);
  wait('ave',ave(34.08,14.53,4.117),A+3.05,53,1.047);
  walk('OfficeWalk',avenue(19.6,42,105),.427,false,1.11,28,.974);
  walk('SatchelWalk',avenue(-32.52,17,74),.461,true,1.15,18,1.045);
  // Man Yiu on both sides of the dual carriageway. The west side is the
  // narrow IFC forecourt, the east has a different kerb and shop setback.
  const along=(lo,hi,x0,x1,sign)=>paths.corridor('road',
    (v,shift)=>ave(x0+(x1-x0)*(v-lo)/(hi-lo)+sign*shift,v,4.108),
    lo,hi,[0,.67,1.56,2.45,3.51,4.63,5.77,7.2]);
  walk('OfficeWalk',along(26,49,119.1,119.2,-1),.29,false,1.24,16);
  walk('SatchelWalk',along(58,103,118.94,118.31,-1),.54,true,1.07,11,.973);
  walk('OfficeWalk',along(58,83,143.91,143.37,1),.24,true,1.19,41,.983);
  walk('SatchelWalk',along(85,109,143.25,142.46,1),.18,false,1.21,28,1.033);
  walk('OfficeWalk',along(145,177,141.36,138.71,1),.23,false,1.12,53,.981);
  walk('SatchelWalk',along(141,167,116.83,114.1,-1),.4,false,1.23,18);
  walk('OfficeWalk',along(176,210,113.84,107.47,-1),.79,true,1.15,12,.971);
  // The arcade has a full-height open centre between shop bays, a 4.11 m
  // floor, and a second 4.135 m apron. Keep its central route to the pier free.
  const quay=(kind,lo,hi,layout)=>paths.corridor(kind,layout,lo,hi,[0]);
  wait('arcade',pier(-3.21,-75.28,.011),H+.37,16,1.04);
  walk('SatchelWalk',quay('arcade',-75.2,-61.7,y=>pier(3.7,y,.011)),.81,false,1.081,11);
  walk('OfficeWalk',quay('arcade',8.55,39.5,x=>pier(x,-62.78,.011)),.297,false,1.143,28,.981);
  walk('OfficeWalk',quay('pier',-56.7,-40.16,y=>pier(-2.81,y,.036)),.429,false,1.16,18,.962);
  wait('pier',pier(7.23,-46.74,.036),H+2.71,53,1.006);
  walk('SatchelWalk',quay('pier',-56.2,-41.8,y=>pier(9.64,y,.036)),.069,true,1.18,16,.983);

  // The driver rig already has the 90° seated hips and hands. The clone
  // is attached to the vehicle, never added to the player's interaction list.
  function driver(o,kind){
    if(!o)return;
    const where=kind==='bus'?[5.005,.253,.685]:kind==='van'?[1.277,.281,.396]:[-.144,.0,.401];
    const a=body('Driver',kind==='bus'?41:kind==='van'?16:18,o,new T.Vector3(...where),-PI/2,1);
    if(a)drivers.push({...a,car:o})
  }
  for(const o of parent.children)if(o.name.startsWith('Service_'))driver(o,o.name.split('_')[1]);
  driver(I.standTaxi,'car');driver(I.bus,'bus');
  const hall=ctx.zones.avenue.exchange,layover=[];
  if(hall?.buses){
    for(const [x,y,z,r,lane] of hall.buses){
      const bus=ctx.streetObject('TR_Bus12M',zone(x,y,z),r);
      bus.userData.radius=113;bus.name='Exchange_'+lane;
      const footprint=I.bus.getObjectByName('Contact');
      if(footprint)bus.add(footprint.clone());
      layover.push(bus);driver(bus,'bus')
    }
    for(const [x,y,z,r,tone,scale] of hall.waiting){
       const a=body('FerryWait',tone,parent,zone(x,y,z),r,scale);
       if(a)people.push({...a,station:true})
    }
    console.log('Exchange: buses / passengers',layover.length,hall.waiting.length)
  }

  const point=new T.Vector3();
  function step(a,dt){
    if(a.station)return dt;
    if(a.pause>0){
      a.pause-=dt;
      a.o.rotation.y=angular(a.o.rotation.y,a.yaw+(a.dir<0?PI:0),1-Math.exp(-dt*5.6));
      return dt*.22
    }
    const dist=a.dir>0?a.length-a.u:a.u;
    let goal=a.speed*clamp(dist/.75,.19,1);
    point.lerpVectors(a.p,a.q,clamp((a.u+a.dir*.61)/a.length,0,1));
    if(point.distanceToSquared(I.hero.position)<.88**2||inside(point,I.cab,2.35,.94,.46))goal=0;
    a.vel=clamp(goal,max(0,a.vel-dt*3.12),a.vel+dt*1.91);
    const ds=min(dist,a.vel*dt);a.u+=a.dir*ds;
    a.o.position.lerpVectors(a.p,a.q,a.u/a.length);
    if(dist-ds<.002){a.dir*=-1;a.pause=.83+.571*a.start;a.vel=0}
    return ds*a.rate
  }
  return {
    step(dt){
      for(const a of people){
        const dtClip=step(a,dt);
        const d=a.o.position.distanceToSquared(cam.position);
        a.o.visible=d<81**2;
        a.delay+=dtClip;
        if(a.o.visible&&(d<29**2||a.delay>.062)){a.mixer.update(a.delay);a.delay=0}
      }
      for(const a of drivers){
        a.o.visible=a.car.visible&&a.car.position.distanceToSquared(cam.position)<32**2;
        if(a.o.visible)a.mixer.update(dt)
      }
    },
    collides(p,r){
      for(const bus of layover)if(inside(p,bus,shape.bus.length,shape.bus.width,r))return true;
      for(const a of people)if(p.distanceToSquared(a.o.position)<(.285+r)**2)return true;
      return false
    }
  }
}

export function initStreetLife(ctx){
  const layer=new T.Group();layer.name='Central_street_life';ctx.scene.add(layer);
  const traffic=motorpool(ctx,layer),crowd=commuters(ctx,layer);
  let clock=0;
  return {
    update(dt){
      clock+=dt;
      traffic.step(clock,dt);crowd.step(dt)
    },
    collides(p,radius=0){
      return traffic.collides(p,radius)||crowd.collides(p,radius)
    }
  }
}
