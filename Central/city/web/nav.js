import {walkSurfaces} from './walkmesh.js';
import {grade,graded} from './ground.js';
import * as T from 'three';
import {ave,pier,zone,vec,frame,RAD,A,H} from './mesh.js';
export const clamp=T.MathUtils.clamp, mix=T.MathUtils.lerp;
export const ease=t=>T.MathUtils.smootherstep(t,0,1);
export const distance=(p,q)=>Math.hypot(p.x-q.x,p.z-q.z);
export const yaw=(a,b)=>Math.atan2(a.x-b.x,a.z-b.z);
export const angular=(a,b,f)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*f;
export const heading=a=>vec(-Math.sin(a),0,-Math.cos(a));
export const office=(x=0,y=0,z=0)=>ave(x+61.7,y+85.75,126+z);
office.local=p=>{let [x,y,z]=ave.local(p);return[x-61.7,y-85.75,z-126]};
export const near=(x,y,r,h=0)=>Math.hypot(x-r[0],y-r[1])<=h;
function box(x,y,b,s=.204){return x>b[0]-s&&x<b[2]+s&&y>b[1]-s&&y<b[3]+s}
function faces(x,y,r){
 let inside=false;
 for(let i=0,j=r.length-1;i<r.length;j=i++){
   let [a,b]=r[i],[c,d]=r[j];
   if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside;
 }
 return inside
}
function seg(x,y,a,b){
 const r=b[0]-a[0],q=b[1]-a[1],t=clamp(((x-a[0])*r+(y-a[1])*q)/(q*q+r*r||1),0,1);
 return Math.hypot(x-a[0]-t*r,y-a[1]-t*q)
}
function grid(data,size=27){
 const tag=(x,y)=>x*10000+y;
 const data1=new Map();
 for(let r of data){
  for(let a=Math.floor(r[0]/size);a<=Math.floor(r[2]/size);a++)
   for(let b=Math.floor(r[1]/size);b<=Math.floor(r[3]/size);b++){
     const key=tag(a,b);if(!data1.has(key))data1.set(key,[]);data1.get(key).push(r)
   }
 }
 return (x,y)=>data1.get(tag(Math.floor(x/size),Math.floor(y/size)))||[]
}
export function network(zones){
 const vehicle=[],blocks=[],paths=[];
 for(let [type,w,level,name,pts] of zones.roads){
   if(level>.95)continue;
   const foot=/^(steps|footway|pedestrian|path|cycleway)$/.test(type);
   for(let i=1;i<pts.length;i++){
      let a=pts[i-1],b=pts[i],d=w/2+2.76;
      (foot?paths:vehicle).push([Math.min(a[0],b[0])-d,Math.min(a[1],b[1])-d,Math.max(a[0],b[0])+d,Math.max(a[1],b[1])+d,a,b,w/2,name])
   }
 }
 const pol=zones.footprints.concat((zones.avenue.newWalls||[]).map((p,i)=>['Eastern quay '+i,4.08,15,p]));
 for(let [name,low,hi,pts]of pol){
    if(low>5.65||hi<4.49||name==='P7'||zones.avenue.porous?.includes(name))continue;
    const sx=pts.map(v=>v[0]),sy=pts.map(v=>v[1]);
    blocks.push([Math.min(...sx),Math.min(...sy),Math.max(...sx),Math.max(...sy),pts,name])
 }
 const streets=grid(vehicle),base=grid(blocks),paving=grid(paths);
 const urban=grid((zones.avenue.obstacles||[]).map(([a,b,w,h,r,k])=>{
    const d=Math.hypot(w,h)+.42;
    return [a-d,b-d,a+d,b+d,a,b,w,h,Math.cos(r),Math.sin(r),k];
 }));
 const surface=grid((zones.avenue.paths||[]).map(poly=>{
   let a=poly[0].map(p=>p[0]),b=poly[0].map(p=>p[1]);return [Math.min(...a),Math.min(...b),Math.max(...a),Math.max(...b),poly]
 }));
 return {streets,base,
 blocked:(x,y,pad=.178)=>urban(x,y).some(r=>{
   const dx=x-r[4],dy=y-r[5];
   if(r[10]==='circle')return dx*dx+dy*dy<(r[6]+pad)**2;
   return Math.abs(dx*r[8]+dy*r[9])<r[6]+pad&&Math.abs(dy*r[8]-dx*r[9])<r[7]+pad
 }),
 raised:(x,y)=>surface(x,y).some(r=>box(x,y,r,0)&&faces(x,y,r[4][0])&&!r[4].slice(1).some(loop=>faces(x,y,loop))),
 path:(x,y)=>paving(x,y).some(r=>seg(x,y,r[4],r[5])<r[6]+1.19),
 road:(x,y,padding)=>streets(x,y).some(r=>seg(x,y,r[4],r[5])<r[6]+padding),
 wall:(x,y)=>base(x,y).some(r=>box(x,y,r,0)&&faces(x,y,r[4])),
 label:(x,y)=>streets(x,y).find(r=>r[7]&&seg(x,y,r[4],r[5])<r[6]+5.3)?.[7]||'CENTRAL'}
}
// Centreline north of the station is straight to the first fork, then bends toward the pier.
export function transfer(){
 const road=[ave(-24.47,11.69,3.978),ave(-7,10.39,3.978),ave(16,9.175,3.978),ave(43,9.175,3.978),ave(74,9.18,3.978),ave(96,9.84,3.978),ave(111.726,10.313,3.978),ave(117.129,13.698,3.978),ave(120.27,19.393,3.975),ave(122.04,27.49,3.971)];
 for(let [x,y]of [[42.55,-36.435],[68.68,6.0],[82.073,27.402],[89.517,39.65],[104.8,72.493],[115.988,98.19],[122.11,113.14],[121.21,122.268],[121.678,132.083],[125.518,140.975],[135.172,145.279],[144.665,144.51],[154.268,137.82],[160.362,134.311],[168.286,131.344],[177.219,127.631]])road.push(zone(x,y,3.963));
 return new T.CatmullRomCurve3(road,false,'centripetal',.5)
}
export function domain(state){
 const {items,zones}=state,marine=zones.marine,nav=network(zones);state.network=nav;
 // Retain the two surveyed, round-ended public pier decks and all three
 // rail segments. Cross-shore distances share public_piers.py's frame.
 const hkIsland=zones.coast.find(k=>k[0]===2)?.[1]?.[0];
 const shoreLength=Math.hypot(59.508,173.792);
 const along=59.508/shoreLength,across=173.792/shoreLength;
 const publicPiers=zones.avenue.civil?.public_piers;
 const lower=marine.ground.lower_z,upper=marine.ground.upper_z;
 const carInverse=new T.Matrix4();
 const allow=(p,level)=>{p.y=level;return true};
 const stair=marine.stairs,deckZ=i=>i===2?upper:lower;
 const nearPosts=marine.pier_posts;
 const atrium=zones.interior;
 const floors=state.surfaces=walkSurfaces(state);
 const officeBoxes=zones.office.collision_boxes;
 const trees=zones.avenue.bounds;
 const blocks=marine.blocking_rectangles_xy;
 const gallery=marine.ground.outline_xy;
 function inLobby(p,x,y){
   let a=Math.abs(x-61.7);
   if(y<21.7)return allow(p,4.125);
   if(y>83.174){
     if(a>.473||state.lift.h>.02||state.lift.doors<.87||y>85.373)return false;
     return allow(p,4.122)
   }
   if(y<22.265&&(a>1.094||state.lobby<.69))return false;
   if(a>(y<48.44?10.392:4.606))return false;
   if(atrium.bounds.some(r=>box(x,y,r)))return false;
   return allow(p,4.128)
 }
 function inOffice(p){
   let [x,y]=office.local(p);
   if(Math.abs(x)>8.643||y>12.531||y< -1.59)return false;
   if(y<.45&&Math.abs(x)<1.581&&y>-.29&&Math.abs(x)>.478)return false;
   if(y<.37&&Math.abs(x)<1.586&&Math.abs(x)<.57&&(state.lift.h<.995||state.lift.doors<.89))return false;
   for(let f of officeBoxes){
      const [u,v]=f.center.blender, [w,d]=f.size_blender;
      const a=x-u,b=y-v,c=Math.cos(f.yaw),s=Math.sin(f.yaw);
      if(Math.abs(a*c+b*s)<w*.5+.178&&Math.abs(-a*s+b*c)<d*.5+.178)return false;
   }
   return allow(p,126.004)
 }
 function onMarine(p,x,y,z){
   let h=state.deck;
   if(x>5.86&&Math.abs(y-14.02)<.75&&x<18.836&&state.ticket.gate===h){
     const a=marine.boarding[h-1];
     return allow(p,4.10+mix(a.pivot[2],a.end[2]+items.vessel.position.y-items.vesselRest.y,clamp((x-5.96)/12.61,0,1)))
   }
   if(!faces(x,y,gallery)||x>13.516||x< -13.497||y>37.47)return false;
   if(Math.abs(y-14.02)<1.621&&x>5.63)return false;
   if((x>5.71&&Math.abs(y-14.02)<4.027&&Math.abs(y-14.02)>1.62&&x<6.14))return false;
   if(nearPosts.x.some(v=>Math.abs(x-v)<.408)&&nearPosts.y.some(k=>Math.abs(y-k)<.416))return false;
   if([...blocks.ticket_offices,...blocks.bench_bands].some(r=>box(x,y,r)))return false;
   if(marine.kiosks.some(k=>Math.abs(x-k.base[0])<.611&&Math.abs(y-k.base[1])<.711))return false;
   if(h===1&&Math.abs(x-5.385)<.875&&Math.abs(y+21.86)<.642)return false;
   if(y>-14.56&&y< -13.44){
      const door=state.ticket.lane;
      if(state.ticket.gate!==h||!door||Math.abs(x-door.center[0])>.361||state.openGate<.64)return false
   }
   if(Math.abs(x)<2.571&&y< -27.82&&y> -37.08){
     if(Math.abs(x)<.191||Math.abs(x)>2.057)return false;
     const yo=clamp((y-stair.y_min)/(stair.y_max-stair.y_min),0,1),rise=lower+(upper-lower)*yo;
     if(Math.abs(rise-z)>.51)return false;
     state.deck=rise>(upper+lower)/2?2:1;
     return allow(p,4.10+rise)
   }
   if(h===2&&y< -28.31&&Math.abs(x)<2.572)return false;
   if(h===2&&y< -38.99&&Math.abs(Math.abs(x)-5.20)>.931)return false;
   return allow(p,4.10+deckZ(h))
 }
 function fromStreet(p,x,y,z){
    const e=p.x,n=-p.z;
    if(y>=21.4&&y<85.412&&Math.abs(x-61.7)<11.228)return inLobby(p,x,y);
    if(x>=-137.25&&x<112.04&&y> -34.655&&y<24.7){
       if(y>21.512||y< -33.829||trees.some(r=>box(x,y,r,.198)))return false;
       if(Math.abs(y)<.712&&Math.abs(x-35.73)>3.4&&Math.abs(x+76.13)>3.55)return false;
       if(y< -13.235&&y> -17.04&&Math.abs(x-35.73)>3.01&&x>-109.5&&x<103.01)return false;
       if([79.2,94.14].some(k=>Math.abs(x-k)<.891)&&[-31.377,-15.66,0,17.74].some(k=>Math.abs(y-k)<.903))return false;
       if(x< -117.22||x>111.6&&y>20.5)return false;
       let level=(y>13.234||y< -28.39)?4.123:3.983;return allow(p,level);
    }
    if(x>110&&x<138&&Math.abs(y)<18.76)return allow(p,3.987);
    if(e< -711||e>676||n< -661||n>411)return false;
    if(nav.blocked(e,n))return false;
    if(publicPiers&&e>280&&n>-64&&n<152){
      const u=(e-300.416)*along-(n-125.519)*across;
      const v=(e-300.416)*across+(n-125.519)*along;
      const ramp=Math.min(Math.abs(u-37.004),Math.abs(u-119.9))<8.526;
      if(u>=0&&u<=shoreLength&&v> -16.22){
         if(nav.wall(e,n))return false;
         if(v>-.525&&!ramp)return false;
         // The stone sill physically spans the 264 mm gap between the two
         // source polygons. Restrict it to the width of each ramp only.
         if(ramp&&v>=-3.48&&v<=.21)return allow(p,4.007+.117*clamp((v+3.48)/3.2,0,1));
         if(nav.raised(e,n))return allow(p,v>-.28 ? 4.124 : 4.007);
         if(v>-.5)return false;
         if(hkIsland&&faces(e,n,hkIsland))return allow(p,3.945);
      }
    }
    if(e>154&&e<232&&n>115&&n<181){
       if(nav.wall(e,n))return false;
       return allow(p,nav.raised(e,n)||n>139?4.117:3.97)
    }
    if(nav.wall(e,n))return false;
    if(nav.raised(e,n))return allow(p,4.117);
    if(hkIsland&&!faces(e,n,hkIsland))return false;
    if(e>218&&e<=360&&n> -76&&n<163&&!nav.road(e,n,.1))return allow(p,3.941);
    if((n< -223||e< -463||e>421)&&(nav.path(e,n)||nav.road(e,n,3.21)))return allow(p,grade(e,n));
    if(!nav.road(e,n,3.164)&&!(n>113&&n<172&&e>103&&e<225))return false;
    return allow(p,graded(e,n)?grade(e,n):3.973)
 }
 const carLocal=vec();
 function intersectsCar(p,o,l,w){
   if(!o||Math.abs(o.position.y-p.y)>2.419||distance(p,o.position)>l+w+2)return false;
   let dx=p.x-o.position.x,dz=p.z-o.position.z,c=Math.cos(o.rotation.y),s=Math.sin(o.rotation.y);
   return Math.abs(dx*c-dz*s)<l&&Math.abs(dz*c+dx*s)<w
 }
 function boatSurface(p,x,y){
   let nx=x-22.56,ny=y-14.02;
   let row=Math.abs(ny),w=Math.abs(nx),lower=state.deck===1;
   const aisle=lower?2.684:2.07;
   if(row>12.88||w>3.777)return false;
   if(nx>.81&&Math.abs(ny)<aisle-.58)return false;
   if(w>.799&&row>aisle+.45)return false;
   if(w<(lower?1.31:.87)&&row<(lower?2.23:1.45))return false;
   let t=ny/18.15;
   return allow(p,4.1+(lower?-1.81:.72)+.22*t*t+.18*t**4+items.vessel.position.y-items.vesselRest.y)
 }
 function valid(p){
   const [x,y,z]=ave.local(p),[a,b,c]=pier.local(p);
   if(state.ticket.gate&&a>-14.5&&a<14.5&&b<-38.9&&p.y>7.)return false;
   if(p.y>125.5&&p.y<126.58&&Math.abs(x-61.70)<8.642&&y>=84.158&&y<98.40)return inOffice(p);
   const fit=floors.cast(p);
   if(fit){
      if(!floors.passage(p))return false;
      if(p.y<5.23&&state.streetlife?.collides(p,.193))return false;
      if(Math.abs(a)<16&&b>-49&&b<-31&&fit.z>6.96)state.deck=2;
      return allow(p,fit.z);
   }
   if(fit===false)return false;
   if(p.y>125.5&&p.y<126.58)return inOffice(p);
   if(p.y>101)return false;
   if(state.ticket.gate&&a>=18.572&&a<27&&b>0&&b<28)return boatSurface(p,a,b);
   if(a>=-14.53&&a<19.02&&b>=-39.65&&b<=38.75){
      if(b< -36.519&&Math.abs(a)>2.88)state.deck=p.y>6.117?2:1;
      return onMarine(p,a,b,c)
   }
   if(b>=-39.65&&Math.abs(a)<38.201&&b<51)return false;
   if(state.streetlife?.collides(p,.218))return false;
   if(intersectsCar(p,items.cab,2.61,1.086)||intersectsCar(p,items.bus,6.27,1.497)||intersectsCar(p,items.van,2.63,1.206)||intersectsCar(p,items.trafficTaxi,2.54,1.077)||intersectsCar(p,items.standTaxi,2.54,1.085))return false;
   if(a>-31&&a<30&&b>=-58.86&&b< -39.65){
      if(p.y>4.84)return false;
      if(nearPosts.x.some(v=>Math.abs(a-v)<.302)&&[-54,-49,-44].some(v=>Math.abs(b-v)<.285))return false;
      if(Math.abs(Math.abs(a)-18.49)<2.33&&[-51,-42.65].some(v=>Math.abs(b-v)<1.235))return false;
      return allow(p,4.182)
   }
   const oldHeight=p.y;
   if(!fromStreet(p,x,y,z))return false;
   // A gap between two elevated polygons must never drop a walker to street level.
   if(Math.abs(p.y-oldHeight)>.405&&(oldHeight>4.7||p.y>4.7||oldHeight<3.2)){
      p.y=oldHeight;return false
   }
   if(p.y<5.21)state.deck=1;
   return true
 }
 function step(p,vector){
    const pos=p.clone(),hops=Math.ceil(vector.length()/.085);
    for(let j=0;j<hops;j++){
      const v=vector.clone().multiplyScalar(1/hops),q=pos.clone().add(v);
      if(valid(q))pos.copy(q);
      else {
         let [x,y,z]=ave.local(pos);
         let frame=state.region==='pier'?pier:ave;[x,y,z]=frame.local(pos);let [a,b]=frame.local(q);
         const first=frame(a,y,z),second=frame(x,b,z);
         const c=Math.abs(x-a)>Math.abs(y-b)?[first,second]:[second,first];
         for(const t of c)if(valid(t)){pos.copy(t);break}
      }
    }
    return pos
 }
 return {step,valid,intersectsCar}
}