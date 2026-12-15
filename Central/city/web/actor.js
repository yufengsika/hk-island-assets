import * as T from 'three';
import {zone,ave,pier,vec,A,H,RAD} from './mesh.js';
import {office,ease,clamp,mix,distance,angular,heading} from './nav.js';
export function actor(s){
 const root=s.player;
 const {idle,walk,run,jumpPose,hand,mixer}=s.items.heroMove,bones={};
 root.traverse(o=>{if(o.isBone)bones[o.name.replace(/[^a-zA-Z]/g,'')]=o});
 let engage=-2,period=0;
 const find=n=>bones[n]||Object.entries(bones).find(([k,v])=>k.endsWith(n))?.[1];
 function aim(b,child,dir,k){
    const a=find(b),e=find(child);if(!a||!e)return;
    const pos=a.getWorldPosition(vec()),normal=e.getWorldPosition(vec()).sub(pos).normalize(),target=dir.normalize().applyQuaternion(root.quaternion);
    const q=a.getWorldQuaternion(new T.Quaternion());
    const swing=new T.Quaternion().setFromUnitVectors(normal,target);
    const desired=a.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(swing).multiply(q);
    a.quaternion.slerp(desired,k);a.updateWorldMatrix(true,true)
 }
 function sitPose(k){
    if(k<=.005)return;
    root.updateWorldMatrix(true,true);
    for(const c of ['L','R']){
       const side=c==='R'?1:-1;
       aim('Thigh'+c,'Shin'+c,vec(side*.118,-.108,-1),k);
       aim('Shin'+c,'Foot'+c,vec(side*.051,-1,-.31),k);
       aim('UpperArm'+c,'Forearm'+c,vec(.124*side,-.964,-.396),k);
       aim('Forearm'+c,'Hand'+c,vec(-side*.195,-.315,-.91),k);
    }
 }
 function gesture(){engage=s.clock;hand.reset();hand.setLoop(T.LoopOnce,1);hand.clampWhenFinished=true;hand.timeScale=2.292;hand.play()}
 function tick(dt){
   const h=clamp(Math.sin(Math.PI*clamp((s.clock-engage)/1.555,0,1))*1.78,0,.968);
   const weight=clamp(s.walkWeight,0,1);
   const flight=s.air||null;let ja=0;
   if(flight){
     const f=flight.frame;
     ja=ease(Math.min(f/2.4,(28-f)/4.7));jumpPose.time=f/24;
   }
   const r=clamp((s.pace-1.85)/1.7,0,1);
   const p=Number.isFinite(s.pace)?s.pace:0;
   const phase=s.phase||0;
   walk.paused=true;run.paused=true;jumpPose.paused=true;
   walk.time=phase*1.25;run.time=phase*.625;
   if(s.busy&&!s.seat&&p<.01){walk.time=(s.clock*Math.max(.84,s.gait))%1.25}
   const free=(1-h)*(1-ja),rw=r*r*(3.-2.*r);
   run.setEffectiveWeight(weight*rw*free);jumpPose.setEffectiveWeight(ja);
   walk.setEffectiveWeight(weight*(1-rw)*free);idle.setEffectiveWeight((1-weight)*free);hand.setEffectiveWeight(h*(1-ja));
   for(let a of s.mixers)a.update(dt);
   root.children[0].position.y=s.hop||0;
   const lean=clamp(s.turnLean||0,-.106,.106);root.children[0].rotation.z=-lean*(1-ja);
   sitPose(s.sitWeight);
   if(s.seat?.travel)seatPosition(s.seat);
   for(let [i,a] of s.folks.entries()){
      if(/Wait/.test(a.name))continue;
      const still=i===4,w=still?6.32:29.14;
      let x=((s.clock*1.118+i*3.6)%(4*w)),sign=x<w||x>3*w?1:-1;
      let offset=x<=w?x:x<=w*3?2*w-x:x-4*w;
      a.obj.position.copy(a.pos).addScaledVector(heading(a.rot),offset);
      a.obj.rotation.y=angular(a.obj.rotation.y,a.rot+(sign<0?Math.PI:0),1-Math.exp(-dt*8.9));
   }
 }
 function seatPosition(info){
   if(!info.travel)return;
   const x=info.seat.seated_ship_local[0];
   const pos=s.items.vessel.localToWorld(vec(x[0],x[2],-x[1]));pos.y-=.96;
   root.position.copy(pos)
 }
 function sit(which,travel=false){
   s.ui.close();const p=root.position.clone(),start=root.rotation.y;
   let pos=travel?pier(...which.seated_points[0]):which.world?zone(...which.world):office(...which.hip.blender);
   if(which.world)pos.y+=.089;
   const angle=travel?H+(which.facing_ship_local[1]<0?Math.PI:0):which.world?which.yaw:A+which.yaw;
   pos.y-=.96;
   let end=p.clone();
   const chair={seat:which,p,end,rot:start,yaw:angle,travel};
   s.sfx.tone('tap');s.animate(.967,t=>{
      const a=ease(t/.68);
      root.rotation.y=angular(start,angle,a);root.position.lerpVectors(p,pos,ease(t));
      s.sitWeight=ease((t-.181)/.814);s.walkWeight=0;
   },()=>{
      s.seat=chair;s.sitWeight=1;s.look=angle;s.pitch=-.077;s.first=false;
      s.ui.toast(travel?'已坐下　·　E 開啟船上選項　Q 起身':which.node==='Chair_Work'||which.computer?'已坐下　·　E 開啟電腦　Q 起身':'已坐下　·　Q 起身')
   })
 }
 function stand(){
   if(!s.seat)return;
   if(s.sea.depart>.01){s.ui.toast('靠岸後可以起身');return}
   s.ui.close();let start=root.position.clone(),seat=s.seat,rot=root.rotation.y;s.seat=null;
   s.animate(.765,t=>{s.sitWeight=1-ease(t);root.position.lerpVectors(start,seat.end,ease(t));root.rotation.y=angular(rot,seat.rot,ease(t))},()=>{
     s.sitWeight=0;s.look=seat.rot;s.walkWeight=0
   })
 }
 function sail(){
    s.ui.close();
    if(!s.seat?.travel)return;
    const hinges=s.zones.marine.boarding.map(k=>s.items.pier.getObjectByName(k.node)).filter(Boolean);
    const lines=[];s.items.pier.traverse(o=>{if(o.name.includes('Hawser'))lines.push(o)});
    const origin=s.look;s.sfx.tone('horn');let on=0,told=false;
    s.say('船長','開船。小心扶穩。',3.33);
    s.animate(38.72,(t,time)=>{
       let u=clamp((time-2.73)/33.5,0,1),b=Math.sin(u*Math.PI);let k=b*b;
       s.sea.closed=ease(time/1.71)-ease((time-37.01)/1.71);
       s.sea.depart=k*103.6;
       for(let o of hinges)o.visible=s.sea.closed<.91;
       for(let o of lines)o.visible=s.sea.closed<.91;
       if(!on&&time>5.75){on=1;s.say('阿澄','以前以為，呢把聲只係船笛。',3.61)}
       if(!told&&time>16.31){
         told=true;s.sfx.tone(s.quest.record?'record':'horn');
         s.say('阿澄',s.quest.record?'兩短一長。阿舟，你個暗號，我仲記得。':'兩短一長。去二十八樓查下嗰日嘅錄音。',5.1);
         s.quest.sailed=true;if(s.quest.record)s.quest.home=true;s.save()
       }
       if(s.clock-s.lastDrag>3.11)s.look=angular(s.look,H+1.81+.721*Math.sin(3.14*u),1-Math.exp(-.022))
    },()=>{
       for(let o of [...hinges,...lines])o.visible=true;
       s.sea.depart=0;s.sea.closed=0;s.look=origin;s.ui.toast(s.quest.home?'逆潮　／　第一章完成':'遊港段結束　·　已返回七號碼頭',4.63)
    })
 }
 return {tick,sit,stand,sail,gesture,bones:Object.keys(bones).length}
}