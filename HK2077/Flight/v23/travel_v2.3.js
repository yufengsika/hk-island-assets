
// Station controller. Each hold separates an input from the following action.
// Indices refer to the 24 Hz route clock, not the re-timed MP4.
function makeService(data){
 const {poses:P,chap,departures}=data,N=P.length/8,stops=[],starts=[],dist=new Float64Array(N);
 for(let i=0;i<N;i++){
  if(starts[P[i*8+7]]==null)starts[P[i*8+7]]=i;
  let j=8*i;
  if(i)dist[i]=dist[i-1]+Math.hypot(P[j]-P[j-8],P[j+1]-P[j-7],P[j+2]-P[j-6])
 }
 function mark(at,until,label,action,kind='walk'){
  stops.push({at,until,label,action,kind});
 }
 function rail(id,at,land,end,kind='sky'){
  mark(at-1,at+20,id,'開門',kind);
  mark(at+20,land-1,id,'上車',kind);
  mark(land-1,end,id,'下車',kind)
 }
 function cab(start,arrival,end,title){
  mark(start-1,start+22,title,'打開左後門','taxi');
  mark(start+22,arrival-1,title,'坐入後座','taxi');
  mark(arrival-1,end,title,'下車','taxi')
 }
 function boarding(k,a,b,c,id,go,out){
  mark(a,b,id,go,k);mark(b,c,id,out,k)
 }
 cab(326,841,957,'紅的士  ·  國金二期');
 rail('07   國金 → 力寶',3982,4778,4864);
 rail('港島綫  ·  中環',6743,7365,7447,'metro');
 rail('機場鐵路  ·  九龍',10623,11567,11660,'metro');
 rail('09   中央站 → 西站',16040,16752,16839);
 boarding('air',18262,19310,19445,'A01   西九 → 信德','登機','離機');
 boarding('boat',20664,21154,21233,'水上的士  ·  浮市','登船','上岸');
 boarding('boat',22456,22785,22862,'水上的士  ·  信德','返航','上岸');
 cab(23475,24753,24869,'紅的士  ·  西隧 → ICC');
 boarding('ferry',34765,35631,35714,'天星小輪  ·  尖沙咀','登船','上岸');
 boarding('air',36767,37860,37994,'A02   尖沙咀 → 金鐘','登機','離機');
 rail('07   力寶 → 灣仔',38572,39334,39420);
 rail('07   灣仔 → 國金',39692,40833,40918);
 const lifts=['國金二期  +63','交易廣場  +98','橫移斜升  +140','力寶中心  G','圓方  G','西九空中街  +330','西九空港  +280','信德碼頭  G','圓方  B9','香港站  B1','國金商場','尖沙咀空港  +68','力寶站  +164','國金大堂  +63','國金二期  G'];
 let li=0;
 for(const [k,ci,from,to] of departures){
  if(/Lift|\.Cab$|\.Car$|Shuttle04/.test(k)){
   let shuttle=k==='Shuttle04';
   mark(from-(shuttle?1:16),to+2,lifts[li++]||chap[ci].cn,shuttle?'乘搭':'搭升降機',shuttle?'shuttle':'lift')
  }
 }
 for(let [id,sec] of data.effects)if(id==='tap'){
  const at=Math.floor(sec*24);
  mark(at-2,Math.min(at+15,Math.min(...stops.filter(s=>s.at>at).map(s=>s.at))-1),at===34357?'七號碼頭  ·  下層':'感應閘機','拍卡')
 }
 stops.sort((a,b)=>a.at-b.at);
 let t=0,auto=false,ride=null,hold=null,running=false,speed=1,ended=false,waiting=false,paused=false,phase=-1,lo=0;
 const last=N-1,clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
 function seek(n){
  n=clamp(n,0,chap.length-1);t=starts[n];auto=false;ride=hold=null;paused=false;ended=false;
  let ongoing=stops.find(s=>s.at<=t&&s.until>t);
  if(ongoing&&t===ongoing.at)hold=ongoing;
  else if(ongoing)ride=ongoing;
  lo=t;phase=-1
 }
 function act(){
  if(ended){seek(0);return}
  if(paused){paused=false;return}
  if(hold){ride=hold;hold=null;return}
  if(!ride){let next=stops.find(s=>s.at>=t);
   if(next&&next.at-t<=18){t=next.at;ride=next}
  }
 }
 function tick(dt,input){
  if(!Number.isFinite(dt)||dt<0)return;
  if(!Number.isFinite(t))t=0;
  const i=Math.floor(t),mode=P[i*8+6];
  let delta=dt*24*speed,walk=mode>=1&&mode<=3;
  if(ended||paused)return;
  if(hold){if(!auto)return;act()}
  if(!ride&&!auto){
    if(input.back){
     if(t>lo)t=Math.max(lo,t-delta*1.9);return
    }
    if(walk){
     if(!input.forward)return;
     let a=Math.max(0,i-3),b=Math.min(last,i+3),v=24*(dist[b]-dist[a])/(b-a);
     delta*=clamp((input.fast?5:2.15)/Math.max(.04,v),.055,3.5)
    }else if(input.fast)delta*=2;
  } else if(!ride&&auto&&walk&&input.fast)delta*=2;
  if(ride){t=Math.min(ride.until,t+delta);if(t>=ride.until){lo=t;ride=null}}
  else{
   const next=stops.find(s=>s.at>=t);
   if(next&&next.at<=t+delta){hold=next;t=next.at}
   else t=Math.min(last,t+delta)
  }
  if(t>=last){ended=true;auto=false}
 }
 return {tick,seek,act,starts,stops,dist,chap,departures,N,
   get t(){return t},get i(){return Math.min(last,Math.max(0,Math.floor(Number.isFinite(t)?t:0)))},get ch(){return P[Math.min(last,Math.max(0,Math.floor(Number.isFinite(t)?t:0)))*8+7]||0},get mode(){return P[Math.min(last,Math.max(0,Math.floor(Number.isFinite(t)?t:0)))*8+6]||0},
   get hold(){return hold},get ride(){return ride},get ended(){return ended},
   get auto(){return auto},toggle(){if(ended)seek(0);auto=!auto;paused=false;return auto},
   get paused(){return paused},pause(){paused=!paused},
   get speed(){return speed},rate(){speed=speed===1?2:speed===2?4:1;return speed}
 }
}
