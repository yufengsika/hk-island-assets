// HK2077 • White Sail 77, v1.6. Standalone, dependency-free mesh, textures and camera builder.
// Authoring axes are +X starboard, +Y inland, +Z up. Export is right-handed, +Y up, metres.
// The source silhouette was measured on HK2077_WK77_ThreeViews_v1.0.png.
// All render inputs come from re-opening the generated binary. No image is used as a billboard.
function geometryKit(scene,origin=[0,0,0],dx=[1,0,0],dy=[0,1,0],dz=[0,0,1]){
 const {sqrt,abs,min,max,cos,sin,hypot,PI}=Math
 const mul=(p,n)=>p.map(v=>v*n),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=p=>mul(p,1/(hypot(...p)||1)),lerp=(p,q,t)=>p.map((v,i)=>v+t*(q[i]-v))
 const world=p=>origin.map((x,i)=>x+p[0]*dx[i]+p[1]*dy[i]+p[2]*dz[i]),local=p=>[dx,dy,dz].map(d=>dot(sub(p,origin),d))
 let name='Auxiliary',objs={}
 function group(n){name=n}
 function faces(mat,pts,polys,rounded=false,texcoords=null){
  let key=name+'|'+mat
  if(!objs[key]){objs[key]={group:name,mat,v:[],f:[],sm:[],uv:null};scene.objects.push(objs[key])}
  let {v,f,sm}=objs[key],n=v.length/3
  if(texcoords){const obj=objs[key];if(!obj.uv)obj.uv=[];if(obj.uv.length!==n*2||texcoords.length!==pts.length)throw Error('UV rows '+key);for(let pair of texcoords)obj.uv.push(...pair)}
  for(let p of pts){if(!isFinite(p[0]+p[1]+p[2]))throw Error('bad part in '+key);v.push(...world(p))}
  for(let [idx,P] of polys.entries())for(let j=2;j<P.length;j++){
    let a=P[0],b=P[j-1],c=P[j];if(hypot(...cross(sub(pts[b],pts[a]),sub(pts[c],pts[a])))<1e-7)continue
    f.push(n+a,n+b,n+c);sm.push((typeof rounded==='boolean'?rounded:rounded[idx])?1:0);scene.tris++
  }
 }
 const quad=(m,...ps)=>faces(m,ps,[ps.map((_,i)=>i)])
 function loft(mat,rows,caps=true,rounded=false){
  let n=rows[0].length,fs=[],smooth=[]
  for(let j=0;j<rows.length-1;j++)for(let i=0;i<n;i++){
   let a=n*j+i,b=n*j+(i+1)%n
   fs.push([a,b,b+n,a+n]);smooth.push(rounded)
  }
  if(caps){fs.push(Array.from({length:n},(_,i)=>n-1-i),Array.from({length:n},(_,i)=>n*(rows.length-1)+i));smooth.push(false,false)}
  faces(mat,rows.flat(),fs,smooth)
 }
 function shaft(m,p,q,profile,rounded=false){
   let d=sub(q,p);if(hypot(...d)<1e-7)return
   let k=unit(d),x=unit(cross(k,abs(k[2])>.99?[0,1,0]:[0,0,1])),y=cross(k,x)
   loft(m,[p,q].map(a=>profile.map(([u,v])=>add(a,add(mul(x,u),mul(y,v))))),true,rounded)
 }
 function beam(m,p,q,w,h=w){shaft(m,p,q,[[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]])}
 function rod(m,p,q,r,n=10){shaft(m,p,q,Array.from({length:n},(_,i)=>[r*cos(i*2*PI/n),r*sin(i*2*PI/n)]),true)}
 function box(m,[x,y,z],[w,d,h]){let a=w/2,b=d/2;loft(m,[-h/2,h/2].map(c=>[[x-a,y-b,z+c],[x+a,y-b,z+c],[x+a,y+b,z+c],[x-a,y+b,z+c]]))}
 function path(m,pts,w,h){for(let i=0;i<pts.length-1;i++)beam(m,pts[i],pts[i+1],w,h)}
 return {group,world,local,faces,quad,loft,shaft,beam,box,rod,path,mul,add,sub,dot,cross,unit,lerp}
}
function frame77(s,K){
 const {PI,abs,sqrt,hypot,sin,cos,exp,atan2,acos,min,max,floor,ceil,round,pow,sign}=Math;
 const {group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=K;
 const U=.30,tau=2*PI,clamp=(x,a=0,b=1)=>max(a,min(b,x)),mix=(a,b,u)=>a+(b-a)*u,dr=x=>PI*x/180;
 const pt=(x,y,z)=>[x-302,y,z],A=(x,y,z)=>[x-302,y,820-z];
 const radial=(p,r,t,z=0)=>add(p,[r*cos(t),r*sin(t),z]);
 const series=(n,fn)=>Array.from({length:n},(_,i)=>fn(i));
 const rand=n=>{let x=Math.imul(1664525,n+6742331)|0;x=Math.imul(x^(x>>>16),0x45d9f3b);x=Math.imul(x^(x>>>16),0x45d9f3b);return ((x^(x>>>16))>>>0)/4294967296};
 const at=(set,x,linear=false)=>{let k=0;while(k<set.length-2&&set[k+1][0]<x)k++;
 let a=set[k],b=set[k+1],p=set[max(0,k-1)],q=set[min(set.length-1,k+2)],h=b[0]-a[0],t=clamp((x-a[0])/h);
 return a.slice(1).map((v,j)=>{let i=j+1;if(linear)return mix(v,b[i],t);let m0=(b[i]-p[i])*h/(b[0]-p[0]),m1=(q[i]-v)*h/(q[0]-a[0]);return mix(v,b[i],t*t*(3-2*t))+t*(1-t)*((1-t)*m0-t*m1)})};
 function axisCurve(p,n=4){let seq=p.map((v,i)=>[i,...v]);return series((p.length-1)*n+1,i=>at(seq,i/n))}
 function alignment(pts,i,n){return unit(cross(sub(pts[min(i+1,pts.length-1)],pts[max(i-1,0)]),n))}
 function ribbon(m,pts,width,axis=[0,0,1],d=0){let rings=pts.map((p,i)=>{let t=alignment(pts,i,axis);let z=add(p,mul(axis,d));return [add(z,mul(t,width*.5)),add(z,mul(t,-width*.5))]});for(let i=1;i<rings.length;i++)quad(m,rings[i-1][0],rings[i][0],rings[i][1],rings[i-1][1])}
 function tube(m,pts,r,n=8){let rows=[],prev;for(let i=0;i<pts.length;i++){let v=unit(sub(pts[min(i+1,pts.length-1)],pts[max(0,i-1)])),d=prev||((abs(v[2])>.96)?[1,0,0]:[0,0,1]),u=unit(cross(d,v)),w=unit(cross(v,u));prev=w;let R=Array.isArray(r)?r[i]:r;rows.push(series(n,j=>add(pts[i],add(mul(u,R*cos(tau*j/n)),mul(w,R*sin(tau*j/n))))))}loft(m,rows,true,true)}
 function closed(m,ps,w,h=w){path(m,ps.concat([ps[0]]),w,h)}
 function circle(m,p,r,t,n=28,a=0,b=tau){ribbon(m,series(n+1,i=>radial(p,r,mix(a,b,i/n))),t)}
 function rr(x,y,z,w,d,r=2,k=1,orient=0){let out=[];for(let j=0;j<4;j++){let t=j*PI/2;for(let i=0;i<=k;i++){let theta=t+i*PI/(2*k),u=(j===0||j===3?1:-1)*(w/2-r)+r*cos(theta),v=(j===0||j===1?1:-1)*(d/2-r)+r*sin(theta);out.push([x+u*cos(orient)-v*sin(orient),y+u*sin(orient)+v*cos(orient),z])}}return out}
 function ringBand(m,rowA,rowB){for(let i=0;i<rowA.length;i++){let j=(i+1)%rowA.length;quad(m,rowA[i],rowA[j],rowB[j],rowB[i])}}
 function plate(m,r){faces(m,r,[r.map((_,i)=>i)])}
 function rib(name,control,axis=[0,-1,0],opts={}){
  let P=axisCurve(control,opts.n||4),rows=[],mat=opts.m||'pearl',nu=opts.face||0;
  for(let i=0;i<P.length;i++){let p=P[i].slice(0,3),dir=unit(sub(P[min(P.length-1,i+1)].slice(0,3),P[max(0,i-1)].slice(0,3))),t=unit(cross(dir,typeof axis==='function'?axis(p,i):axis)),n=unit(cross(t,dir));
   let w=P[i][3]*.5,b=P[i][4]*.5,a=P[i][5]||0;let ca=cos(a),sa=sin(a);
   let uv=[[-.99,.36],[-.78,.77],[nu,1.10],[.81,.76],[1,.31],[.95,-.55],[.55,-.97],[-.61,-.96],[-.97,-.48]];
   let row=uv.map(([x,y])=>add(p,add(mul(t,(x*ca-y*sa)*w),mul(n,(y*ca+x*sa)*b))));rows.push(row)
  }
  group(name);
  let N=rows[0].length;for(let i=1;i<rows.length;i++){let a=rows[i-1],b=rows[i];for(let j=0;j<N;j++){let k=(j+1)%N;
    let m=opts.m?mat:j===0||j===4?'silk':j===5||j===6||j===7?'alloy':j===8?'silver':'pearl';
    let corners=[a[j],b[j],b[k],a[k]];
    if((i+j)%2)corners.push(corners.shift());quad(m,...corners);
    if(opts.joints!==false&&j<=3&&i<rows.length-1&&i%2===0){beam('grout',b[j],b[k],opts.seam||.25);if((j===1||j===2)&&i%4===0)beam('grout',b[j],rows[i-2][k],.155)}
  }}
  plate(opts.m||'pearl',rows[0]);plate(opts.m||'pearl',rows.at(-1).slice().reverse());
  if(opts.edge){let edge=rows.map(q=>q[opts.edge]);tube('brass',edge,.48,5);tube('warm',edge.map(p=>add(p,[0,-.23,-.14])),.37,6)}
  return rows
 }
 function girder(m,p,q,r0,r1,n1=[0,-1,0],depth=.68){let d=unit(sub(q,p)),w=unit(cross(d,n1)),n=unit(cross(w,d));let row=(p,r)=>[[-1,.38],[-.72,1],[.73,1],[1,.38],[1,-.65],[.7,-1],[-.72,-1],[-1,-.5]].map(([a,b])=>add(p,add(mul(w,r*a*.5),mul(n,r*depth*b*.5))));loft(m,[row(p,r0),row(q,r1)])}
 const local=(name,origin,angle=0,scale=1/U)=>{let l=geometryKit(s,origin,[cos(angle)*scale,sin(angle)*scale,0],[-sin(angle)*scale,cos(angle)*scale,0],[0,0,scale]);l.group(name);return l};
 // Section stations from the approved front silhouette. All coordinates are relative to the vertical axis below the inclined lifts.
 const rows=[
 [0,296,-1,193,137],[49,295,-2,183,131],[95,293,-2,170,122],[126,292,0,159,115],[196,288,3,142,102],[266,283,6,126,89],[325,277,10,116,80],
 [370,273,14,108,74],[420,270,19,94,67],[472,275,25,78,61],[520,286,31,65,53],[565,298,38,55,46],[612,312,46,46,39],[663,327,55,36,32],[713,342,67,27,24],[757,357,78,17,16],[787,370,88,7.5,8.5],[808,380,96,.33,.36]];
 function section(z){let [x,y,a,b]=at(rows,z);return [x-302,y,a,b]}
 function skin(z,t,ofs=0){let [x,y,a,b]=section(z);return [x+(a+ofs)*cos(t),y+(b+ofs)*sin(t),z]}
 function fore(z,X,sgn=-1,ext=0){let [x,y,a,b]=section(z),u=clamp((X-x)/a,-.997,.997);return [X,y+sgn*(b*sqrt(1-u*u)+ext),z]}
 function side(z,Y,sgn=1,ext=0){let [x,y,a,b]=section(z),u=clamp((Y-y)/b,-.997,.997);return [x+sgn*(a*sqrt(1-u*u)+ext),Y,z]}
 return {...K,s,K,PI,tau,abs,sqrt,hypot,sin,cos,exp,atan2,acos,min,max,floor,ceil,round,pow,sign,U,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,alignment,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side}
}
function tower77(C){
 const {s,PI,tau,abs,sqrt,hypot,sin,cos,exp,atan2,min,max,floor,round,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side,group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=C;
 const levels=[0,20,38,54,70,86,101,115,130,144,158,172,186,200,214,228,242,256,270,284,298,312,326,340,354,368,382,396,410,424,438,452,466,480,494,508,522,536,550,564,578,592,606,620,634,648,662,676,690,704,718,732,746,760,774,788,799,808];
 const base=-PI*.5;
 const band=(m,z,thickness,offset,N=96)=>{let low=series(N,i=>skin(z,base+i*tau/N,offset)),high=series(N,i=>skin(z+thickness,base+i*tau/N,offset));ringBand(m,low,high);ringBand(m,high,series(N,i=>skin(z+thickness,base+i*tau/N,-1.3)));ringBand(m,series(N,i=>skin(z,base+i*tau/N,-1.3)),low)};
 const ring=(z,ofs,n=96)=>series(n,i=>skin(z,base+tau*i/n,ofs));
 group('01 • central support / plant core');
 let core=[0,265,396,498,600,700,761].map(z=>{let [x,y,a,b]=section(z);return series(24,i=>[x+min(a*.5,31)*cos(i*PI/12),y+min(b*.60,29)*sin(i*PI/12),z])});
 loft('gunmetal',core);plate('stone',ring(.1,-.4));plate('nickel',ring(807.7,0,16));
 let doorBand=z=>z<=30;
 for(let level=0;level<levels.length-1;level++){
   let z=levels[level],top=levels[level+1],n=z<368?96:z<648?64:z<746?32:16;
   let decks=[130,200,270],transfer=decks.includes(z),piano=z===0||z===38||z===70||z===101||transfer||z===298||z===340;
   let label=z<128?'02 • arrivals and winter gardens':z<326?'03 • departure lounges':z<498?'04 • central gallery':'05 • sail / spire';
   group(label);
   let sideN=n, uvCount=n<=16?1:n===32?1:z<228?2:z>=522?1:2;
   let uvBase=level%24, off=(level%4)*7;
   for(let i=0;i<n;i++){
     let a=base+tau*i/n,b=a+tau/n,t=(a+b)/2;
     let isSpine=abs(cos(t))<.16&&sin(t)<0,publicFace=sin(t)<-.42||cos(t)>.41;
     let mat=z<326?(publicFace?'hallGlass':'bronzeGlass'):(z<412&&publicFace?'bronzeGlass':'towerGlass');
     if(z>=774)mat='smoke';
     if(z>=266&&sin(t)<0&&cos(t)<-.40&&z<400)mat='towerGlass';
     if(z<326&&cos(t)<-.22&&cos(t)>-.91&&z>38)mat='bronzeGlass';
     let ed=(j,f)=>skin(f,j,0);
     let a0=ed(a,z),a1=ed(b,z),b0=ed(a,top),b1=ed(b,top);
     let us=i*uvCount+off,vs=uvBase,vt=[[us/64,(vs+1)/24],[(us+uvCount)/64,(vs+1)/24],[(us+uvCount)/64,vs/24],[us/64,vs/24]];
     if(!doorBand(z))faces(mat,[a0,a1,b1,b0],[[0,1,2,3]],false,mat==='smoke'?null:vt);
     else {
       let inside=(th,k)=>skin(k,th,-13.2);
       faces('hallGlass',[inside(a,z),inside(b,z),inside(b,top),inside(a,top)],[[0,1,2,3]],false,vt);
       quad('clear',a0,a1,b1,b0);
       if(i%4===0){
         let p=skin(z,a,-6.6),q=skin(top,a,-6.6);rod('sand',p,q,1.35,8);
         if(z===20){girder('brass',lerp(p,q,.7),skin(top,a-tau/n,-4.5),1,1.9);girder('brass',lerp(p,q,.7),skin(top,a+tau/n,-4.5),1,1.9)}
       }
       if(i%2===0){beam('lit',skin(top-2,a,-8.5),skin(top-2,b,-8.5),.47)}
     }
     const x1=skin(z,a,.35),x2=skin(top,a,.35),wf=z>740?.42:z>678?.64:(i%4===0?1.17:.64);
     if(z<778){
       let l=skin(z,a,-.36),h=skin(top,a,-.36);
       if(i%4===0||z<40){
        beam(i%4===0?'mullion':'brass',x1,x2,wf,1.28*wf);
        beam(z>480?'nickel':'bronze',skin(z,a,1.11*wf),skin(top,a,1.11*wf),wf*.36,wf*.44);
       }else{
        let fw=.32*wf/section(z)[2];
        quad('mullion',skin(z,a-fw,.42),skin(z,a+fw,.42),skin(top,a+fw,.42),skin(top,a-fw,.42));
       }
     }
     if(piano&&z>25&&i%3!==0)beam(z<290?'warm':'brass',skin(z+1.35,a,1.20),skin(z+1.35,b,1.20),.35,.42);
   }
   if(z<774){
     if(piano||level%3===0||z>704)band(z<360?'bronze':'mullion',z,z<360?1.32:.98,z<360?1.14:.9,n);
     else ringBand('mullion',ring(z,.32,n),ring(z+.75,.32,n));
   }
 }
 group('01 • central support / plant core');
 for(let z of [19.8,37.6,70,130,200,270,340,410,506,620])plate('sand',ring(z,-.8));
 // Narrow parallel lift tracks follow the front tangent of the tapered curtain wall.
 const track=[[272,304],[361,304],[409,299],[476,302],[567,321],[660,343],[715,355],[783,374],[808,380]];
 function lift(z,out=0,dx=0){let X=at(track,z)[0]-302;let [cx,cy,a,b]=section(z),u=clamp((X-cx)/a,-.97,.97),scale=clamp((808-z)/69,.018,1);
  return [X+dx*scale,cy-b*sqrt(1-u*u)-out*scale,z]}
 group('06 • funicular / recessed rails');
 let seq=series(76,i=>272+i*(807-272)/75);
 let cols=[[-12,.4],[-10,3.25],[-8.4,4.7],[-7.5,4.4],[-6,3.6],[0,3.2],[6,3.6],[7.5,4.4],[8.4,4.7],[10,3.25],[12,.4]];
 for(let i=1;i<seq.length;i++)for(let j=1;j<cols.length;j++){
   let p=(k,c)=>lift(seq[k],cols[c][1],cols[c][0]);
   quad(['alloy','mullion','crimson','red','redglass','redglass','red','crimson','mullion','alloy'][j-1],p(i-1,j-1),p(i-1,j),p(i,j),p(i,j-1));
 }
 for(let d of [-1,1]){
   let radii=seq.map(z=>max(.085,min(1,(808-z)/62)));
   tube('red',seq.map(z=>lift(z,5.1,d*6.4)),radii.map(u=>u*1.48),8);
   tube('laser',seq.map(z=>lift(z,6.23,d*6.25)),radii.map(u=>u*.70),6);
   tube('nickel',seq.map(z=>lift(z,4.1,d*10.1)),radii.map(u=>u*.58),6);
 }
 for(let z=275;z<774;z+=6.8)beam('crimson',lift(z,3.5,-5),lift(z,3.5,5),.8,.57);
 s.lifts=[];
 for(let [i,z] of [358,476,567,659].entries()){
   group('07 • inclined capsule / '+(i+1));
   let origin=lift(z,10.3),dz=unit(sub(lift(z+6,10.3),lift(z-6,10.3))),dy=unit(cross(dz,[1,0,0])),dx=unit(cross(dy,dz));
   let L=geometryKit(s,origin,dx,dy,dz);L.group('07 • inclined capsule / '+(i+1));
   let row=(z,w,d,r=2.6)=>rr(0,0,z,w,d,r,3);
   L.loft('crimson',[row(-12.2,10,6),row(-10.4,15.4,10),row(-8.4,15.9,10.8),row(8,15.9,10.8),row(11,15.2,10.2),row(12,10,7)]);
   L.loft('cab',[row(-7.5,15.95,11.6),row(-6.3,16.2,12.45),row(5.4,16.2,12.45),row(7.9,15.95,11.8)]);
   for(let sn of [-1,1]){
    L.loft('red',[row(sn*7.65,16.2,12),row(sn*8.4,16.7,12),row(sn*10.7,15.5,10.85),row(sn*11.55,13,8.3)]);
    L.box('laser',[0,-6.07,sn*8.4],[11.55,.67,.74]);L.beam('red',[sn*5.8,-6.1,-8.4],[sn*5.8,-6.1,8.4],1.3,1.23);
    L.box('gunmetal',[sn*4.25,6.4,0],[2.4,5.8,13.7]);L.box('nickel',[sn*4.25,8.45,0],[1.35,4.55,16]);
    L.box('red',[sn*7.9,-1.58,0],[.65,.98,16]);
   }
   for(let j=-2;j<=2;j++)L.box('lit',[j*1.85,-6.36,-2.7+.67*sin(5*j)],[.99,.31,3.5+sin(1.4*j)]);
   L.box('brass',[0,-6.34,-4.9],[11,.58,.53]);s.lifts.push(origin);
 }
 group('06 • funicular / recessed rails');
 rod('laser',lift(803,3),pt(380,96,808),.79,8);
 for(let d of [-1,1]){
    let pts=series(35,i=>skin(465+i*10,base+d*.95,1.0));tube('nickel',pts,.77,6)
 }
}
function wings77(C){
 const {s,PI,tau,abs,sqrt,hypot,sin,cos,exp,min,max,floor,round,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side,group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=C;
 // Front and back folds meet on a single swept crest. Columns are x, depth and ordinate of top corner followed by those of the scarf.
 const long=[
 [281,-93,400, 287,-102,425, -65,-26],
 [316,-75,375, 326,-100,409,  9,25],
 [424,-22,296, 396,-82,392,  77,52],
 [535,-2,278, 508,-55,365,  84,55],
 [624,14,264, 601,-40,342,  78,49],
 [700,31,252, 674,-26,325, 49,12]];
 const short=[
 [252,-42,337, 211,-63,374,  38,46],
 [206,-36,349, 183,-60,391,  57,42],
 [148,-11,362, 128,-42,412,  74,59],
 [116,17,386, 102,-13,419,  61,37]];
 let ledges=[];
 function wing(spec,sign,label){
   group(label+' / skin');
   const L=spec.length-1;
   function node(k){let [x,y,z,u,v,w,back,back2]=spec[k];
    let crest=A(x,y,z),toe=A(u,v,w);
    let seam=add(lerp(crest,toe,.22),[sign*(k===0?0:1.45),k===0?-2:-11.4,k===0?0:.7]);
    let tip=add(lerp(crest,toe,.89),[0,-2,0]);
    let fold=add(crest,[sign*(k===L?-5:0),(back-y)*.45,k===0?.8:k===L?-1:1.9]);
    let a=A(x-(k===L?10*sign:0),back,z+(k===0?12:sign===1?19:12));
    let b=A(u-(k===L?7*sign:0),back2,w+(k===0?-9:7));
    let c=lerp(toe,b,.84),d=lerp(toe,b,.095);c[2]-=3;d[2]-=4.8;
    let h=lerp(a,b,.76);h[1]+=3;
    return [crest,seam,tip,toe,d,c,b,h,a,fold]
   }
   let nodes=series(L+1,node);
   function p(t,j){let n=clamp(floor(t),0,L-1);return lerp(nodes[n][j],nodes[n+1][j],clamp(t-n))}
   function f(t,y,d=0){let i=y<=.22?0:y<=.89?1:2,range=[0,.22,.89,1];let a=lerp(p(t,i),p(t,i+1),(y-range[i])/(range[i+1]-range[i]));return add(a,[0,-d,.05*d])}
   let nout=sign===1?4:3;
   for(let k=0;k<L;k++){
    let cnt=max(2,round(hypot(...sub(p(k,0),p(k+1,0)))/(sign===1?25:21)));
    for(let r=0;r<cnt;r++){
     let t=k+r/cnt,u=t+1/cnt;
     for(let j=0;j<10;j++){
      let a=p(t,j),b=p(t,(j+1)%10),c=p(u,(j+1)%10),d=p(u,j);
      let mat=['silk','pearl','silk','silver','gunmetal','nickel','silver','pearl','pearl','silk'][j];
      let arr=[a,b,c,d];if((r+j)%2===0)arr.push(arr.shift());
      if(sign<0)arr.reverse();
      if(j===1&&rand(k*23+r*13)<.19)mat='satin';
      quad(mat,...arr);
      if([0,1,2,7,8,9].includes(j)){
        beam('grout',a,b,.175);
        if(j===1||j===7||j===9){let alt=(k+r)%2;beam('grout',alt?a:b,alt?c:d,.127)}
      }
      if([0,2,3,6,8].includes(j))beam(j===3?'nickel':'silk',a,d,j===3?1.25:.56);
     }
    }
   }
   for(let k of [0,L]){let m=nodes[k],o=mul(m.reduce(add),.1);o[0]+=sign*(k===L?1:-2);
    for(let i=0;i<m.length;i++)quad(k===0?'silver':i<4?'silk':'alloy',m[i],m[(i+1)%m.length],o)}
   // Two inlaid scarlet darts on the upper fold, never floating decals.
   function fillFace(poly,m,ofs=.62){
    let [a,b,c]=poly,n=18;
    let v=(i,j)=>{let t1=i/n,t2=j/n,uv=a.map((k,d)=>k+(b[d]-k)*t1+(c[d]-k)*t2);return f(uv[0],uv[1],ofs)};
    for(let i=0;i<n;i++)for(let j=0;j<n-i;j++){let v0=v(i,j),v1=v(i+1,j),v2=v(i,j+1);quad(m,v0,v1,v2);if(i+j+1<n)quad(m,v1,v(i+1,j+1),v2)}
   }
   let t=sign===1?[[1.955,.509],[2.33,.012],[3.053,.007]]:[[2.69,.752],[1.56,.019],[2.10,.016]];
   fillFace(t,'crimson',.85);
   fillFace([t[0],t[1],[mix(t[1][0],t[2][0],.68),.012]],'signal',1.17);
   fillFace([t[0],[mix(t[0][0],t[2][0],.48),mix(t[0][1],t[2][1],.54)],t[2]],'red',1.43);
   if(sign===1){
    group('11 • 77 / inset graphite insignia');
    function decal(x,y){return f(3.686+x,.246+.579*y,1.41)}
    for(let a of [0,.39]){
      let line=(x0,y0,x1,y1,x2,y2,x3,y3)=>{
        for(let j=0;j<12;j++){
          let u=j/12,v=u+1/12;
          quad('ink',decal(a+mix(x0,x3,u),mix(y0,y3,u)),decal(a+mix(x1,x2,u),mix(y1,y2,u)),decal(a+mix(x1,x2,v),mix(y1,y2,v)),decal(a+mix(x0,x3,v),mix(y0,y3,v)))}
      };
      line(.109,0,.469,0,.429,.204,.065,.204);
      line(.294,.204,.429,.204,.211,1.0,.048,1.0)
    }
   }
   group(label+' / vaulted underframe');
   let landing=sign>0?[[326,-65,406],[355,-44,444],[392,4,492],[412,18,496],[465,5,450],[556,-16,390],[656,-9,333]]:[[225,-40,367],[200,-38,415],[178,6,469],[151,10,465],[138,13,447],[123,15,432],[106,24,420]];
   let soffit=landing.map(([x,y,z])=>A(x,y,z));
   let braces=[],back=[];
   for(let i=0;i<7;i++){
    let t=(sign>0?[.90,1.28,1.91,2.35,3.02,3.95,4.92]:[.05,.35,.8,1.43,2.19,2.7,2.98])[i];
    let top=p(t,4),bot=soffit[i],half=(i===6?3:i===0?11:i>3?20:31);
    let backTop=p(t,5),bot2=add(bot,[0,half*1.5,0]);braces.push([top,bot]);back.push([backTop,bot2]);
    for(let [a,b] of [[top,bot],[backTop,bot2]])girder(i===2||i===4?'silver':'nickel',a,b,i===4?6:4.8,i===2?10:5.1);
    if(!i)continue;
    for(let [list,drift] of [[braces,1],[back,-1]]){
     let [a,b]=list[i-1],[c,d]=list[i],v=[0,drift*(i===6?2:11),0];
     quad('recess',add(a,v),add(c,v),add(d,v),add(b,v));
     girder('alloy',b,d,i===1?6.1:8.1,i===6?3.8:8);
     girder('nickel',i%2?a:b,i%2?d:c,6.4,i%2?7:4.4);
     let mid=lerp(a,c,.5),low=lerp(b,d,.48),pin=lerp(mid,low,.46);
     girder('bronze',mid,low,2.85,3.9);girder('gunmetal',pin,i%2?b:a,3.7,3);girder('nickel',pin,i%2?c:d,2.8,2.2);
     girder('gunmetal',lerp(a,b,.56),lerp(c,d,.58),1.8,2.7);
     beam('brass',lerp(a,b,.045),lerp(c,d,.045),1.68);
     if(sign>0&&i>1){
       let e0=lerp(a,c,.13),e1=lerp(a,c,.83),d0=[0,-drift*1.2,-1.2];
       beam('lit',add(e0,d0),add(e1,d0),1.31,1.31);
       let dp=add(pin,[0,-drift*1.1,0]);beam('nickel',dp,lerp(a,c,.22),1.55);beam('bronze',dp,lerp(b,d,.7),1.52)
     }
     if(i>1)beam('warm',lerp(a,mid,.16),lerp(a,mid,.88),1.04);
    }
    let q=braces[i-1][1],r=back[i-1][1];
    quad('titanium',q,r,bot2,bot);beam('nickel',q,bot2,2.1);beam('nickel',bot,r,2.1);
    let mid1=lerp(q,r,.5),mid2=lerp(bot,bot2,.5);beam('brass',mid1,mid2,2.7,1.86);
    beam('warm',add(lerp(mid1,mid2,.15),[0,0,-.91]),add(lerp(mid1,mid2,.89),[0,0,-.91]),1.25);
    girder('silver',top,backTop,3.2,2.5)
   }
   if(sign===1){
    girder('alloy',A(399,4,492),A(485,-38,368),8.2,5.4);
    girder('alloy',A(489,17,437),A(537,-24,358),9,4.9)
   }
   ledges.push({spec,nodes});
 }
 wing(long,1,'10 • starboard foil');wing(short,-1,'12 • landward foil');
 // The main diagonal sweeps continuously from foot to the lower lip of the foil.
 rib('13 • port load path / main sweep',[
   [ -207,-92,24,23,26,.21],[-187,-104,50,48,49,.3],[-166,-112,71,52,45,.2],
   [-134,-107,127,43,42,.08],[-112,-93,178,42,39,.04],[-80,-91,241,34,34,.09],[-51,-89,310,29,33,.07],
   [-28,-94,369,29,37,-.08],[-14,-90,402,38,42,-.12],[10,-78,417,33,37,-.17],[42,-65,425,16,22,-.22],[88,-41,436,3,9,-.18]
 ],[0,-1,0],{n:3,face:-.18});
 rib('14 • port load path / fork',[
  [-190,-90,49,38,32,.3],[-157,-70,116,30,29,.36],[-143,-47,207,25,27,.33],[-135,-35,293,18,21,.2],
  [-120,-46,349,19,25,.14],[-96,-53,408,18,18,.11],[-62,-45,464,14,20,.16],[-49,-34,480,4,11,.08]
 ],[-.53,-1,0],{n:3});
 rib('15 • fork return / inner diagonal',[
  [-115,-90,194,14,19,0],[-89,-104,174,14,13,.05],[-52,-125,119,12,12,.04],
  [-5,-172,61,11.3,13,.05],[21,-218,18,8,9,.05],[35,-241,3,4,5,.11]
 ],[0,-1,0],{n:3});
 // Braced window bays behind the pale diagrid. The underside of the primary support stays pearl.
 group('16 • recessed triangulation');
 let trussRows=[];
 for(let k=0;k<=10;k++){let z=65+k*34,x=at([[65,137],[170,169],[270,210],[400,273]],z)[0],p=pt(x,-73,z),q=pt(at([[65,122],[205,158],[330,173],[405,195]],z)[0],-32,z);
  let p0=fore(z,p[0],-1,6),q0=fore(z,q[0],-1,3);
  let a=add(lerp(p,p0,.46),[-2,8,0]),b=add(q,[0,-1,0]);trussRows.push([a,b]);
  if(!k)continue;
  let [v,w]=trussRows[k-1];let mid=lerp(a,b,.48),foot=lerp(v,w,.48);
  beam('gunmetal',a,b,2.8);beam('bronze',a,v,2.6);beam('bronze',b,w,2.1);girder('nickel',v,mid,2.6,2);girder('nickel',mid,w,2.1,2.6);beam('gunmetal',foot,b,1.46);beam('gunmetal',foot,a,1.46);
  beam('brass',mid,foot,.9);beam('bronze',b,q0,1.3);beam('bronze',a,p0,1.3)
 }
 group('17 • future connection / recessed portal');
 const location=side(333,-5,-1,1.5),xx=location[0];s.socket=[xx,-5,333];
 const arch=(x)=>series(13,i=>[x,-5+24*cos(i*PI/12),334+16*sin(i*PI/12)]);
 let p0=arch(xx+6),p1=arch(xx-2.7);
 ringBand('alloy',p0,p1);plate('smoke',p1);path('silver',p1,1.8);path('warm',arch(xx-3.12),.53);
 for(let i=-4;i<5;i++){let y=i*5;beam('bronze',[xx-3.3,y-5,333],[xx-3.3,y-5,334+15.8*sqrt(1-y*y/(24*24))],1)}
 beam('silver',[xx-2,-30,333],[xx-2,20,333],3.8,2);
 s.foilTip=long.at(-1).slice(0,3);s.frontKnee=[-112,-93,178];s.frontRoots=[A(281,-93,400),A(252,-42,337)]
}
function base77(C){
 const {s,PI,tau,abs,sqrt,hypot,sin,cos,exp,min,max,floor,round,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side,group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=C;
 // An asymmetric pair of fan vaults shelters the glass lobby. The front edges curve into the two thin noses of the court.
 const left=[[-244,-57,.75,3,4,-.1],[-226,-78,27,21,29,-.07],[-196,-99,45,39,54,.1],[-175,-118,54,40,57,.16],[-133,-147,48,34,45,.3],[-85,-175,39,26,34,.35],[-24,-209,23,15,24,.36],[12,-230,11,10,16,.32],[37,-245,.5,3,4,.22]];
 const right=[[51,-245,.5,3.1,4,.28],[73,-224,18,20,27,.36],[111,-192,35,31,38,.28],[160,-144,48,37,47,.19],[212,-93,54,41,52,.16],[254,-62,45,32,43,.17],[298,-35,27,20,28,.11],[332,-13,.45,2,3,.03]];
 const west=[[-258,13,.65,3,5,.03],[-248,22,18,21,23,0],[-217,42,40,32,33,-.04],[-171,76,61,39,42,-.02],[-115,105,65,37,38,.04],[-57,125,52,28,36,.06],[3,147,39,24,27,.13],[71,159,19,13,17,.04],[109,161,.7,4,6,.01]];
 const east=[[322,19,.3,2,3,0],[291,56,25,18,23,-.08],[257,84,41,24,29,-.11],[210,109,53,36,41,-.14],[156,142,56,37,44,-.19],[87,175,47,28,36,-.18],[9,191,35,21,28,-.16],[-61,182,18,13,14,-.04],[-105,162,.5,4,6,.04]];
 let arches=[left,right,west,east];
 let list=['quay / west petal','quay / east petal','city / west arc','city / east arc'];
 for(let i=0;i<4;i++){
   let v=arches[i],sg=i<2?-1:1,ax=[0,sg,0];let q=rib('20 • '+list[i],v,ax,{n:4,face:-.24});
   let pathPoints=axisCurve(v,4);let normals=pathPoints.map((p,j)=>{let t=unit(sub(pathPoints[min(j+1,q.length-1)].slice(0,3),pathPoints[max(j-1,0)].slice(0,3)));let u=[-t[1],t[0],0];return mul(unit(u),-sg)});
   let foots=[],heads=[],lights=[],sills=[];
   group('21 • double-height glass / '+list[i]);
   for(let j=0;j<q.length;j++){
    let [x,y,z,w,d]=pathPoints[j];let inside=normals[j];
    let height=max(.36,z-.29*w);
    let p=add([x,y,.27],mul(inside,d*.21)),t=add([x,y,height],mul(inside,d*.11));
    let a=add(p,mul(inside,4.25)),b=add(t,mul(inside,4.25));foots.push(a);heads.push(b);
    let light=add(t,mul(inside,-d*.19));lights.push(add(light,[0,0,-2.2]));sills.push(add(t,[0,0,-2.43]));
    if(!j)continue;
    let prev=foots[j-1],prevh=heads[j-1];
    if(height>3){
      let glass='hallGlass';let cols=max(1,round(hypot(...sub(a,prev))/6.5));
      for(let k=0;k<cols;k++){
       let a0=lerp(prev,a,k/cols),a1=lerp(prev,a,(k+1)/cols),b0=lerp(prevh,b,k/cols),b1=lerp(prevh,b,(k+1)/cols);
       let u=(j*2+k)/64;let topUV=2/24;
       faces(glass,[a0,a1,b1,b0],[[0,1,2,3]],false,[[u,topUV],[u+1/64,topUV],[u+1/64,topUV-min(b[2]/17,2)/24],[u,topUV-min(b[2]/17,2)/24]]);
       let c0=add(a0,mul(inside,-4.75)),c1=add(b0,mul(inside,-3.55));
       beam('bronze',c0,c1,k===0?.75:.5,.67);
       if(height>14)beam('brass',lerp(c0,c1,.47),add(lerp(a1,b1,.47),mul(inside,-4.19)),.63);
      }
      beam('dark',prevh,b,2.55,2.55);
      if(j%4===1&&height>16){let c=add(a,mul(inside,-3.58)),k=add(b,mul(inside,-3.15));
        rod('sand',c,lerp(c,k,.81),1.15,9);girder('brass',lerp(c,k,.73),lerp(prevh,b,.29),1.55,2.85);
        girder('brass',lerp(c,k,.73),k,1.55,2.86);
      }
    }
   }
   tube('nickel',sills,1.34,6);tube('warm',lights.map(p=>[p[0],p[1],max(.5,p[2])]),.69,6)
 }
 rib('22 • eastern return / short knee',[[206,-91,29,20,22,.14],[220,-79,64,34,38,.1],[198,-46,97,27,25,.08],[177,-18,135,22,22,.1],[156,18,189,21,22,.07],[131,50,239,19,20,.03],[112,65,266,18,18,.06],[102,59,296,13,16,.03],[99,39,338,12,16,.03]],[.5,-1,0],{n:3});
 rib('22 • eastern return / fork',[[205,-72,74,24,25,0],[167,-57,103,16,16,0],[148,-30,163,13,13,0],[130,7,196,8,11,0]],[0,-1,0],{n:4});
 // Wrapped portal joins the two lobes without an external bridge.
 let row=series(33,i=>{let a=i/32,d=sin(PI*a),x=mix(-78,104,a),z=3+37*Math.pow(d,.71);return fore(z,x,-1,8.4+12*d)});
 group('23 • garden arcade / brass portals');
 tube('silk',row,3.78,8);tube('brass',row.map(p=>add(p,[0,1,-3.46])),1.3,6);tube('warm',row.map(p=>add(p,[0,-.34,-4.2])),.74,6);
 for(let i=1;i<row.length;i++){
   let a=row[i-1],b=row[i],l=add([a[0],a[1],.25],[0,3,0]),m=add([b[0],b[1],.25],[0,3,0]);
   if(i%2===0)beam('brass',l,a,1.09,1.15);
   if(i>8&&i<24)quad('clear',l,m,b,a);
   if(i>5&&i<27)beam('bronze',lerp(l,a,.39),lerp(m,b,.39),.78,1.2);
   if(i%2&&i>7&&i<26)beam('warm',lerp(l,a,.40),lerp(m,b,.40),.45,.4);
   let end0=fore(a[2],a[0],-1,-.9),end1=fore(b[2],b[0],-1,-.9);quad('alloy',a,b,end1,end0);beam('brass',a,end0,1.08,1.08)
 }
 for(let i=-3;i<=3;i++){
   let x=12+i*10.3,y=-149+abs(x)*.1;
   box('bronze',[x,y,13.28],[10.3,3.2,1.61]);box('lit',[x,y-1.34,12.95],[9,.82,.37]);
   for(let j of [-1,1]){
     box('nickel',[x+j*4.85,y,6.53],[.47,.69,13.04]);box('clear',[x+j*2.44,y,6.51],[4.65,.32,12.65]);
     box('brass',[x+j*.48,y-.45,4.3],[.17,.35,3.12])
   }
 }
 // Side porticos overlap the vaults at their structural springs.
 for(let sg of [-1,1]){
   let p=sg<0?[[-240,-58,.3,3,4],[-224,-25,29,25,29],[-204,6,48,29,36],[-206,41,48,28,28],[-205,81,30,23,25],[-210,117,.5,4,6]]:[[321,-13,.3,4,4],[276,10,29,23,27],[236,34,46,28,30],[210,77,52,31,35],[201,114,42,26,26],[217,147,.4,4,6]];
   rib('24 • flank arch '+sg,p,[sg,0,0],{n:4});
 }
}
function rear77(C){
 const {s,PI,tau,abs,sqrt,hypot,sin,cos,exp,min,max,floor,round,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side,group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=C;
 const trim=[0,1,0];
 // Three dimensional rear buttresses saddle both wings and cross above the city hall.
 rib('25 • rear / overpassing Y',[
  [-160,73,19,19,27,-.06],[-133,104,56,42,47,-.1],[-101,132,110,39,39,-.09],
  [-70,140,175,35,36,.03],[-33,135,249,31,34,.09],[4,123,318,26,32,.11],[32,100,379,29,32,.19],[56,71,410,35,31,.13],[106,56,430,24,30,.17],[153,57,437,7,17,0]
 ],trim,{n:4,face:-.15});
 rib('26 • rear / east shoulder',[
  [209,88,45,36,44,.1],[162,100,83,28,29,.18],[117,104,149,21,27,.08],[91,101,214,17.5,21,.1],
  [63,93,290,16,23,.11],[51,85,358,16,24,.2],[48,72,420,17,21,.07]
 ],[.44,1,0],{n:3});
 rib('27 • rear / arch to fold',[
  [133,130,39,24,27,.09],[79,151,68,24,24,.05],[24,151,98,20,23,.2],
  [-38,133,144,18,22,.15],[-89,106,204,18,23,-.08],[-111,87,268,17,21,-.11],[-113,75,340,17,21,-.04],[-112,54,411,19,21,.15],[-82,44,456,15,19,.06],[-58,32,472,7,11,.21]
 ],trim,{n:4});
 rib('28 • rear / west cradle',[
   [-225,50,32,19,27,.04],[-195,77,70,35,36,.05],[-166,93,154,25,37,.12],[-151,96,250,21,31,.1],[-144,87,335,18,26,.06],
   [-155,77,383,26,34,.24],[-183,55,402,20,27,.16],[-198,33,404,5,8,.10]
 ],[-.56,1,0],{n:3});
 rib('29 • rear / city fork',[
  [-180,84,109,33,31,.1],[-159,105,143,23,25,.15],[-119,116,168,15,21,.14],[-68,115,205,14,17,.04],[-28,111,255,8,12,.02]
 ],trim,{n:3});
 rib('29 • rear / west shoulder',[
  [-150,99,223,16,22,.2],[-111,99,259,16,18,.08],[-65,112,300,14,16,-.08],[-27,102,356,15,19,.16],[-15,90,432,13,17,.19],
  [2,77,511,11,13,.05],[14,77,571,9,11,.17],[40,76,666,6,8,.05],[73,89,794,1,2,0]
 ],trim,{n:3});
 group('40 • city side / steel and glazing');
 // Pin the triangulated window wall to each return of the fork.
 const p=[[40,-204,78,-68,138],[75,-195,79,-88,133],[145,-165,95,-79,123],[227,-152,94,-49,118],[316,-144,83,-7,104],[392,-153,66,12,90],[435,-109,49,5,81],[485,-60,50,-1,76],[538,-33,53,5,74],[616,-19,54,18,77],[681,0,63,27,82],[737,30,76,54,94],[793,67,89,74,99]];
 const bay=(z,t)=>{let [x,y,X,Y]=at(p,z),r=mix(x,X,t);return [r,mix(y,Y,t)+sin(PI*t)*5.4,z]};
 let l=series(31,i=>i<17?50+i*23:418+(i-16)*26);
 for(let k=1;k<l.length;k++){
  let z=l[k-1],h=l[k],n=z<400?5:z<532?3:2;
  for(let j=0;j<n;j++){
   let a=bay(z,j/n),b=bay(z,(j+1)/n),c=bay(h,(j+1)/n),d=bay(h,j/n),aa=add(a,[0,-4.1,0]),bb=add(b,[0,-4.1,0]),cc=add(c,[0,-4.1,0]),dd=add(d,[0,-4.1,0]);
   let t=.5+.14*sin(k*9.31),e=lerp(c,d,t),g=lerp(a,b,t);
   let u=((k%3)*11+2*j)/64,v=(k%19)/24;
   faces(z>462?'towerGlass':'bronzeGlass',[bb,aa,dd,cc],[[0,1,2,3]],false,[[u,v+.075],[u+.047,v+.075],[u+.047,v],[u,v]]);
   let f=z<452?1:.56;
   beam('gunmetal',a,b,3.65*f,4.85*f);beam('bronze',a,d,2.55*f,3.25*f);
   beam('gunmetal',b,c,2.44*f);beam('bronze',g,e,1.17*f);
   girder('nickel',k%2?a:d,k%2?e:g,2.7*f,2.25*f,[0,1,0]);
   girder('nickel',k%2?b:c,k%2?e:g,2.74*f,2.25*f,[0,1,0]);
   beam('bronze',k%2?g:e,k%2?d:a,1.23*f);beam('bronze',k%2?g:e,k%2?c:b,1.23*f);
   if(k%3===0)beam('warm',add(aa,[0,0,2]),add(bb,[0,0,2]),.78*f);
   if(j===0||j===n-1){
     let r=j===0?a:b,rr=j===0?d:c,inner=fore(z,r[0],1,-4),upper=fore(h,rr[0],1,-4);
     if(j===0){inner=skin(z,2.68,-4);upper=skin(h,2.68,-4)}
     beam('gunmetal',inner,r,3*f,4*f);beam('bronze',rr,inner,2.9*f);beam('nickel',r,upper,2.4*f);
     let u=lerp(r,inner,.2),v=lerp(rr,upper,.2);
     if(z<430){quad('recess',u,v,upper,inner);girder('alloy',r,rr,6.8*f,6.1*f)}
   }
  }
 }
 group('41 • west foil / cooling plant');
 // Service recesses lie inside an armoured recess behind the glass spine, clear of both white blade surfaces.
 for(let sideSign of [-1,1]){
   let w=sideSign<0?-95:51,y0=sideSign<0?78:88;
   let a=[w,y0,422],b=[w+sideSign*32,y0-8,422],c=[w+sideSign*6,120,424],d=[w-sideSign*15,121,424];
   let roof=sideSign<0?[[-133,64,403],[-80,48,403],[-66,112,403],[-105,119,403]]:[[27,53,408],[98,67,408],[81,120,408],[33,116,408]];
   let z=roof[0][2],u=roof.map(q=>[q[0],q[1],q[2]-18]);
   loft('gunmetal',[u,roof]);
   let bevel=roof.map(([x,y,z],j)=>[x+(j<2?-.36:1.05)*sideSign,y+(j>1?1.5:0),z-1.3]);
   let bottom=u.map(([x,y,z],j)=>[x*.93,j>1?y+1.26:y,z-1.0]);
   ringBand('alloy',bottom,bevel);
   for(let q=0;q<4;q++){
     let t=(q+1)%4;beam('silver',bottom[q],bottom[t],2.6,2.6);
     beam('warm',add(bottom[q],[0,0,-1.2]),add(bottom[t],[0,0,-1.2]),1.06,.87)
   }
   closed('silver',roof,2.4,2.4);
   let inside=roof.map(q=>[q[0]*.74,q[1]-19,q[2]-38]);
   for(let j=0;j<4;j++){
     quad('recess',inside[j],inside[(j+1)%4],u[(j+1)%4],u[j]);
     beam('nickel',inside[j],roof[j],2.77);
     beam('bronze',u[j],inside[(j+1)%4],2.7)
   }
   if(typeof serviceUnit==='function'){
    let pts=sideSign<0?[[-96,70],[-91,99]]:[[55,93],[78,87]];
    for(let i=0;i<2;i++)serviceUnit(local('41 • mechanical well '+sideSign,[...pts[i],z+.02],sideSign>0?-.14:-.21,2.63),sideSign===1?i:2*i);
   }
   let row=sideSign<0?[[-145,68,346,14,21,.07],[-146,78,377,18,27,.15],[-127,98,394,22,29,.15],[-91,112,396,20,32,.18],[-55,108,382,13,24,.14],[-14,102,347,8,15,.03]]:[[22,98,350,19,24,.10],[44,112,380,22,28,.16],[65,113,396,24,26,.19],[96,94,414,24,19,.15],[134,73,430,16,23,.14],[183,62,448,6,15,.08]];
   rib('41 • shoulder reveals '+sideSign,row,[0,1,0],{n:3,face:.04});
   group('41 • west foil / cooling plant');
   girder('silver',roof[1],skin(z-96,sideSign>0?.848:2.783,-3),5.5,8.2);
   girder('silk',roof[3],skin(z+81,sideSign>0?1.24:2.54,1),9,6.7)
 }
 collar77(C);
}
function collar77(C){
 const {group,faces,lerp,add,sub,mul,section,axisCurve,path,tube,beam}=C;
 const {sqrt,max,min,PI,abs}=Math;
 group('42 • rear cowl / continuous folded return');
 // Stations read from the long wing inwards, then out along the short wing.
 // Each pair is the high arris and low arris in XYZ. Neither crosses the lift face.
 const stations=[
 [252,80.1,524.6, 226,51,452.3, .01],
 [233,84.22,523.43, 206,57.0,447.9, .36],
 [189,87.9,516.36, 173,75.8,439.3, 2.1],
 [150,91.2,509.9, 142,95,427.1, 3.7],
 [122,93.7,503.0, 124,110,418, 4.8],
 [81,100.3,477.65, 98,128,409, 5.6],
 [49,108.9,457.5, 70,137,398, 6.1],
 [7,115.7,441.5, 35,141,388, 6.2],
 [-26,116,438.5, -5,141,386, 6.15],
 [-58,114,440, -44,140,388, 6.15],
 [-91,108,445, -86,137,392, 5.9],
 [-124,92,449, -125,121,396, 5.2],
 [-142,81.5,448.5, -151,91,399, 3.5],
 [-154,75.22,446.06, -174,60.27,400.9, 1.6],
 [-164.3,63.6,432.5, -182,45,398, .01]];
 const raw=axisCurve(stations,12), D=[0];
 for(let i=1;i<raw.length;i++){
   const d=sub(raw[i],raw[i-1]), L=(Math.hypot(d[0],d[1],d[2])+Math.hypot(d[3],d[4],d[5]))*.5;
   D.push(D[i-1]+L);
 }
 const count=Math.round(D[D.length-1]/19.8);
 const guide=Array.from({length:count+1},(_,i)=>{
   let s=D[D.length-1]*i/count,j=1;
   while(j<D.length-1&&D[j]<s)j++;
   return lerp(raw[j-1],raw[j],(s-D[j-1])/(D[j]-D[j-1]))
 });
 // Offset the hidden return from the elliptical wall at its *own* elevation.
 // A whole chord behind the tower would intersect the tapering central glazing.
 const fit=([x,y,z])=>{
   const [cx,cy,a,b]=section(z);
   const dy=(b+10.5)*sqrt(max(0,1-((x-cx)/(a+11))**2));
   const floor=cy+dy;
   return [x,(floor+y+sqrt((floor-y)**2+4))/2,z];
 };
 const rows=guide.map(([x,y,z,u,v,w,d],i)=>{
   const a=[x,y,z],b=[u,v,w];
   const fade=min(1,i/6,(guide.length-1-i)/2.5);
   const front=(k,D)=>{
     const crease=3*min(k/.76,(1-k)/.24);
     return add(lerp(a,b,k),[0,crease*(1-fade)+d*D*fade,0])
   };
   const q=add(b,[0,-max(6,2.05*d),d*.48]);
   const t=add(a,[0,-max(6,6.15*d),-d*1.95]);
   // Feather the top flashing into the two existing sloped roof skins.
   const f1=min(1,max(0,(x-80)/48)),f2=min(1,max(0,(-x-94)/35));
   const peak1=503.78+(x-122)*18/111,peak2=444.8+(x+154)*12/58-max(0,-x-153)*1.06;
   t[2]+=f1*(peak1-t[2])+f2*(peak2-t[2]);
   const inner=k=>{
     const P=fit(lerp(q,t,k));
     // Recess the inner wall around the existing equipment wells.
     const demand=5.6;
     if(k<.56) P[1]=max(P[1],lerp(b,a,k)[1]-demand);
     return P
   };
   return [a,front(.21,.90),front(.76,1.03),front(.77+min(1,Math.max(0,(fade-.23)/.77))*.158,.43),b,inner(0),inner(.30),inner(.55),inner(.8),inner(1)];
 });
 const verts=rows.flat(),polys=[],toes=[],n=rows[0].length;
 for(let i=1;i<rows.length;i++)for(let k=0;k<n;k++){
   let h=(k+1)%n,p=(i-1)*n,q=i*n;
   let idx=[p+k,p+h,q+h,q+k];
   if(k===1&&i%2===0)idx.push(idx.shift());
   if(k===3)toes.push(idx);else polys.push(idx)
 }
 for(let j of [0,rows.length-1]){
   let c=mul(rows[j].reduce(add),1/n),id=verts.push(c)-1;
   for(let k=0;k<n;k++){let f=[id,n*j+k,n*j+(k+1)%n];polys.push(j===0?f.reverse():f)}
 }
 faces('pearl',verts,polys);
 // The anodized hem returns into the narrower silver fold of both fins.
 for(let p of toes)faces('silver',p.map(i=>verts[i]),[[0,1,2,3]]);
 group('42 • cowl / seams');
 for(let i=2;i<rows.length-1;i++){
   let p=rows[i],v=rows[i-1];
   path('grout',p.slice(0,5),.183);
   let alt=i%2===0;
   if(i>2)beam('grout',v[alt?2:1],p[alt?1:2],.114);
   beam('grout',p[0],p[9],.161);
   if(i>2)beam('grout',v[0],p[9],.116);
 }
 tube('silver',rows.slice(2,-1).map(r=>r[4]),.63,6);
}
function decks77(C){
 const {s,PI,tau,abs,sqrt,hypot,sin,cos,exp,min,max,floor,round,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side,group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=C;
 // The deck's inboard mouth is keyed directly into the ellipse at a real transfer level.
 s.decks=[];
 for(let [index,[z,end,Y,span,W]] of [[270,260,9,136,67],[200,284,-47,140,68],[130,321,-104,144,70]].entries()){
   let num=3-index,id='30 • terrace '+num,XX=end-span*.5;
   group(id+' / folded rim');
   let mouth=XX-span*.5,tail=mouth+17,cy=Y;
   const rim=(expand,dz,ofs=0)=>rr(XX+ofs,Y,z+dz,span+expand*2,W+expand*2,16+expand*.42,1);
   let shell=[[0,0],[-.36,-1.13],[-1,-2.35],[-1.52,-3.57],[-2.26,-4.01],[-2.58,-4.94],[-7.6,-8.85],[-8.4,-9.36],[-9,-10.4],[-11.62,-10.92]];
   for(let i=1;i<shell.length;i++)ringBand(['','silver','alloy','silk','nickel','warm','pearl','brass','titanium','alloy'][i],rim(...shell[i-1]),rim(...shell[i]));
   plate('titanium',rim(-11.62,-10.92));plate('apron',rim(-.01,.025));closed('silver',rim(-.3,.20),.68,.64);
   function connect(m,k,d,j){
      let front=Y-W/2+8+k,rear=Y+W/2-8-k;let low=max(Y-W/2+8+k,-section(z)[3]*.86+section(z)[1]);let u=side(z,rear,1,-4.6),v=side(z,low,1,-5.6),rtl=tail+j;
      let out=[];for(let b=0;b<2;b++){
       let q=b?u:v,sg=b?1:-1;
       let h=side(z,Y+sg*(W*.48-k+1),1,-6);
       let pathX=min(q[0],rtl-30);
       let finalY=sg===-1?front:rear;let landing=[[pathX-6,q[1]+sg*3.67,z+d],[mix(pathX,rtl,.45),mix(q[1],finalY,.53)-sg*2.4,z+d],[rtl-17,finalY-sg*.6,z+d],[rtl,finalY+sg*1.54,z+d]];
       let row=axisCurve(landing,3);out.push(row)
      }
      for(let i=1;i<out[0].length;i++)quad(m,out[0][i-1],out[0][i],out[1][i],out[1][i-1]);
      return out
   }
   let innerR=connect('terrace',1,-.031,19),outsideR=connect('gunmetal',6,-10,9);
   let slant=connect('silver',2,-2.75,12);
   for(let k=0;k<2;k++){
    let a=innerR[k],b=outsideR[k],c=slant[k];
    for(let j=1;j<a.length;j++){
      quad('pearl',a[j-1],a[j],c[j],c[j-1]);quad('alloy',c[j-1],c[j],b[j],b[j-1])
    }
    tube('warm',c,.72,7);tube('bronze',b,1.2,7);
   }
   // Tapered load transfer. The root enters the curtain and flares into the entire pad.
   let deep=side(z-33,Y*.7,1,-20),q=side(z-2,Y*.7,1,-16);
   let stations=[[min(deep[0],mouth-8),Y*.78,z-34,17,24],[mouth+5,Y*.88,z-23,23,15],[XX-9,Y,z-15.0,22,8],[end-39,Y,z-10.5,13,3.65]];
   let foot=stations.map(([x,y,t,w,h])=>[[x,y-w,t+h],[x,y+w,t+h],[x,y+w*.92,t+.43*h],[x,y+w*.47,t-.35*h],[x,y,t-h*.58],[x,y-w*.47,t-.35*h],[x,y-w*.92,t+.43*h]]);
   loft('alloy',foot);
   for(let sg of [-1,1]){
    let a=add(q,[0,18*sg,0]),mid=[XX-2,Y+sg*16,z-12.4],p0=add(deep,[0,sg*11,-4]);
    girder('silver',p0,mid,10.5,3.8,[0,1,0],.78);girder('bronze',p0,a,9.5,6.6);
    const forepoint=[mouth+17,Y+sg*(W*.5-5.5),z-5.7],tip=[end-19,Y+sg*(W*.5-9.0),z-6.2],toward=[mouth+37,Y+sg*(W*.5-12),z-18.1];
    girder('alloy',forepoint,toward,5.4,4.3,[0,sg,0]);girder('silver',toward,tip,5.6,2.4,[0,sg,0]);
    quad('titanium',forepoint,tip,toward);girder('nickel',toward,mid,3.3,3.1,[0,sg,0]);
    let h0=add(lerp(toward,tip,.22),[0,sg*1.21,-1.51]),h1=add(lerp(toward,tip,.75),[0,sg*1.21,-1.51]);beam('amber',h0,h1,1.26);
    girder('silk',lerp(a,forepoint,.05),forepoint,2.55,5.1,[0,sg,0])
    let ir=lerp(p0,mid,.25);beam('brass',ir,mid,2.2);beam('warm',add(ir,[0,0,-.83]),add(mid,[0,0,-.83]),.95);
    for(let j=0;j<4;j++){let x=XX+4+j*11,b=[x,Y+sg*14.2,z-11.53];beam('nickel',[x-8,Y,z-11.62],b,1.02);beam('warm',[x-4,Y,z-11.32],lerp(b,[x+2,Y,z-11.51],.1),.63)}
   }
   group(id+' / safety markings');
   closed('paint',rim(-6.05,.14),.68,.125);closed('brass',rim(-6.96,.115),.39,.14);
   closed('grout',rim(-3.93,.15),.4,.2);
   let p=rim(-2.4,.49);
   for(let j=0;j<p.length;j++){
     let a=p[j],b=p[(j+1)%p.length],n=max(1,round(hypot(...sub(a,b))/11.5));
     for(let k=0;k<n;k++){
       let c=lerp(a,b,k/n);box('gunmetal',c,[2.0,2,.65]);box('cyan',add(c,[0,0,.41]),[1.25,1.27,.55]);
     }
   }
   let track=[XX-span*.5+8,Y,z+.14];
   beam('yellow',track,[end-14,Y,z+.14],1.03,.145);
   let pads=[];
   for(let [j,P] of [-1,1].entries()){
     let cent=[XX+P*(span*.220),Y,z+.23];
     pads.push(cent);
     for(let a=0;a<4;a++){
       let b=a*PI/2;
       circle('yellow',cent,22.4,.87,16,b+.086,b+PI*.5-.086);
       beam('paint',radial(cent,20,b),radial(cent,24.7,b),1.12,.15);
       for(let i=0;i<3;i++){
         let c=b+.21+i*.57;
         beam('yellow',radial(cent,20.3,c),radial(cent,21.4,c),.57,.103)
       }
     }
     for(let d of [-1,1])beam('paint',add(cent,[d*4,-5,0]),add(cent,[d*4,5,0]),1.22,.19);
     beam('paint',add(cent,[-4,0,.11]),add(cent,[4,0,.11]),1.1,.15);
     if(typeof airTaxi==='function')airTaxi(local('32 • taxi '+num+' / '+(j?'B':'A'),add(cent,[0,0,-.205]),dr(j?-7:4)),index*2+j);
   }
   // Curved boarding balcony follows the glass instead of sitting on a freestanding pedestal.
   group(id+' / gallery');
   let [cx,cy0,ax,ay]=section(z),alpha=Math.asin(clamp((Y-cy0)/ay,-.94,.96));
   let op1=index===0?-.28:index===1?-.91:-1.19,op2=index===0?.42:index===1?-.21:-.50;
   let angles=series(45,i=>mix(-1.585,.54,i/44));
   let rows=angles.map(t=>[skin(z,t,-2),skin(z,t,12.4),skin(z-2,t,12.22),skin(z-5.9,t,8.34),skin(z-7.56,t,-2)]);
   for(let j=1;j<rows.length;j++){
     let t=.5*(angles[j]+angles[j-1]),a=rows[j-1],b=rows[j],portal=t>op1&&t<op2;
     for(let k=0;k<4;k++)quad(['terrace','pearl','silver','gunmetal'][k],a[k],b[k],b[k+1],a[k+1]);
     beam('brass',a[2],b[2],.85);beam('warm',a[3],b[3],.72);
     if(!portal){
       let l=add(a[1],[0,0,3.7]),r=add(b[1],[0,0,3.7]);
       quad('clear',a[1],b[1],r,l);beam('brass',l,r,.46);beam('nickel',a[1],l,.41);
       if(j%2===0)beam('warm',a[1],b[1],.36)
     }
   }
   for(let sg of [-1,1]){let row=innerR[sg>0?1:0];for(let j=1;j<=6;j++){
     let a=row[j-1],b=row[j],c=add(a,[0,0,3.45]),d=add(b,[0,0,3.45]);beam('silver',a,c,.52);beam('brass',c,d,.54);quad('clear',a,b,d,c)
   }}
   s.decks.push({name:'D'+num,z,outer:end,root:side(z,Y*.72,1),mouth:innerR.map(row=>row[0]),pads})
 }
}
function courtDetail(K,type,seed){
 let s=(seed^0x61316d)>>>0,{sin,cos,PI}=Math,R=()=>((s=Math.imul(1664525,s)+1013904223)>>>0)/4294967296,A=(n,f)=>Array.from({length:n},(_,i)=>f(i)),S=1,D=1
 R();R();R()
 function shape(m,n,rows,j=0){
  K.loft(m,rows.map(([x,y,z,r,d=r])=>A(n,i=>{
   let a=(i+.5)*2*PI/n,b=1+j*(R()-.5)
   return [S*D*(x+r*b*cos(a)),S*D*(y+d*b*sin(a)),S*z]
  })),true)
 }
 if(type==='tree'){
  S=.92+.2*R();D=.946
  let t=.23*R()-.115,a=6*R()
  shape('trunk',6,[[0,0,0,.21],[t,0,1.15,.125],[0,t,2.4,.095],[0,0,4.72,.031]],.22)
  function tuft(x,y,z,r,m){shape(m,6,[[x,y,z-.51*r,r*.58],[x,y,z,r],[x+t,y,z+.6*r,r*.51]],.48)}
  A(6,i=>{
   let b=a+2.4*i+.36*R(),u=cos(b),v=sin(b),r=1.18-i*.074+.22*R(),x=u*r,y=v*r,z=3.31+i*.30+.19*R(),h=x*.65+v*.51,k=y*.65-u*.51
   shape('trunk',4,[[0,t*.7,z-1.52,.09],[x*.58,y*.58,z-.92,.066],[x,y,z,.02]])
   shape('trunk',4,[[x*.58,y*.58,z-.92,.044],[h,k,z-.14,.021]])
   tuft(x,y,z,.62+.27*R(),'leaf'+(1+(i+(R()>.5?1:0))%3))
   tuft(h,k,z-.14,.62+.27*R(),i<2?'leaf4':i<4?'leaf1':'leaf2')
  })
  tuft(0,0,5.13,.95,'leaf3')
 }else if(type==='shrub'){
  let h=.64+R()*.28
  A(15,i=>{
   let a=i*2.4+.32*R(),u=cos(a),v=sin(a),r=.65-.038*i,z=h*(.44+i*.035),w=.07+.055*R(),x=.65*u*r,y=.65*v*r
   K.faces('leaf'+(i%3+1),[[.025*u,.025*v,0],[x-v*w,y+u*w,z*.75],[u*r,v*r,z],[x+v*w,y-u*w,z*.75],[x,y,z*.84]],[[4,1,0],[2,1,4],[4,3,2],[0,3,4]])
  })
 }else if(type==='person'){
  S=(1.55+.3*R())/1.75
  let a=R()<.32?0:.12+R()*.16,b=R()<.29,m=['suit','shirt','coat','suit','dark','red','coat'][R()*7|0]
  shape(m,6,[[0,0,.78,.19,.14],[0,0,1.04,.166,.128],[0,.02,1.37,.232,.14],[0,.026,1.48,.086,.09]])
  shape('skin',5,[[0,.04,1.435,.06],[0,.05,1.56,.111,.125],[0,.044,1.68,.093,.1]])
  shape('dark',5,[[0,.028,1.62,.112,.121],[0,.032,1.75,.07,.082]])
  for(let i of [-1,1]){
   let x=i*.099,y=i*a,d=b&&i===1,f=d?.44:i*.31,g=d?-.04:-y*.7
   shape('suit',4,[[x,y,.069,.083,.088],[x,y*.46+.052,.48,.093,.109],[x,0,.88,.122,.147]])
   shape('dark',4,[[x,y+.061,0,.085,.181],[x,y+.034,.115,.073,.131]])
   shape(m,3,[[f,g,.82,.061],[i*(d?.362:.273),g*.47-.04,1.096,.087],[i*.17,.021,1.405,.103]])
   shape('skin',3,[[f,g,.727,.042],[f,g,.84,.058]])
  }
  if(b){shape('leather',4,[[.46,-.046,0,.14,.235],[.46,-.046,.506,.122,.191]]);shape('brass',3,[[.46,-.04,.501,.013],[.44,-.04,.772,.013]])}
 }
}
function airTaxi(K,variant=0){
 const {faces,loft,rod,beam}=K,{PI,sin,cos}=Math,A=(n,f)=>Array.from({length:n},(_,i)=>f(i*2*PI/n,i)),trim=variant%2?'brass':'nickel'
 const S=[[-5.5,.11,1.34,.1],[-5.32,.42,1.38,.31],[-4.86,.77,1.45,.55],[-4.1,.98,1.59,.84],[-3.35,1.14,1.69,1.07],[-2.54,1.22,1.72,1.24],[-1.34,1.25,1.73,1.29],[.5,1.25,1.74,1.25],[1.63,1.16,1.8,1.13],[2.42,.96,1.89,.91],[3.35,.65,2,.58],[4.3,.39,2.13,.33],[5.42,.19,2.29,.17],[5.86,.08,2.33,.08]]
 const ring=([y,w,z,h],n=16)=>A(n,t=>[w*sin(t),y,z+h*cos(t)]),R=S.map(s=>ring(s)),P=R.flat(),M={pearl:[],visor:[],silver:[]}
 S.slice(1).forEach((_,i)=>{for(let j=0;j<16;j++){
 const u=Math.min(j,15-j),a=16*i+j,b=16*i+(j+1)%16
 M[i>=2&&i<9&&u<4&&(i<6||u>0)?'visor':u>5&&i<10?'silver':'pearl'].push([a,b,b+16,a+16])
 }})
 const cap=A(16,(_,i)=>i)
 M.pearl.push(cap.slice().reverse(),cap.map(i=>i+P.length-16))
 for(const m in M){const idx=[...new Set(M[m].flat())];faces(m,idx.map(i=>P[i]),M[m].map(p=>p.map(i=>idx.indexOf(i))),true)}
 function foil(s,rows){loft('pearl',rows.map(([x,y,z,c,h])=>A(8,t=>[x*s,y+c*cos(t),z+s*h*sin(t)])),true,true)}
 for(let s of [-1,1]){
 for(let i=2;i<9;i++)beam(trim,R[i][s>0?4:12],R[i+1][s>0?4:12],.043,.046)
 for(let i of [5,7])for(let j=1;j<4;j++)beam('nickel',R[i][(16+s*j)%16],R[i][(16+s*(j+1))%16],.04)
 beam('lit',[.24*s,-5.35,1.58],[.64*s,-4.89,1.72],.074)
 foil(s,[[.1,5.23,2.28,.61,.114],[2.07,5.74,2.51,.25,.055],[2.3,5.96,2.75,.13,.032]])
 for(let e of [-1,1]){
 const x=s*4.04,y=e*2.54,l=s<0?'red':'cyan'
 foil(s,[[.79,e*1.19,1.61,.97,.26],[2.08,e*1.74,1.8,.62,.18],[4.11,y,2.13,.38,.09]])
 rod('nickel',[s*.70,e*2.25,1.24],[x,y,2.11],.066,6)
 loft('pearl',[[-1.06,.065,2.12,.09],[-.62,.267,2.14,.23],[.07,.33,2.18,.314],[.57,.25,2.19,.24],[1.05,.055,2.14,.063]].map(([a,w,z,h])=>ring([y+a,w,z,h],8).map(([b,c,d])=>[x+b,c,d])),true,true)
 rod('dark',[x,y,2.42],[x,y,2.7],.153,8)
 rod(trim,[x,y,2.57],[x,y,2.64],.206,8)
 rod(l,[x-.095,y-1,2.13],[x+.095,y-1,2.13],.068,6)
 for(let n=0;n<3;n++){
 const a=n*2*PI/3+s*e*.56+variant*.44
 const blade=(r,t,z)=>[x+r*cos(a)-t*sin(a),y+r*sin(a)+t*cos(a),z+2.69]
 loft('dark',[[.1,0,.063],[.49,-.026,.123],[1.56,.09,.106],[1.84,.23,.057]].map(([r,d,b])=>[blade(r,d+b,.04),blade(r,d-b,.023),blade(r,d-b,-.037),blade(r,d+b,-.022)]))
 beam('pearl',blade(1.71,.106,.022),blade(1.71,.248,.032),.075,.031)
 }
 const xx=s*.85,yy=e*1.94
 rod('nickel',[s*.54,yy-.29,.91],[xx,yy,.26],.081,6)
 rod('rubber',[xx-.122,yy,.255],[xx+.122,yy,.255],.255,12)
 rod('silver',[xx-.137,yy,.255],[xx+.137,yy,.255],.128,8)
 }
 }
 loft('pearl',[[2.25,4.95,.89,.099],[3.31,5.56,.5,.074],[3.62,5.84,.305,.042]].map(([z,y,c,w])=>A(8,t=>[w*cos(t),y+c*sin(t),z])),true,true)
 beam('red',[0,5.67,3.62],[0,5.95,3.62],.079)
}
function serviceUnit(K,v){
 const {box,beam,rod,loft,quad}=K,D='dark',G='gunmetal',N='nickel',B='brass',R='rubber',b=(m,x,y,z,w,d,h)=>box(m,[x,y,z],[w,d,h]),pair=[-1,1],ring=(n,f)=>Array.from({length:n},(_,i)=>f(Math.cos(i*6.2831853/n),Math.sin(i*6.2831853/n)))
 for(let s of pair){
  for(let t of pair)b(R,2.85*s,3.79*t,.11,.77,.88,.22)
  b(G,2.85*s,0,.32,.42,9.56,.22)
  b(N,3.55*s,0,.61,.09,8.98,.18)
 }
 b(D,0,0,.48,7.2,9.16,.12)
 b(G,2.66,0,.95,1.22,7.94,.82)
 for(let j=-3;j<=3;j++)b(j==-3?N:D,2.66,j*1.1,1.38,1,1.05,.06)
 b('amber',2.66,-3.26,1.43,.72,.09,.05)
 if(v===0){
  b(G,-.7,0,1.05,5.1,8.6,1.02)
  for(let s of pair){
   let y=s*2.09,p=(r,a,z)=>[-.7+r*Math.cos(a),y+r*Math.sin(a),z],face=(r,z)=>ring(24,(c,d)=>[-.7+r*c,y+r*d,z])
   rod(R,[-.7,y,1.55],[-.7,y,1.6],1.88,24)
   loft(N,[face(1.97,1.56),face(1.97,1.88),face(1.85,1.94),face(1.85,1.59)],false)
   rod(N,p(0,0,1.6),p(0,0,1.95),.34,12)
   for(let i=0;i<9;i++){
    let a=i*2*Math.PI/9
    quad(G,p(.24,a,1.66),p(1.74,a+.28,1.69),p(1.74,a+.68,1.79),p(.24,a+.55,1.74))
   }
   for(let i=0;i<6;i++)beam(D,p(1.92,i*.5236,1.95),p(-1.92,i*.5236,1.95),.071,.065)
   loft(G,[face(1.25,1.91),face(1.25,2.02)],false)
  }
 }else{
  b(G,.60,0,1.05,2.55,8.38,1.02)
  b(R,.60,0,1.59,2.39,7.68,.06)
  for(let i=-11;i<=11;i++)b(N,.60,i*.33,1.74,2.33,.13,.24)
  for(let i of pair)b(G,.6+i*.89,0,1.89,.09,7.75,.1)
  let pipe=(x,r,h,m,n)=>{
   let a=[0,.393,1.178,1.964,2.749,Math.PI]
   loft(m,[[-3.96,.54],[-3.96,h*.75],[-3.62,h],[3.62,h],[3.96,h*.75],[3.96,.54]].map(([y,z],i)=>ring(n,(c,d)=>[x+r*c,y+r*d*Math.cos(a[i]),z-r*d*Math.sin(a[i])])),false)
  }
  if(v===1){
   for(let j=0;j<3;j++)pipe(-2.93+j*.86,.32,1.45,[G,B,N][j],9)
   for(let s of pair){
    b(D,-2.06,s*2.6,.85,2.64,.45,.62)
    b(G,-2.06,s*2.6,1.82,2.64,.28,.12)
   }
  }else{
   for(let s of pair)b(D,-2.13,s*2.26,.79,1.78,.53,.5)
   const cyl=(m,r,a,z)=>rod(m,[-2.13,a,1.35],[-2.13,z,1.35],r,16)
   cyl(N,.79,-3.25,3.25)
   for(let y of [-3,-1,1,3])cyl(G,.86,y-.09,y+.09)
   for(let s of pair)rod(B,[-2.13,s*3,1.35],[-2.13,s*4.26,1.35],.21,8)
   pipe(-1.03,.14,1.28,B,8)
  }
 }
}
function gardens77(C){
 const {s,PI,tau,abs,sqrt,hypot,sin,cos,exp,min,max,floor,round,clamp,mix,dr,pt,A,radial,series,rand,at,axisCurve,ribbon,tube,closed,circle,rr,ringBand,plate,rib,girder,local,section,skin,fore,side,group,faces,beam,quad,loft,rod,box,path,mul,add,sub,dot,cross,unit,lerp}=C;
 const Q=(t,inset=0,z=0)=>[37+(327-inset)*cos(t),-24+(242-inset)*sin(t),z], perimeter=(d,z)=>series(176,i=>Q(i*tau/176,d,z));
 group('50 • elliptic quay / granite plinth');
 let list=[[0,-5.2],[0,-2.6],[1,-1.75],[2.05,-.8],[2.05,-.24],[3.35,0]];
 for(let i=1;i<list.length;i++)ringBand(['','line','brass','stone','line','sand'][i],perimeter(...list[i-1]),perimeter(...list[i]));
 plate('line',perimeter(0,-5.2).reverse());plate('paving',perimeter(3.35,0));
 for(let d of [5.5,14.5,16,32,57,79])ringBand(d===14.5||d===32?'brass':'stone',perimeter(d,.092),perimeter(d+(d===16?.96:.36),.092));
 for(let i=0;i<144;i++){let a=tau*i/144;
  beam('stone',Q(a,3.5,.055),Q(a,87,.055),.13,.07);
  if(i%2===1){
   let p=Q(a,5.5,.11);rod('bronze',p,add(p,[0,0,2.69]),.5,6);
   rod('lit',add(p,[0,0,2.57]),add(p,[0,0,3.21]),.55,6)
  }
 }
 s.plants=[];s.people=[];
 function detail(type,p,key,ang=0,sz=1){
    let name=type==='person'?'55 • passenger figures':type==='tree'?'53 • ficus':'54 • border plants';
    let k=local(name,p,ang,sz/.3);courtDetail(k,type,key+69);
    if(type==='person')s.people.push(p);else s.plants.push(p)
 }
 function grove(x,y,r,seed,sz=1){
   let c=[x,y,.075];group('52 • planters and uplights');
   let rim=(z,rad)=>series(16,j=>radial(c,rad,tau*j/16,z));
   loft('stone',[rim(0,r-1),rim(.82,r),rim(1.69,r-.23)]);plate('soil',rim(1.74,r-1.37));
   closed('brass',rim(1.67,r-.54),.33,.28);
   detail('tree',[x,y,1.825],seed,rand(seed+7)*tau,sz);
   for(let j=0;j<5;j++){
     let theta=tau*j/5+seed*.272;
     let b=radial(c,r*.61,theta,1.74);
     if(j%2===0)detail('shrub',b,seed*5+j,theta,.89);
     else rod('warm',b,add(b,[0,0,.23]),.69,6)
   }
 }
 // Paved central path and narrow planted pockets follow the V at the entrance.
 group('51 • garden axis');
 for(let sg of [-1,1]){
   let p=axisCurve([[11+sg*13,-140,.127],[22+sg*14,-172,.127],[35+sg*10,-212,.127],[44+sg*6,-249,.127]],6);ribbon('line',p,1.23);ribbon('brass',p,.49,[0,0,1],.037);
   for(let i=0;i<p.length;i+=2){
     let q=p[i];if(i%4===0){box('brass',add(q,[0,0,.98]),[1.05,1.02,2.18]);box('warm',add(q,[0,0,2.11]),[1.08,1.06,.46])}
   }
 }
 for(let j=0;j<6;j++){let a=lerp([11,-142,.117],[45,-250,.117],(j+1)/7);beam('stone',add(a,[-13,-3,0]),add(a,[13,3,0]),.3,.12)}
 let inside=[[-37,-159,10.8,1.11],[-12,-168,9.4,.99],[3,-184,8.1,1],[10,-200,5.8,.72],[62,-164,9.6,.99],[77,-171,8.5,1.03],[61,-185,7.4,.84],[58,-201,6.4,.69],[108,-153,9.4,1.03],[139,-132,8.4,1.03],[-86,-147,10,1.07]];
 inside.forEach(([x,y,r,h],i)=>grove(x,y,r,i+16,h));
 let trees=[[-264,-55],[-265,-14],[-261,21],[-235,71],[-140,116],[-112,147],[-80,162],[-44,149],[21,164],[52,177],[128,175],[169,151],[219,122],[252,92],[281,61],[301,35],[284,-70],[249,-105],[216,-133],[187,-159],[154,-181],[137,-203],[-28,-224],[-61,-211],[-115,-186],[-154,-164],[-184,-143],[-212,-126],[-240,-92]];
 trees.forEach(([x,y],i)=>grove(x,y,7.4+rand(i)*2.4,i+55,.73+rand(66+i)*.49));
 // Low glazed viewing gardens on the three departure levels. Avoid the gate and both landing discs.
 for(let [k,z] of [130,200,270].entries()){
   let arcs=[[-1.49,-1.33,.09,.25,.41],[-1.49,-1.30,-1.13,.13,.30],[-1.5,-1.27,-1.05,-.81,-.58]][k];
   for(let j=0;j<arcs.length;j++){
    let [xx,yy]=skin(z,arcs[j],6.7);group('52 • planters and uplights');
    let q=rr(xx,yy,z+.71,6.51,7.1,1.6,2,arcs[j]);loft('stone',[q.map(([x,y])=>[x,y,z+.13]),q]);plate('soil',q.map(p=>add(p,[0,0,.035])));
    detail('tree',[xx,yy,z+.75],k*27+j+300,j*.46,.51);
   }
   for(let j=0;j<13;j++){
    let t=arcs[j%arcs.length]+(rand(k*77+j)-.5)*.13;
    let [x,y]=skin(z,t,3.16+5.1*rand(j+74));detail('person',[x,y,z+.03],j+204+k*31,t+.48*j,.96)
   }
   let d=s.decks[2-k],a=d.mouth[0],b=d.mouth[1],xx=d.pads[0][0]-39,yy=d.pads[0][1];
   for(let j=0;j<8;j++){
     let t=(j+.5)/8;
     let P=lerp(a,b,t),p=lerp(P,[xx,yy+(t-.5)*25,z],.62+.16*rand(k*80+j));
     detail('person',[p[0],p[1],z+.01],k*83+j+109,-1.65)
   }
 }
 for(let i=0;i<53;i++){
    let t=tau*(i+rand(i+603)*.72)/53,p=Q(t,9+3*rand(i*51),.14);
    if(s.plants.some(q=>q[2]<5&&hypot(q[0]-p[0],q[1]-p[1])<2.5))continue;
    detail('person',p,603+i,t+(i%4)*1.5);
 }
 for(let i=0;i<20;i++){
   let t=rand(342+i),a=lerp([13,-158,.18],[44,-252,.18],t);
   let x=a[0]+(rand(315+i)-.5)*(15-7*t);detail('person',[x,a[1],.17],766+i,i%4===1?2.81:.14)
 }
}
function create77(options={}){const s={objects:[],tris:0,options},K=geometryKit(s),C=frame77(s,K);
tower77(C);
wings77(C);
base77(C);
rear77(C);
decks77(C);
gardens77(C);
return s}

const palette77={
 pearl:['f0edf0',.27,.32],silk:['f9f5f3',.24,.29],silver:['b5b7c1',.48,.32],satin:['e3e1e9',.28,.30],alloy:['aaa8b1',.52,.35],grout:['9b98a0',.32,.47],
 nickel:['847e7f',.66,.31],brass:['be8b50',.75,.31],bronze:['544337',.65,.31],mullion:['353038',.63,.29],gunmetal:['464553',.61,.33],dark:['222430',.52,.42],recess:['252027',.45,.47],titanium:['514a47',.63,.33],
 ink:['171923',.22,.41],signal:['ec2417',.36,.27,'6c0903'],crimson:['790719',.37,.25],red:['d3111a',.33,.27,'97070c'],redglass:['671024',.51,.17,'72070c'],laser:['ff2716',.23,.19,'ff1809',2.3],cab:['793340',.48,.19,'dd391f'],
 stone:['ab9b87',.18,.58],terrace:['94816d',.27,.51],brushed:['786e61',.46,.43],sand:['e0c7a6',.14,.43],line:['74655c',.21,.44],concrete:['c1b6a9',.11,.64],paving:['d5c9b6',.16,.54],soil:['443621',0,.91],
 warm:['ffc573',.14,.32,'ff9d32',2.5],lit:['fff1ce',.16,.32,'ffdd97',1.9],amber:['f7a433',.19,.35,'ff721e',1.8],cyan:['a1efff',.17,.26,'44c9ff',2.2],
 smoke:['25303e',.48,.23],clear:['d4dfed',.35,.15],towerGlass:['ffffff',.27,.27,'ffffff'],bronzeGlass:['ffffff',.23,.25,'ffffff'],hallGlass:['ffffff',.18,.32,'ffffff'],
 visor:['162a43',.63,.18],rubber:['25232a',.09,.61],apron:['484652',.19,.63],yellow:['f3b532',.18,.52,'925323'],paint:['f2eee6',.19,.49],glassDoor:['69492e',.42,.22,'995423'],
 trunk:['574333',.05,.89],leaf1:['293d27',.03,.86],leaf2:['47532b',.02,.84],leaf3:['7f832c',.03,.74],leaf4:['a29237',.03,.85,'73451e'],
 leather:['63392a',.06,.63],skin:['ba835e',.07,.71],shirt:['e2d7c0',.07,.67],coat:['77716d',.05,.76],suit:['242637',.04,.75],reveal:['392f2a',.58,.42]
}

function facade77(type,u,v,out){
 const {abs,cos,floor,min,max,exp,pow}=Math;
 const r=(i,j)=>{let h=Math.imul(i+24294,374761393)+Math.imul(j-20,668265263);h=Math.imul(h^(h>>>13),1274126177);return ((h^(h>>>16))>>>0)/4294967295};
 let U=(u-floor(u))*64,V=(v-floor(v))*24,x=floor(U),y=floor(V),s=U-x,t=V-y;
 let a=r(x,y),b=r(x>>1,y),c=r(x>>2,y+11),f=r(30,y),m=r(x*2,y+72);
 let lounge=type===0,dim=type===2;
 let p=dim?.22:!lounge?.54:.92;
 let on=(b*.67+a*.33<p&&f>(dim?.12:0)),d=max(0,min(1,(.5-t)*2.2));
 let glass=dim?1.0:lounge?.54:.83;
 let bw=glass*(.65+.39*b+.26*f);
 let trim=s<.033||s>.982||t<.03||t>.941,post=x%5===0&&s<.14,top=t<.13;
 let panel=trim||post;
 let wash=(.38+.36*a+.32*c)*(.84+.19*f);
 let lamp=on?wash*(1.08-d*.47):.062+.11*a;
 if(t<.12)lamp*=.43;
 let jamb=min(s,1-s);lamp*=.83+min(.17,jamb*.75);
 let sill= (t>.71&&t<.84) || (t>.62&&t<.7&&s<.29);
 let seam=abs(s-(.25+.56*m))<.017;
 if(top||t>.882||seam)lamp*=.54;
 let strip=(t>.16+.034*s&&t<.195+.034*s&&s>.1&&s<.89)||(t>.252&&t<.269&&s<.55&&a>.38);
 if(strip&&on)lamp+=.8;
 let interior=(t>.64&&t<.84&&abs(s-m)<.08&&a<.76)||(t>.78&&t<.86&&s>.5&&f>.5);
 if(interior||sill&&m<.59)lamp*=interior?.22:.61;
 if(t>.701&&t<.726&&m>.47&&s<.46)lamp+=.64;
 if(panel){bw*=.64;lamp=.012}
 if(!on&&a>.85&&s>.5&&t>.62&&t<.78)lamp+=.33;
 if(y%3===0&&t>.89)lamp*=.4;
 if(dim&&on)lamp*=.85;
 let glow=max(0,lamp*(dim?1.14:1.30));
 let temp=.84+.29*m,soft=max(0,glow-.78);
 out[0]=bw*(dim?47:58)+5+10*c;out[1]=bw*58+8+9*c;out[2]=bw*79+10+8*c;
 out[3]=min(255,glow*238);out[4]=min(247,glow*(132+42*a)*temp+soft*60);out[5]=min(225,glow*(51+30*f)*temp+soft*104);
 out[6]=panel?.59:.21+.085*m;out[7]=panel?.72:.33;out[8]=panel?.79:.80+.18*(min(.2,jamb)*5)
}

function zipper(bytes){
 let b=new Uint8Array(Math.ceil(bytes.length*1.16)+5000),i=0,bits=0,pack=0
 let push=(v,n)=>{pack|=v<<bits;bits+=n;while(bits>=8){b[i++]=pack&255;bits-=8;pack>>>=8}}
 function rev(v,n){let r=0;for(let j=0;j<n;j++)r=r*2+((v>>j)&1);return r}
 const ln=[],code=[],ds=[]
 for(let k=0;k<288;k++){let n=k<144?8:k<256?9:k<280?7:8;ln[k]=n;code[k]=rev(k<144?k+48:k<256?k+256:k<280?k-256:k-88,n)}
 for(let k=0;k<32;k++)ds[k]=rev(k,5)
 function put(sym){push(code[sym],ln[sym])}
 const vlen=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],len=new Uint8Array(259)
 for(let j=0;j<29;j++)for(let q=vlen[j];q<(vlen[j+1]||259);q++)len[q]=j
 const dict=new Int32Array(65536).fill(-1),last=new Int32Array(32768).fill(-1),n=bytes.length
 const hash=j=>((Math.imul(((bytes[j]<<16)|(bytes[j+1]<<8)|bytes[j+2]),0x1e35a7bd)>>>14)&65535)
 function add(j){const t=hash(j),p=dict[t];last[j&32767]=p;dict[t]=j;return p}
 b[i++]=120;b[i++]=1;push(3,3)
 let p=0
 while(p<n){
   let pos=add(p),best=2,dist=0,steps=0,end=Math.min(n-p,258)
   while(pos>=0&&steps++<18&&p-pos<32768&&best<end){
    if(bytes[pos+best]===bytes[p+best]&&bytes[pos]===bytes[p]){
     let r=1;while(r<end&&bytes[pos+r]===bytes[p+r])r++
     if(r>best){best=r;dist=p-pos;if(r>=100)break}
    }
    pos=last[pos&32767]
   }
   if(best<3){put(bytes[p++]);continue}
   let L=len[best],e=L===28?0:Math.max(0,(L>>2)-1);put(257+L);if(e)push(best-vlen[L],e)
   if(dist<5)push(ds[dist-1],5)
   else{let m=30-Math.clz32(dist-1),c=(dist-1)>>m;push(ds[2*m+c],5);push((dist-1)&((1<<m)-1),m)}
   for(let j=1;j<best;j++)add(p+j)
   p+=best
 }
 put(256);if(bits)b[i++]=pack
 let a=1,d=0;for(let j=0;j<n;j++){a=(a+bytes[j])%65521;d=(d+a)%65521}
 b[i++]=d>>8;b[i++]=d&255;b[i++]=a>>8;b[i++]=a&255
 return b.slice(0,i)
}

function writePNG(w,h,data,factor=1,filter=0){
 const W=Math.floor(w/factor),H=Math.floor(h/factor),stride=3*W+1;
 let raw=new Uint8Array(stride*H),off=0;
 for(let y=0;y<H;y++){
  raw[off++]=filter;let last=[0,0,0];
  for(let x=0;x<W;x++)for(let c=0;c<3;c++){
   let s=0;for(let i=0;i<factor;i++)for(let j=0;j<factor;j++)s+=data[((y*factor+i)*w+x*factor+j)*3+c];
   let b=Math.max(0,Math.min(255,Math.round(s/(factor*factor))));raw[off++]=b-(filter===1?last[c]:0);last[c]=b
  }
 }
 let zip=zipper(raw);
 const crcTab=Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=n&1?(n>>>1)^0xedb88320:n>>>1;return n})
 const b=new Uint8Array(zip.length+57),v=new DataView(b.buffer);let i=0
 function int(n){v.setUint32(i,n);i+=4}
 function start(s){i+=4;for(let c of s)b[i++]=c.charCodeAt(0)}
 function end(st){v.setUint32(st,i-st-8);let c=0xffffffff;for(let j=st+4;j<i;j++)c=(c>>>8)^crcTab[(c^b[j])&255];int(~c)}
 int(0x89504e47);int(0x0d0a1a0a)
 let st=i;start('IHDR');int(W);int(H);b[i++]=8;b[i++]=2;i+=3;end(st)
 st=i;start('IDAT');b.set(zip,i);i+=zip.length;end(st);st=i;start('IEND');end(st)
 if(i!==b.length)throw Error('PNG length');return b
}

function makeAtlases(){
 let w=1536,h=768,im=[],buf=new Float32Array(9);
 for(let k=0;k<3;k++){
   let a=new Uint8ClampedArray(w*h*3),b=new Uint8ClampedArray(w*h*3),c=new Uint8ClampedArray(w*h*3);
   for(let y=0,t=0;y<h;y++)for(let x=0;x<w;x++,t+=3){
     facade77(k,(x+.5)/w,(y+.5)/h,buf);
     a[t]=buf[0];a[t+1]=buf[1];a[t+2]=buf[2];
     b[t]=buf[3];b[t+1]=buf[4];b[t+2]=buf[5];
     c[t]=buf[8]*255;c[t+1]=buf[6]*255;c[t+2]=buf[7]*255
   }
   for(let [ch,v] of [a,b,c].entries())im.push({name:['hallGlass','bronzeGlass','towerGlass'][k]+' / '+['albedo','emissive','occlusion roughness metal'][ch],bytes:writePNG(w,h,v)})
 }
 return im
}

const cameras77=[
  {
    "id": "01",
    "name": "Front",
    "az": 0,
    "el": 0,
    "focus": [
      54.05137,
      0,
      401.6546
    ],
    "span": 915,
    "w": 1450,
    "h": 1740,
    "scale": 2
  },
  {
    "id": "02",
    "name": "Harbour",
    "az": -13,
    "el": 29,
    "focus": [
      43.41181,
      -35.02586,
      373.16673
    ],
    "span": 989,
    "w": 1536,
    "h": 1920,
    "scale": 2
  },
  {
    "id": "03",
    "name": "Airside",
    "az": 39,
    "el": 19,
    "focus": [
      79.68714,
      -18.57739,
      366.76983
    ],
    "span": 1016,
    "range": 2410,
    "w": 1440,
    "h": 1840,
    "scale": 2
  },
  {
    "id": "04",
    "name": "City",
    "az": 161,
    "el": 6,
    "focus": [
      49.63065,
      0.09583,
      384.58672
    ],
    "span": 912,
    "w": 1420,
    "h": 1800,
    "scale": 2
  },
  {
    "id": "05",
    "name": "Aprons",
    "az": 19,
    "el": 15,
    "focus": [
      92,
      -47,
      196
    ],
    "span": 363,
    "w": 1800,
    "h": 1260,
    "scale": 2
  },
  {
    "id": "06",
    "name": "Wing",
    "az": -1,
    "el": -13,
    "focus": [
      140,
      0,
      463
    ],
    "span": 405,
    "w": 1920,
    "h": 1240,
    "scale": 2
  },
  {
    "id": "07",
    "name": "Side",
    "az": 90,
    "el": 0,
    "focus": [
      10,
      -24,
      401.6546
    ],
    "span": 902,
    "w": 1240,
    "h": 1740,
    "scale": 2
  },
  {
    "id": "08",
    "name": "Plan",
    "az": 0,
    "el": 90,
    "focus": [
      54.05137,
      -24,
      360
    ],
    "span": 583,
    "w": 1740,
    "h": 1330,
    "scale": 2
  },
  {
    "id": "09",
    "name": "Overlook",
    "az": -18,
    "el": 48,
    "focus": [
      32.36384,
      -54.32102,
      366.05868
    ],
    "span": 915,
    "w": 1536,
    "h": 1872,
    "scale": 2
  },
  {
    "id": "10",
    "name": "Dusk",
    "az": -4,
    "el": -6,
    "focus": [
      42.44877,
      -30.04639,
      377.4609
    ],
    "span": 920,
    "range": 2950,
    "dark": true,
    "w": 1470,
    "h": 1800,
    "scale": 2
  },
  {
    "id": "11",
    "name": "WingJoint",
    "az": 161,
    "el": 6,
    "focus": [
      42,
      90,
      431
    ],
    "span": 205,
    "w": 1920,
    "h": 782,
    "scale": 2
  },
  {
    "id": "12",
    "name": "RearWrap",
    "az": 199,
    "el": 59,
    "focus": [
      32,
      72,
      422
    ],
    "span": 280,
    "w": 1840,
    "h": 1024,
    "scale": 2
  }
];

function pack77(scene,imgs,cameras=cameras77){
 const {min,max,floor,sin,cos,PI,hypot,sqrt,atan}=Math;
 const step=.3,world=(p)=>[step*p[0],step*p[2],-step*p[1]],ax=p=>[p[0],p[2],-p[1]];
 const hex=h=>[0,2,4].map(j=>parseInt(h.slice(j,j+2),16)/255).map(x=>x<.04045?x/12.92:((x+.055)/1.055)**2.4);
 let gl={asset:{version:"2.0",generator:"WK77 | White Sail architectural model v1.6",extras:{units:"metres",scale:step,reference:"HK2077_WK77_ThreeViews_v1.0.png",phase:"Standalone design study"}},extensionsUsed:['KHR_materials_emissive_strength'],scene:0,scenes:[{name:"White Sail 77",nodes:[0]}],nodes:[{name:"WK77 | White Sail",children:[],extras:{deckCenters:scene.decks.map(d=>d.pads.map(p=>world([p[0],p[1],d.z+.025]))),socket:world(scene.socket),redCars:scene.lifts.map(world)}}],meshes:[],materials:[],accessors:[],bufferViews:[],buffers:[],cameras:[],images:[],textures:[],samplers:[{magFilter:9729,minFilter:9987,wrapS:10497,wrapT:10497}]};
 let chunks=[],pos=0;
 function append(a,target){
   let byteOffset=(pos+3)&~3,vw={buffer:0,byteOffset,byteLength:a.byteLength};if(target)vw.target=target;chunks.push({byteOffset,b:new Uint8Array(a.buffer,a.byteOffset,a.byteLength)});pos=byteOffset+a.byteLength;return gl.bufferViews.push(vw)-1
 }
 function acc(v,n,extrema=false){
   let obj={bufferView:append(v,n===1?34963:34962),type:n===1?'SCALAR':'VEC'+n,count:v.length/n,componentType:v instanceof Float32Array?5126:v instanceof Uint16Array?5123:5125};
   if(extrema){
    obj.min=Array(n).fill(Infinity);obj.max=Array(n).fill(-Infinity);
    for(let i=0;i<v.length;i++){obj.min[i%n]=min(obj.min[i%n],v[i]);obj.max[i%n]=max(obj.max[i%n],v[i])}
   }
   return gl.accessors.push(obj)-1
 }
 let glasses=['hallGlass','bronzeGlass','towerGlass'];
 imgs.forEach((v,i)=>{
   let name=v.name||glasses[floor(i/3)]+' / '+['albedo','emissive','occlusion roughness metal'][i%3];
   gl.images.push({name,mimeType:'image/png',bufferView:append(v.bytes)});
   gl.textures.push({name,sampler:0,source:i})
 });
 let lookup={};
 for(let [key,arr] of Object.entries(palette77)){
   let [base,metallicFactor,roughnessFactor,emit,energy]=arr;
   let p={baseColorFactor:hex(base).concat(key==='clear'?.125:1),metallicFactor,roughnessFactor};
   let m={name:key,pbrMetallicRoughness:p,doubleSided:true};
   if(emit)m.emissiveFactor=hex(emit);
   if(energy)m.extensions={KHR_materials_emissive_strength:{emissiveStrength:energy}};
   let i=glasses.indexOf(key)*3;if(i>=0){
     p.metallicFactor=1;p.roughnessFactor=1;
     p.baseColorTexture={index:i};p.metallicRoughnessTexture={index:i+2};
     m.emissiveTexture={index:i+1};m.occlusionTexture={index:i+2,strength:.84}
   }
   if(key==='clear')m.alphaMode='BLEND';
   lookup[key]=gl.materials.push(m)-1
 }
 const bundles=new Map();
 for(let o of scene.objects){
   let name=o.group;if(!bundles.has(name))bundles.set(name,new Map());let parts=bundles.get(name);
   if(!parts.has(o.mat))parts.set(o.mat,[]);parts.get(o.mat).push(o)
 }
 let total=0,omitted=0,count=0;
 for(let [name,parts] of bundles){
  let prims=[];
  for(let [mat,src] of parts){
   if(lookup[mat]===undefined)throw Error('Missing material '+mat);
   let V=[],N=[],T=[],F=[],map=new Map(),tex=glasses.includes(mat);
   function intern(x,y,z,nx,ny,nz,u,v){
     let tag=x+','+y+','+z+';'+Math.round(nx*4096)+','+Math.round(ny*4096)+','+Math.round(nz*4096)+(tex?';'+u+','+v:'');
     let a=map.get(tag);if(a===undefined){a=V.length/3;map.set(tag,a);V.push(x,y,z);N.push(nx,ny,nz);if(tex)T.push(u,v)}
     return a
   }
   for(let o of src){
    let p=o.v,f=o.f,uv=o.uv,nn=new Float32Array(p.length),out=new Float32Array(p.length),faceNormal=new Float64Array(f.length);
    if(tex&&(!uv||uv.length*3!==p.length*2))throw Error('texture '+name);
    for(let i=0;i<p.length;i+=3){
     out[i]=p[i]*step;out[i+1]=p[i+2]*step;out[i+2]=-p[i+1]*step
    }
    for(let i=0;i<f.length;i+=3){
     let a=f[i]*3,b=f[i+1]*3,c=f[i+2]*3;
     let x=out[b]-out[a],y=out[b+1]-out[a+1],z=out[b+2]-out[a+2],s=out[c]-out[a],t=out[c+1]-out[a+1],u=out[c+2]-out[a+2];
     let nx=y*u-z*t,ny=z*s-x*u,nz=x*t-y*s,l=hypot(nx,ny,nz);
     if(l<1e-11){omitted++;continue}
     nx/=l;ny/=l;nz/=l;faceNormal[i]=nx;faceNormal[i+1]=ny;faceNormal[i+2]=nz;
     if(o.sm[i/3])for(let j of [a,b,c]){nn[j]+=nx;nn[j+1]+=ny;nn[j+2]+=nz}
    }
    for(let i=0;i<f.length;i+=3){
     let nx=faceNormal[i],ny=faceNormal[i+1],nz=faceNormal[i+2];
     if(nx===0&&ny===0&&nz===0)continue;
     for(let k=0;k<3;k++){
      let j=f[i+k],a=3*j;
      let sx=nx,sy=ny,sz=nz;
      if(o.sm[i/3]){let l=hypot(nn[a],nn[a+1],nn[a+2]);if(l>.0001){sx=nn[a]/l;sy=nn[a+1]/l;sz=nn[a+2]/l}}
      F.push(intern(out[a],out[a+1],out[a+2],sx,sy,sz,tex?uv[j*2]:0,tex?uv[j*2+1]:0))
     }
    }
   }
   if(!F.length)continue;
   let att={POSITION:acc(new Float32Array(V),3,true),NORMAL:acc(new Float32Array(N),3)};
   if(tex)att.TEXCOORD_0=acc(new Float32Array(T),2);
   let idx=V.length/3>=65535?new Uint32Array(F):new Uint16Array(F);
   prims.push({attributes:att,indices:acc(idx,1),material:lookup[mat],mode:4});
   total+=F.length/3;count+=V.length/3
  }
  if(prims.length){
   let id=gl.meshes.push({name,primitives:prims})-1;
   let n=gl.nodes.push({name,mesh:id})-1;gl.nodes[0].children.push(n)
  }
 }
 for(let cfg of cameras){
  let {az,el,focus,span,w,h,range}=cfg,a=az*PI/180,b=el*PI/180;
  let V=[sin(a)*cos(b),-cos(a)*cos(b),sin(b)],eye=world(focus.map((x,i)=>x+(range||2000)*V[i]));
  let type=range?'perspective':'orthographic',camera={name:cfg.name,type,extras:{id:cfg.id,w,h,previewRange:range||2000,look:cfg.dark?'Dusk':'Daylight'}};
  camera[type]=range?{aspectRatio:w/h,yfov:2*atan(span*.5/range),znear:.1,zfar:2500}:{xmag:span*.5*w/h*step,ymag:span*.5*step,znear:.1,zfar:2000};
  let idx=gl.cameras.push(camera)-1,q=[-cos(a/2)*sin(b/2),sin(a/2)*cos(b/2),sin(a/2)*sin(b/2),cos(a/2)*cos(b/2)];
  gl.scenes[0].nodes.push(gl.nodes.push({name:cfg.id+' / '+cfg.name,camera:idx,translation:eye,rotation:q})-1)
 }
 let size=(pos+3)&~3;gl.buffers=[{byteLength:size}];
 let str=JSON.stringify(gl).replace(/[^\x20-\x7e]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'));
 let jsz=(str.length+3)&~3,start=28+jsz;
 let buffer=new Uint8Array(start+size),v=new DataView(buffer.buffer),wr=(a,b)=>v.setUint32(a,b,true);
 wr(0,0x46546c67);wr(4,2);wr(8,buffer.length);wr(12,jsz);wr(16,0x4e4f534a);
 for(let i=0;i<jsz;i++)buffer[20+i]=i<str.length?str.charCodeAt(i):32;
 wr(20+jsz,size);wr(24+jsz,0x004e4942);
 for(let {byteOffset,b} of chunks)buffer.set(b,start+byteOffset);
 return {buffer,gl,stats:{bytes:buffer.length,meshes:gl.meshes.length,vertices:count,triangles:total,omitted,materials:gl.materials.length,textures:gl.textures.length,cameras:gl.cameras.length}}
}

function unpack(png){
 const v=new DataView(png.buffer,png.byteOffset,png.length),w=v.getUint32(16),h=v.getUint32(20)
 if(png[24]!==8||png[25]!==2||v.getUint32(37)!==0x49444154)throw Error("unexpected format")
 let size=v.getUint32(33),z=png.subarray(41,41+size)
 let bits=0,bank=0,j=2,ptr=0,raw=new Uint8Array(h*(1+w*3)),out=new Uint8Array(w*h*3)
 const read=n=>{if(j>z.length)throw Error('past end');while(bits<n){bank|=z[j++]<<bits;bits+=8}let x=bank&((1<<n)-1);bank>>>=n;bits-=n;return x}
 let tab=new Uint16Array(512),len=new Uint8Array(512),ds=[],ll=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258]
 function rev(k,n){let x=0;for(let i=0;i<n;i++)x=x*2+((k>>i)&1);return x}
 for(let k=0;k<288;k++){let n=k<144?8:k<256?9:k<280?7:8,base=rev(k<144?k+48:k<256?k+256:k<280?k-256:k-88,n)
 for(let a=base;a<512;a+=1<<n){tab[a]=k;len[a]=n}}
 for(let k=0;k<32;k++)ds.push(rev(k,5))
 if(read(3)!==3)throw Error('only single fixed block')
 while(ptr<=raw.length){
  while(bits<9){bank|=z[j++]<<bits;bits+=8}
  let a=tab[bank&511],n=len[bank&511];bank>>>=n;bits-=n
  if(a<256){raw[ptr++]=a;continue}
  if(a===256)break
  let i=a-257,extra=i===28?0:Math.max(0,(i>>2)-1),number=ll[i]+read(extra)
  let q=ds[read(5)],m=(q>>1)-1,dist=q<4?q+1:1+((2+(q&1))<<m)+read(m)
  if(dist>ptr||ptr+number>raw.length)throw Error('dictionary')
  for(let c=0;c<number;c++,ptr++)raw[ptr]=raw[ptr-dist]
 }
 if(ptr!==raw.length)throw Error('length')
 let u=1,d=0
 for(let i=0;i<ptr;i++){u=(u+raw[i])%65521;d=(d+u)%65521}
 if((((d<<16)|u)>>>0)!==v.getUint32(41+size-4))throw Error('adler')
 for(let row=0,i=0,k=0;row<h;row++){let filter=raw[i++];for(let x=0;x<w*3;x++,k++)out[k]=raw[i++]+(filter===2&&row?out[k-3*w]:filter===1&&x>2?out[k-3]:0)}
 return {w,h,data:out}
}

function read77(bin){
 const {abs,min,max,sqrt,hypot,atan2,asin,sin,cos,tan,PI,floor,round}=Math;
 const dv=new DataView(bin.buffer,bin.byteOffset,bin.byteLength);
 const u=(i)=>dv.getUint32(i,true),jsz=u(12),start=jsz+28;
 function ok(q,tag){if(!q)throw Error(tag)}
 ok(u(0)===0x46546c67&&u(4)===2&&u(8)===bin.length&&u(16)===0x4e4f534a&&u(24+jsz)===0x004e4942&&u(20+jsz)+start===bin.length,'container');
 let txt='';for(let p=20;p<20+jsz;p+=4096)txt+=String.fromCharCode(...bin.subarray(p,min(p+4096,20+jsz)));
 const gl=JSON.parse(txt);
 ok(gl.buffers.length===1&&!gl.buffers[0].uri&&gl.buffers[0].byteLength===bin.length-start,'internal binary');
 let views=gl.bufferViews.map(v=>{ok(v.byteOffset%4===0&&v.byteLength>0&&v.buffer===0&&start+v.byteOffset+v.byteLength<=bin.length,'buffer view');return bin.subarray(start+v.byteOffset,start+v.byteOffset+v.byteLength)});
 let acc=gl.accessors.map(a=>{let d=views[a.bufferView],ct={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
  let n={SCALAR:1,VEC2:2,VEC3:3}[a.type];ok(d&&ct&&a.count*n*ct.BYTES_PER_ELEMENT===d.byteLength,'bound');let b=new ct(d.buffer,d.byteOffset,a.count*n);
  ok(b.every(Number.isFinite),'finite values');if(a.min){for(let i=0;i<b.length;i++)ok(b[i]>=a.min[i%n]-.00001&&b[i]<=a.max[i%n]+.00001,'position bound')}return b});
 let cams=[],s={objects:[],tris:0},cverts=0,bad=0,groups={},rms=0,used=new Set(),least=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity],meta=gl.nodes[0].extras;
 let img=gl.images.map(im=>{let b=views[im.bufferView];ok(im.mimeType==='image/png'&&!im.uri,'image embeddeding');return unpack(b)});
 let mats=gl.materials.map(m=>{let p=m.pbrMetallicRoughness;if(p.baseColorTexture){
    let maps=[p.baseColorTexture,m.emissiveTexture,p.metallicRoughnessTexture,m.occlusionTexture].map(k=>gl.textures[k.index].source);
    ok(maps[0]%3===0&&maps[1]===maps[0]+1&&maps[2]===maps[0]+2&&maps[3]===maps[2],'texture layout')
   }
   return m.name
 });
 for(let n of gl.nodes){
   if(n.mesh!==undefined){
    ok(!n.matrix&&!n.translation&&!n.rotation&&!n.scale,'untransformed mesh');
    let group=n.name;
    for(let primitive of gl.meshes[n.mesh].primitives){
     let attr=primitive.attributes,P=acc[attr.POSITION],N=acc[attr.NORMAL],uv=acc[attr.TEXCOORD_0],f=acc[primitive.indices],mat=mats[primitive.material];
     ok(P&&N&&f&&mat&&P.length===N.length&&P.length%3===0&&f.length%3===0&&primitive.mode===4,'layout');
     ok(!mat.endsWith('Glass')||(uv&&uv.length*3===P.length*2),'UV');
     used.add(mat);let v=new Float32Array(P.length);
     for(let i=0;i<P.length;i+=3){
       let err=abs(hypot(N[i],N[i+1],N[i+2])-1);rms=max(rms,err);v[i]=P[i]/.30;v[i+1]=-P[i+2]/.30;v[i+2]=P[i+1]/.30;
       for(let j=0;j<3;j++){least[j]=min(least[j],P[i+j]);hi[j]=max(hi[j],P[i+j])}
     }
     for(let k=0;k<f.length;k+=3){
      let i=3*f[k],j=3*f[k+1],l=3*f[k+2];ok(max(i,j,l)+2<P.length,'index');
      let a=P[j]-P[i],b=P[j+1]-P[i+1],c=P[j+2]-P[i+2],d=P[l]-P[i],e=P[l+1]-P[i+1],g=P[l+2]-P[i+2];
      if(hypot(b*g-c*e,c*d-a*g,a*e-b*d)<1e-11)bad++
     }
     s.objects.push({group,mat,v,f,uv});s.tris+=f.length/3;cverts+=v.length/3;groups[group]=(groups[group]||0)+f.length/3
    }
   }else if(n.camera!==undefined){
     let c=gl.cameras[n.camera],{id,w,h}=c.extras;
     let [x,y,z,t]=n.rotation,forward=[2*(x*z+y*t),-(1-2*(x*x+y*y)),2*(y*z-x*t)];
     let a=atan2(forward[0],-forward[1])*180/PI,b=asin(max(-1,min(1,forward[2])))*180/PI;
     if(abs(b-90)<.0001)a=0;
     let [X,Z,Y]=n.translation,eye=[X/.30,-Y/.30,Z/.30];
     let orth=c.type==='orthographic',dist=c.extras.previewRange||2000,focus=eye.map((v,i)=>v-dist*forward[i]);
     let span=orth?c.orthographic.ymag*2/.30:2*dist*tan(c.perspective.yfov/2);
     ok(abs(hypot(x,y,z,t)-1)<.00001&&c[c.type].zfar>dist*.3+150,'camera');
     cams.push({id,name:c.name,w,h,dark:c.extras.look==='Dusk',az:a,el:b,range:orth?0:dist,focus,span})
   }
 }
 ok(!bad&&rms<.0001&&gl.nodes[0].children.length===gl.meshes.length,'geometry quality');
 function atlas(k,u,v,out){let a=img[3*k],b=img[3*k+1],c=img[3*k+2],i=floor((u-floor(u))*a.w-.5),j=floor((v-floor(v))*a.h-.5);
  let x=u*a.w-.5-floor(u*a.w-.5),y=v*a.h-.5-floor(v*a.h-.5);
  if(i<0)i+=a.w;if(j<0)j+=a.h;
  let l=(i+1)%a.w,m=(j+1)%a.h,I=3*(i+j*a.w),J=3*(l+j*a.w),K=3*(i+m*a.w),L=3*(l+m*a.w),u0=(1-x)*(1-y),u1=x*(1-y),v0=y*(1-x),v1=y*x;
  let aa=a.data,bb=b.data;
  for(let q=0;q<3;q++){
    out[q]=aa[I+q]*u0+aa[J+q]*u1+aa[K+q]*v0+aa[L+q]*v1;
    out[3+q]=bb[I+q]*u0+bb[J+q]*u1+bb[K+q]*v0+bb[L+q]*v1
  }
  out[6]=c.data[I+1]/255;out[7]=c.data[I+2]/255;out[8]=c.data[I]/255;
 }
 const F=v=>v.map(q=>round(q*1000)/1000);
 let report={bytes:bin.length,meshes:gl.meshes.length,primitives:s.objects.length,vertexCount:cverts,triangleCount:s.tris,badTriangles:bad,maxNormalError:rms,materials:used.size,textures:img.length,internalBuffers:gl.buffers.length,cameras:cams.length,minXYZ:F(least),maxXYZ:F(hi),elevationM:hi[1],markedPads:meta.deckCenters.length*2,taxis:Object.keys(groups).filter(n=>n.startsWith('32 ')).length,liftCars:Object.keys(groups).filter(n=>n.startsWith('07 ')).length};
 return {s,gl,cams,report,atlas,meta}
}

function checks77(model) {
 const {s,meta,report,cams}=model,{hypot,min,max,abs,round,sin,cos,PI}=Math,point=(x,y)=>round(x*y)/y;
 let clearance=[],photos=[],plates=[];
 for(let i=0;i<3;i++){
  let deck=3-i,d=meta.deckCenters[i],D=d[0][1],apron=s.objects.find(o=>o.group.startsWith("30 • terrace "+deck)&&o.mat==='apron');if(!apron)throw Error('missing deck');
  let edge=-1e9,low=1e9,high=-1e9;for(let j=0;j<apron.v.length;j+=3){
   edge=max(edge,apron.v[j]);low=min(low,apron.v[j+2]);high=max(high,apron.v[j+2])
  }
  if(abs(low*.3-D)>.0001||high-low>.0001)throw Error('deck out of plane');
  let corners=Array.from({length:apron.v.length/3},(_,i)=>[apron.v[i*3],apron.v[i*3+1]]);
  let rr=0,tip=-Infinity;
  for(let o of s.objects)if(o.group.startsWith('30 • terrace '+deck+' / folded rim')){for(let j=0;j<o.v.length;j+=3)tip=max(tip,o.v[j])}
  plates.push({id:'D'+deck,surfaceM:point(D,10000),widthM:point((edge-min(...corners.map(q=>q[0])))*.3,100),depthM:point((max(...corners.map(q=>q[1]))-min(...corners.map(q=>q[1])))*.3,100),frontEdgeX:point(tip+302,10),referenceX:[562,586,623][i],terraceTipZ:point(low,100)});
  let testDisc=d.map(([X,Z,Y],b)=>({x:X/.3,y:-Y/.3,z:Z/.3,tag:"32 • taxi "+deck+" / "+(b?"B":"A"),r:0,bottom:Infinity,top:-Infinity,margin:Infinity}));
  for(let pad of testDisc)for(let o of s.objects.filter(p=>p.group===pad.tag)){
    for(let k=0;k<o.v.length;k+=3){let x=o.v[k],y=o.v[k+1],z=o.v[k+2];pad.r=max(pad.r,hypot(x-pad.x,y-pad.y));pad.bottom=min(pad.bottom,z);pad.top=max(pad.top,z)
     for(let j=0;j<corners.length;j++){
       let [a,b]=corners[j],[c,e]=corners[(j+1)%corners.length];
       pad.margin=min(pad.margin,((c-a)*(y-b)-(e-b)*(x-a))/hypot(c-a,e-b))
     }
    }
  }
  let between=hypot(testDisc[0].x-testDisc[1].x,testDisc[0].y-testDisc[1].y)-testDisc[0].r-testDisc[1].r;
  for(let p of testDisc){
   let intrusions=new Set();
   for(let o of s.objects){if(o.group===p.tag||o.group.startsWith("30 • terrace "+deck+" / safety"))continue;let f=o.f,v=o.v;
    for(let t=0;t<f.length;t+=3){
     let a=f[t]*3,b=f[t+1]*3,c=f[t+2]*3;
     if(max(v[a+2],v[b+2],v[c+2])<p.z+.64||min(v[a+2],v[b+2],v[c+2])>p.top+1)continue;
     let x=max(0,min(v[a],v[b],v[c])-p.x,p.x-max(v[a],v[b],v[c])),y=max(0,min(v[a+1],v[b+1],v[c+1])-p.y,p.y-max(v[a+1],v[b+1],v[c+1]));
     if(x*x+y*y<p.r*p.r)intrusions.add(o.group+' / '+o.mat);
    }
   }
   clearance.push({stand:p.tag.split('taxi ')[1],minWheelGapMM:point((p.bottom-p.z)*300,100),heightM:point((p.top-p.z)*.3,100),radiusM:point(p.r*.3,1000),apronMarginM:point(p.margin*.3,1000),pairGapM:point(between*.3,1000),obstacles:[...intrusions]})
  }
 }
 return {container:report,levels:plates,aircraft:clearance,geometryPass:clearance.every(v=>v.obstacles.length===0&&abs(v.minWheelGapMM)<.1&&v.apronMarginM>0&&v.pairGapM>0),reference:{basis:"Front silhouette in v1.0, origin at column 302 and baseline row 820. Scale 0.30 m per source pixel. Edge X compares outboard limits, not civil survey data.",leftmostGround:report.minXYZ[0],tipHeightM:report.elevationM},purpose:"Geometry and parked-vehicle fit checks. No flight operations or structural certification."}
}

function project77(scene,cfg,surface=true){
 const {w,h,az=0,el=0,focus=[0,0,402],span=884,range=0}=cfg,{min,max,ceil,floor,abs,hypot,sin,cos,PI}=Math;
 const a=az*PI/180,b=el*PI/180;
 const X=[cos(a),sin(a),0],Y=[-sin(a)*sin(b),cos(a)*sin(b),cos(b)],V=[sin(a)*cos(b),-cos(a)*cos(b),sin(b)];
 const f=(cfg.fullHeight||h)/span,cx=w*.5,cy=(cfg.fullHeight||h)*.5-(cfg.firstRow||0);
 let D=new Float32Array(w*h).fill(-1e8),ID=surface?new Uint16Array(w*h):null,N=surface?new Float32Array(w*h*3):null,T=surface?new Float32Array(w*h*2):null;
 let g=0,visible=0;
 for(let idx=0;idx<scene.objects.length;idx++){
  let o=scene.objects[idx],{v,f:index,uv,mat}=o;
  if(mat==='clear'||cfg.omit?.(o))continue;
  let M=v.length/3,pts=new Float32Array(v.length),recip=range?new Float32Array(M):null;
  for(let i=0;i<v.length;i+=3){
    let x=v[i]-focus[0],y=v[i+1]-focus[1],z=v[i+2]-focus[2];
    let view=x*V[0]+y*V[1]+z*V[2],k=range?range/(range-view):1;
    pts[i]=cx+f*k*(x*X[0]+y*X[1]);
    pts[i+1]=cy-f*k*(x*Y[0]+y*Y[1]+z*Y[2]);pts[i+2]=view;if(range)recip[i/3]=k
  }
  for(let j=0;j<index.length;j+=3){
   let I=index[j]*3,J=index[j+1]*3,K=index[j+2]*3;
   let ax=pts[I],ay=pts[I+1],bx=pts[J],by=pts[J+1],dx=pts[K],dy=pts[K+1];
   let l=max(0,ceil(min(ax,bx,dx)-.5)),r=min(w-1,floor(max(ax,bx,dx)-.5)),t=max(0,ceil(min(ay,by,dy)-.5)),btm=min(h-1,floor(max(ay,by,dy)-.5));
   if(l>r||t>btm)continue;
   let area=(bx-ax)*(dy-ay)-(dx-ax)*(by-ay);if(abs(area)<.000001)continue;
   let xu=(dy-ay)/area,xv=(ay-by)/area,yu=(ax-dx)/area,yv=(bx-ax)/area,z0=pts[I+2],z1=pts[J+2],z2=pts[K+2],ia=1,ib=1,ic=1;
   if(range){ia=recip[I/3];ib=recip[J/3];ic=recip[K/3];if(ia<=0||ib<=0||ic<=0)continue}
   let nx,ny,nz,u0,u1,u2,v0,v1,v2;
   if(surface){
    let ex=v[J]-v[I],ey=v[J+1]-v[I+1],ez=v[J+2]-v[I+2],gx=v[K]-v[I],gy=v[K+1]-v[I+1],gz=v[K+2]-v[I+2];
    nx=ey*gz-ez*gy;ny=ez*gx-ex*gz;nz=ex*gy-ey*gx;let mag=(area<0?1:-1)/(Math.sqrt(nx*nx+ny*ny+nz*nz)||1);nx*=mag;ny*=mag;nz*=mag;
    if(uv){let f0=I/3*2,f1=J/3*2,f2=K/3*2;u0=uv[f0];u1=uv[f1];u2=uv[f2];v0=uv[f0+1];v1=uv[f1+1];v2=uv[f2+1]}
   }
   g++;
   for(let y=t;y<=btm;y++){
    let u=(l+.5-ax)*xu+(y+.5-ay)*yu,tt=(l+.5-ax)*xv+(y+.5-ay)*yv;
    for(let x=l,pos=y*w+l;x<=r;x++,pos++,u+=xu,tt+=xv){
     if(u<-.000001||tt<-.000001||u+tt>1.000001)continue;
     let ma=(1-u-tt)*ia,mb=u*ib,mc=tt*ic,proj=range?1/(ma+mb+mc):1,z=(ma*z0+mb*z1+mc*z2)*proj;
     if(z<=D[pos])continue;D[pos]=z;
     if(surface){
       ID[pos]=idx+1;let ii=pos*3;N[ii]=nx;N[ii+1]=ny;N[ii+2]=nz;
       if(uv){T[pos*2]=(u0*ma+u1*mb+u2*mc)*proj;T[pos*2+1]=(v0*ma+v1*mb+v2*mc)*proj}
       visible++
     }
    }
   }
  }
 }
 return {D,ID,N,T,X,Y,V,w,h,f,focus,range,cx,cy,g,visible}
}

function paint77(scene,cfg,buf,shadow,mode=0){
 let {D,ID,N,T,X,Y,V,w,h,f,focus,range,cx,cy}=buf;
 const {sin,cos,hypot,max,min,sqrt,exp,floor,pow,abs,round,PI,atan2}=Math;
 const clamp=(x,a=0,b=1)=>max(a,min(x,b)),hex=h=>h?[0,2,4].map(n=>parseInt(h.slice(n,n+2),16)):[0,0,0];
 let obj=[null,...scene.objects.map((o,i)=>{let p=palette77[o.mat];if(!p)throw Error(o.mat);return {name:o.mat,C:hex(p[0]),metal:p[1],rough:p[2],E:hex(p[3]),intensity:p[4]||1,tex:o.uv?(o.mat==='hallGlass'?0:o.mat==='bronzeGlass'?1:2):-1}})];
 let data=new Uint8ClampedArray(3*w*h),lit=new Float32Array(w*h),tmp=new Float32Array(9);
 let dirs=[];for(let i=1;i<=(cfg.fast?10:24);i++){let angle=i*2.39996,n=cfg.fast?10:24,r=max(1.3,(1.48+21.5*pow(i/n,1.72))*f),dx=round(r*cos(angle)),dy=round(r*sin(angle));dirs.push([dx,dy,dx+w*dy,r/f])}
 let dark=cfg.dark||false;
 let light=shadow?.V||[-.54,-.56,.62];
 const screenShadow=(x,y,z,nl)=>{
   if(!shadow||nl<=0)return 0;
   let {X,Y,V,D,f,w,h,focus:o}=shadow;
   x-=o[0];y-=o[1];z-=o[2];
   let ix=floor(w/2+f*(x*X[0]+y*X[1])),iy=floor(h/2-f*(x*Y[0]+y*Y[1]+z*Y[2]));
   if(ix<2||ix>=w-2||iy<2||iy>=h-2)return 0;
   let depth=x*V[0]+y*V[1]+z*V[2]+1.32/f/(nl+.16),i=iy*w+ix;
   return ((D[i]>depth)*2+(D[i-1]>depth)+(D[i+1]>depth)+(D[i-w]>depth)+(D[i+w]>depth)+(D[i+w+1]>depth)+(D[i-w-1]>depth))/8
 };
 for(let y=0,ii=0;y<h;y++)for(let x=0;x<w;x++,ii++){
   let off=ii*3;
   let id=ID[ii];if(!id){let l=(y+(cfg.firstRow||0))/(cfg.fullHeight||h),shade=cfg.background==='pure'?0:clamp(2/((abs(l-.95)*25)**2+1))*exp(-5*(x/w-.5)**2);
     if(dark){let t=exp(-((l-.82)**2)*11.7),hue=t*exp(-2.5*(x/w-.62)**2);data[off]=19+19*l+58*hue;data[off+1]=28+23*l+24*hue;data[off+2]=55+19*l+12*hue}
     else {data[off]=253-shade*4;data[off+1]=251-shade*4.5;data[off+2]=248-shade*5}
     continue}
   let mat=obj[id],nx=N[off],ny=N[off+1],nz=N[off+2],depth=D[ii],q=range?(1-depth/range):1;
   let u=(x+.5-cx)*q/f,v=(cy-y-.5)*q/f;
   let wx=focus[0]+X[0]*u+Y[0]*v+V[0]*depth,wy=focus[1]+X[1]*u+Y[1]*v+V[1]*depth,wz=focus[2]+X[2]*u+Y[2]*v+V[2]*depth;
   let ndot=max(0,nx*V[0]+ny*V[1]+nz*V[2]);
   let nl=max(0,nx*light[0]+ny*light[1]+nz*light[2]);
   let sh=screenShadow(wx,wy,wz,nl);
   let dir=nl*(1-sh*.91);
   let gr=0,cont=0;let nright=nx*X[0]+ny*X[1],nup=nx*Y[0]+ny*Y[1]+nz*Y[2];
   for(let j=0;j<dirs.length;j++){let pair=dirs[j];let px=x+pair[0],py=y+pair[1];if(px<0||px>=w||py<0||py>=h)continue;
    let other=ii+pair[2],diff=D[other]-depth;if(diff<-.24||diff>55)continue;
    let n=(pair[0]*nright-pair[1]*nup)*q/f+diff*ndot;
    let d=sqrt(diff*diff+pair[3]*pair[3]);if(n>.21&&d<41){gr+=(n-.21)/d*(1-d/41);if(d<4.6)cont++}
   }
   let ao=max(.46,1-(gr*1.78+cont*.125)/dirs.length);
   let rx=2*nx*ndot-V[0],ry=2*ny*ndot-V[1],rz=2*nz*ndot-V[2];
   let fres=pow(clamp(1-ndot),3.28),az=atan2(ry,rx)+.0005*wx+.00032*wy;
   let strip=pow(max(0,cos(az*5.2+.001*wz+.15)),19);
   let rim=pow(max(0,cos(az*2.1-.2)),22);
   let sunset=pow(max(0,cos(az*1.37+.53)),20);
   let sky=clamp((rz+.15)*1.68),edge=pow(1-min(1,abs(rz)),4),glow=0;
   let spec=(.22+.78*(1-mat.rough))*(.3+mat.metal*.78);
   let noise=0.5-(((Math.imul((ii^483124),103422719)>>>7)&1023)/1023);
   let R=0,G=0,B=0;
   if(mat.tex>=0){
     if(cfg.atlas)cfg.atlas(mat.tex,T[ii*2],T[ii*2+1],tmp);else facade77(mat.tex,T[ii*2],T[ii*2+1],tmp);
     let fade=(1-fres*.73)*(1-.28*sh)*(1-.18*rim)*(.69+.31*ao);
     let skyAmp=(1-sh*.75)*(.46+sky*.6)*(tmp[6]>.5?.28:1)*(dark?.42:1);
     let gr0=tmp[3]*fade,gr1=tmp[4]*fade,gr2=tmp[5]*fade;
     let shine=(.13+fres*1.27+strip*.64+rim*.51+sunset*.72)*skyAmp*ao;
     let env=(.56+.37*dir)*ao*(dark?.63:.94);
     R=tmp[0]*env+shine*(111+sunset*51)+gr0*1.07;
     G=tmp[1]*env+shine*(130+sunset*14)+gr1*1.03;
     B=tmp[2]*env+shine*(178-sunset*34)+gr2*.95;
     glow=max(0,(gr0-140)*.54)*(mat.tex===2?.54:1);
   } else {
     let c=mat.C,e=mat.E;let skyBounce=(.5+nz*.5),illum=(.56+.23*skyBounce+.25*dir+.042*(nx-ny))*(dark?.68:1);
     let specInt=spec*(.67-.42*sh)*(.5+sky*.50)*(.75+mat.metal*.45);
     let bright=specInt*(fres*113+strip*108+rim*91+sunset*88+sky*30+edge*20);
     let proximity=clamp((320-wz)/270)*(.4+.6*max(0,-nz));
     let local=proximity*max(0,1-abs(wx)/361)*clamp(1-abs(wy)/257);
     let amber=18*local+clamp(-nz)*10+pow(1-skyBounce,3)*9;
     let tone=(1-.076*mat.metal);
     R=(c[0]*tone*(illum*1.017+dir*.022)+bright*(.9+.28*sunset)+amber*(.48+mat.metal))*ao;
     G=(c[1]*tone*(illum*.998)+bright+amber*.44)*ao;
     B=(c[2]*tone*(illum*1.018+.048*(1-dir))+bright*1.12-amber*.09)*ao;
     if(mat.name==='apron'||mat.name==='stone'||mat.name==='paving'){let seam=abs(wx/11-round(wx/11))<.015||abs(wy/11-round(wy/11))<.014;let d=seam?.84:.97+.02*sin(floor(wx/11)*688+floor(wy/11)*411.11)+noise*.05;R*=d;G*=d;B*=d}
     if(e[0]||e[1]||e[2]){
      let u=mat.intensity;
      R=max(R,e[0]*u)+.18*R;G=max(G,e[1]*u)+.13*G;B=max(B,e[2]*u)+.11*B;
      if(mat.name==='laser'){G=55;B=28}
      if(mat.name==='warm'||mat.name==='lit'){G=216;B=137}
      glow=max(0,e[0]*u-128)*.6
     }
   }
   let yv=.8*noise;
   data[off]=R>227?227+28*(1-exp(-(R-227)/48))+yv:R+yv;
   data[off+1]=G>231?231+24*(1-exp(-(G-231)/42))+yv:G+yv;
   data[off+2]=B>231?231+24*(1-exp(-(B-231)/42))+yv:B+yv;
   lit[ii]=glow
 }
 if(!cfg.noBloom){
   let temp=new Float32Array(lit.length);
   const blur=(rad)=>{for(let y=0;y<h;y++){let b=y*w,v=0;for(let x=-rad;x<w;x++){if(x+rad<w)v+=lit[b+x+rad];if(x>rad)v-=lit[b+x-rad-1];if(x>=0)temp[b+x]=v/(2*rad+1)}}
    for(let x=0;x<w;x++){let v=0;for(let y=-rad;y<h;y++){if(y+rad<h)v+=temp[(y+rad)*w+x];if(y>rad)v-=temp[(y-rad-1)*w+x];if(y>=0)lit[y*w+x]=v/(2*rad+1)}}};
   for(let r of [1.5,4.7,11]){blur(max(1,round(r*f)));blur(max(1,round(r*f)));for(let i=0;i<lit.length;i++){if(lit[i]<.6)continue;let q=lit[i]*(r===1.5?.38:r===4.7?.32:.20);data[i*3]+=q;data[i*3+1]+=q*.53;data[i*3+2]+=q*.12}}
 }
 return data
}

function cameraPhoto(model,cam,samples=2,down=1){
 const {s,atlas}=model;
 const W=Math.round(cam.w/down),H=Math.round(cam.h/down),w=W*samples,h=H*samples;
 const shadow=project77(s,{w:2000,h:2000,span:1100,focus:[32,0,359],az:-41,el:39},false);
 const pixels=new Uint8Array(W*H*3);
 const overlap=Math.ceil(36*h/cam.span)+6;
 const stride=Math.min(420,Math.ceil(1600000/w/samples));
 let total=0,bounds=[W,H,0,0],parts=new Map();
 for(let a=0;a<H;a+=stride){
  const b=Math.min(H,a+stride),top=Math.max(0,a*samples-overlap),bottom=Math.min(h,b*samples+overlap);
  let cfg={...cam,w,h:bottom-top,fullHeight:h,firstRow:top,atlas};
  let buffer=project77(s,cfg),color=paint77(s,cfg,buffer,shadow);
  for(let y=a;y<b;y++)for(let x=0;x<W;x++){
    let R=0,G=0,B=0;
    for(let i=0;i<samples;i++){
     let t=(y*samples-top+i)*w+x*samples;
     for(let j=0;j<samples;j++){
       let p=t+j,q=p*3,id=buffer.ID[p];
       if(id){
         if(x<bounds[0])bounds[0]=x;if(x>bounds[2])bounds[2]=x;
         if(y<bounds[1])bounds[1]=y;if(y>bounds[3])bounds[3]=y;total++;
         parts.set(id,(parts.get(id)||0)+1);
       }
       R+=color[q];G+=color[q+1];B+=color[q+2]
     }
    }
    let t=3*(y*W+x),u=samples*samples;pixels[t]=Math.round(R/u);pixels[t+1]=Math.round(G/u);pixels[t+2]=Math.round(B/u)
  }
 }
 let groups={};
 for(let [id,n] of parts){let g=s.objects[id-1].group;groups[g]=(groups[g]||0)+n}
 let details={width:W,height:H,id:cam.id,name:cam.name,azimuth:Math.round(cam.az*100)/100,elevation:Math.round(cam.el*100)/100,projection:cam.range?'perspective':'orthographic',bounds,coverage:Math.round(10000*total/(w*h))/100,visibleAircraft:Object.keys(groups).filter(g=>g.startsWith('32 ')&&groups[g]>20*samples*samples).length,visibleLiftCars:Object.keys(groups).filter(g=>g.startsWith('07 ')&&groups[g]>20*samples*samples).length};
 if(!['05','06','11','12'].includes(cam.id)&&Math.min(bounds[0]/W,bounds[1]/H,1-bounds[2]/W,1-bounds[3]/H)<.025)throw Error('crop '+cam.name);
 return {pixels,details,image:writePNG(W,H,pixels)}
}
function wrapAudit77(s){
 const {sqrt,abs,min,max}=Math;
 const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], sub=(a,b)=>a.map((x,j)=>x-b[j]), dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const target=[],faces=[];
 function triangle(o,i){
   let pts=Array.from({length:3},(_,k)=>{let j=o.f[i+k]*3;return [o.v[j],o.v[j+1],o.v[j+2]]});
   let edges=pts.map((p,j)=>sub(pts[(j+1)%3],p));
   let lo=[0,1,2].map(k=>min(pts[0][k],pts[1][k],pts[2][k])),hi=[0,1,2].map(k=>max(pts[0][k],pts[1][k],pts[2][k]));
   return {p:pts,e:edges,n:cross(edges[0],edges[1]),lo,hi,g:o.group,m:o.mat};
 }
 function overlap(a,b){
   return a.lo[0]<=b.hi[0]&&a.hi[0]>=b.lo[0]&&a.lo[1]<=b.hi[1]&&a.hi[1]>=b.lo[1]&&a.lo[2]<=b.hi[2]&&a.hi[2]>=b.lo[2]
 }
 function contact(a,b){
   function separated(n){let x=dot(n,n);if(x<1e-15)return false;
     const d0=dot(a.p[0],n),d1=dot(a.p[1],n),d2=dot(a.p[2],n),t0=dot(b.p[0],n),t1=dot(b.p[1],n),t2=dot(b.p[2],n),e=1e-7*sqrt(x);
     return max(d0,d1,d2)<min(t0,t1,t2)-e || min(d0,d1,d2)>max(t0,t1,t2)+e;
   }
   if(separated(a.n)||separated(b.n))return false;
   for(let u of a.e)for(let v of b.e)if(separated(cross(u,v)))return false;
   for(let u of a.e)if(separated(cross(a.n,u)))return false;
   for(let u of b.e)if(separated(cross(b.n,u)))return false;
   return true
 }
 let region={lo:[1e6,1e6,1e6],hi:[-1e6,-1e6,-1e6]};
 for(let o of s.objects)if(o.group.startsWith("42 ")){
   for(let i=0;i<o.f.length;i+=3){
     let t=triangle(o,i);target.push(t);if(o.group.includes('rear cowl'))faces.push(t);
     for(let k=0;k<3;k++){region.lo[k]=min(region.lo[k],t.lo[k]);region.hi[k]=max(region.hi[k],t.hi[k])}
   }
 }
 let seam={},hull={},metal={},broad=0,glazing=0;
 for(let o of s.objects)if(!o.group.startsWith("42 ")){
   const lab=Number(o.group.slice(0,2));
   const glass=/glass/i.test(o.mat);
   for(let i=0;i<o.f.length;i+=3){
     if(glass)glazing++;
     let a=o.f[i]*3,b=o.f[i+1]*3,c=o.f[i+2]*3,v=o.v;
     if(max(v[a+2],v[b+2],v[c+2])<region.lo[2]||min(v[a+2],v[b+2],v[c+2])>region.hi[2]||max(v[a+1],v[b+1],v[c+1])<region.lo[1])continue;
     let t=triangle(o,i);if(!overlap(t,region))continue;
     for(let q of target)if(overlap(t,q)){
       broad++;if(contact(t,q)){
         let list=glass?seam:lab<8?metal:hull,key=o.group+' / '+o.mat;
         list[key]=(list[key]||0)+1;
       }
     }
   }
 }
 let edge=new Map(),fold=0,totalVol=0;
 for(let j=0;j<faces.length;j++){
   let t=faces[j];totalVol+=dot(t.p[0],cross(t.p[1],t.p[2]))/6;
   for(let k=0;k<3;k++){
     let a=t.p[k].join(','),b=t.p[(k+1)%3].join(','),id=a<b?a+'|'+b:b+'|'+a;
     let x=edge.get(id)||[0,0];x[0]++;x[1]+=a<b?1:-1;edge.set(id,x)
   }
   for(let h=0;h<j;h++){
     let b=faces[h];if(!overlap(t,b))continue;
     if(t.p.some(p=>b.p.some(q=>p[0]===q[0]&&p[1]===q[1]&&p[2]===q[2])))continue;
     if(contact(t,b))fold++
   }
 }
 let freeEdges=[...edge.values()].filter(p=>p[0]!==2||p[1]!==0).length;
 return {newTriangles:target.length,outerShellTriangles:faces.length,glazingTriangles:glazing,overlapCandidates:broad,glassIntersections:seam,centralStructureIntersections:metal,interfaces:hull,selfIntersections:fold,unpairedOrReversedEdges:freeEdges,signedVolumeM3:Math.round(totalVol*.027*100)/100,
  pass:!Object.keys(seam).length&&!Object.keys(metal).length&&!fold&&!freeEdges&&totalVol>0&&Object.keys(hull).some(k=>k.startsWith("10 ")&&k.includes("/ skin"))&&Object.keys(hull).some(k=>k.startsWith("12 ")&&k.includes("/ skin"))};
}
function compare77(baseBytes,nextBytes,base,next){
 // Check each named submesh by its original accessors, independent of node order.
 function readBuffers(bytes,gl){
   let first=28+new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength).getUint32(12,true);
   return gl.bufferViews.map(v=>bytes.subarray(first+v.byteOffset,first+v.byteOffset+v.byteLength))
 }
 const left=readBuffers(baseBytes,base.gl),right=readBuffers(nextBytes,next.gl);
 const match=(a,b)=>a&&b&&a.length===b.length&&a.every((p,i)=>p===b[i]);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function checkAccessor(i,j){
  const a=base.gl.accessors[i],b=next.gl.accessors[j];
  if(!a||!b||a.type!==b.type||a.count!==b.count||a.componentType!==b.componentType)return false;
  return match(left[a.bufferView],right[b.bufferView]);
 }
 const original=new Set(base.gl.meshes.map(m=>m.name)),changed=[],added=[];
 for(const b of next.gl.meshes)if(!original.has(b.name))added.push(b.name);
 let primitives=0;
 for(let a of base.gl.meshes){
   let b=next.gl.meshes.find(m=>m.name===a.name);
   let ok=b&&a.primitives.length===b.primitives.length&&a.primitives.every((p,k)=>{
     const q=b.primitives[k];primitives++;
     return p.mode===q.mode&&p.material===q.material&&checkAccessor(p.indices,q.indices)&&
       same(Object.keys(p.attributes),Object.keys(q.attributes))&&
       Object.keys(p.attributes).every(key=>checkAccessor(p.attributes[key],q.attributes[key]));
   });
   if(!ok)changed.push(a.name)
 }
 const keepCamera=base.cams.every((c,i)=>same(c,next.cams[i]));
 const keepMaterials=same(base.gl.materials,next.gl.materials)&&same(base.gl.textures,next.gl.textures);
 const keepImages=base.gl.images.length===next.gl.images.length&&base.gl.images.every((im,i)=>match(left[im.bufferView],right[next.gl.images[i].bufferView]));
 const camera=base.cams[0],u=project77(base.s,camera),v=project77(next.s,camera);
 let mask=0,visibleDepth=0,mat=0;
 for(let i=0;i<u.D.length;i++){
   if(Boolean(u.ID[i])!==Boolean(v.ID[i]))mask++;
   if(u.D[i]!==v.D[i])visibleDepth++;
   if(base.s.objects[u.ID[i]-1]?.mat!==next.s.objects[v.ID[i]-1]?.mat)mat++
 }
 let before=cameraPhoto(base,camera,2),after=cameraPhoto(next,next.cams[0],2);
 const pixelsEqual=match(before.pixels,after.pixels),pngEqual=match(before.image,after.image);
 return {baseline:base.gl.asset.generator,revision:next.gl.asset.generator,baseMeshes:base.gl.meshes.length,basePrimitives:primitives,changed,added,keepCamera,keepMaterials,keepImages,
  front:{width:camera.w,height:camera.h,mask,visibleDepth,mat,pixelsEqual,pngEqual},
  pass:!changed.length&&added.length===2&&added.every(n=>n.startsWith("42 "))&&keepCamera&&keepMaterials&&keepImages&&!mask&&!visibleDepth&&!mat&&pixelsEqual&&pngEqual};
}
function build77(){
  const model=create77();
  const {buffer,stats}=pack77(model,makeAtlases(),cameras77);
  return {buffer,stats};
}
function assetName77(cam){return 'HK2077_WK77_'+cam.id+'_'+cam.name+'_v1.6.png'}

// Run in a Node.js environment. The output directory must be new.
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
export { create77, build77, read77, checks77, cameraPhoto, cameras77, wrapAudit77, compare77 };
if (typeof process!=='undefined' && process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const dir=process.argv[2] || 'WK77_v1.6';
  const photos=join(dir,'previews'),file=join(dir,'HK2077_WK77_WhiteSail_v1.6.glb');
  mkdirSync(dir); mkdirSync(photos);
  const exported=build77();
  writeFileSync(file,exported.buffer,{flag:'wx'});
  const read=read77(readFileSync(file));
  const report=checks77(read); if(!report.geometryPass)throw Error('Gate clearance check failed');
  report.wrap=wrapAudit77(read.s);
  if(!report.wrap.pass)throw Error('Cowl and glazing checks failed');
  if(process.argv[3]){
    const prior=readFileSync(process.argv[3]),base=read77(prior);
    report.comparison=compare77(prior,exported.buffer,base,read);
    if(!report.comparison.pass)throw Error('Baseline or front camera changed');
    report.originalAtNewCameras=[];
    const dest=join(dir,'comparisons');mkdirSync(dest);
    for(const cam of read.cams.slice(10)){
      const shot=cameraPhoto(base,cam,2);
      writeFileSync(join(dest,assetName77(cam).replace(cam.name,'Original'+cam.name)),shot.image,{flag:'wx'});
      report.originalAtNewCameras.push({...shot.details,fileBytes:shot.image.length});
    }
  }
  report.photos=[];
  for(const cam of read.cams){
    const shot=cameraPhoto(read,cam,2);
    writeFileSync(join(photos,assetName77(cam)),shot.image,{flag:'wx'});
    report.photos.push({...shot.details,fileBytes:shot.image.length});
  }
  writeFileSync(join(dir,'Checks_v1.6.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});
}
