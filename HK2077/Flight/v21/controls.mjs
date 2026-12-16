import * as T from 'three';
const clamp=T.MathUtils.clamp,rad=Math.PI/180;
export const hot=[
 ['01.ICC_Outline','环球贸易广场','ICC · WEST KOWLOON',36],
 ['01.ICC_Mall','圆方 · 西翼','ELEMENTS · WEST',2],
 ['01.WK09_HarbourStreet','西九空中街','HARBOUR STREET · +329',4],
 ['01.WK09_ThroughDoor','09 线 · 车厢','LINE 09 · WEST KOWLOON',2],
 ['02.AustinPavement','柯士甸道','AUSTIN ROAD',5],
 ['03.AirTaxi','西九空港','VICTORIA AIR',6],
 ['08e.P7_Ticket_Hall','中环 7 号码头','CENTRAL · PIER 7',2],
 ['04.Exchange.Crossing','中环高空连廊','CENTRAL · EX32',4],
 ['06.Statue_Square.Atrium','皇后像广场','STATUE SQUARE',4],
 ['01.WK09_South','西九龙全景','WEST KOWLOON · 2077',48],
 ['01.IGC_Overview','环球汇 · 四塔','IGC · WEST KOWLOON',15],
 ['01.IGC_Garden','环球汇 · 平台','IGC · TERRACE',4],
 ['01.Elements_East','圆方 · 东翼','ELEMENTS · EAST',2],
 ['01.Elements_Oculus','圆方 · 中庭','ELEMENTS · ATRIUM',2],
 ['01.Elements_Entry','圆方 · 东门','ELEMENTS · ENTRY',3],
 ['01.ICC_Street','圆方 · 街口','ELEMENTS · ENTRY',3],
 ['01.ICC_Reception','ICC 大堂','ICC · RECEPTION',2],
 ['01.ICC_DragonTail','ICC 龙尾','ICC · DRAGON TAIL',5],
 ['01.WK09_BingSutt','西九冰室','BING SUTT',2],
 ['01.WK09_Diagonal','承重塔与斜拉索','SKY DISTRICT',30],
 ['02.Austin_Crown','红的士','AUSTIN ROAD · CROWN',3],
 ['04.F2.140m.Lobby','国金二期','TWO IFC',3],
 ['05.Central.45F','半山缆车','MID-LEVELS',7],
 ['07.Queensway.40F','金钟空中站','QUEENSWAY',4],
 ['08b.Ferry','天星小轮','STAR FERRY',6],
 ['09c.Harbour_Diner','海上餐厅','WESTERN HARBOUR',2],
 ['10.B9_Observation','海底观景廊','HARBOUR TUNNEL · B9',2]
];
export function controls(canvas,cam,manifest,root,active){
 const $=k=>root.getElementById(k);
 const cm=manifest.cameras,p=new T.Vector3(),aim=new T.Vector3(),f=new T.Vector3(),r=new T.Vector3(),up=new T.Vector3(0,1,0);
 const v=new T.Vector3(),d=new T.Vector3(),keys=new Set(),menu=$('menu');
 let yaw=0,pitch=0,speed=36,third=true,spawn=hot[0][0],actor,toastT,hudT=0,stats=false,grab=null,number=0,windowed=false;
 let index=0,cameraPosition=new T.Vector3(),loaded=false;
 const resetKeys=()=>{keys.clear();v.set(0,0,0);grab=null};
 function announce(s,ms=2140){$('toast').hidden=false;$('toast').textContent=s;clearTimeout(toastT);toastT=setTimeout(()=>{$('toast').hidden=true},ms)}
 function orient(){
   f.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch));
   r.set(Math.cos(yaw),0,Math.sin(yaw));
 }
 function label(c){
   const match=hot.find(a=>a[0]===c[0]);
   $('place').textContent=match?match[1]:c[0].replace(/^[0-9a-z]+\./,'').replace(/[_.]/g,' ');
   $('sub').textContent=match?match[2]:'HONG KONG · '+c[0].slice(0,2);
 }
 function jump(n){
   const c=cm.find(a=>a[0]===n)||cm.find(a=>a[0]===hot[0][0]);if(!c)throw Error('ICC 起点未找到');
   resetKeys();spawn=c[0];index=cm.indexOf(c);p.fromArray(c,1);aim.fromArray(c,4).sub(p).normalize();
   yaw=Math.atan2(aim.x,-aim.z);pitch=Math.asin(aim.y);speed=hot.find(a=>a[0]===spawn)?.[3]??(c[2]>400?28:4);
   orient();label(c);if(menu.open)menu.close();canvas.focus();hudT=-1;
 }
 function restore(){
  const nums=location.hash.slice(1).split(',').map(Number);
  if(nums.length!==7||!nums.every(Number.isFinite))return false;
  p.set(clamp(nums[0],-3900,4200),clamp(nums[1],-105,1650),clamp(nums[2],-3800,2440));
  yaw=nums[3];pitch=clamp(nums[4],-1.54,1.54);speed=clamp(nums[5],.6,140);third=nums[6]!==0;
  orient();hudT=-1;return true;
 }
 function enter(from,direction,initial){
   resetKeys();$('osd').hidden=false;$('toast').hidden=true;hudT=-1;speed=11;
   p.copy(from);aim.copy(direction).normalize();
   yaw=Math.atan2(aim.x,-aim.z);pitch=Math.asin(aim.y);orient();third=true;
   spawn='Origin';
   const o=[spawn,...p.toArray(),...p.clone().add(direction).toArray(),78];
   const ix=cm.findIndex(k=>k[0]===spawn);if(ix<0)cm.push(o);else cm[ix]=o;
   $('place').textContent='中环';$('sub').textContent='CENTRAL · FREE FLIGHT';
   if(initial==='icc')jump(hot[0][0]);else if(initial==='restore')restore();
   canvas.focus();
 }
 function leave(){resetKeys();if(menu.open)menu.close();unlocked();$('osd').hidden=true;}
 const unlocked=()=>{if(document.pointerLockElement)document.exitPointerLock()};
 function browse(which){
   unlocked();resetKeys();$('share').hidden=true;
   for(const t of ['all','manual','places'])$(t).setAttribute('aria-current',String(which===t));
   $('controls').hidden=which!=='manual';const list=$('list');list.hidden=which==='manual';list.replaceChildren();
   const entries=which==='all'?cm.map(c=>[c[0],hot.find(d=>d[0]===c[0])?.[1]||c[0].replace(/_/g,' ')]):hot;
   for(let [i,[id,title]] of entries.entries()){
    const c=cm.find(a=>a[0]===id);if(!c)continue;
    const btn=document.createElement('button');btn.dataset.at=id;
    if(id===spawn)btn.className='active';
    const serial=document.createElement('i'),name=document.createElement('strong'),elev=document.createElement('span');
    serial.textContent=which!=='all'?(i<10?(i+1)%10:'·'):String(i+1).padStart(2,'0');
    name.textContent=title;elev.textContent=Math.round(c[2])+' m';
    btn.append(serial,name,elev);btn.onclick=()=>jump(id);list.append(btn);
   }
   if(!menu.open)menu.showModal();list.scrollTop=0;
 }
 for(const t of ['all','manual','places'])$(t).onclick=()=>browse(t);
 $('go').onclick=()=>browse('places');$('info').onclick=()=>browse('manual');
 $('close').onclick=()=>menu.close();menu.onclose=()=>canvas.focus();
 $('copy').onclick=async()=>{
  const link=new URL(location.href);
  link.hash=[p.x,p.y,p.z,yaw,pitch,speed,Number(third)].map(x=>+x.toFixed(5)).join(',');
  try{await navigator.clipboard.writeText(link.href);menu.close();announce('已复制当前坐标和视角')}
  catch{$('share').hidden=false;$('share').value=link.href;$('share').select()}
 };
 function wheel(dir){speed=clamp(speed*(dir>0?1.45:1/1.45),.6,140);announce('巡航　'+speed.toFixed(1)+' m/s',940)}
 const k=(...args)=>args.some(s=>keys.has(s)),shift=()=>k('ShiftLeft','ShiftRight');
 function onKey(e){if(!active())return;
   if(e.metaKey||e.altKey||e.ctrlKey||e.code==='Tab')return;
   const z=e.code;
   if(menu.open){if(z==='KeyM'){e.preventDefault();menu.close()}return}
   if(!/^(Digit[0-9]|Key[WASDQECZVMRHF]|F3|Arrow(Left|Right|Up|Down)|Space|Slash|Minus|Equal|ShiftLeft|ShiftRight)$/.test(z))return;
   e.preventDefault();if(e.repeat)return;keys.add(z);
   if(z==='KeyM'||z==='Slash')browse(z==='KeyM'?'places':'manual');
   if(z==='F3'){$('perf').hidden=stats;stats=!stats}
   if(z==='KeyH')$('osd').hidden=!$('osd').hidden;
   if(z==='KeyR')jump(e.shiftKey?hot[0][0]:spawn);
   if(z==='KeyV'){third=!third;announce(third?(actor?'第三人称':'角色载入中，可先自由飞行'):'第一人称')}
   if(z==='KeyF'){try{(document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()).catch(()=>{})}catch{}}
   if(z==='Equal'||z==='Minus')wheel(z==='Equal'?1:-1);
   if(z.startsWith('Digit'))jump(hot[(Number(z.slice(-1))+9)%10][0]);
 }
 window.addEventListener('keydown',onKey);window.addEventListener('keyup',e=>keys.delete(e.code));
 window.addEventListener('blur',resetKeys);document.addEventListener('visibilitychange',resetKeys);
 canvas.addEventListener('wheel',e=>{if(!active())return;e.preventDefault();if(e.deltaY)wheel(-e.deltaY)},{passive:false});
 canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onpointerdown=e=>{if(!active())return;if(document.pointerLockElement||e.pointerType==='touch')return;canvas.focus();grab=[e.clientX,e.clientY,0];canvas.setPointerCapture(e.pointerId)};
 document.onpointermove=e=>{if(!active())return;
  if(menu.open)return;
  let x,y;
  if(document.pointerLockElement===canvas){x=e.movementX;y=e.movementY}
  else if(grab){x=e.clientX-grab[0];y=e.clientY-grab[1];grab[0]=e.clientX;grab[1]=e.clientY;grab[2]+=Math.abs(x)+Math.abs(y)}
  else return;
  yaw+=clamp(x,-390,390)*.00265;pitch=clamp(pitch-clamp(y,-390,390)*.00265,-1.54,1.54);
 };
 canvas.onpointerup=e=>{if(!active())return;
   if(grab&&grab[2]<4&&canvas.requestPointerLock){
     try{const req=canvas.requestPointerLock();req?.catch(()=>announce('当前窗口可拖动环视'))}catch{}
   }
   grab=null;
 };
 canvas.onpointercancel=()=>grab=null;document.onpointerlockchange=()=>{grab=null;resetKeys()};
 function tick(dt,t,fps,renderer){
   dt=Math.min(dt,.085);
   const x=+k('KeyD')-k('KeyA'),y=+k('Space','KeyE')-k('KeyQ','KeyC'),z=+k('KeyW')-k('KeyS');
   yaw+=(+k('ArrowRight')-k('ArrowLeft'))*dt*1.53;
   pitch=clamp(pitch+(+k('ArrowUp')-k('ArrowDown'))*dt*1.33,-1.55,1.55);orient();
   const top=k('KeyZ')?1.4:shift()?Math.min(350,speed*5.6):speed;
   d.copy(f).multiplyScalar(z).addScaledVector(r,x).addScaledVector(up,y).normalize().multiplyScalar(top);
   if(!d.lengthSq())v.set(0,0,0);else v.lerp(d,1-Math.exp(-dt*16.2));
   if(!menu.open)p.addScaledVector(v,dt);
   p.set(clamp(p.x,-3900,4200),clamp(p.y,-105,1650),clamp(p.z,-3800,2440));
   const fp=!third||!actor;
   actor?.pose(p,yaw,dt,t,z,x,y,!fp);
   cam.position.copy(p);
   if(!fp){
    const boom=speed<8?2.72:3.64;
    cam.position.addScaledVector(f,-boom).addScaledVector(r,.42).addScaledVector(up,.15);
    cam.lookAt(aim.copy(p).addScaledVector(f,boom*2.55).addScaledVector(r,.48).addScaledVector(up,-.96));
   }else cam.lookAt(aim.copy(p).add(f));
   if(t>hudT){
    hudT=t+.085;
    const angle=(Math.round(yaw/rad)%360+360)%360;
    $('bearing').textContent=['N','NE','E','SE','S','SW','W','NW'][Math.round(angle/45)%8]+'  '+String(angle).padStart(3,'0')+'°';
    $('ruler').style.backgroundPositionX=(-angle*1.4+94)+'px';
    $('alt').textContent=p.y.toFixed(1);$('speed').textContent=v.length().toFixed(1);
    $('mode').textContent=(fp?'第一人称':'第三人称')+'　'+(k('KeyZ')?'慢飞':shift()?'加速':'巡航')+' '+top.toFixed(top<10?1:0);
    $('bar').style.width=100*Math.sqrt(top/350)+'%';
    if(stats)$('perf').textContent='E '+(834450+p.x).toFixed(2)+'   N '+(816250-p.z).toFixed(2)+'   mPD '+p.y.toFixed(2)+'\n'+fps.toFixed(1)+' fps   '+renderer.info.render.calls+' draws   '+renderer.info.render.triangles.toLocaleString()+' tris\n'+spawn;
   }
 }
 return {tick,jump,p,enter,leave,ready(o){actor=o},get actor(){return actor},get view(){return {pt:p.toArray(),yaw,pitch,third,spawn,speed,rig:!!actor,shown:!!actor?.root.visible,bones:actor?.bones}},announce};
}
