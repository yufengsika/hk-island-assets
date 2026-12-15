import {grade,graded} from './ground.js';
import * as T from 'three';
import {ave,pier,zone,vec,A,H,RAD} from './mesh.js';
import {office,clamp,mix,ease,yaw,distance,angular,heading} from './nav.js';
import {spots} from './hud.js';
// All motions are measured relative to the pivots embedded in the glTF and the metre-based scene.
function actuator(root,name,axis,r){
 let o=root.getObjectByName(name);if(!o)throw Error('Missing rig '+name);
 const initial=o.rotation[axis];return f=>o.rotation[axis]=initial+f*r*RAD
}
const rest=o=>{let p=o.position.clone();return (x=0,y=0,z=0)=>o.position.set(p.x+x,p.y+y,p.z+z)};
export function equipment(s){
 const {rigs,zones:Z,items:I,player:P,ui:U,sfx:M}=s;
 const {open,close,title,status,choice,toast}=U;
 const cab=I.cab,ferry=I.vessel,marine=Z.marine,cart=I.vendor;
 let doorIndex=0,gate=null;
 const drives=['RL','FL','FR','RR'].map((v,i)=>actuator(cab,'Door_'+v,'y',[-61,-66,66,61][i]));
 const gates=marine.gates.map(g=>g.hinges.map(k=>actuator(I.pier,k.node,'y',k.swing_deg)));
 const boarding=marine.vessel_doors.filter(o=>o.side==='port').flatMap(g=>g.hinges.map(k=>actuator(I.pier,k.node,'y',-k.swing_deg)));
 const tread=['FL','FR','RL','RR'].map(n=>actuator(cab,'Wheel_'+n,'z',-180/Math.PI/.311));
 const steer=actuator(cab,'Steering_Wheel','z',-181);
 const busDoors=[];for(let d of ['Board','Exit'])for(let i of [1,2]){
   let name='B_'+d+'_leaf_'+i;
   if(I.bus.getObjectByName(name))busDoors.push(actuator(I.bus,name,'y',i===1?-86:86))
 }
 const slide=Object.fromEntries(Object.entries(rigs).map(([n,o])=>[n,rest(o)]));
 const drop={};for(let kind of ['Tea','Soda','Water']){
    drop[kind]=[rest(cart.getObjectByName('Vend_Out_'+kind)),rest(cart.getObjectByName('Vend_Button_'+kind))]
 }
 const flap=actuator(cart,'Vend_Flap','x',-102);
 const paper=marine.kiosks.map(k=>{let el=I.pier.getObjectByName(k.ticket_node);return el?rest(el):null});
 let lift=s.lift,lobbyLast=0,boat=S=>S,callAt=0;
 const mark=(n,yes,dt,duration=.53)=>s[n]=clamp(s[n]+(yes?1:-1)*dt/duration,0,1);
 function parts(dt){
   const [x,y,z]=ave.local(P.position),[a,b]=pier.local(P.position);
   let closeBy=Math.abs(x-61.7)<2.96&&Math.abs(y-21.744)<3.39&&z<10.374;
   if(closeBy)lobbyLast=s.clock+1.036;
   let door=mark('lobby',closeBy||s.clock<lobbyLast,dt,.575);
   const g=ease(lift.doors),dz=lift.h*(126-4.115);
   for(const [n,h] of [['L',-1],['R',1]]){
     const shift=(k,d,z=0)=>slide[k+n](h*d*Math.cos(A),z,-h*d*Math.sin(A));
     shift('lobbyGlass',ease(door)*1.381);
     shift('ground',lift.h<.002?.714*g:0);
     shift('upper',lift.h>.998?.714*g:0);
     shift('carG',lift.h<.002?.714*g:0,dz);
     shift('carU',lift.h>.998?.714*g:0,dz)
   }
   slide.cab(0,dz,0);
   for(let i=0;i<drives.length;i++)drives[i](ease(s.doors[i]));
   for(let f of busDoors)f(ease(s.bus));
   for(let i=0;i<gates.length;i++)for(const t of gates[i])t(i===gate?ease(s.openGate):0);
   const {ride,sea}=s;
   for(let t of tread)t(ride.wheel);
   steer(ride.steering);
   ferry.position.copy(I.vesselRest);
   let rate=s.clock,delta=.043*Math.sin(rate*1.25)+.011*Math.cos(rate*.41);
   ferry.position.y+=delta;ferry.position.x+=.023*Math.sin(rate*1.08);
   ferry.rotation.z=.00655*Math.sin(rate*1.354);
   ferry.rotation.x=.00334*Math.sin(.981*rate);
   for(let arm of boarding)arm(sea.closed);
   if(sea.depart>0){
     ferry.position.z-=sea.depart;ferry.position.x+=3.24*Math.min(1,sea.depart/42);
     for(let a of [1,2]){let m=I.pier.getObjectByName('P7_D'+a+'_Brow_Hinge');if(m)m.visible=sea.depart<.46}
   }
   if(s.openGate>0&&!s.busy&&s.ticket.lane&&Math.abs(b+14)>2.8)s.openGate=Math.max(0,s.openGate-dt*1.53);
 }
 const r=s.ride;
 function cabPose(seat=-.938,side=-.394,up=.04){return vec(seat,up,side).applyQuaternion(cab.quaternion).add(cab.position)}
 function poseDoor(index){return cabPose(index===1||index===2?-.13:-1.046,index>1?1.438:-1.458,.011)}
 function loadCab(asDriver=false){
   if(r.active)return;
   close();const index=asDriver?2:0;
   const from=P.position.clone(),left=poseDoor(index),dest=cabPose(asDriver?-.144:-1.121,asDriver?.403:-.41,.04);
   const rot=P.rotation.y;
   M.tone('door');s.gesture();s.manualLook=false;s.look=cab.rotation.y-Math.PI*.5;
   s.animate(1.94,t=>{
      s.doors[index]=clamp((t-.158)*3.021,0,1)-clamp((t-.771)*4.372,0,1);
      P.position.lerpVectors(from,left,ease(t/.362));
      P.rotation.y=angular(rot,yaw(left,dest),ease(t/.33));
      if(t>.362){
         const f=ease((t-.362)/.426);
         P.position.lerpVectors(left,dest,f);P.position.y-=Math.sin(f*Math.PI)*.298;
         P.rotation.y=angular(yaw(left,dest),s.look,f)
      }
      s.walkWeight=t<.34?.49:0;
      s.hiddenPlayer=t>.588
   },()=>{
     r.active=true;r.drive=asDriver;r.speed=0;r.auto=false;r.cockpit=false;s.hiddenPlayer=true;I.driver.visible=!asDriver;
     M.tone('shut');s.walkWeight=0;s.subtitle='';s.look=cab.rotation.y-Math.PI/2;
     if(!asDriver)tripMenu();else toast('W 加速　S 剎車及倒車　A D 轉向　Q 下車',4.5)
   })
 }
 function tripMenu(){
   let before=r.ratio<.991;
   let p=title('紅的　·　HK 0729','METER　 /　 FOR HIRE')+status()+'<p>「老地方，去七號碼頭？」</p>';
   if(before)p+=choice('去七號碼頭','pier','經民耀街　·　$ 29',s.wallet<29&&!s.quest.ride);
   else p+=choice('回民祥街','return','回到的士站');
   p+=choice(r.drive?'換到後座':'親自駕駛','drive',r.drive?'乘車':'W A S D')+choice('開關左後門','toggle',s.doors[0]>.5?'關門':'開門')+choice('下車','leave','Q');
   open('fare',p,k=>{
     if(k==='leave'){leaveCab();return}
     if(k==='toggle'){toggleDoor(0,true);return}
     if(k==='return'){s.jump('curb');return}
     if(k==='drive'){close();r.auto=false;r.drive=!r.drive;r.speed=0;s.doors.fill(0);I.driver.visible=!r.drive;return}
     if(k==='pier'){
       if(r.drive&&distance(cab.position,s.track[Math.round(r.ratio*100)])>8){toast('請先返回民祥街上車點');return}
       if(!s.quest.ride&&!s.debit(29,'的士 · 七號碼頭'))return;
       close();s.quest.ride=true;r.drive=false;I.driver.visible=true;
       s.doors.fill(0);r.auto=true;r.cockpit=false;M.tone('start');s.say('司機','坐穩，轉個彎就見到海。',3);
     }
   })
 }
 function toggleDoor(i,inCab=false){
    close();let origin=s.doors[i];M.tone('door');if(!inCab)s.gesture();
    s.animate(.6,t=>s.doors[i]=mix(origin,1-origin,t),()=>{if(origin>.5)M.tone('shut');if(inCab)tripMenu()})
 }
 function leaveCab(){
   close();if(!r.active)return;
   if(r.auto){r.auto=false;r.speed=0}
   if(Math.abs(r.speed)>.8){toast('先停車，再打開車門');return}
   let i=r.drive?2:0;
   const a=cabPose(r.drive?-.154:-1.01,r.drive?.40:-.41,.108);
   let to=poseDoor(i),safe=false;
   for(let j of [i,0,3,1]){
     let pos=poseDoor(j);
     if(s.ground.valid(pos)){i=j;to=pos;safe=true;break}
   }
   if(!safe){toast('車門被擋住了，請駛到空位再下車');return}
   const h=s.doors[i];
   s.look=cab.rotation.y-Math.PI/2;r.speed=0;M.tone('door');
   s.animate(1.54,t=>{
     s.doors[i]=h+(1-h)*clamp(t/.304,0,1)-clamp((t-.649)/.351,0,1);
     if(t>.292){r.active=false;s.hiddenPlayer=false}
     P.position.lerpVectors(a,to,ease((t-.244)/.381));
     P.position.y-=Math.sin(ease((t-.223)/.412)*Math.PI)*.24;
     P.rotation.y=s.look
   },()=>{M.tone('shut');r.drive=false;r.cockpit=false;I.driver.visible=true;
      if(s.quest.ride&&r.ratio>=.99){s.look=H;P.rotation.y=H;s.say('阿澄','七號碼頭。佢話，尾班船之前。',3.51)}
   })
 }
 function moveCar(dt){
   if(!r.active||s.busy||s.modal)return;
   const old=cab.position.clone();
   if(r.auto){
     const left=(1-r.ratio)*s.pathLength;
     let turn=s.curve.getTangentAt(r.ratio).dot(s.curve.getTangentAt(Math.min(1,r.ratio+.025)));
     let goal=Math.min(14.08,Math.sqrt(5.17*left+.028),5.49+8.6*clamp((turn-.783)/.212,0,1));
     r.speed+=clamp(goal-r.speed,-4.217*dt,2.649*dt);
     r.ratio=Math.min(1,r.ratio+r.speed*dt/s.pathLength);
     cab.position.copy(s.curve.getPointAt(r.ratio));
     let prev=cab.rotation.y,direction=s.curve.getTangentAt(r.ratio);
     cab.rotation.y=angular(prev,Math.atan2(-direction.z,direction.x),1-Math.exp(-dt*11.21));
     r.steering=clamp((cab.rotation.y-prev)/(dt+.0001)*1.157,-1,1);
     if(r.ratio>.99993){r.ratio=1;r.speed=0;r.steering=0;r.auto=false;M.tone('meter');s.say('司機','到了，沿住條天橋行，前面就係。',3.11);toast('到達民光街　　Q 下車')}
   }else if(r.drive){
     let [side,ax]=s.axes();
     r.speed=clamp(r.speed+dt*(ax*(Math.sign(r.speed)*ax<0?10.118:5.44)-.42*r.speed),-6.4,15.41);
     if(Math.abs(ax)<.12)r.speed*=Math.exp(-2*dt);
     r.steering=mix(r.steering,-side,1-Math.exp(-7*dt));
     if(Math.abs(r.speed)>.3)s.doors.fill(0);
     let theta=cab.rotation.y+(Math.tan(.51*r.steering)/2.681)*r.speed*dt;
     let next=old.clone().addScaledVector(heading(theta-Math.PI/2),r.speed*dt);
     let check=p=>{
       let [x,y]=ave.local(p);
       if(s.network.blocked(p.x,-p.z,.81))return false;
       if(x> -112.5&&x<112.07&&y>-35&&y<24)return (Math.abs(y)<12.419&&Math.abs(y)>.97)||(x>-90&&y<-17.29&&y>-27.325);
       if(x>110.9&&x<134&&y>-13.5&&y<15.9)return true;
       return p.x<616&&p.x>-675&&-p.z<256&&-p.z> -636&&s.network.road(p.x,-p.z,-.315)&&!s.network.wall(p.x,-p.z)
     };
     const end=next.clone().addScaledVector(heading(theta-Math.PI/2),r.speed>=0?1.931:-1.758);
     const rear=next.clone().addScaledVector(heading(theta-Math.PI/2),r.speed>=0?-1.761:1.81);
     const clear=!s.streetlife||(!s.streetlife.collides(next,.926)&&!s.streetlife.collides(end,1.025)&&!s.streetlife.collides(rear,.912));
     if(clear&&check(next)&&check(end)&&check(rear)&&!s.ground.intersectsCar(end,I.bus,6.45,2.19)&&!s.ground.intersectsCar(end,I.standTaxi,2.82,1.645)&&!s.ground.intersectsCar(end,I.van,2.89,1.86)){
       next.y=graded(next.x,-next.z)?grade(next.x,-next.z):3.976;
       cab.position.copy(next);cab.rotation.y=theta;
     }else{if(Math.abs(r.speed)>2)M.tone('curb');r.speed=0}
   }
   r.wheel+=Math.sign(r.speed)*distance(old,cab.position);
   if(s.clock-s.lastDrag>1.41)s.look=angular(s.look,cab.rotation.y-Math.PI*.5,1-Math.exp(-3.781*dt));
   P.position.copy(cabPose());P.rotation.y=cab.rotation.y-Math.PI/2
 }
 function teleportLift(level){
   lift.h=level;lift.doors=0;parts(0)
 }
 function callLift(top=false){
   const level=top?1:0,original=lift.h;
   s.gesture();M.tone('tap');
   let wait=Math.abs(original-level)>.9?2.53:.15;
   s.animate(wait+.65,(f,t)=>{
     if(t<=wait)lift.h=mix(original,level,ease(t/wait));
     lift.doors=clamp((t-wait)/.65,0,1)
   },()=>{M.tone('chime');lift.h=level;lift.doors=1;liftMenu(top)})
 }
 function liftMenu(top){
   const p=title('二號升降機','LIFT　02')+'<div class="display">'+(top?'28':'G')+' <small> 門已開啟 </small></div>'+choice('<strong>28</strong>　辦公室','28',top?'本層':'往上',top)+choice('<strong>G</strong>　民祥街大堂','G',top?'往下':'本層',!top)+choice('離開升降機','cancel','返回');
   open('lift',p,k=>{
     close();if(k==='cancel')return;
     const f0=top?1:0,f1=1-f0,b=P.position.clone(),h0=top?126:4.115,h1=top?4.115:126;
     const start=ave(61.7,84.75,h0),finish=ave(61.7,84.75,h1),exit=ave(61.7,top?81.71:87.535,h1);
     const entryYaw=P.rotation.y,arriveYaw=top?A+Math.PI:A;s.look=arriveYaw;
     let last=0;
     s.animate(9.48,(t,time)=>{
       s.walkWeight=time<1.69||time>7.94?.93:0;s.hiddenPlayer=time>1.28&&time<8.295;
       const camRide=time>=.83&&time<8.79;
       s.fpLock=camRide;
       P.rotation.y=angular(entryYaw,arriveYaw,ease(time/.61));
       if(time<1.69){P.position.lerpVectors(b,start,ease(time/1.69));return}
       if(last<1.69)M.tone('lift');
       lift.doors=clamp(1-(time-1.69)/.651,0,1)+clamp((time-7.28)/.65,0,1);
       let h=T.MathUtils.smootherstep(time,2.47,7.28);
       lift.h=mix(f0,f1,h);
       P.position.lerpVectors(start,finish,h);
       if(time>7.92)P.position.lerpVectors(finish,exit,ease((time-7.92)/1.56));
       if(time>7.26&&last<=7.26)M.tone('chime');
       let floor=Math.round(28*lift.h);
       if(s.uiFloor!==floor&&time>2.34&&time<7.94){s.uiFloor=floor;toast((top?'▼':'▲')+'　'+(floor===0?'G':floor)+'　/　28',.64)}
       last=time
     },()=>{
       P.position.copy(exit);s.walkWeight=0;s.hiddenPlayer=false;s.fpLock=false;lift.h=f1;lift.doors=1;
       s.look=arriveYaw;s.pitch=-.031;s.quest.lift=true;s.save();
       toast(top?'G　民祥街大堂':'28　海旁辦公室')
     })
   })
 }
 function vend(){
   const list=[['Tea','港式檸檬茶',10,'350'],['Soda','橙味汽水',8,'330'],['Water','礦泉水',7,'500']];
   const prompt=s.dispenser;
   let code=title('凍飲','07　 /　 DRINKS')+status()+'<p>按一下飲品，再到取貨口領取。</p>';
   code+=prompt?choice('取走'+prompt[1],'collect','取貨口'):list.map(([id,name,amount,size],i)=>choice('<b class="can d'+i+'"></b>'+name+' <small>'+size+' ml</small>',id,'$ '+amount+'.0',s.wallet<amount)).join('');
   if(!prompt)code+=choice('查看隨身物品','bag','手機 ↗');
   open('vending',code,id=>{
     close();if(id==='bag'){s.phone('bag');return}
     s.gesture();
     if(id==='collect'){
       const a=s.dispenser;
       if(!a)return;
       M.tone('can');s.animate(.59,(t,sec)=>{
          flap(ease(1-t));drop[a[0]][0](0,-.288-.181*t,.096+.157*t)
       },()=>{
          drop[a[0]][0]();s.quest.drink=true;s.bag[a[0]]++;s.dispenser=null;toast('已取走　'+a[1]+'　·　P 查看物品');s.save()
       });return
     }
     let product=list.find(a=>a[0]===id);
     if(!product||s.dispenser||!s.debit(product[2],product[1]))return;
     M.tone('pay');s.dispenser=product;
     let hit=false;s.animate(1.31,(t,sec)=>{
        let fall=Math.min(1,t*1.68);
        drop[id][0](0,-.288*fall*fall,.092*clamp((t-.44)*2.3,0,1));drop[id][1](0,0,-.006*Math.sin(Math.min(1,t*3)*Math.PI));
        flap(ease((t-.53)/.47));
        if(t>.54&&!hit){hit=true;M.tone('can')}
     },()=>toast('請到取貨口領取　'+product[1]))
   })
 }
 function tickets(index=0,staff=false){
   const h=Z.marine.kiosks[index];let n=s.deck;
   const update=()=>{
     const fare=n===1?4.0:5.6;
     let code=title(staff?'售票處':'自助售票','STAR CROSSING　 /　 07')+'<div class="journey"><b>中環</b><i>→</i><b>尖沙咀</b><small>CENTRAL</small><u></u><small>TSIM SHA TSUI</small></div>';
     if(s.pending){code+='<p>已付款。請在下方出票口取票。</p>'+choice('取票','collect','E　確認')}
     else if(s.ticket.count||s.ticket.gate){
       code+='<p>'+ (s.ticket.gate?'已過閘，你可以登船。':'持有一張'+(s.ticket.deck===1?'下層':'上層')+'船票。到相應樓層刷票，或按下方改層。')+'</p>';
       code+=choice('前往閘口','gate','前往');if(!s.ticket.gate)code+=choice('退回船票','refund','HK$ '+s.ticket.fare.toFixed(1))
     }else{
       code+='<p>單程　·　成人 '+status()+'</p>';
       for(let k of [1,2])code+=choice((k===n?'◉':'○')+'　'+(k===1?'下層船艙':'上層船艙'),'deck'+k,k===1?'$ 4.0':'$ 5.6');
       code+='<div class="total">'+choice('拍卡付款','pay','HK$ '+fare.toFixed(1),s.wallet<fare)+'</div>'
     }
     open('ticket',code,id=>{
       if(id.startsWith('deck')){n=+id.slice(-1);update();return}
       close();
       if(id==='refund'){
          s.wallet+=s.ticket.fare;s.ticket.count=0;s.ticket.fare=0;M.tone('pay');s.save();toast('票款已退回');return
       }
       if(id==='gate'){s.jump('gate');return}
       if(id==='collect'){collectTicket();return}
       if(id!=='pay'||s.pending||s.ticket.count||!s.debit(fare,'中環至尖沙咀 · 船票'))return;
       s.gesture();s.pending={idx:index,deck:n,fare,staff};s.save();M.tone('pay');
       s.animate(.788,t=>paper[index]?.(0,0,.106*ease(t)),()=>{M.tone('paper');if(staff)collectTicket();else toast('已付款　·　E 在出票口取票')})
     })
   };update()
 }
 function collectTicket(){
    if(!s.pending)return;
    const h=s.pending;s.gesture();close();
    s.animate(.443,t=>paper[h.idx]?.(0,0,.106*(1-t)),()=>{
       s.ticket.deck=h.deck;s.ticket.count=1;s.ticket.fare=h.fare;s.pending=null;s.quest.paid=true;M.tone('paper');s.save();
       toast('已取票　／　'+(s.ticket.deck===1?'下層':'上層')+'　·　前往閘機')
    })
 }
 function validate(g){
   let leaving=pier.local(P.position)[1]>-14;
   if(!leaving&&(!s.ticket.count||s.ticket.deck!==s.deck)){
      M.tone('deny');
      if(s.ticket.count)return toast(s.ticket.deck===2?'這是上層船票，請走樓梯或按 N 上樓':'這是下層船票，請下樓或按 N');
      if(s.pending)return toast('已付款，請先返回售票機取票。');
      return toast('需要一張船票　·　N 前往自助售票機')
   }
   let [x,,z]=g.center;
   gate=marine.gates.indexOf(g);s.ticket.lane=g;s.ticket.gate=s.deck;
   M.tone('pay');s.gesture();
   let u=P.position.clone(),v=pier(x,leaving?-12.977:-15.04,z),end=pier(x,leaving?-15.66:-12.27,z),startYaw=P.rotation.y,targetYaw=leaving?H+Math.PI:H;
   s.look=targetYaw;
   s.animate(3.104,(t,time)=>{
      s.openGate=clamp((time-.331)/.589,0,1)-clamp((time-2.635)/.469,0,1);
      P.rotation.y=angular(startYaw,targetYaw,ease(time/.432));
      s.walkWeight=time>.733||distance(u,v)>.35?.858:0;
      if(time<.832)P.position.lerpVectors(u,v,ease(time/.832));else P.position.lerpVectors(v,end,clamp((time-.832)/1.97,0,1))
   },()=>{
      s.ticket.count=0;s.walkWeight=0;s.openGate=0;s.quest.scanned=true;
      if(leaving){s.ticket.gate=0;s.ticket.lane=null}
      s.save();toast(leaving?'已離開候船區':'驗票成功　·　前往右邊登船口')
   })
 }
 function board(leaving=false){
   const deck=s.deck;if(!leaving&&s.ticket.gate!==deck)return toast('請先入閘');
   const arr=marine.boarding[deck-1].walk_path.map(([x,y,z])=>pier(x,y,z));
   const start=pier(4.766,14.02,marine.boarding[deck-1].pivot[2]);
   arr.unshift(start);if(leaving)arr.reverse();arr.unshift(P.position.clone());
   close();M.tone('hull');
   const path=new T.CatmullRomCurve3(arr,false,'catmullrom',.162);
   const duration=path.getLength()/1.842;
   const old=s.look;
   s.animate(duration,(t,time)=>{
      P.position.copy(path.getPointAt(t));
      let d=path.getTangentAt(t);P.rotation.y=Math.atan2(-d.x,-d.z);
      s.look=angular(old,leaving?H+Math.PI/2:H-Math.PI/2,ease(time/.86));s.walkWeight=.96;
      if(time>duration-1.881)s.look=angular(s.look,leaving?H+Math.PI:H,ease(1-(duration-time)/1.881));
   },()=>{
      s.walkWeight=0;s.quest.boarded=true;s.save();s.look=P.rotation.y=leaving?H+Math.PI:H;
      if(!leaving)s.say('船員','揀個位坐低。聽唔聽到收音機有沙沙聲？',4.44)
   })
 }
 function reset(){
   gate=null;s.openGate=0;r.active=r.auto=r.drive=r.cockpit=false;r.speed=0;r.steering=0;s.doors.fill(0);
   s.hiddenPlayer=false;s.fpLock=false;s.walkWeight=0;s.lookAt=null;s.focus=null;I.driver.visible=true;
   for(let k of [1,2]){const m=I.pier.getObjectByName('P7_D'+k+'_Brow_Hinge');if(m)m.visible=true}
   ferry.position.copy(I.vesselRest);s.sea.closed=0;s.sea.depart=0
 }
 return {parts,reset,loadCab,leaveCab,tripMenu,poseDoor,cabPose,toggleDoor,callLift,liftMenu,teleportLift,moveCar,vend,tickets,validate,board,collectTicket,toggleBus(){
   s.gesture();M.tone('shut');let start=s.bus;s.animate(1.104,t=>s.bus=mix(start,1-start,t))
 }}
}
