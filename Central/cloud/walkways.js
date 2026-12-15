/* Navigation integration checks run over the very same exported scene layers. */
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {domain,transfer} from '../city/web/nav.js';
import {vec,zone,ave,pier} from '../city/web/mesh.js';
const json=p=>JSON.parse(readFileSync('site/'+p+'.json','utf8'));
let zones={};for(let tag of ['coast','avenue','roads','footprints','interior'])zones[tag]=json('geo/'+tag);
for(let tag of ['marine','office','taxi','vending'])zones[tag]=json('models/'+tag+'_points');
const items={cab:{position:ave(-24.47,11.69,3.978),rotation:{y:0}}};
const s={items,zones,ticket:{gate:0},region:'street',lift:{h:0,doors:0},deck:1};
const street=domain(s),net=s.network;
const home=zones.avenue.civil.public_piers;
const sections={};
for(const k of ['P9','P10']){
  const spec=home[k];const trace=spec.walk_axis;
  let past=zone(...trace[0]),samples=0,d=0,up=0,bad=[],worst=0;
  for(const next of trace.slice(1)){
     const a=past.clone(),b=zone(...next),n=Math.ceil(a.distanceTo(b)/.09);
     for(let j=1;j<=n;j++){
        const q=a.clone().lerp(b,j/n);
        if(!street.valid(q)&&bad.length<4)bad.push([q.x,-q.z,net.raised(q.x,-q.z),net.blocked(q.x,-q.z),net.wall(q.x,-q.z)]);
        const rise=Math.abs(q.y-past.y);worst=Math.max(worst,rise);
        samples++;up+=Math.max(0,q.y-past.y);d+=q.distanceTo(past);past=q;
     }
  }
  const east=past.clone();east.x+=12;
  const waterBlocked=!street.valid(east);
  console.log('DECK',k,samples,d,up,worst,JSON.stringify(bad),waterBlocked);
  sections[k]={samples,metres:d,rise:up,worst,bad,waterBlocked};
}
let hazards=[],path=transfer();
for(let j=0;j<=2100;j++){
   let p=path.getPointAt(j/2100);
   const e=p.x,n=-p.z;
   if(net.blocked(e,n,.861)&&hazards.length<8)hazards.push([j,e,n]);
}
console.log('CENTRELINE',JSON.stringify(hazards));
assert.equal(hazards.length,0,'roadside collision crossing the playable lane');
let platforms=[];
if(zones.avenue.exchange){
 let hall=zones.avenue.exchange;
 assert.equal(hall.axes.length,10);
 for(const [index,width,xy]of hall.axes){
    const a=zone(...xy[0]),b=zone(...xy[1]);a.y=b.y=4.03;
    let n=Math.ceil(a.distanceTo(b)/.10),walls=0,props=0,invalid=0,first=null;
    for(let j=0;j<=n;j++){
        const q=a.clone().lerp(b,j/n),x=q.x,y=-q.z,hit=net.wall(x,y),fixed=net.blocked(x,y,.28),ok=street.valid(q);
        walls+=+hit;props+=+fixed;invalid+=+!ok;
        if(!first&&(hit||fixed||!ok))first=[x,y];
    }
    platforms.push({index,width,samples:n+1,walls,props,invalid,first});
 }
 console.log('BUS AXES',JSON.stringify(platforms));
}
let points=[];
for(const [x,y,t] of [[177.22,127.63,0],[51.28,99.22,1],[107,131,2],[297,92,3],[317,92.5,4],[121.678,132.083,5]]){
 const p=zone(x,y,4.12);points.push([t,street.valid(p),p.y])
}
console.log('SPOTS',JSON.stringify(points));
writeFileSync('site/central/boarding-qa.json',JSON.stringify({sections,points,hazards,platforms},null,2));
for(const r of platforms)assert(r.walls===0&&r.props===0&&r.invalid===0,JSON.stringify(r));
for(const k in sections)assert(sections[k].waterBlocked&&sections[k].bad.length===0&&sections[k].worst<.12,k+' cannot be crossed on foot');
