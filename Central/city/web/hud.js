import {zone,ave,pier,vec,A,H} from './mesh.js';
import {office,transfer,yaw,mix,clamp,distance,heading} from './nav.js';
const $=id=>document.getElementById(id), svg=path=>'<svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+path+'</svg>';
const images={
 phone:svg('<rect x="6" y="2.2" width="12" height="19.6" rx="2.6"/><path d="M10.5 18.8h3"/>'),
 loc:svg('<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15M15 6v15"/>'),
 help:svg('<circle cx="12" cy="12" r="9.5"/><path d="M9.1 9a3 3 0 0 1 5.9.3c0 2.4-3 2.3-3 4.3m0 3.1v.12"/>'),
 close:svg('<path d="M5 5l14 14M5 19L19 5"/>'),
 wave:svg('<path d="M2 8q3-3 5 0t5 0t5 0t5 0M2 14q3-3 5 0t5 0t5 0t5 0M8 4l4-2 4 2"/>'),
 place:svg('<path d="M3 3l18 8-7 3-3 7L3 3z"/>'),
 eye:svg('<path d="M1 12 Q12 -4 23 12 Q12 28 1 12Z"/><circle cx="12" cy="12" r="4"/>'),
 boot:svg('<path d="M15 4a9 9 0 1 1-6 0M12 1v10"/>')
};
const tip=(key,t)=>'<button type="button" data-key="'+key+'"><kbd>'+key+'</kbd>'+t+'</button>';
export const spots={
 street:['民祥街','MAN CHEUNG STREET',ave(-31,11.98,3.984),A-Math.PI/2,'走到紅色的士旁'],
 curb:['的士站','TAXI STAND',ave(-25.76,13.956,4.124),A-2.47,'左後門'],
 lobby:['國金大堂','CONCOURSE',ave(61.66,18.233,4.125),A,'穿過自動門'],
 lift:['升降機大堂','LIFT LOBBY',ave(62.03,81.435,4.128),A,'乘升降機上樓'],
 office:['寫字樓','28 / CENTRAL',office(0,1.182,.01),A,'靠近窗邊辦公桌'],
 desk:['辦公桌','28 / WINDOW SEAT',office(3.56,7.162,.01),A,'坐下開機'],
 pier:['七號碼頭','CENTRAL PIER 7',pier(4.12,-43.845,.091),H,'進入候船室'],
 counter:['售票大堂','CONCOURSE',pier(3.13,-24.067,.088),H,'自助售票機'],
 vendor:['飲品機','PIER KIOSK',pier(5.51,-23.481,.088),H,'自動售賣機'],
 gate:['入閘口','LOWER DECK',pier(.02,-15.529,.088),H,'拍卡入閘'],
 stairs:['上層入口','UPPER DECK',pier(1.113,-37.587,.088),H,'由樓梯往上層'],
 henderson:['美利道','THE HENDERSON',zone(175.843,-460.749,5.2),-2.203,'遮打花園向東'],
 bankofchina:['中銀大廈','BANK OF CHINA TOWER',zone(242.91,-574.061,5.1),2.862,'金鐘道向南'],
 hsbc:['滙豐總行','QUEEN’S ROAD CENTRAL',zone(92.883,-499.619,4.2),2.122,'德輔道中向西'],
 cheungkong:['長江集團中心二期','CHEUNG KONG CENTER II',zone(247.393,-476.082,5.2),-1.27,'遮打道向東'],
 bus:['巴士站','HONG KONG STATION',ave(47.55,-8.98,3.982),A+Math.PI/2,'巴士上落客'],
 mall:['國金商場','IFC MALL',ave(91.303,-50.25,4.115),A,'香港站 G　往商場 L1'],
 gallery:['國金中庭','IFC ATRIUM',ave(-7.138,51.423,9.88),A+Math.PI/2,'L1　扶手電梯'],
 malllift:['商場升降機','IFC LIFT',ave(-104.38,31.198,9.88),A,'L1　往平台花園'],
 oneifc:['國金一期','ONE IFC',zone(-216.075,-20.059,3.963),.661,'港景街正門'],
 exchange:['交易廣場','EXCHANGE SQUARE',zone(-83.5955,-121.8949,4.117),2.57465,'巴士總站登樓'],
 station:['香港站','HONG KONG STATION',zone(-191.8302,15.15886,4.115),A+Math.PI,'地面步行入口'],
 bridge:['民祥街西橋','WEST WALK',ave(-102.43,-10.,9.875),A-.053,'直通國金與香港站'],
 terrace:['民耀街','MAN YIU STREET',ave(148.01,151.828,4.115),A+Math.PI/2,'沿天橋往碼頭'],
 finance:['金融街','FINANCE STREET',zone(-156.955,139.135,3.938),-1.995,'西翼天橋樓梯'],
};
export const lnames=['雨後斜陽','晴天','微雨','藍調'];
export function routeLine(s){
 let p=s.player.position,[x,y,z]=ave.local(p),[a,b]=pier.local(p);
 if(s.place==='boat')return [p,pier(22.56,20.07,-1.81)];
 if(s.place==='pier'){
    let dest=s.ticket.gate?[pier(0,14.02,.088),pier(22.56,14.02,-1.81)]:s.ticket.count?[pier(0,-14,.088)]:[pier(3.208,-21.86,.088)];
    return [p,...dest];
 }
 if(s.place==='office')return [p,office(3.55,7.34,.06)];
 if(s.place==='lobby')return [p,ave(61.7,82,4.1)];
 if(s.place==='taxi')return [s.items.cab.position,...s.track.filter((_,i)=>i/100>s.ride.ratio)];
 if(s.quest.ride&&s.ride.ratio>.96)return [p,pier(4.12,-43,.091)];
 return [p,s.items.cab.position,...s.track.slice(1)]
}
function canvas2(node){
 let c=node.getContext('2d',{alpha:false});
 let w=0,h=0;
 return (s,larger=false)=>{
   let nw=Math.round(node.clientWidth*Math.min(2,devicePixelRatio)),nh=Math.round(node.clientHeight*Math.min(2,devicePixelRatio));
   if(!nw||!nh)return;
   if(nw!==w||nh!==h){node.width=w=nw;node.height=h=nh}
   let p=s.ride.active?s.items.cab.position:s.player.position,view=larger?s.atlas:vec(p.x,0,p.z);
   const inside=s.place==='room'||s.place==='skywalk';
   const pixel=w/node.clientWidth,scale=larger?Math.min(w/701,h/506)*s.zoom:Math.min(w/282,h/185)*s.miniZoom*(inside?(s.place==='room'?3.65:1.673):1.);
   const theta=larger?0:s.look;
   c.setTransform(1,0,0,1,0,0);c.fillStyle='#1c3841';c.fillRect(0,0,w,h);
   c.translate(w/2,h*(larger?.5:.615));c.scale(scale,scale);c.rotate(theta);c.translate(-view.x,-view.z);c.lineJoin='round';c.lineCap='round';
   const path=pts=>{c.moveTo(pts[0][0],-pts[0][1]);for(let j=1;j<pts.length;j++)c.lineTo(pts[j][0],-pts[j][1])};
   c.fillStyle='#26373c';
   c.beginPath();for(const [id,polys]of s.zones.coast)for(const r of polys){path(r);c.closePath()}
   c.fill('evenodd');
   const dist=Math.hypot(w,h)/scale*.862;
   let minx=view.x-dist,maxx=view.x+dist,miny=-view.z-dist,maxy=-view.z+dist;
   let show=([x,y])=>x>=minx&&x<=maxx&&y>=miny&&y<=maxy;
   c.beginPath();c.fillStyle='#37484a';
   for(let [name,low,high,pts]of s.zones.footprints)if(pts.some(show)){path(pts);c.closePath()}
   c.fill();
   for(let high of [false,true]){
    let selected=s.zones.roads.filter(([type,w,g,n,ps])=>(g>1)===high&&ps.some(show)&&(larger?w>2.2:w>1.5));
    for(let outline of [true,false]){
      for(const [k,w,g,n,ps] of selected){
       c.beginPath();path(ps);
       c.lineWidth=(w*(w<3?.426:.811)+(outline?1.23:0));
       c.strokeStyle=outline?'#16252a':g>1?'#9da5a0':w>4?'#819092':'#4d6264';c.stroke()
      }
    }
   }
   function line(pts,col,l){c.beginPath();for(let [i,v]of pts.entries())i?c.lineTo(v.x,v.z):c.moveTo(v.x,v.z);c.lineWidth=l;c.strokeStyle=col;c.stroke()}
   for(let v of [-26.3,-6.91,6.62,16.624])line([ave(-135,v),ave(113,v)],v===16.624?'#4e6263':'#849392',v===16.624?2.11:v===-26.3?7.24:10.894);
   line([pier(0,-40),pier(0,38)],'#63787b',23.42);line([pier(0,-40),pier(0,38)],'#2f4144',20.66);
   // Draw the same level footprint, lift stops and stair bearings that drive the avatar.
   if(inside||larger){
      const floorZ=p.y;
      c.save();
      for(const room of Object.values(s.surfaces?.rooms||{})){
         for(const f of room.floors||[]){
            if(Math.abs(f.z-floorZ)>.55)continue;
            c.fillStyle='#52726f';c.strokeStyle='#9db7ae';c.lineWidth=.191;
            for(const poly of f.areas){
               if(!larger&&!poly[0].some(show)&&!inside)continue;
               c.beginPath();for(const r of poly){path(r);c.closePath()}
               c.fill('evenodd');c.stroke()
            }
            if(scale/pixel>1.5){
               c.fillStyle='#203738';
               for(const poly of f.blocks||[]){
                 if(!poly[0].some(show))continue;
                 c.beginPath();for(const r of poly){path(r);c.closePath()}c.fill('evenodd')
               }
            }
         }
         for(const t of room.slopes||[]){
            if(floorZ<Math.min(t.from[2],t.to[2])-.51||floorZ>Math.max(t.from[2],t.to[2])+.51)continue;
            line([zone(...t.from),zone(...t.to)],'#f2c96a',Math.max(t.width*.69,1.12*pixel/scale));
         }
         for(const l of room.lifts||[])for(const t of l.stops){
            if(Math.abs(floorZ-t.at[2])>.67)continue;
            const side=3.58*pixel/scale;
            c.fillStyle='#aef1d4';c.fillRect(t.at[0]-side,-t.at[1]-side,2*side,2*side)
         }
      }
      c.restore()
   }
   let way=inside?[]:larger?[...s.track,pier(4,-50,.1),pier(3,-35,.1),pier(3.2,-22,.1),pier(0,-16),pier(0,14),pier(22,14)]:routeLine(s);
   line(way,'#273432',(larger?5.9:5.4)*pixel/scale);
   line(way,'#ffbb42',(larger?3.15:2.97)*pixel/scale);
   function tag(v,label,size,pin){
     c.save();c.translate(v.x,v.z);c.rotate(-theta);c.scale(pixel/scale,pixel/scale);
     c.textAlign='center';c.font='700 '+size+'px Arial, Harbour, sans-serif';c.lineWidth=3;c.strokeStyle='#1a3036';c.fillStyle='#e6ecea';
     if(pin){c.beginPath();c.arc(0,0,5.54,0,6.29);c.stroke();c.fillStyle='#ffe9a5';c.fill();c.fillStyle='#f9eeca'}
     if(label){c.strokeText(label,0,pin?-11:0);c.fillText(label,0,pin?-11:0)}
     c.restore()
   }
   if(larger){
     for(const key of ['henderson','bankofchina','hsbc','cheungkong'])tag(spots[key][2],spots[key][0],11,true);
     tag(ave(61.7,69),'國際金融中心',13,true);tag(ave(-79,-83),'香港站',13,false);tag(pier(-29,14),'七號碼頭',14,true);
     tag(zone(-127,239),'維 多 利 亞 港',15,false);tag(zone(136,-55),'中環',17,false);tag(s.items.cab.position,'的士',12,true);
   }else{tag(s.items.cab.position,'',8,true);tag(pier(3.208,-21.86),'',8,true);tag(ave(61.7,23.4),'',8,true)}
   c.translate(p.x,p.z);c.rotate(-(s.ride.active?s.items.cab.rotation.y-Math.PI/2:s.look));
   c.scale(pixel/scale,pixel/scale);c.beginPath();c.moveTo(0,-10.5);c.lineTo(-7,7.1);c.lineTo(0,4.02);c.lineTo(7,7.1);c.closePath();
   c.lineWidth=2.5;c.strokeStyle='#111e24';c.stroke();c.fillStyle='#fff';c.fill()
 }
}
export function buildHud(s){
 const root=$('hud');
 root.innerHTML=`
 <section id="explore">
 <div id="job" class="shade"><small id="chapter">第 01 程　 /　 碼頭快線</small><div id="objective"></div><p id="hint"></p></div>
 <div id="tools"><button data-key="P" aria-label="手機">${images.phone}<span>隨身電話</span></button><button data-key="M" aria-label="地圖">${images.loc}<span>地圖</span></button><button data-key="?" aria-label="操作">${images.help}<span>操作</span></button></div>
 <button id="radar" data-key="M" aria-label="開啟地圖"><canvas id="mini"></canvas><i id="north">N</i><div class="bands"><s></s><s></s><s></s></div></button>
 <div id="location" class="shade"><b id="place"></b><small id="place-en"></small></div>
 <div id="keys"></div>
 <button id="interact" data-key="E"><span id="press"></span><i></i></button>
 <div id="caption"><span></span></div><div id="telemetry"></div>
 </section>
 <section id="overlay" hidden><div id="panel"></div></section>
 <aside id="flash" hidden></aside><div id="cut"></div>
 <button id="restore" data-key="H" hidden>界面</button>
 <div id="attr"><a href="credits.html" target="_blank" rel="noopener">© 香港特區政府及相關機構　·　地政總署</a>　<a href="https://osm.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a></div>`;
 const mini=canvas2($('mini'));
 const go=$('interact'),press=$('press'),panel=$('panel'),overlay=$('overlay');
 let msg='',key='',stamp=0,full=null,prevLoc='',subt='',toastEnd=-1,hide=false;
 let p=s.player.position;
 function showToast(txt,duration=3.2){
   $('flash').innerHTML=txt;$('flash').hidden=false;toastEnd=s.clock+duration
 }
 function close(){
    if(s.modal==='terminal')s.computer.exitView();
    s.modal='';s.menuAction=null;overlay.hidden=true;panel.innerHTML='';root.classList.remove('open');s.keys.clear();full=null;document.getElementById('viewport').focus({preventScroll:true})
 }
 function modal(id,code,onClick){
   s.modal=id;s.menuAction=onClick;overlay.hidden=false;
   panel.className=id;root.classList.add('open');panel.innerHTML='<button class="x" data-key="ESC" aria-label="關閉">'+images.close+'</button>'+code;
   s.keys.clear();panel.scrollTop=0;
   const first=panel.querySelector('button[data-action]:not([disabled])');if(first)first.focus({preventScroll:true})
 }
 function status(){
   return '<small class="balance">錢包　HK$ '+s.wallet.toFixed(1)+'</small>'
 }
 function title(cn,en){return '<div class="mast"><small>'+en+'</small><h2>'+cn+'</h2></div>'}
 function choice(label,id,note='',disabled=false){
    return '<button type="button" data-action="'+id+'" '+(disabled?'disabled':'')+'><span>'+label+'</span><em>'+note+'</em></button>'
 }
 function map(){
   if(s.modal==='map'){close();return}
   s.zoom=s.place==='room'?3.11:1;s.atlas=s.place==='room'||s.place==='skywalk'?s.player.position.clone():zone(24,73);s.miniZoom=1;
   let list=['street','curb','lobby','lift','office','desk','pier','counter','vendor','gate','stairs','bus','henderson','bankofchina','hsbc','cheungkong','mall','gallery','malllift','oneifc','exchange','station','bridge','finance','terrace'];
   modal('map','<div class="atlas"><canvas id="chart"></canvas><div class="mapButtons"><button data-action="zoom">＋</button><button data-action="wide">−</button><button data-action="home">'+images.place+'</button></div><span>© OpenStreetMap contributors　/　ODbL</span></div><div class="routes">'+title('中環','HONG KONG ISLAND　 ／　 01')+'<div class="pins">'+list.map((k,i)=>choice('<i>'+String(i+1).padStart(2,'0')+'</i> '+spots[k][0],k,spots[k][4])).join('')+'</div><small>選擇地點快速前往　 /　 滾輪縮放</small></div>',act=>{
      if(['zoom','wide','home'].includes(act)){if(act==='home'){s.atlas.copy(p);s.zoom=2.11}else s.zoom=clamp(s.zoom*(act==='zoom'?1.42:1/1.42),.62,12);return}
      if(Object.hasOwn(spots,act))s.jump(act);
   });
   const node=$('chart');full=canvas2(node);full(s,true);
   node.addEventListener('wheel',ev=>{s.zoom=clamp(s.zoom*Math.exp(-ev.deltaY*.0016),.62,12);ev.preventDefault()},{passive:false});
   node.onpointerdown=ev=>{node.setPointerCapture(ev.pointerId)};
   node.onpointermove=ev=>{if(!node.hasPointerCapture(ev.pointerId))return;let t=1/Math.min(node.clientWidth/701,node.clientHeight/506)/s.zoom;s.atlas.x-=ev.movementX*t;s.atlas.z-=ev.movementY*t}
 }
 function help(){
   modal('help',title('操作','AFTERWAVE　 /　 ON FOOT')+'<dl>'+[
     ['W A S D','行走或駕駛'],['拖動  /  滑鼠','左右轉身，抬頭或低頭'],['SHIFT','跑步　5 米／秒'],['SPACE','跳躍'],['E  /  F','上車、坐下或使用面前物件'],['Q  /  ESC','起身、離開或關閉面板'],['N','按當前目標前往下一站'],['M  /  P','地圖或手機'],['V','第一身、跟隨視角'],['L','切換光照和天氣'],['H','隱藏界面，重按恢復'],['1 – 9','快速前往地圖上的地點'],['R','回到最近的安全位置']].map(([k,t])=>'<dt>'+k+'</dt><dd>'+t+'</dd>').join('')+'</dl><p>按住滑鼠拖動視角，放開後使用畫面上的按鈕。街上與大堂可自由探索。票價、班次、對白及內部設計均為劇情設定。</p><footer><a href="credits.html" target="_blank">資料及署名 ↗</a><a href="./">獨立模型 ↗</a></footer>',()=>{})
 }
 function location(a,b){
   if(a===prevLoc)return;
   prevLoc=a;$('place').textContent=a;$('place-en').textContent=b;
 }
 function objective(n,name,title,hint=''){
   let id=n+title+hint;if(id===msg)return;msg=id;
   $('chapter').textContent='第 '+('0'+n).slice(-2)+' 程　 /　 '+name;
   $('objective').innerHTML='<i></i>'+title;$('hint').textContent=hint
 }
 function update(dt=0,force=false){
   const wide=s.modal==='map';
   if(s.clock>toastEnd)$('flash').hidden=true;
   if((s.clock-stamp>.129||force||wide)&&!hide){stamp=s.clock;if(wide&&full)full(s,true);else if(!s.modal)mini(s)}
   if(s.modal||hide)return;
   let t=s.target;
   go.hidden=!t||s.busy||!!s.subtitle&&s.speechTime>s.clock;
   if(!go.hidden){
      let at=t.at.clone();at.y+=t.y??1.43;at.project(s.cam);
      let k=t.k||'E',tx='<kbd>'+k+'</kbd>'+t.text;
      if(tx!==press.innerHTML)press.innerHTML=tx;
      go.style.left=clamp(50+50*at.x,14,86)+'%';go.style.top=clamp(50-50*at.y,24,77)+'%';
      go.classList.toggle('away',at.z>1||Math.abs(at.x)>.98)
   }
   let mode=s.ride.active?'taxi':s.seat?'chair':s.place==='boat'?'boat':'walk';
   let driver=s.ride.drive;
   if(mode+driver!==key){
      key=mode+driver;
      let html=mode==='taxi'?driver?tip('WASD','駕駛')+tip('E','路線')+tip('Q','下車'):tip('E','行程')+tip('V','視角')+tip('Q','下車'):mode==='chair'?tip('E','使用')+tip('Q','起身')+(s.seat?.seat?.node==='Chair_Work'?tip('T','辦公桌'):''):tip('WASD','移動')+tip('SHIFT','跑步')+tip('空格','跳躍')+tip('E','互動')+tip('V','視角');
      $('keys').innerHTML=html+tip('N','下一站')+tip('M','地圖')
   }
   $('north').style.transform='translate('+Math.sin(s.look)*31+'px,'+(-Math.cos(s.look)*31)+'px)';
   let speech=s.speechTime>s.clock?s.subtitle:'';
   if(speech!==subt){subt=speech;$('caption').firstChild.innerHTML=speech}
   $('caption').hidden=!speech;
   $('telemetry').textContent=s.ride.active?Math.round(Math.abs(s.ride.speed)*3.6)+' KM/H · '+(s.ride.drive?'手動駕駛':'乘客'):'';
 }
 root.addEventListener('click',e=>{
    let node=e.target.closest('button');if(!node||node.disabled)return;
    s.sfx.wake();
    if(node.dataset.key)s.action(node.dataset.key,true);
    else if(node.dataset.action){s.sfx.tone('tap');s.menuAction?.(node.dataset.action)}
 });
 overlay.addEventListener('click',e=>{if(e.target===overlay)close()});
 return {open:modal,close,location,status,objective,update,map,help,choice,title,images,toast:showToast,hide(){
   hide=!hide;$('explore').hidden=hide;$('restore').hidden=!hide&&!matchMedia('(pointer:coarse)').matches?true:!hide;
   if(hide&&matchMedia('(pointer:fine)').matches)$('restore').hidden=true;root.classList.toggle('hide-ui',hide)
 },cut(k){$('cut').style.opacity=k}}
}
