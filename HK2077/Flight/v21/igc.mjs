import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
// The alternatives evaluated here are for the game world, not a surveyed as-built structural model.
export function adjustD(name,p){if(!name.startsWith('WK.01.D.'))return;for(let i=0;i<p.length;i+=3){p[i]=489+.477*(p[i]-489)+9.7*(p[i+1]-5)/278;p[i+2]=-2190+.6*(p[i+2]+2190)}}
export function oldIGC(name){return /^MAP\.(?:01|03)\.WestKowloon\.12_1[45](?:\.|$)|^MAP\.02\.WestKowloon\.平安中心_/.test(name)}
export function replaceIGC(X,Z){return X>=498&&X<=633&&Z<=-2052&&Z>=-2331}
export function igc(api,rows=JSON.parse(gunzipSync(readFileSync('Central/city/geo/build.json.gz')).toString())){
 const P='WK.01.IGC.',M='igc_',mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),len=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),ta=2*Math.PI;
 const B=(id,m,...r)=>api.box(P+id,M+m,...r),Q=(id,m,...r)=>api.quad(P+id,M+m,...r),T=(id,m,...r)=>api.tube(P+id,M+m,...r);
 for(const [k,v] of Object.entries({pleat:[0xbdc7cb,.72,.27],pearl:[0xe2e2db,.66,.26],inox:[0x6a838f,.73,.28],rib:[0x2a414e,.5,.36],silver:[0x7b9dae,.39,.17,.65],ice:[0x517587,.43,.18,.71],ocean:[0x3b5668,.48,.19,.74],clear:[0x91c1c7,.14,.12,.35],screen:[0x41586a,.3,.39],floor:[0xa29e91,.12,.45],stone:[0xccc9ba,.09,.46],brass:[0xae8554,.61,.34],amber:[0xffdaad,.11,.31,1,.48],leaf:[0x435944,.01,.74],fern:[0x60784c,.01,.76]}))api.material(M+k,...v);
 const data=[['One','3499118543T20260615',23,117.8],['PingAn','3503618508T20260615',30,147.6],['Three','3502018393T20260615',24,121.7],['UBS','3499118344T20260615',19,100.8]];
 function contour(p){
  const poly=[],ar=[0];
  for(let i=0;i<p.length;i++){
   const a=p.at(i-1),b=p[i],d=p[(i+1)%p.length],u=mix(b,a,.5),v=mix(b,d,.5);
   for(let j=0;j<12;j++){
    let t=j/12;poly.push(len(a,b)>38||len(b,d)>38?t<.5?mix(u,b,t*2):mix(b,v,t*2-1):mix(mix(u,b,t),mix(b,v,t),t));
   }
  }
  poly.push(poly[0]);for(let j=1;j<poly.length;j++)ar.push(ar.at(-1)+len(poly[j-1],poly[j]));
  const n=2*Math.ceil(ar.at(-1)/4.5);let k=1;
  return Array.from({length:n},(_,i)=>{let s=i*ar.at(-1)/n;while(ar[k]<s)k++;return mix(poly[k-1],poly[k],(s-ar[k-1])/(ar[k]-ar[k-1]))});
 }
 function disc(id,m,c,p){for(let i=0;i<p.length;i+=2)Q(id,m,c,p[i],p[i+1],p[(i+2)%p.length])}
 function belt(id,m,a,b){for(let i=0;i<a.length;i++){let j=(i+1)%a.length;Q(id,m,a[i],a[j],b[j],b[i])}}
 for(const [id,uid,n,top] of data){
  const row=rows.find(r=>r.id===uid);
  if(!row||row.h!==top||row.b!==21.8)throw Error('Check IGC survey '+uid);
  const p=contour(row.p[0][0]),L=p.length,[x,y]=p.reduce(([a,b],[c,d])=>[a+c/L,b+d/L],[0,0]);
  const geo=row.p[0][0],ii=geo.findIndex((a,j)=>len(a,geo[(j+1)%geo.length])>38),U=geo[ii],V=geo[(ii+1)%geo.length],mid=mix(U,V,.5),theta=Math.atan2(V[1]-U[1],V[0]-U[0]);
  const seam=p.map(a=>Math.abs(len(a,U)+len(a,V)-len(U,V))<.03);
  console.log('[city] IGC',id,uid,x,y,top);
  function ring(z,r=0){
   const foot=Math.max(0,1-(z-row.b)/16),cap=Math.max(0,1-(top-z)/16);
   return p.map(([X,Y])=>{let f=1-.104*foot*foot-.086*cap*cap+(r-.18)/Math.hypot(X-x,Y-y);
    return [x+(X-x)*f,y+(Y-y)*f,z]})
  }
  B(id+'.Core','screen',x,y,(row.b+top-3.835)/2,13,16,top-3.765-row.b,-.56);
  for(let f=0;f<n;f++){
   const z=row.b+f*4.2,h=f===n-1?top:row.b+(f+1)*4.2;
   const bottom=ring(z),sill=ring(z+.66),up=ring(f===n-1?top-2.32:h);
   if(f>0&&f<18&&['Three','One'].includes(id))B(id+'.Walk','floor',...mid,z-.19,6.7,10,.358,theta);
   disc(id+'.Floors',f===n-1?'stone':'floor',[x,y,z],bottom);
   for(let i=0;i<L;i++){
    const j=(i+1)%L,tint=f===n-1?'clear':f<2?'silver':['silver','ice','ice','ocean','ice'][(Math.floor(i/9)+Math.floor(f/5))%5];
    if(f<18&&seam[i]&&seam[j]&&len(mix(p[i],p[j],.5),mid)<2.9)continue;
    Q(id+'.Spandrel','rib',bottom[i],bottom[j],sill[j],sill[i]);
    Q(id+'.Glass',tint,sill[i],sill[j],up[j],up[i]);
    if(f<n-1&&((f+Math.floor(i/10)*3)%7)<2){
     const a=mix(up[i],[x,y,h],.085),b=mix(up[j],[x,y,h],.085);
     Q(id+'.Soffits','amber',a,b,[b[0],b[1],h-.19],[a[0],a[1],h-.19]);
    }
   }
  }
  const roof=top-1.55;
  const knots=[row.b,row.b+4.2,row.b+8.4,row.b+16.8,top-16,top-9.6,top-5.4,top-2.7,roof,top-.36,top];
  const rims=knots.map((h,i)=>ring(h,i===10?-3.5:i===9?-1.23:i===8?-.32:.135));
  for(let i=0;i<L;i++){
   if(seam[i])continue;
   const j=(i+1)%L,k=(i+L-1)%L,dx=p[j][0]-p[k][0],dy=p[j][1]-p[k][1],R=Math.hypot(dx,dy);
   const w=i%4===0?.34:.15,depth=.51+.16*Math.cos(ta*i*4/L);
   let prev;
   for(let t=0;t<rims.length;t++){
    const [a,b,c]=rims[t][i],d=t===10?.09:depth;
    const pt=(u,v)=>[a+dx/R*u-dy/R*v,b+dy/R*u+dx/R*v,c];
    const e=[pt(0,-.08),pt(-w/2,d),pt(w/2,d),pt(.07,-.08)];
    if(prev)for(let o=0;o<3;o++)Q(id+'.Pleats',o===1?i%4===0?'pearl':'pleat':o===0?'inox':'rib',prev[o],prev[o+1],e[o+1],e[o]);
    prev=e;
   }
  }
  belt(id+'.Halo','pearl',rims[9],rims[10]);belt(id+'.Halo','inox',ring(top,-3.5),ring(top-.59,-3.5));
  B(id+'.Roof','inox',x,y,top-2.95,11,14,1.7,-.56);
  for(let i=-3;i<=3;i++)B(id+'.Roof','rib',x+i*1.05,y,top-2.018,.78,8,.16,-.05);
  const edging=ring(row.b+(n-1)*4.2,-4.7),leaves=ring(top-2.9,-4.85);
  belt(id+'.Garden','leaf',edging,leaves);belt(id+'.Garden','fern',leaves,ring(top-2.9,-6.25));
 }
 for(const [id,x,y,points] of [
  ['South',553,2119,[[509,2059.8],[563,2059.8],[589,2068],[604,2112],[606,2140],[598,2175],[562,2177],[540,2171],[518,2128],[505,2096]]],
  ['North',561,2278,[[513,2250],[545,2245],[564,2220],[610,2220],[628,2237],[627,2270],[610,2308],[568,2329],[515,2328],[512,2291]]]]){
  const p=contour(points),deck=(z,f)=>p.map(([a,b])=>[x+(a-x)*f,y+(b-y)*f,z]);
  for(const [z,h] of [[5.04,14.7],[14.7,21.792]]){
   const a=deck(z,.971),b=deck(h-.59,.983),u=deck(h-.59,1),v=deck(h,1);
   disc(id,'stone',[x,y,z],deck(z,1));belt(id,'pleat',u,v);belt(id,'inox',u,b);belt(id,'brass',deck(h-.78,.984),b);
   for(let i=0;i<a.length;i++){
    let j=(i+1)%a.length;
    const [ux,uy]=mix(a[i],a[j],.5);
    if(z>14&&uy>2160&&uy<2248&&Math.abs(ux-547)<3.55)continue;
    if(i%4===0)T(id,'pearl',a[i],b[i],.24);
    if(Math.abs(a[i][1]-2198)<42&&i%12<6)continue;
    Q(id,'clear',a[i],a[j],b[j],b[i]);
    if(i%3===0)T(id,'rib',a[i],b[i],.07,5);
   }
  }
  disc(id,'stone',[x,y,21.792],deck(21.792,1));
  for(let i=0;i<p.length;i+=8){
   const [u,v]=p[i],a=[x+(u-x)*.68,y+(v-y)*.68,5],b=[a[0],a[1],12.3];
   T(id,'pearl',a,b,.56);for(let j of [-3,3])T(id,'stone',b,deck(21.79,.804)[(i+j+p.length)%p.length],.45)
  }
  for(let s of [-1,1])for(let i=-2;i<=2;i++){
   const a=x+(id==='South'&&s<0?17:23)*s,b=y+12*i;
   B(id,'screen',a,b,9.74,10.2,11.65,9.36);
   B(id,'brass',a-5.15*s,b,10.5,.24,11.65,.88);
   B(id,'amber',a-5.28*s,b,10.18,.06,10.38,.075);
   B(id,'clear',a-5.58*s,b,7.55,.09,10.8,5.02);
  }
 }
 const id='Court',x=571,y=2199;
 B(id,'stone',x,y,5.066,64,59,.14);
 for(const side of [-1,1]){
  B(id,'floor',x+22*side,y+(side<0?6.5:0),14.4,9,side<0?82:69,.58);
  B(id,'stone',x+18.65*side,y,21.47,24.7,69,.59);
  B(id,'stone',x,y+21.65*side,21.47,12.6,25.7,.59);
  for(let off of [-1,1]){
   T(id,'pearl',[x+side*22,y+off*14,5.02],[x+side*22,y+off*14,21.2],.62,12);
   B(id,'inox',x+side*27,y+off*15,22.16,3.4,19,.83);
   B(id,'fern',x+side*27,y+off*15,22.72,3.2,18.8,.42);
  }
  B(id,'clear',x+30.94*side,y,22.4,.087,56,1.3);
  B(id,'brass',x+30.94*side,y,23.07,.12,56,.10);
 }
 for(let s of [-1,1]){
  B(id,'screen',x+2.85*s,y,17.33,5.62,5.15,24.6);
  for(let j of [-1,1]){
   const z=j===s?23.4:16.34;
   B(id,'clear',x+2.85*s,y+j*4.33,z,4.47,3.32,3.2);
   for(let t of [-1,1])B(id,'brass',x+2.85*s,y+j*4.33,z+t*1.66,4.55,3.4,.164);
   for(let t of [-1,1])T(id,'inox',[x+s*2.85+t*2.38,y+j*3.15,5.06],[x+s*2.85+t*2.38,y+j*3.15,29.5],.113);
  }
 }
 const oval=(a,b,h,v)=>Array.from({length:44},(_,i)=>{let t=i*ta/44;return [x+a*Math.cos(t),y+b*Math.sin(t),h+v*Math.sin(2*t)]});
 const a=oval(6.26,8.7,21.76,0),b=oval(6.6,9.4,29.7,.15),c=oval(11.2,13.5,31.5,.9),d=oval(12.1,14,31.18,.9);
 belt(id,'clear',a,b);belt(id,'pearl',b,c);belt(id,'inox',c,d);disc(id,'clear',[x,y,29.7],b);
 for(let i=0;i<a.length;i+=2){T(id,'pearl',a[i],b[i],.12);T(id,'brass',b[i],d[i],.089)}
}
