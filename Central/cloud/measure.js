/* Horizontal playable footprint. Run against the served geometry and its own
 * collision controller, never screen-space counts. Public space estimates,
 * no claim of topological reachability or cadastral floor area.
 */
import fs from 'node:fs';
import {zone,pier,ave} from '../city/web/mesh.js';
import {grade,graded} from '../city/web/ground.js';
const bbox=[-711,-661,676,411],N=13;
const hash=(x,y)=>Math.floor(x/N)+Math.floor(y/N)*4096;
function index(rooms){
 const cells=new Map();
 function keep(g,z){
   let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
   for(const [x,y] of g){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}
   for(let j=Math.floor(y0/N);j<=Math.floor(y1/N);j++)
     for(let i=Math.floor(x0/N);i<=Math.floor(x1/N);i++){
       const id=i+4096*j;if(!cells.has(id))cells.set(id,new Set());cells.get(id).add(z);
     }
 }
 for(const g of Object.values(rooms)){
    for(const r of g.floors)for(const poly of r.areas)keep(poly[0],r.z);
    for(const r of g.slopes){
       const [x,y,z]=r.from,[X,Y,Z]=r.to,dx=X-x,dy=Y-y,d=dx*dx+dy*dy;
       if(d<.0004)continue;
       const w=r.width*.5;
       keep([[x-w,y-w],[x+w,y+w],[X-w,Y-w],[X+w,Y+w]],(e,n)=>z+(Z-z)*Math.min(1,Math.max(0,((e-x)*dx+(n-y)*dy)/d)))
    }
 }
 return cells
}
export function measure(s,world){
 const table=index(s.zones.interior.rooms),[l,b,r,t]=bbox,empty=[],p=zone(0,0,0),levels=[];
 function count(h){
    const step=h*h, pack={}, map={cell:h,xy:0,stacked:0,streetLayer:0,extraLevels:0,multiStoreyXY:0,pack};
    const ok=(e,n,z,deck,base=false)=>{
       for(const v of levels)if(Math.abs(v-z)<.239)return;
       p.set(e,z,-n);s.deck=deck;
       if(!base&&!s.surfaces.cast(p)&&!(e>155&&e<254&&n>154&&n<279))return;
       if(!world.valid(p)||Math.abs(p.y-z)>.585)return;
       for(const v of levels)if(Math.abs(v-p.y)<.239)return;
       const room=s.surfaces.cast(p)?.floor?.pack||'ground_pier_or_lobby';
       levels.push(p.y);pack[room]=(pack[room]||0)+step;
       if(base)map.streetLayer+=step;
    };
    for(let n=b+h/2;n<t;n+=h)for(let e=l+h/2;e<r;e+=h){
       levels.length=0;
       let g=graded(e,n)?grade(e,n):4.06;
       ok(e,n,g,1,true);
       const rows=table.get(hash(e,n))||empty;
       for(const z of rows)ok(e,n,typeof z==='number'?z:z(e,n),1);
       if(e>155&&e<254&&n>154&&n<279){
          p.set(e,0,-n);let [x,y]=pier.local(p);
          if(Math.abs(x)<14.54&&Math.abs(y)<39.66){
            ok(e,n,4.1+s.zones.marine.ground.upper_z,2)
          }
       }
       if(!levels.length)continue;
       map.xy+=step;map.stacked+=levels.length*step;
       if(levels.length>1)map.multiStoreyXY+=step;
    }
    map.extraLevels=map.stacked-map.xy;
    console.log('AREA GRID',JSON.stringify(map));return map
 }
 const out={bbox,gross:(r-l)*(t-b),method:'Metre grid centre probes of avatar validity. XY counts the union. Stacked counts all retained heights once. No cars, no unlocked gate, no connectivity assumption. Horizontal projection, not saleable area.',grid:[count(1),count(.5)]};
 fs.writeFileSync('site/central/area-check.json',JSON.stringify(out));s.deck=1;
}
