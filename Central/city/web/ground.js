// Index the same grade triangles used by the renderer. No second, flat coordinate system.
const terrain=new Map(),transport=new Map();
const key=(a,b)=>a*32768+b;
export function captureGrade(pack,item,v,indices){
 const ground=pack==='island'&&item.class==='terrain';
 if(!ground&&!(pack==='roads'&&['Ground','Ground paths','Regional'].includes(item.groupKey)))return;
 const [x,y,z]=item.o,cell=12,bins=ground?terrain:transport;
 for(let i=0;i<indices.length;i+=3){
    const a=indices[i]*3,b=indices[i+1]*3,c=indices[i+2]*3;
    const ax=x+v[a],ay=y+v[a+1],az=z+v[a+2],bx=x+v[b],by=y+v[b+1],cx=x+v[c],cy=y+v[c+1];
    let lx=Math.min(ax,bx,cx),hi=Math.max(ax,bx,cx),ly=Math.min(ay,by,cy),hy=Math.max(ay,by,cy);
    if(lx>815||hi< -823||ly>508||hy< -729)continue;
    const cross=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);
    if(Math.abs(cross)<1e-6)continue;
    const data=[ax,ay,az,(bx-ax)/cross,(by-ay)/cross,(cx-ax)/cross,(cy-ay)/cross,z+v[b+2]-az,z+v[c+2]-az];
    for(let u=Math.floor(lx/cell);u<=Math.floor(hi/cell);u++)for(let t=Math.floor(ly/cell);t<=Math.floor(hy/cell);t++){
       const k=key(u,t);if(!bins.has(k))bins.set(k,[]);bins.get(k).push(data)
    }
 }
}
function tri(map,k,x,y,low,high){
 let level=-1e5;
 const list=map.get(k);if(!list)return level;
 for(let i=0;i<list.length;i++){
   const a=list[i],dx=x-a[0],dy=y-a[1],s=dx*a[6]-dy*a[5],t=dy*a[3]-dx*a[4];
   if(s<-.0001||t<-.0001||s+t>1.0001)continue;
   const z=a[2]+s*a[7]+t*a[8];
   if(z>=low&&z<=high)level=Math.max(level,z)
 }
 return level
}
export function grade(x,y){
 const k=key(Math.floor(x/12),Math.floor(y/12));
 const t=tri(terrain,k,x,y,1.,130.),g=t<0?3.925:t;
 return Math.max(g,tri(transport,k,x,y,g-.25,g+.73))+.024
}
export const graded=(x,y)=>y< -235||x< -236&&y<69;
