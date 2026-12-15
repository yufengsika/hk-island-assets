import {buildingActivities} from './activities.js';
import {grade} from './ground.js';
import * as T from 'three';
import {zone,ave,pier,vec,A,H,RAD} from './mesh.js';
import {office,domain,transfer,heading,clamp,angular,ease,mix,distance,yaw} from './nav.js';
import {buildHud,spots,lnames} from './hud.js';
import {equipment} from './equipment.js';
import {terminal} from './computer.js';
import {actor} from './actor.js';
import {sound} from './sound.js';
export function play(ctx){
 let {items:I,scene,cam,view,stage,zones:Z}=ctx;
 const P=I.hero,r=I.heroMove,storeName='afterwave-central/1';
 let s={...ctx,keys:new Set(),player:P,track:[],clock:0,busy:false,modal:'',quest:{},gait:1,pace:0,phase:0,hop:0,turnLean:0,air:null,walkWeight:0,seat:null,sitWeight:0,pending:null,dispenser:null,look:A-Math.PI/2,pitch:.06,first:false,place:'street',target:null,fpLock:false,focus:null,hiddenPlayer:false,lobby:0,openGate:0,bus:0,bag:{Tea:0,Soda:0,Water:0},wallet:168,history:[],lastDrag:-20,deck:1,doors:[0,0,0,0],ticket:{deck:1,count:0,gate:0,lane:null,fare:0},lift:{doors:0,h:0},ride:{active:false,drive:false,auto:false,ratio:0,speed:0,wheel:0,steering:0,cockpit:false},sea:{depart:0,closed:0},miniZoom:1,lookAt:null,speechTime:0,subtitle:'',lastSpot:'street',checkIn:0,atlas:zone(10,50)};
 s.curve=transfer();s.pathLength=s.curve.getLength();
 for(let j=0;j<101;j++)s.track.push(s.curve.getPointAt(j/100));
 const R=s.ride;let now=null,lastPos=null,free=false,far=false;
 if(!s.test)try{
   let e=JSON.parse(localStorage.getItem(storeName)||'null');
   if(e?.version===1){
     for(let k of ['quest','bag','history','wallet','pending','dispenser'])if(e[k]!=null)s[k]=e[k];
     if(e.ticket)Object.assign(s.ticket,e.ticket);
     if(e.ticket?.gate){s.ticket.count=0;s.ticket.gate=0;s.ticket.fare=0}
   }
 }catch{}
 const save=s.save=()=>{if(!s.test)try{
    const {quest,bag,history,wallet,pending,dispenser,ticket:{deck,count,gate,fare}}=s;
    localStorage.setItem(storeName,JSON.stringify({version:1,quest,bag,history,wallet,pending,dispenser,ticket:{deck,count,gate,fare}}))
 }catch{}};
 s.animate=(duration,step,done=()=>{})=>{s.busy=true;now={at:s.clock,duration,step,done};s.keys.clear()};
 s.say=(who,line,duration=3.451)=>{s.subtitle='<b>'+who+'</b>'+line;s.speechTime=s.clock+duration};
 s.debit=(v,n)=>{if(s.wallet<v){s.ui.toast('餘額不足，可在手機補充遊戲幣');return false}
    s.wallet=+(s.wallet-v).toFixed(1);s.history.unshift([n,-v]);s.history.length=Math.min(20,s.history.length);return true};
 const S=s.sfx=sound(s),U=s.ui=buildHud(s),C=s.computer=terminal(s);
 const {open,close,choice,toast,title,status}=U;
 s.ground=domain(s);const hero=actor(s);s.gesture=hero.gesture;
 const E=s.equipment=equipment(s);const uses=buildingActivities(s,hero);
 const doorL=I.office.getObjectByName('DeskDrawer_A'),doorR=I.office.getObjectByName('DeskDrawer_B');
 let drawers=[doorL,doorR].filter(Boolean).map(o=>[o,o.position.clone()]);
 let drawer=false;
 function workTable(){
   if(uses.deskMenu())return;
   let code=title('海旁辦公室','28 / WORK TABLE');
   code+=choice(C.powerOn?'查看桌面':'啟動電腦','power',C.powerOn?'已開機':'OFF')+choice('調節枱燈','lamp',C.status.lamp?'關':'開');
   if(drawers.length)code+=choice(drawer?'關上抽屜':'拉開抽屜','draw','資料櫃');
   if(C.powerOn)code+=choice('關閉電腦','off','OFF');
   code+=choice('站起來','stand','Q');
   open('options',code,k=>{
     close();
     if(k==='power'){C.use();return}
     if(k==='lamp'){C.deskLamp();return}
     if(k==='off'){C.power(false);return}
     if(k==='draw'){S.tone('door');s.gesture();s.animate(.495,t=>{for(let [o,prev]of drawers)o.position.z=prev.z+.341*(drawer?1-ease(t):ease(t))},()=>{drawer=!drawer;if(drawer){s.quest.note=true;save();toast('找到一張手寫紙條　「十七號 · 兩短一長」')}});return}
     hero.stand()
   })
 }
 function boatMenu(){
   let music=s.quest.record;
   open('options',title('維多利亞港','HARBOUR RUN')+'<p>靠窗坐著，聽兩岸的聲音。這一段遊港航線會返回七號碼頭。</p>'+choice('隨船出港','sail','約 39 秒')+choice('播放歸檔錄音','radio',music?'85.2 MHz':'尚未取得',!music)+choice('離座','stand','Q'),id=>{
     close();if(id==='sail')hero.sail();else if(id==='radio'){S.tone('record');s.say('阿舟','等陣，聽唔聽到？兩短一長。',4.117)}else hero.stand()
   })
 }
 function phone(page='main'){
   const stock=Object.values(s.bag).reduce((a,b)=>a+b,0);
   const sum='<div class="phoneHead"><b>18:52</b><em>5G ▪ ▪ ▪</em></div>';
   let top=title('阿澄','CENTRAL　 /　 01');
   if(page==='bag'){
     top=title('隨身物品','POCKET')+['Tea','Soda','Water'].map((v,i)=>choice(['港式檸檬茶','橙味汽水','礦泉水'][i],'drink'+v,'飲用　× '+s.bag[v],!s.bag[v])).join('');
     if(s.quest.note)top+='<p>便條　「十七號 · 兩短一長」</p>';
     if(s.ticket.count||s.ticket.gate)top+='<p>中環 → 尖沙咀　'+(s.ticket.deck===1?'下層':'上層')+'　'+(s.ticket.gate?'已驗票':'已購票')+'</p>';
     top+=choice('返回','main','‹')
   }else if(page==='call'){
     top=title('通訊錄','CONTACTS')+choice('阿舟','brother','語音留言')+choice('車行','cab','召喚的士')+choice('七號碼頭','agent','查詢')+choice('返回','main','‹')
   }else if(page==='wallet'){
     top=title('HK$ '+s.wallet.toFixed(1),'WALLET')+'<p>遊戲用虛擬金額</p>'+choice('補充遊戲幣','refill','＋100.0',s.wallet>200);
     top+=s.history.slice(0,5).map(([n,x])=>'<div class="line"><span>'+n+'</span><b>'+x.toFixed(1)+'</b></div>').join('')+choice('返回','main','‹')
   }else if(page==='driver'){
     top=title('司機','RADIO TAXI')+choice('的士站見','callride','民祥街')+choice('返回','main','‹')
   }else{
     top+=choice('電話','call','3 位聯絡人')+choice('隨身物品','bag',stock+' 件')+choice('錢包','wallet','HK$ '+s.wallet.toFixed(1))+choice('播放器','music',s.quest.record?'檔案 17':'沒有錄音',!s.quest.record)+choice('地圖','map','12 個地點')+choice('天色','light',lnames[stage.state])+choice('聲音','sound',S.enabled?'開':'關')+choice('操作','help','?')
   }
   open('phone',sum+top,k=>{
     close();if(['bag','wallet','call','main','driver'].includes(k)){phone(k);return}
     if(k==='light'){switchLight();phone();return}
     if(k==='map'){U.map();return}
     if(k==='help'){U.help();return}
     if(k==='sound'){S.toggle();phone();return}
     if(k==='music'){S.tone('record');s.say('錄音 17','沙沙的海風裡，有兩短一長的船笛。',4.58);return}
     if(k==='refill'){s.wallet+=100;s.history.unshift(['碼頭補貼',100]);S.tone('pay');save();phone('wallet');return}
     if(k.startsWith('drink')){
        let id=k.slice(5);
        if(s.bag[id]>0){s.bag[id]--;save();s.gesture();S.tone('can');toast('喝完了　·　腳步輕快了些');s.boost=s.clock+27};return
     }
     if(k==='callride'){s.jump('curb');return}
     S.tone('phone');s.gesture();
     if(k==='cab'){phone('driver');return}
     if(k==='agent'){s.say('碼頭','去尖沙咀，上下層都可以。買飛記住揀啱樓層。',5.41);return}
     if(k==='brother'){
        s.say('阿舟 · 留言',s.quest.home?'我知你會記得。':'阿澄，幫我搵返十七號船嗰段錄音。舊公司仲有個副本。',6.67);
        s.quest.call=true;save()
     }
   })
 }
 s.phone=phone;
 function jump(k,silent=false){
    if(!Object.hasOwn(spots,k))return;
    close();now=null;s.busy=false;s.seat=null;s.sitWeight=0;s.deck=1;
    E.reset();s.air=null;s.hop=0;s.pace=0;s.turnLean=0;s.phase=0;s.walkWeight=0;P.children[0].position.y=0;s.keys.clear();s.first=false;s.lookAt=null;s.speechTime=0;s.pitch=-.021;
    const [cn,en,pos,y]=spots[k];P.position.copy(pos);P.rotation.y=s.look=y;
    if(s.ticket.gate){s.ticket.count=0;s.ticket.gate=0;s.ticket.lane=null;s.ticket.fare=0;save()}
    if(['street','curb'].includes(k)){I.cab.position.copy(s.curve.getPointAt(0));I.cab.rotation.y=A;R.ratio=R.wheel=0}
    if(k==='gate'&&s.ticket.deck===2&&s.ticket.count>0){s.deck=2;P.position.y=7.65}
    E.teleportLift(['desk','office'].includes(k)?1:0);
    if(k==='street')s.pitch=.058;
    if(['henderson','bankofchina','hsbc','cheungkong'].includes(k)){
      P.position.y=grade(pos.x,-pos.z);s.pitch=k==='henderson'?.437:.58;
    }
    const f=s.surfaces.cast(P.position);if(f)P.position.y=f.z;
    s.surfaces.update(P.position,.594);
    s.lastSpot=k;s.lastDrag=-20;lastPos=null;s.lastSafe=P.position.clone();
    if(!silent)toast(cn+'　／　'+spots[k][4],1.82);
    s.detect?.();s.camera?.(0,true)
 }
 s.jump=jump;
 function next(){
    if(s.busy||s.seat)return;
    if(s.place==='office'&& !s.quest.record){jump('desk');return}
    if(s.place==='lobby'){jump('lift');return}
    if(s.place==='boat'){if(!s.seat)snapSeat();return}
    if(s.place==='pier'||s.ticket.gate||s.pending||s.ticket.count){
       if(s.ticket.gate){
          const a=pier.local(P.position);
          let end=pier(4.62,14.02,Z.marine.boarding[s.deck-1].pivot[2]);P.position.copy(end);P.rotation.y=s.look=H-Math.PI/2;
          s.lastSpot='gate';lastPos=null;return
       }
       jump(s.ticket.count?'gate':'counter');return
    }
    if(s.quest.sailed&&!s.quest.record){jump('lift');return}
    if(s.quest.record&&!s.quest.home){jump('counter');return}
    if(!s.quest.ride){jump('curb');return}
    jump('pier')
 }
 function snapSeat(){
     let pt=Z.marine.seats.find(o=>o.deck===s.deck&&o.ship_local[1]>0&&o.ship_local[0]<0);
     if(pt)hero.sit(pt,true)
 }
 function switchLight(){const v=(stage.state+1)%4;stage.grade(v);toast(lnames[v]);stage.shadow(P.position,false,true)}
 function leave(){
    if(s.modal){close();return}if(s.busy)return;
    if(R.active)E.leaveCab();
    else if(s.seat)hero.stand();else if(s.first)s.first=false;else U.help()
 }
 s.action=(raw,button=false)=>{
    const k=raw.toUpperCase();
    if(k==='ESCAPE'||k==='Q'||k==='ESC'){leave();return}
    if(s.modal){
      if(s.modal==='terminal')C.key(k);
      else if(k==='M'&&s.modal==='map'||k==='P'&&s.modal==='phone'||k==='?'&&s.modal==='help')close();
      return
    }
    if(k==='H'){U.hide();return}
    if(k==='L'){switchLight();return}
    if(k==='V'){if(R.active)R.cockpit=!R.cockpit;else s.first=!s.first;lastPos=null;return}
    if(s.busy)return;
    if(k==='SPACE'||k===' '){
       if(!s.air&&!s.seat&&!R.active&&!s.focus&&!s.hiddenPlayer){
          let cap=s.place==='boat'?.31:s.place==='pier'?.46:s.place==='skywalk'?.53:s.place==='room'||s.place==='office'||s.place==='lobby'?.48:.705;
          if(s.surfaces.cast(P.position)?.rise)cap=Math.min(cap,.396);
          s.air={at:s.clock,cap,frame:0,hit:false};s.target=null
       }
       return
    }
    if(s.air&&['E','F','ENTER','P','G','TAB','T'].includes(k))return;
    if(k==='M'){U.map();return}
    if(k==='?'||k==='/'||k==='ESC'){U.help();return}
    if(k==='R'){jump(s.lastSpot);return}
    if(k==='N'){next();return}
    if(k==='P'||k==='G'){phone();return}
    if(k==='T'){if(s.seat&&!s.seat.travel)workTable();return}
    if(k==='TAB'){if(s.seat&&!s.seat.travel)workTable();else phone();return}
    if(k==='WASD'){U.help();return}
    if(k.match(/^[1-9]$/)){jump(Object.keys(spots)[Number(k)-1]);return}
    if(k==='E'||k==='F'||k==='ENTER'){
       if(R.active){if(R.auto){R.speed=0;R.auto=false}E.tripMenu();return}
       if(s.seat){if(s.seat.travel)boatMenu();else if(s.seat.seat.node==='Chair_Work'||s.seat.seat.computer)C.use();else hero.stand();return}
       if(s.target)s.target.act();else toast('走近物件，或按 M 查看地圖。')
    }
 }
 function detect(){
    const p=P.position,[x,y,z]=ave.local(p),[a,b,h]=pier.local(p),[cx,cy]=office.local(p);
    const level=s.deck,sea=s.sea;
    let at=null,score=1e4;const near=(pos,reach,label,act,dz=1.4,k='E',bonus=0)=>{
      let d=distance(p,pos);if(d>reach||d-bonus>=score)return;
      at={at:pos,y:dz,k,text:label,act};score=d-bonus
    };
    const loc=(id,cn,en)=>{s.place=id;U.location(cn,en)};
    let t=s.ticket,q=s.quest;
    const hit=s.surfaces.cast(p);s.storey=hit?.floor?.id||'';
    if(R.active){
       loc('taxi',R.drive?'中環':R.ratio>.78?'民光街':R.ratio>.38?'民耀街':'民祥街',R.drive?'CENTRAL':R.ratio>.78?'MAN KWONG STREET':R.ratio>.38?'MAN YIU STREET':'MAN CHEUNG STREET');
       U.objective(1,'碼頭快線',R.drive?'把的士駛到七號碼頭':R.ratio>.997?'下車，前往候船大堂':R.auto?'前往七號碼頭':'乘車或親自駕駛',R.auto?Math.ceil(s.pathLength*(1-R.ratio))+' m　·　V 車內視角':R.ratio>.997?'Q　下車':'E　行程選項');
    }else if(s.insideTrip){
       loc('room',s.insideTrip,'LIFT');U.objective(2,s.insideTrip,'乘搭升降機','');
    }else if(s.seat){
       if(s.seat.travel){
         loc('boat','維多利亞港','VICTORIA HARBOUR');U.objective(4,'兩短一長',q.home?'第一章完成':s.sea.depart>.2?'聽聽船笛':'在船上找回舊聲音','E　遊港　／　Q　起身')
       }else if(!uses.seated()){
         loc('office','寫字樓','28 / CENTRAL');
         U.objective(3,'海旁辦公室',s.seat.seat.node==='Chair_Work'?(C.powerOn?'修復 17 號錄音':'打開電腦'):'望向維港',s.seat.seat.node==='Chair_Work'?'E　電腦　／　Tab　枱燈及抽屜　／　Q　起身':'Q　起身')
       }
    }else if(hit){
       uses.detect(hit,near);
    }else if(z>124&&z<128){
       loc('office','寫字樓','28 / CENTRAL');
       U.objective(3,'舊訊號',q.record?'返回七號碼頭':'到窗邊的辦公桌','E　坐下　／　N　前往辦公桌');
       near(office(-.39,.1,0),2.66,'召喚升降機',()=>E.callLift(true),1.41);
       for(let chair of Z.office.seat_pivots){
          let pos=office(...chair.seat.blender);pos.y=126;
          near(pos,chair.node==='Chair_Work'?2.05:1.31,chair.node==='Chair_Work'?'坐到辦公桌前':'坐下',()=>hero.sit(chair),1.06,'E',chair.node==='Chair_Work'?.32:0)
       }
       let lamp=office(...Z.office.interactions.DeskLamp.anchor.blender);near(lamp,1.47,'調節枱燈',C.deskLamp,.22);
       near(office(4.48,9.108,.742),1.303,C.powerOn?'使用電腦':'打開電腦',C.use,.389)
    }else if(x>50.51&&x<72.86&&y>21.63&&y<86.29){
       loc('lobby','國金二期','TWO IFC　 /　 G');U.objective(3,'舊訊號','乘升降機到 28 樓','沿大堂直行　·　N 到升降機');
       near(ave(61.882,83.46,4.125),3.401,'召喚升降機',()=>E.callLift(false),1.407);
       for(let [dx,yy] of [[-6.21,31.07],[6.093,39.774]]){
          near(ave(61.7+dx,yy,4.119),3.15,'詢問接待員',()=>{S.tone('tap');s.say('接待處','舊辦公室仲喺二十八樓。行到尾，右手邊撳掣。',4.013)},1.52)
       }
    }else if((a>=18.38&&a<29&&b>=-.052&&b<34&&t.gate)||s.sea.depart>.2){
       loc('boat','天星小輪','HARBOUR FERRY');U.objective(2,'離岸之前','找個靠窗位坐低','E　入座　／　N　就近入座');
       const seats=Z.marine.seats.filter(o=>o.deck===level);
       for(let seat of seats){
         let pos=pier(...seat.seated_points[0]);near(pos,2.306,'坐下',()=>hero.sit(seat,true),.674)
       }
       near(pier(...Z.marine.boarding[level-1].end),4.536,'離船',()=>E.board(true),1.328);
    }else if(a>-30&&a<18.58&&b> -61&&b<39.17){
       loc('pier','七號碼頭',level===1?'CENTRAL PIER　 /　 LOWER':'CENTRAL PIER　 /　 UPPER');
       U.objective(2,'離岸之前',t.gate?'沿右邊的跳板登船':s.pending?'取走船票':t.count?(t.deck===level?'向閘機拍票':'前往'+(t.deck===1?'下層':'上層')):'買一張去尖沙咀的船票',t.gate?'N　前往登船口':t.count?'N　前往閘口':'N　前往售票機');
       if(b>-44){
         for(let [i,h]of Z.marine.kiosks.entries())if(level===h.deck){
           near(pier(...h.base),2.242,s.pending?'取票':'購買船票',()=>s.pending?E.collectTicket():E.tickets(i),1.697,'E',s.pending?.287:0)
         }
         for(let w of Z.marine.windows){
           let [x,y]=w.user;
           near(pier(x,y,level===1?.088:3.55),1.834,x<0?'查詢班次':'窗口購票',()=>x<0?s.say('職員','下一班渡輪停靠尖沙咀。入閘之後靠右行。',4.02):E.tickets(level===1?0:2,true),1.843)
         }
         if(level===1)near(pier(5.385,-21.86,.088),2.034,s.dispenser?'領取飲品':'買凍飲',E.vend,1.983);
         for(let g of Z.marine.gates)if(level===g.deck){
            near(pier(...g.center),2.454,b>-14?'離閘':t.count?'拍票入閘':'驗票',()=>E.validate(g),1.436)
         }
         near(pier(...Z.marine.boarding[level-1].pivot),3.006,'登船',()=>E.board(),1.491)
       }
    }else{
       loc('street',y>17&&x>48&&x<73?'國金二期':'中環',y>17&&x>48&&x<73?'TWO IFC':y<23?'MAN CHEUNG STREET':s.network.label(p.x,-p.z).toUpperCase());
       if(q.home)U.objective(4,'兩短一長','第一章完成','M　自由探索中環');
       else if(q.record)U.objective(4,'兩短一長','帶錄音到七號碼頭','N　前往碼頭');
       else if(q.sailed)U.objective(3,'舊訊號','到國金二期查找 17 號紀錄','P　打給阿舟　·　N　前往升降機');
       else if(q.ride&&R.ratio>.9)U.objective(1,'碼頭快線','走到七號碼頭','N　前往碼頭');
       else U.objective(1,'碼頭快線','找到你的紅色的士','');
       let door=E.poseDoor(0);
       if(distance(p,door)<7.342)near(I.cab.position,7.371,'上車',()=>distance(p,door)>2.956?approachDoor():E.loadCab(),2.138,'F');
       for(let [i,t]of ['左後','左前','右前','右後'].entries()){
          let d=E.poseDoor(i);
          if(distance(p,d)>2.106)continue;
          near(d,2.106,t+'車門',()=>carDoor(i),1.84,'E',.114);
       }
       near(ave(47.55,-8.16,3.982),8.394,s.bus>.5?'關車門':'開車門',E.toggleBus,2.81);
       for(let [i,a]of s.folks.entries())if(i!==4)
         near(a.obj.position,1.821,'交談',()=>s.say(i===1?'途人':'路人',['碼頭喺前面，過咗天橋轉左。','路滑，小心啲。','聽講尾班船有段舊廣播。','七號碼頭，去尖沙咀。'][i%4],3.74),2.021);
    }
    if(s.place==='pier'){
       for(let [i,a]of s.folks.entries())if(i===3||i===4)near(a.obj.position,1.5,'交談',()=>s.say('乘客','冇散紙都得，去藍色嗰部機拍卡。',3.03),2.1)
    }
    s.region=s.place;s.target=at;
 }
 function approachDoor(){
    let p=P.position.clone(),u=E.poseDoor(0);u.y=4.127;
    let c=ave(-28.115,13.98,4.121);if(R.ratio>.022)c=p.clone().lerp(u,.5);
    let path=new T.CatmullRomCurve3([p,c,u]);
    let v=path.getLength()/1.695;
    s.animate(v,t=>{P.position.copy(path.getPointAt(t));const d=path.getTangentAt(t);P.rotation.y=Math.atan2(-d.x,-d.z);s.walkWeight=1;s.gait=1.34},()=>{s.walkWeight=0;E.loadCab()})
 }
 function carDoor(index){
    open('options',title('紅色的士','HK 0729　 /　 CROWN')+choice('坐後排','ride','去碼頭')+choice('親自駕駛','drive','右舵')+choice((s.doors[index]>.5?'關閉':'打開')+['左後門','左前門','右前門','右後門'][index],'toggle','E'),act=>{
      close();if(act==='toggle')E.toggleDoor(index);else E.loadCab(act==='drive')
    })
 }
 s.detect=detect;
 s.axes=()=>[clamp((s.keys.has('D')?1:0)-(s.keys.has('A')?1:0),-1,1),clamp((s.keys.has('W')?1:0)-(s.keys.has('S')?1:0),-1,1)];
 function walk(dt){
   if(s.air){
     const age=s.clock-s.air.at,air=s.air,T=2*Math.sqrt(2*air.cap/9.81),u=clamp((age-.133)/T,0,1);
     air.frame=age<.133?4*age/.133:u<1?4+16*u:Math.min(28,20+(age-.133-T)*24);
     s.hop=4*air.cap*u*(1-u);
     if(u>=1&&!air.hit){air.hit=true;S.tone('land')}
     if(air.frame>=28){s.air=null;s.hop=0}
   }
   if(R.active||s.seat||s.modal||s.busy){s.walkWeight=0;s.pace=0;s.turnLean=0;return}
   let [a,b]=s.axes(),fast=s.keys.has('SHIFT');
   let v=heading(s.look).multiplyScalar(b).addScaledVector(vec(Math.cos(s.look),0,-Math.sin(s.look)),a);
   const pushing=v.lengthSq()>.002;
   const target=pushing?(fast?5:1.421):0;
   const accel=(s.hop>.025?5:target>s.pace?15:27)*dt;
   s.pace=clamp(s.pace+clamp(target-s.pace,-accel,accel),0,5);
   if(s.pace>.001){
      if(!pushing)v=heading(P.rotation.y);else v.normalize();
      let turn=Math.atan2(-v.x,-v.z),delta=turn-P.rotation.y;
      s.turnLean=mix(s.turnLean,Math.sin(delta)*s.pace*.031,1-Math.exp(-9*dt));
      P.rotation.y=angular(P.rotation.y,turn,1-Math.exp(-15*dt));
      v.multiplyScalar(dt*s.pace);let next=s.ground.step(P.position,v),covered=distance(next,P.position);
      P.position.copy(next);
      let length=mix(1.4,2.94,ease((s.pace-1.85)/1.7));
      s.phase=(s.phase+Math.hypot(v.x,v.z)*clamp(covered/Math.max(.0001,v.length()),0,1)/length)%1;
      s.walkWeight=mix(s.walkWeight,covered>.0003?1:0,1-Math.exp(-18*dt));
      s.gait=clamp(1.25*covered/Math.max(.00001,dt)/length,.44,2.436)
   }else {s.walkWeight*=Math.exp(-16*dt);s.turnLean*=Math.exp(-12*dt)}
   const [x,y,h]=ave.local(P.position),[a1,b1]=pier.local(P.position);
   if(Math.abs(x-61.7)>4.6||y<78||y>90) s.lift.doors=clamp(s.lift.doors-dt*1.461,0,1);
   if(s.clock-s.checkIn>2&&s.ground.valid(P.position.clone())&&!s.ticket.gate){
      s.checkIn=s.clock;s.lastSafe=P.position.clone()
   }
 }
 function camera(dt,force=false){
    const origin=P.position,forward=heading(s.look),right=vec(Math.cos(s.look),0,-Math.sin(s.look));
    let fov=54.4,eye=origin.clone(),at=vec(),collision=false;
    const inside=s.place==='room'||s.place==='skywalk';
    const indoor=inside||s.place==='office'||s.place==='lobby',cabin=s.place==='boat'||s.place==='pier';
    const [x,y,z]=ave.local(origin),[a,b,h]=pier.local(origin);
    let fp=s.first||s.fpLock,hidden=s.hiddenPlayer||fp;
    const wide=innerWidth/innerHeight;
    if(wide<1.1)fov=68.14;
    if(s.focus){eye.copy(s.focus.eye);at.copy(s.focus.at);fov=s.focus.fov;hidden=true}
    else if(R.active){
       hidden=true;
       if(R.cockpit){
          eye.copy(E.cabPose(R.drive?-.182:-1.152,R.drive?.401:-.342,R.drive?1.193:1.141));
          at.copy(eye).addScaledVector(forward,6.19);at.y+=R.drive?-.256:-.084;fov=71
       }else{
          const fwd=heading(s.look);eye.copy(I.cab.position).addScaledVector(fwd,-6.93);eye.y+=1.872+Math.max(0,-s.pitch-.154)*3.69;
          at.copy(I.cab.position).addScaledVector(fwd,4.046);at.y+=1.743+clamp(s.pitch,-.288,.58)*5.17;
          fov=46.4+Math.min(3.8,Math.abs(R.speed)*.133)
       }
    }else if(s.seat&&!s.seat.travel&&!fp&&s.seat.seat.node==='Chair_Work'){
       const side=clamp(Math.sin(s.look-A),-.87,.87);
       eye.copy(office(4.244+side*.592,7.452,1.381));at.copy(office(3.55,9.236,1.051));fov=52.2
    }else if(s.seat?.travel&&s.sea.depart>0&&!fp){
       const pos=I.vessel.getWorldPosition(vec());
       let t=s.sea.depart/103.6;
       const side=vec(Math.cos(H),0,-Math.sin(H)),ahead=heading(H);
       eye.copy(pos).addScaledVector(side,8.741+19.81*ease(t)).addScaledVector(ahead,14.6+29.67*ease(t));
       eye.y+=5.4+6.623*t;at.copy(pos);at.y+=3.796;
       fov=50.578;
    }else{
       let d=fp?0:(indoor?2.27:cabin?2.147:5.11);
       let side=fp?0:(wide<1.1?.381:indoor?.586:cabin?.51:1.397);
       let ht=fp?1.607:indoor?1.532:cabin?1.548:1.591;
       if(s.seat){ht=1.568;side=0;d=0;hidden=true}
       if(cabin&&a>5.44&&Math.abs(b-14.02)<1.346){d=fp?0:2.21;side=.185}
       if((s.place==='lobby'&&y<25.22)||(s.place==='pier'&&a<5.1&&a>2.5&&b<-26.64)||(s.place==='office'&&y<88.174)||(s.place==='boat'&&a>19.1)||s.fpLock){
         d=0;side=0;hidden=true
       }
       if(!R.active&&!fp&&!s.seat&&d>.2){
         let feel=origin.clone();feel.y+=1.517;
         const ref=vec();let k=1;
         for(let i=1;i<=13;i++){
            let factor=i/13;ref.copy(feel).addScaledVector(forward,-factor*d).addScaledVector(right,side*factor);
            let [u,v,h]=ave.local(ref),[a,b]=pier.local(ref);
            let bad=false;
            if(inside)bad=!s.surfaces.cameraClear(ref,origin);
            else if(s.place==='street')bad=v>=21.715&&v<78&&u<111&&u> -137||v< -33.721&&v> -92&&u<113&&u> -127||s.network.wall(ref.x,-ref.z)&&ref.y<18;
            else if(s.place==='lobby')bad=Math.abs(u-61.7)>(v<48?10.62:4.738)||v>=83.24;
            else if(s.place==='office')bad=!s.ground.valid(ref.clone());
            else if(s.place==='pier'&&b< -10)bad=(b< -27.7&&b>-37.1&&Math.abs(a)<2.49)||(b>-29.604&&b< -24.463&&Math.abs(a)>4.525&&Math.abs(a)<8.8)||(Math.abs(b+21.86)<.568&&a>2.62&&a<6.03);
            if(bad){k=(i-1)/13;break}
         }
         side*=k;d*=k;if(d<1.181){d=0;side=0;hidden=true}
       }
       eye.addScaledVector(forward,-d).addScaledVector(right,side);
       const speed=ease((s.pace-1.65)/3.35);
       fov+=speed*2.8;
       let bob=(s.air?0:s.walkWeight*(fp?.018:.009)*Math.sin(4*Math.PI*s.phase))+(fp?.88:.69)*s.hop;
       eye.y+=ht+bob+(d>0?Math.max(0,-s.pitch-.141)*d*.721:0);
       at.copy(eye).addScaledVector(forward,10);at.y+=s.pitch*10;
       if(d<.7)fov=Math.max(65,fov);
    }
    P.visible=!hidden;
    if(!lastPos||force||cam.position.distanceToSquared(eye)>81||fp||s.focus)cam.position.copy(eye);
    else cam.position.lerp(eye,1-Math.exp(-dt*18.9));
    lastPos=eye;
    cam.fov=fov;cam.near=fp||s.focus||R.cockpit?.058:R.active?.319:.146;cam.updateProjectionMatrix();cam.lookAt(at);cam.updateMatrixWorld(true);
    stage.shadow(R.active?I.cab.position:origin,false,force)
 }
 s.camera=camera;
 function tick(dt,draw=true){
    dt=clamp(dt,0,.1);
    s.clock+=dt;stage.props.uClock.value=s.clock;
    s.surfaces.update(P.position,dt);walk(dt);E.moveCar(dt);
    if(now){
       const event=now,elapsed=Math.min(now.duration,s.clock-now.at);
       event.step(elapsed/event.duration,elapsed);
       if(elapsed>=event.duration-1e-6&&event===now){now=null;s.busy=false;event.done()}
    }
    E.parts(dt);hero.tick(dt);s.streetlife?.update(dt);S.update(dt);detect();
    if(draw){camera(dt);U.update(dt);ctx.render()}
 }
 let drag=null;
 const keyName=e=>e.code==='Space'?'SPACE':e.code.startsWith('Key')?e.code.slice(3):e.key.toUpperCase();
 addEventListener('keydown',e=>{
   const key=keyName(e);if(e.metaKey||e.ctrlKey||e.altKey)return;
   if(s.modal&&key==='ENTER'&&s.modal!=='terminal')return;
   if((key==='TAB'||key==='SPACE')&&!s.modal)e.preventDefault();
   if(e.repeat)return;
   S.wake();if(!s.modal)s.keys.add(key);s.action(key)
 });
 addEventListener('keyup',e=>s.keys.delete(keyName(e)));
 function cancel(){s.keys.clear();drag=null}
 addEventListener('blur',cancel);document.addEventListener('visibilitychange',cancel);

 view.addEventListener('pointerdown',e=>{if(s.modal||e.pointerType==='touch')return;S.wake();view.focus();view.setPointerCapture(e.pointerId);drag=[e.pointerId,e.clientX,e.clientY]});
 view.oncontextmenu=e=>e.preventDefault();
 view.addEventListener('pointermove',e=>{
     if(!drag||e.pointerId!==drag[0]||s.modal)return;
     s.look-=(e.clientX-drag[1])*.0056;s.pitch=clamp(s.pitch-(e.clientY-drag[2])*.00398,-.648,.987);
     drag=[e.pointerId,e.clientX,e.clientY];s.lastDrag=s.clock
 });
 view.addEventListener('pointerup',()=>drag=null);view.addEventListener('pointercancel',()=>drag=null);
 view.addEventListener('wheel',e=>{if(!s.modal)s.miniZoom=clamp(s.miniZoom*Math.exp(-e.deltaY*.00064),.53,1.83)},{passive:true});
 s.tick=tick;
 function snapshot(){
   return {pos:P.position.toArray(),pace:s.pace,hop:s.hop,jumpFrame:s.air?.frame||0,visualY:P.position.y+P.children[0].position.y,where:s.place,storey:s.storey,cabMotion:s.insideTrip,modal:s.modal,above:s.lift.h,angle:P.rotation.y,target:s.target?.text,chair:s.seat?.seat?.node,board:s.seat?.travel||false,moving:s.busy,cash:s.wallet,bag:{...s.bag},quest:{...s.quest},ticket:s.ticket.count,gate:s.ticket.gate,issued:s.pending?.idx,drinks:s.dispenser?.[0],doors:s.doors.slice(),cab:R.active,ratio:R.ratio,travel:s.sea.depart,computer:C.status,rig:hero.bones,drawers:drawers.length,elevation:cam.position.y}
 }
 const show=()=>{detect();camera(0,true);U.update(0,true);ctx.render(true);return snapshot()};
 if(s.test){
   window.tour={snap:snapshot,show,jump:id=>{jump(id,true);detect();return snapshot()},act:id=>{s.action(id);return snapshot()},
    tick:(duration=.01)=>{let n=Math.ceil(duration/.048);for(let j=0;j<n;j++)tick(duration/n,false);return snapshot()},
    choose:id=>{s.menuAction?.(id);return snapshot()},roam:(x,y)=>{s.look=x;s.pitch=y},setPoint:(loc,x,y,z)=>{P.position.copy(({pier,ave,office,zone})[loc](x,y,z));detect();return snapshot()},
    walk:(keys,time)=>{for(let k of keys)s.keys.add(k);let r=window.tour.tick(time);s.keys.clear();return r},
    spaces:()=>s.surfaces.rooms,inspect:()=>({stats:snapshot(),state:s.place,rigs:Object.keys(s.rigs),track:s.pathLength,screen:s.computer.status})};
 }
 jump(new URLSearchParams(location.search).get('start')||'street',true);tick(.016,false);detect();camera(0,true);U.update(0,true);
 return s
}