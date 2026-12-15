import {measure} from './measure.js';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {domain} from '../city/web/nav.js';
import {zone,ave,pier} from '../city/web/mesh.js';
import {captureGrade} from '../city/web/ground.js';
const read=p=>JSON.parse(fs.readFileSync('site/'+p+'.json','utf8'));
let zones={};for(const tag of ['coast','avenue','roads','footprints','interior'])zones[tag]=read('geo/'+tag);
for(const tag of ['marine','office','taxi','vending'])zones[tag]=read('models/'+tag+'_points');
for(let k of ['roads','island']){
 const src=gunzipSync(fs.readFileSync('stage/city/build/'+k+'.bin.gz'));
 const n=src.readUInt32LE(0),d=JSON.parse(src.subarray(4,n+4).toString().replace(/\u0000+$/,''));
 for(let m of d.objs){
   const q=src.byteOffset+n+4+m.off,V=new Float32Array(src.buffer,q,m.nv*3),I=m.nv<65536?Uint16Array:Uint32Array;
   captureGrade(k,m,V,new I(src.buffer,q+m.nv*12,m.nf*3))
 }
}
const s={items:{},zones,ticket:{gate:0},region:'street',lift:{h:1,doors:1},deck:1,lobby:1};
const w=domain(s),mesh=s.surfaces;
if(process.env.COUNT_AREA==='yes')measure(s,w);
const unit=n=>Math.round(n*1000)/1000;
let sum={paths:0,directions:0,samples:0,steps:0,stops:0,entries:0,gaps:0};
const report={sum,failures:[],groups:{}};
const reportError=(name,q,msg)=>{let loc=[q.x,-q.z,q.y].map(unit),street=ave.local(q).map(unit),r=mesh.cast(q);const t={name,msg,loc,street,floor:r===false?'solid':r?.floor?.id||'void'};report.failures.push(t);if(report.failures.length<=36)console.log('WALK BLOCK',JSON.stringify(t))};
for(let [group,room] of Object.entries(zones.interior.rooms)){
 const g=report.groups[group]={floors:room.floors.length,paths:room.paths.length,slopes:room.slopes.length,lifts:room.lifts.length,seats:(room.seats?.length||0)+(room.workstations?.length||0),distance:0,before:report.failures.length};
 const check=(path,id,bidir=true)=>{
    if(!Array.isArray(path)||path.length<2)throw new Error('bad walk path '+id);
    for(const track of (bidir?[path,path.slice().reverse()]:[path])){
      sum.directions++;
      let start=zone(...track[0]),blocked=false;
      s.deck=start.y>7.03?2:1;
      for(let i=1;i<track.length;i++){
        const a=zone(...track[i-1]),b=zone(...track[i]),d=a.distanceTo(b);
        if(track===path&&bidir)g.distance+=d;
        const len=Math.max(1,Math.ceil(d/.073));
        for(let j=0;j<=len;j++){
           const q=a.clone().lerp(b,j/len),expected=q.clone();
           const valid=w.valid(q);sum.samples++;
           if(!valid||Math.abs(q.y-expected.y)>.24){
              if(!blocked)reportError(id+'@'+i+(track===path?'+':'-'),expected,!valid?'collision':'grade '+unit(q.y));blocked=true;continue
           }
           const v=expected.clone().sub(start);v.y=0;
           if(v.length()<.122){
             const r=w.step(start,v);sum.steps++;
             if(Math.hypot(r.x-expected.x,r.z-expected.z)>.038||Math.abs(r.y-expected.y)>.22){
                if(!blocked)reportError(id+'@'+i+(track===path?'+':'-'),expected,'movement '+unit(r.y));blocked=true;
             }
           }
           start.copy(q);
        }
      }
    }
 };
 for(let [i,path] of room.paths.entries()){
    check(path,group+'#'+i);sum.paths++
 }
 for(let l of room.lifts||[])for(let stop of l.stops){
    let p=zone(...stop.at);if(!w.valid(p))reportError(l.id+'/'+stop.id,p,'lift');sum.stops++
 }
 for(let [i,e]of (room.entries||[]).entries()){
   let p=zone(...e);if(!w.valid(p))reportError(group+' entrance '+i,p,'entry');sum.entries++
 }
 for(let [i,r] of (room.slopes||[]).entries()){
   const a=r.from,b=r.to;
   check([a,b],group+' S'+i+' '+r.id,false)
 }
 g.distance=unit(g.distance);g.failures=report.failures.length-g.before;
 console.log('WALK SET',group,JSON.stringify(g))
}
sum.gaps=report.failures.length;
console.log('SURFACES',JSON.stringify(sum));
fs.writeFileSync('site/central/indoor-check.json',JSON.stringify(report));
assert(sum.paths>18&&sum.samples>1000&&sum.stops>6);
if(sum.gaps&&process.env.PUBLISH_WORLD==='1')throw new Error('Walking acceptance failed for '+sum.gaps+' segments');
