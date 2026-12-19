
// Worker. Metric coordinates are converted once. Triangle tiles keep opaque glass
// spandrels separate from transparent vehicle windows. One clone per moving actor.
function packageDistricts(send) {
 Object.assign(hues,povHandHues);
 const off={Star:[229.8838208376,219.5036377,0,-.3940655174],Waterbus:[-1066.5,742.8,0,0],Shuttle04:[-95.900869693,-105.393219505,98,.89495769017]};
 const rows=new Map(),attrs={},labels=[],all=[], transfers=[];
 const neutral=new Set(['clear','wind','glass','ice','smoke']);
 const warm=new Set(['amber','screen','lamp','cyan','dialLume','dialSecond']);
 const metal=new Set(['steel','silver','rail','titanium','chrome','brushed','brass','metalBevel','metalSatin','titaniumGraphite']);
 const coach=new Set(['pearl','ruby','red','blue','green','yellow','paint','teal']);
 const darkMatte=new Set(['rubber','asphalt','strapInk','strapEdge','dark','dim']);
 const stoneTile=new Set(['tile','stone','concrete','white','roof']);
 const organic=new Set(['handSkin','handWarm','handPad','handFold','handNail','handTip','handMoon','coatNight','coatStorm','coatRib','coatSeam','handStitch']);
 const uvScale={0:.28,3:.55,4:.2,5:.42,6:.5,7:.3,8:1.6,9:.16,10:.35};
 const glassRx=/Platform|Brow|Ferry|Cabin|Railing|Lift|Car$|Stair|Through|Gates|Vestibule|Station|Shuttle|F2.Near|B9.Glass|Saloon|Apron|Screen|Concourse|Entry|Podium|Door|Pearl|Fuselage|Gullwing|Shafts/i;
 const smoothGlassRx=/Pearl|Aircraft|Gullwing|Cabin|Shuttle|Train|Car$|Ferry|Waterbus|Lift|Shafts|Rail|Hand|07|09|IS|NB/i;
 function point(k,p) {
  let [x,y,z]=p, org=off[k];
  if(org){x-=org[0];y-=org[1];z-=org[2];let s=Math.sin(org[3]),c=Math.cos(org[3]);[x,y]=[x*c+y*s,y*c-x*s]}
  if(/^(07|R\.07)/.test(k)){y*=.946;if(z<-.3)z*=1.308/1.15}
  return [x,z,-y];
 }
 function paint(m){
  if(attrs[m])return attrs[m];
  let rgb=rgbMat(m);
  if(m==='clear'||m==='wind'||m==='glass'||m==='ice')rgb=[191,209,207];
  return attrs[m]=rgb.map(c=>Math.round(Math.pow((c/255+.055)/1.055,2.4)*255))
 }
 function classify(m,windowed,actor,smoothGlass){
  if(neutral.has(m)&&(windowed||m==='clear'))return 1;
  if(warm.has(m))return 2;
  if(metal.has(m))return 3;
  if(m==='office')return 9;
  if(/glass|reflect|lowE|frit|petrol|smoke|wind|icc/i.test(m))return (actor||smoothGlass)?10:4;
  if(organic.has(m))return 8;
  if(coach.has(m))return 5;
  if(darkMatte.has(m))return 6;
  if(stoneTile.has(m))return 7;
  return actor?5:0
 }
 function add(kit,choose){
  let prev,k,windowed,smoothGlass,zone,rotCS;
  evaluateKit(kit,(node,m,a,b,c,n,t,u)=>{
   if(node!==prev){
    prev=node;k=choose(node.name);windowed=k!==''||glassRx.test(node.name);
    smoothGlass=k!==''||smoothGlassRx.test(node.name);
    if(k==null)return;
    const phi=off[k]?.[3]||0;rotCS=[Math.cos(phi),Math.sin(phi)];
    zone=k||(/HK\.F2\./.test(node.name)?'IFC':'WORLD');
    for(const L of node.labels)if(L.t.trim()&&L.h>=.055)labels.push({...L,k,p:point(k,L.p),a:L.a-phi});
   }
   if(k==null)return;
   let style=classify(m,windowed,k!=='',smoothGlass),key=zone+'|'+style;
   if(!k)key+='|'+Math.floor(a[0]/240)+'|'+Math.floor(a[1]/240)+'|'+Math.floor(a[2]/120);
   let row=rows.get(key);
   if(!row){row={k,style,parts:[],len:0,zone};rows.set(key,row)}
   if(row.len%2304===0)row.parts.push(new Uint8Array(2304*20));
   const bytes=row.parts.at(-1);
   if(!bytes.floats)bytes.floats=new Float32Array(bytes.buffer);
   const f=bytes.floats,col=paint(m);
   function vertex(v,N){
    let w=(row.len++%2304)*5,b=w*4,d=k?point(k,v):[v[0],v[2],-v[1]];
    f[w]=d[0];f[w+1]=d[1];f[w+2]=d[2];
    let [cx,sx]=rotCS;
    bytes[b+12]=Math.round(127*(N[0]*cx+N[1]*sx));bytes[b+13]=Math.round(127*N[2]);bytes[b+14]=Math.round(127*(N[0]*sx-N[1]*cx));
    bytes[b+16]=col[0];bytes[b+17]=col[1];bytes[b+18]=col[2]
   }
   vertex(a,n);vertex(b,t||n);vertex(c,u||n)
  })
 }
 add(g,n=>Object.hasOwn(trip.tracks,n)?n:n.startsWith('VH.Ferry.Context.Tideway.')?'Star':n==='VH.Fish.Waterbus.SingleVessel'?'Waterbus':n==='HK.X.Transfer04.E2.Car'?'Shuttle04':n.startsWith('Context.ICC.Envelope')?null:'');
 let watch=makeKit();build_pov_hand(watch);add(watch,()=>'Hand');
 for(let id of ['IS','NB','09','07A','07B','07C']){
   let unit=makeKit();build_pov_rail(unit,['IS','NB'].includes(id)?'mtr':'sky');
   if(id==='IS')applyIslTrain(unit);
   add(unit,n=>{let part='R.'+id+n.split('.').at(-1);return trip.tracks[part]?part:id})
 }
 for(let id of ['Pearl','Pearl2']){
  let plane=makeKit();hkAircraft(plane,'A',0,0,0,'ruby',true,-1);
  add(plane,n=>n.endsWith('Gullwing')?id+'.Hatch':n.endsWith('ApronStair')?id+'.Stair':id);
 }
 for(const row of rows.values()){
  let {k,style,len,zone}=row;
  let scale=uvScale[style]||0;
  // Deduplicate shared vertices (position + normal + color + UV) into an indexed BufferGeometry.
  const map=new Map(),up=[],un=[],uc=[],uuv=scale?[]:null,idx=new Uint32Array(len);
  let uCount=0;
  for(let i=0;i<len;i++){
   const b=row.parts[Math.floor(i/2304)],w=(i%2304)*5,f=b.floats,o=w*4;
   const px=f[w],py=f[w+1],pz=f[w+2];
   const nx=b[o+12]>127?b[o+12]-256:b[o+12],ny=b[o+13]>127?b[o+13]-256:b[o+13],nz=b[o+14]>127?b[o+14]-256:b[o+14];
   const cr=b[o+16],cg=b[o+17],cb=b[o+18];
   let su=0,sv=0;
   if(scale){
    const ax=Math.abs(nx),ay=Math.abs(ny),az=Math.abs(nz);
    if(ay>=ax&&ay>=az){su=px*scale;sv=pz*scale}
    else if(ax>=az){su=pz*scale;sv=py*scale}
    else{su=px*scale;sv=py*scale}
   }
   const key=`${Math.round(px*1000)},${Math.round(py*1000)},${Math.round(pz*1000)},${nx},${ny},${nz},${cr},${cg},${cb}`;
   let vi=map.get(key);
   if(vi===undefined){
    vi=uCount++;map.set(key,vi);
    up.push(px,py,pz);un.push(nx,ny,nz);uc.push(cr,cg,cb);
    if(uuv)uuv.push(su,sv);
   }
   idx[i]=vi;
  }
  row.parts.length=0;
  const p=new Float32Array(up),n=new Int8Array(un),c=new Uint8Array(uc);
  const index=uCount<=65535?new Uint16Array(idx):idx;
  const item={k,style,p,n,c,idx:index,zone};
  transfers.push(p.buffer,n.buffer,c.buffer,index.buffer);
  if(uuv){const uv=new Float32Array(uuv);item.uv=uv;transfers.push(uv.buffer)}
  all.push(item)
 }
 const {camera,tracks,chap,effects,departures}=trip;
 const poses=new Float32Array(camera.length*8);
 camera.forEach((p,i)=>poses.set(p,i*8));transfers.push(poses.buffer);
 send({all,labels,poses,tracks,chap,effects,departures},transfers);
}
packageDistricts((data,list)=>self.postMessage(data,list));
