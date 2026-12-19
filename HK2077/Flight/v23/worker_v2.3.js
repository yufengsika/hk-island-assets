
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
  let {k,style,len,zone}=row, p=new Float32Array(3*len),n=new Int8Array(3*len),c=new Uint8Array(3*len);
  let scale=uvScale[style]||0, uv=scale?new Float32Array(2*len):null;
  for(let i=0;i<len;i++){
   const b=row.parts[Math.floor(i/2304)],w=(i%2304)*5,f=b.floats;
   for(let j=0;j<3;j++){p[3*i+j]=f[w+j];n[3*i+j]=b[w*4+12+j];c[3*i+j]=b[w*4+16+j]}
   if(uv){
    const px=p[3*i],py=p[3*i+1],pz=p[3*i+2];
    const ax=Math.abs(n[3*i]),ay=Math.abs(n[3*i+1]),az=Math.abs(n[3*i+2]);
    if(ay>=ax&&ay>=az){uv[2*i]=px*scale;uv[2*i+1]=pz*scale}
    else if(ax>=az){uv[2*i]=pz*scale;uv[2*i+1]=py*scale}
    else{uv[2*i]=px*scale;uv[2*i+1]=py*scale}
   }
  }
  row.parts.length=0;
  const item={k,style,p,n,c,zone};
  transfers.push(p.buffer,n.buffer,c.buffer);
  if(uv){item.uv=uv;transfers.push(uv.buffer)}
  all.push(item)
 }
 const {camera,tracks,chap,effects,departures}=trip;
 const poses=new Float32Array(camera.length*8);
 camera.forEach((p,i)=>poses.set(p,i*8));transfers.push(poses.buffer);
 send({all,labels,poses,tracks,chap,effects,departures},transfers);
}
packageDistricts((data,list)=>self.postMessage(data,list));
