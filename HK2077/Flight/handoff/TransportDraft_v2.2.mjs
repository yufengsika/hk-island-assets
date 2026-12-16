/*
 * DRAFT ONLY — pending user resumption. Not imported, compiled or activated by v2.1.
 * Input P is HK2077/Records/HK2077_Trace_v2.0.json → paths.
 * R is the decompressed Central/city/geo/routes.json.gz in the same E,N datum.
 * Coordinates for navigators are eye positions, not deck or rail heights.
 * Contains design hypotheses. Never use for transport outside this fictional scene.
 * © OpenStreetMap contributors (ODbL 1.0) • see HK2077/Sources/HK2077_Sources_v2.0.md.
 */
// E,N,Z (HK1980 local origin, mPD). Geometry traces, proposed services, and flyover links remain separately identified.
export function makeNetwork(P,R){
 const t=k=>{if(!P[k]?.passed)throw Error(k);return P[k].points_m},nn={},edges=[];
 const node=(id,name,p)=>{nn[id]=[name,...p];return id},at=id=>nn[id].slice(1),len=(p,q)=>Math.hypot(...p.map((x,i)=>x-q[i]));
 const add=(a,b,mode,label,source,speed,via=[],back=true)=>{
  const p=[at(a),...via,at(b)],points=p.filter((v,i)=>!i||len(v,p[i-1])>.0001);
  const distance=points.reduce((s,v,i)=>s+(i?len(v,points[i-1]):0),0);
  edges.push({a,b,mode,label,source,speed,points,distance});
  if(back)edges.push({a:b,b:a,mode,label,source,speed,points:points.slice().reverse(),distance})
 };
 const jump=(a,b,via=[],s=12)=>add(a,b,'link','换乘','飞行接驳',s,via);
 const path=(a,b,k,s=5,m='foot')=>add(a,b,m,nn[a][0]+' ↔ '+nn[b][0],'模型取样',s,t(k));
 const head=k=>t(k)[0],tail=k=>t(k).at(-1);
 node('ICC','ICC 西入口',head('01.ICC_G'));node('ELE','圆方商廊',tail('01.ICC_G'));path('ICC','ELE','01.ICC_G');
 node('KOW','九龙站',[216,2135,6.58]);node('C1','圆方 · C1',[216,2114,18.71]);
 const bridge=(a,b,pts)=>add(a,b,'foot','圆方—高铁连廊','2077 连廊',8,pts.map(([x,y,z])=>[x,y,z+1.45]));
 bridge('ELE','C1',[[114.11,2030.315,5.13],[139,2030.315,5.13],[139,2036.5,5.13],[159,2036.5,5.13],[164,2029.9,5.13],[173.1,2029.9,5.13],[177,2029.9,5.13],[177.71,2032,5.13],[177.71,2053,17.26],[177,2057,17.26],[216,2057,17.26]]);
 bridge('C1','KOW',[[209,2114,17.26],[209.71,2116.4,17.26],[209.71,2137.1,5.13],[209,2139.3,5.13],[216,2139.3,5.13]]);
 node('HOK','香港站',[-113,-64,5.65]);node('P7','中环 7 号码头',head('08_land_to_gate'));
 node('KOP','九龙站月台',[216,2135,-7]);node('HOP','香港站月台',[-113,-64,-17]);
 jump('KOW','KOP',[],5);jump('HOP','HOK',[[-113,-64,.265],[-111.391,-61.378,.265],[-141.796,-42.679,.265],[-143.425,-45.329,.265],[-142.659,-45.8,.265],[-133.834,-51.228,5.565],[-133.068,-51.699,5.565]],5);
 add('KOP','HOP','mtr','东涌线 · 九龙—香港','线路推定',41,[[179,2030,-10],[73,1775,-16],[-56,1460,-20],[-173,1110,-24],[-246,786,-26],[-250,456,-25],[-213,230,-22],[-176,87,-20]]);
 jump('HOK','P7',[[-111.391,-61.378,5.565],[-37.108,-106.417,5.565],[-35.556,-103.893,5.565],[-19.974,-113.476,5.565],[48,-89,10.8],[108,-4,10.8],[165,93,10.8],[188,150,10.8]]);
 node('TIK','7 号售票厅',tail('08_land_to_gate'));path('P7','TIK','08_land_to_gate',3);
 node('BRD','天星候船区',tail('08_pay_to_landing'));
 add('TIK','BRD','foot','闸口至登船区','模型与接驳',4,[...t('08_counter_east').slice(-2),...t('08_pay_to_landing')]);
 node('FERRY','天星客舱',tail('08_salon'));add('BRD','FERRY','foot','舷梯与客舱','模型取样',3,[...t('08_boarding_brow'),...t('08_salon')]);
 node('TST','尖沙咀天星码头',[937,885,5.8]);add('FERRY','TST','ferry','天星小轮 · 中环—尖沙咀','线路推定',22,[[215,311,6],[242,393,7],[368,530,7],[650,715,7],[854,810,7]]);
 node('WEK','高铁西九龙站',[582.4,2017.2,6.58]);node('M','高铁 M 口',[514,2042,16.15]);node('L','高铁 L 口',[553,2042,16.15]);node('IGC','环球汇',[553,2064,16.15]);
 bridge('C1','M',[[246,2114,17.26],[367,2086,17.26],[440,2086,16.45],[496,2060,15.24]]);bridge('M','L',[]);bridge('L','IGC',[]);
 bridge('L','WEK',[[584.8,2042,14.7],[585.39,2037.4,14.7],[585.39,2020.8,5.13],[584.8,2017.2,5.13]]);
 node('AUS','柯士甸 K9',tail('02_K9_Entry'));jump('WEK','AUS',[[582.4,1977,6.58],[591,1952,6.6],[630,1938,6.6],[745,1948,6.6],...t('02_K9_Entry')]);
 const Y=72/Math.hypot(1,.395),X=.395*Y,K=[[-120,0,-22,.29,-.003],[-42,300,-23,.21,-.0037],[50,970,-25,.265,0],[290-X,1500-Y,-22,.395,0],[290,1500,-22,.395,0],[290+X,1500+Y,-22,.395,0],[483,2060,-22,.31,0]];
 function tube(i,j){const r=[];
 for(let l=i;l<j;l++){const a=K[l],b=K[l+1],h=b[1]-a[1],n=Math.ceil(h/14);
 for(let k=0;k<=n;k++){
  if(k===0&&l!==i)continue;
  const u=k/n,inter=(m,g)=>{const w=(b[m]-a[m])/h,v=3*w-2*a[g]-b[g],z=a[g]+b[g]-2*w;return [a[m]+h*u*(a[g]+u*(v+u*z)),a[g]+u*(2*v+3*u*z)]};
  const [x,dx]=inter(0,3),[z]=inter(2,4),y=a[1]+u*h,d=2.56/Math.hypot(1,dx);
  if(y>1&&y<2059)r.push([x+d,y-d*dx,z+.19]);
 }}return r}
 const s=tube(0,4),n=tube(4,6);
 node('BS','海底线 · 香港端',s[0]);node('B9','B9 玻璃管段',n[0]);node('BN','海底线 · 九龙端',n.at(-1));node('OBS','B9 观察室',[273.057,1504.359,-21.67]);
 add('BS','B9','sub','2077 海底线南段','模型轴线旁视',39,s);add('B9','BN','sub','2077 海底线北段','模型轴线旁视',32,n);
 jump('M','BN',[[483,2060,16.15]],8);jump('BS','HOK',[[-120,0,-9],[-114,-48,-4]],7);jump('B9','OBS',[],4);
 node('AIR','西九空港',head('03_Apron'));node('SW','上环信德',[-729,353,38]);
 jump('ICC','AIR',[[32,2027,22],[-28,2000,128],[-133,2011,293],[-149,2098,293]],23);
 add('AIR','SW','heli','2077 直升机 · 西九—上环','新增航线',61,[[-143,2103,302],[-228,2014,335],[-378,1790,345],[-590,1340,272],[-750,840,178],[-745,525,96],[-730,400,64]]);
 jump('SW','P7',[[-740,453,55],[-565,488,76],[-217,420,80],[130,324,86],[168,162,52]],29);
 node('WHK','西隧 · 西九龙',[-264.386,1776.805,6.55]);node('WHS','西隧 · 西营盘',[-1640.318,468.54,5.65]);jump('ICC','WHK',[[15,2004,7],[-113,1932,7]]);
 function western(ids){
  const p=ids.flatMap((id,i)=>R.find(r=>r.id===id).p.slice(i?1:0).map(q=>q.slice(0,2)));
  const s=[0];for(let i=1;i<p.length;i++)s.push(s.at(-1)+len(p[i],p[i-1]));
  const pts=[];
  for(let i=1;i<p.length;i++){
   const a=p[i-1],b=p[i],l=s[i]-s[i-1],n=Math.ceil(l/19);
   for(let k=i===1?0:1;k<=n;k++){
    const t=k/n,d=s[i-1]+l*t,r=Math.min(1,d/675,(s.at(-1)-d)/675);
    pts.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,5.65+.9*Math.max(0,Math.min(1,(a[1]+(b[1]-a[1])*t-1440)/250))-30.5*r*r*(3-2*r)]);
   }
  }return pts
 }
 const wh=(a,b,ids)=>add(a,b,'road','西区海底隧道','OSM 轴线 · 标高推定',36,western(ids),false);
 wh('WHK','WHS',[1195057122,30343323,492202660]);wh('WHS','WHK',[681882530,1195057123,681882521]);
 jump('WHS','SW',[[-1310,526,12],[-956,430,17]],20);
 node('CEN','中环缆车站',head('05.Central.dock'));node('MID','半山缆车站',head('05.MidLevels.dock'));
 jump('HOK','CEN',[[-159,-84,15],[-201,-197,36],...t('05.Central.street'),...t('05.Central.well'),...t('05.Central.upper').slice(0,1)],15);
 for(const u of [true,false])add(u?'CEN':'MID',u?'MID':'CEN','cable',u?'半山线上行':'半山线下行','模型伴飞',19,t(u?'05.up_line_clearance':'05.down_line_clearance').map(([x,y,z])=>[x,y,z+5]),false);
 node('F2','国金二期',tail('04.upper_E2_F2'));node('E2','交易广场',head('04.upper_E2_F2'));path('E2','F2','04.upper_E2_F2',7);jump('HOK','F2',[[11.953,29.869,10.65],[11.953,29.869,113.44]]);
 node('LIFT','西九天梯',head('01_ExpressWell'));node('SKY','空中商街',tail('01_ExitSky'));node('L09','09 线月台',tail('01_P09Street'));
 jump('M','LIFT',[[500.1,2113.6,6.58],[500.1,2135,6.58]]);add('LIFT','SKY','lift','西九天梯','模型与接驳',20,[...t('01_ExpressWell'),...t('01_ExitSky')]);path('SKY','L09','01_P09Street',8);
 node('SQ','皇后像广场',head('06_Descending'));node('SQB','地下月台',tail('06_Descending'));path('SQ','SQB','06_Descending');jump('HOK','SQ',[[-20,-113,5.65],[7,-208,6.4]]);
 node('ADM','金钟力宝中心',head('07.lippo.street1'));node('ADM40','金钟空中站',tail('07.lippo.sky1'));jump('SQ','ADM',[[201,-417,7],[380,-554,9]]);add('ADM','ADM40','lift','力宝换乘','模型与接驳',14,[...t('07.lippo.street1'),...t('07.lippo.well1'),...t('07.lippo.sky1')]);
 node('SEA','海上市场',tail('09_fish_hall'));jump('WHS','SEA',[...t('09_fish_hall')]);
 return {nodes:nn,edges};
}
export function directions(net,a,b,via=[]){
 const {nodes:nn,edges}=net;
 function leg(a,b){
  if(!Object.hasOwn(nn,a)||!Object.hasOwn(nn,b))throw Error('unknown stop');const q=new Set(Object.keys(nn)),dist={[a]:0},prev={};
  while(q.size){let u;for(const k of q)if(dist[k]!==undefined&&(!u||dist[k]<dist[u]))u=k;
   if(!u)throw Error('disconnected network');if(u===b)break;q.delete(u);
   for(const e of edges)if(e.a===u&&q.has(e.b)){const d=dist[u]+e.distance+(e.mode==='link'?30:0);if(!(dist[e.b]<=d)){dist[e.b]=d;prev[e.b]=e}}
  }
  const r=[];for(let k=b;k!==a;k=prev[k].a)r.unshift(prev[k]);return r
 }
 const stops=[a,...via,b];return stops.slice(1).flatMap((to,i)=>leg(stops[i],to))
}
