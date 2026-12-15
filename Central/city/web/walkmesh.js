// EPSG:2326 local metres. A map cell can own several independent floors at the same X and Y.
// Keep inclines continuous through their lips. No query for a bridge changes the position of a car below it.
import {zone} from './mesh.js';
const key=(x,y)=>Math.floor(x/11)+Math.floor(y/11)*4096;
const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));
function ring(x,y,r,pad){
 let inside=false;
 for(let k=0,j=r.length-1;k<r.length;j=k++){
    const a=r[j],b=r[k],dx=b[0]-a[0],dy=b[1]-a[1];
    if((b[1]>y)!==(a[1]>y)&&x<a[0]+dx*(y-a[1])/dy)inside=!inside;
    if(pad&&x>=Math.min(a[0],b[0])-pad&&x<=Math.max(a[0],b[0])+pad&&y>=Math.min(a[1],b[1])-pad&&y<=Math.max(a[1],b[1])+pad){
      const u=clamp(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy||1),0,1);
      if((x-a[0]-dx*u)**2+(y-a[1]-dy*u)**2<=pad*pad)return true;
    }
 }
 return inside;
}
function inside(x,y,poly,pad){
 if(!ring(x,y,poly[0],pad))return false;
 for(let j=1;j<poly.length;j++)if(ring(x,y,poly[j],0))return false;
 return true
}
function add(table,row,loop,extra=.26){
 let x0=1e6,x1=-1e6,y0=1e6,y1=-1e6;
 for(let [x,y]of loop){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
 if(!Number.isFinite(x0+y0+x1+y1)||x1-x0>4100||y1-y0>4100)throw Error('Invalid walking boundary');
 row.lo=x0-extra;row.bottom=y0-extra;row.hi=x1+extra;row.top=y1+extra;
 for(let a=Math.floor(row.lo/11);a<=Math.floor(row.hi/11);a++)
 for(let b=Math.floor(row.bottom/11);b<=Math.floor(row.top/11);b++){
   const i=a+b*4096;if(!table.has(i))table.set(i,[]);table.get(i).push(row)
 }
}
const boxed=(r,x,y)=>x>=r.lo&&x<=r.hi&&y>=r.bottom&&y<=r.top;
const none=[];
export function walkSurfaces(state){
 const rooms=state.zones.interior?.rooms||{},floorTable=new Map(),blockTable=new Map(),rises=new Map();
 const entries=[],doors=[],seats=[],actions=[],lifts=[];
 for(const [k,group] of Object.entries(rooms)){
   for(const floor of group.floors||[]){
      floor.pack=k;
      for(const poly of floor.areas)add(floorTable,{floor,poly},poly[0]);
      for(const poly of floor.blocks||[])add(blockTable,{floor,poly},poly[0]);
   }
   for(const f of group.slopes||[]){
      const [a,b,z]=f.from,[u,v,h]=f.to,dx=u-a,dy=v-b,d=Math.hypot(dx,dy);
      if(d<.02)continue;
      f.pack=k;
      const r={f,a,b,z,dx:dx/d,dy:dy/d,d,dz:h-z,half:Math.max(.18,f.width*.5-.178)};
      add(rises,r,[f.from,f.to],r.half+.21)
   }
   entries.push(...(group.entries||[]));
   for(let door of group.doors||[])doors.push({...door,pos:zone(...door.at),opened:0});
   for(let a of group.actions||[])if(a.kind!=='computer')actions.push({...a,pos:zone(...a.at)});
   for(let a of group.seats||[])seats.push({...a,pos:zone(...a.at)});
   for(let a of group.workstations||[])seats.push({id:a.floor,at:a.seat,pos:zone(...a.seat),yaw:Math.atan2(-a.facing[0],a.facing[1]),computer:true,monitor:a.monitor});
   for(let lift of group.lifts||[])for(let stop of lift.stops)lifts.push({lift,stop,pos:zone(...stop.at)});
 }
 function test(x,y,z,pad=.148,margin=.22){
   const id=key(x,y);
   let hit=null,gap=Infinity;
   for(const r of rises.get(id)||none){
      if(!boxed(r,x,y))continue;
      const along=(x-r.a)*r.dx+(y-r.b)*r.dy;
      if(along<-.099||along>r.d+.099||Math.abs((y-r.b)*r.dx-(x-r.a)*r.dy)>r.half)continue;
      const level=r.z+r.dz*clamp(along/r.d,0,1),h=Math.abs(z-level);
      if(h>margin||h>gap)continue;
      gap=h;
      hit={floor:r.f,z:level,rise:r,t:along/r.d};
   }
   if(hit)return hit;
   const blocks=blockTable.get(id)||none;
   let solid=false;
   for(const r of floorTable.get(id)||none){
      const f=r.floor,delta=Math.abs(z-f.z);
      if(delta>margin||delta>=gap||!boxed(r,x,y)||!inside(x,y,r.poly,.026))continue;
      let blocked=false;
      for(const b of blocks)if(f===b.floor&&boxed(b,x,y)&&inside(x,y,b.poly,pad)){blocked=true;break}
      if(blocked){solid=true;continue}
      gap=delta;hit={floor:f,z:f.z}
   }
   return hit||(solid?false:null)
 }
 function cast(p,pad=.148,margin=.22){return test(p.x,-p.z,p.y,pad,margin)}
 function cameraClear(q,origin){
    const snap=cast(origin,.04,.21);
    if(!snap)return false;
    const limit=snap.rise?2.72:.49;
    return !!test(q.x,-q.z,origin.y,.026,limit)
 }
 function moveDoor(d,v){
    for(const part of d.panels||[]){
       let g=state.rigs?.[part.rig];if(!g)continue;
       if(!g.userData.shut)g.userData.shut=g.position.clone();
       g.position.copy(g.userData.shut);
       g.position.x+=part.delta[0]*v;g.position.y+=part.delta[2]*v;g.position.z-=part.delta[1]*v;
    }
 }
 function update(p,dt){
    for(const d of doors){
      const dist=p.distanceToSquared(d.pos);
      const active=dist<11.63||(dist<16.88&&d.opened>.414);
      if(!active&&!d.opened)continue;
      let v=clamp(d.opened+(active?1.96:-1.52)*dt,0,1);
      if(v===d.opened)continue;
      d.opened=v;moveDoor(d,v*v*(3-2*v))
    }
 }
 function passage(p){
    if(!state.rigs)return true;
    for(let d of doors){
      if(d.opened>.946||Math.abs(d.pos.y-p.y)>.49)continue;
      let axis=d.panels?.[0]?.delta;if(!axis)continue;
      const a=p.x-d.pos.x,b=d.pos.z-p.z,c=Math.hypot(axis[0],axis[1])||1;
      if(Math.abs(a*axis[1]-b*axis[0])/c>.176)continue;
      const half=(d.width||c*2)*.5,x=Math.abs(a*axis[0]+b*axis[1])/c;
      if(x<half+.045&&x+.192>half*d.opened)return false
    }
    return true
 }
 return {rooms,test,cast,cameraClear,doors,update,moveDoor,passage,lifts,seats,actions,entries}
}
