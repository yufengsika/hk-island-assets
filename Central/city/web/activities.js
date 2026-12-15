import * as T from 'three';
import {zone,vec} from './mesh.js';
import {angular,clamp,ease,heading} from './nav.js';

// Moving cabin is only drawn while the landing doors are closed. Its world-space position
// follows the passenger. Keeping shaft geometry on another layer stops intermediate slabs
// from clipping through the passenger's view.
function carriage(s){
 const g=new T.Group();g.name='升降機 / travelling cabin';g.visible=false;
 const mats=new Map(),cube=new T.BoxGeometry(1,1,1);
 function block(x,y,z,w,d,h,color){
    if(!mats.has(color))mats.set(color,new T.MeshBasicMaterial({color}));
    const a=new T.Mesh(cube,mats.get(color));
    a.scale.set(w,h,d);a.position.set(x,z,-y);a.layers.set(6);g.add(a);
 }
 const brass=0xae9673;
 block(0,0,-.045,2.27,2.44,.091,0x716655);
 block(0,0,2.427,2.39,2.46,.126,0xe9e0ce);
 block(0,0,2.355,1.87,1.851,.024,0xfff5da);
 for(let j of [-1,1]){
    block(1.084*j,0,1.164,.08,2.373,2.435,0x584031);
    for(let k=0;k<8;k++)block(1.038*j,-1.092+.31*k,1.23,.029,.019,2.423,brass);
    block(1.012*j,0,.945,.076,2.19,.067,brass);
    block(j*.514,-1.154,1.18,1.015,.085,2.37,0x907e65);
    for(let k=0;k<9;k++)block(j*(.064+.094*k),-1.105,1.174,.002,.011,2.279,0xad9674);
    block(j*.956,-1.072,1.205,.169,.108,2.409,0x5f5449);
    block(j*.925,-1.01,1.205,.018,.015,2.263,0xe8cea4);
 }
 block(0,1.17,1.21,2.175,.071,2.426,0x634936);
 block(0,1.109,1.201,1.836,.069,1.831,0x7c8583);
 block(0,-1.035,2.054,1.97,.079,.363,0x463c33);
 block(0,-.978,2.034,.631,.055,.231,0x172325);
 block(.786,-1.036,1.27,.113,.074,.66,0x34363b);
 for(let i=0;i<6;i++)block(.786,-.986,1.05+i*.092,.047,.011,.039,i==2?0x9de6be:brass);
 const label=document.createElement('canvas');label.width=384;label.height=128;
 const ctx=label.getContext('2d'),map=new T.CanvasTexture(label);map.colorSpace=T.SRGBColorSpace;
 const board=new T.Mesh(new T.PlaneGeometry(.584,.186),new T.MeshBasicMaterial({map}));
 board.layers.set(6);board.rotation.y=Math.PI;board.position.set(0,2.032,.941);g.add(board);
 g.layers.set(6);s.scene.add(g);
 let last='';
 return {g,display(x){
   if(x===last)return;last=x;ctx.fillStyle='#152021';ctx.fillRect(0,0,384,128);ctx.fillStyle='#99eec9';
   ctx.textBaseline='middle';ctx.font='bold 76px system-ui';ctx.textAlign='center';ctx.fillText(x,192,65);map.needsUpdate=true
 }}
}
export function buildingActivities(s,hero){
 const {open,close,title,status,choice,toast}=s.ui,mesh=s.surfaces,player=s.player;
 let ride=null;
 function elevator({lift,stop}){
    let code=title(lift.label,'LIFT   /   '+stop.level);
    for(const [i,dest] of lift.stops.entries()){
       let note=dest===stop?'所在樓層':dest.level==='G'?'街道及大堂':
           /^FM(?:_|$)/.test(lift.id)?(dest.level==='L1'?'香港站及中環碼頭':dest.level==='L4'?'平台花園':'商場及中庭'):
           ['1','1F','L1','P'].includes(dest.level)?'行人天橋':'寫字樓';
       code+=choice(dest.level,'go'+i,note,stop===dest)
    }
    open('options',code,id=>{
       const to=lift.stops[Number(id.slice(2))];if(!to||to===stop)return;
       close();trip(lift,stop,to);
    })
 }
 function trip(lift,from,to){
    const start=player.position.clone(),a=zone(...from.at),b=zone(...to.at);
    const aim=d=>Math.atan2(-d.facing[0],d.facing[1]);
    const yaw=aim(from),end=aim(to)+Math.PI;
    if(!from.cabin||!to.cabin||!from.panels?.length||!to.panels?.length){
       toast('這部升降機尚未開放');return
    }
    const u=zone(...from.cabin),v=zone(...to.cabin),look=s.look;
    const duration=1.81+Math.sqrt(Math.abs(v.y-u.y))*.516;
    const enter=3.731,leave=enter+duration,done=leave+2.831;
    const mask=s.cam.layers.mask,first=s.first;let arrived=false;
    if(!ride)ride=carriage(s);
    const {g}=ride;
    s.fpLock=true;s.insideTrip=lift.label;s.pitch=-.047;s.sfx.tone('door');
    const step=(r,a,d)=>ease(clamp((r-a)/d,0,1));
    s.animate(done,(_,t)=>{
        const call=step(t,0,.693),slide=step(t,.194,.662)-step(t,2.99,.685);
        const inCab=step(t,.948,1.368),turn=step(t,2.237,1.191);
        const travel=step(t,enter,duration),alight=step(t,leave+.837,1.174);
        const arrival=step(t,leave+.072,.686)-step(t,leave+2.057,.731);
        const travelYaw=angular(yaw+Math.PI,end,travel);
        if(t<enter){
          player.position.lerpVectors(start,a,call).lerp(u,inCab);
          s.look=angular(angular(look,yaw,call),yaw+Math.PI,turn);
          s.walkWeight=call>0&&call<1||inCab>0&&inCab<1?.75:0;
        }else{
          player.position.lerpVectors(u,v,travel).lerp(b,alight);s.look=travelYaw;
          s.walkWeight=alight>.01&&alight<.99?.82:0;
        }
        player.rotation.y=s.look;
        mesh.moveDoor(from,slide);mesh.moveDoor(to,arrival);
        if(t>=enter&&t<leave){
          g.visible=true;s.cam.layers.set(6);g.position.copy(player.position);g.rotation.y=travelYaw-Math.PI;
          const up=v.y>u.y;
          ride.display((up?'↑  ':'↓  ')+String(travel<.56?from.level:to.level));
          s.pitch=.084+.067*Math.sin(travel*Math.PI)
        }else{
          g.visible=false;s.cam.layers.mask=mask;
          if(t>=leave&&!arrived){s.sfx.tone('tap');arrived=true;s.pitch=-.045}
        }
    },()=>{
        player.position.copy(b);s.lastSafe=b.clone();s.first=first;s.fpLock=false;s.insideTrip=null;s.walkWeight=0;
        s.cam.layers.mask=mask;g.visible=false;s.look=player.rotation.y=end;
        mesh.moveDoor(from,0);mesh.moveDoor(to,0);
        toast(lift.label+'　／　'+to.level)
    })
 }
 const sales=[['茉莉冷泡茶',22,'熱奶茶',19],['柚子淡香水',85,'木香護手霜',65],['深棕卡片套',86,'帆布散銀包',56],['海軍藍便帽',76,'棉質方巾',38],['中環散步圖冊',58,'維港明信片',12],['鏡頭抹布',16,'偏光鏡片',99]];
 function bag(){
   let purchases=s.quest.merchandise||{};
   let code=title('購物袋','CENTRAL   /   '+Object.values(purchases).reduce((a,b)=>a+b,0))+status();
   for(let [name,count] of Object.entries(purchases))code+=choice(name,'item','× '+count,true);
   code+=choice('返回','back','ESC');
   open('options',code,close);
 }
 function stall(d){
   const list=d.offer||sales[d.sku]||sales[0];
   let code=title(d.label,'IFC  /  '+d.store)+status();
   for(let i of [0,2])code+=choice(list[i],'item'+i,'HK$ '+list[i+1],s.wallet<list[i+1]);
   code+=choice('查看購物袋','bag','BAG')+choice('離開','exit');
   open('options',code,id=>{
      if(id==='bag'){bag();return}
      close();if(!['item0','item2'].includes(id))return;
      const i=Number(id.slice(-1)),cost=list[i+1],item=list[i];
      if(!s.debit(cost,d.label+' · '+item))return;
      let goods=s.quest.merchandise??={};
      goods[item]=(goods[item]||0)+1;if(d.sku===0)s.boost=s.clock+52;
      s.save();s.gesture();s.sfx.tone('tap');toast(item+'　·　餘額 HK$ '+s.wallet.toFixed(1),2.4)
   })
 }
 function seated(){
    const a=s.seat?.seat;if(!a?.world)return false;
    s.place='room';s.ui.location(a.location,String(a.level)+'　 /　 CENTRAL');
    s.ui.objective(3,a.location,a.computer?'使用辦公電腦':'休息一下',a.computer?'E　電腦　／　Q　起身':'Q　起身');return true
 }
 function deskMenu(){
    const a=s.seat?.seat;if(!a?.world)return false;
    let code=title(a.location,'CENTRAL   /   '+a.level);
    if(a.computer){
       code+=choice(s.computer.powerOn?'查看桌面':'啟動電腦','pc',s.computer.powerOn?'ON':'OFF');
       if(s.computer.powerOn)code+=choice('關機','off','OFF')
    }
    code+=choice('查看購物袋','bag','BAG')+choice('起身','stand','Q');
    open('options',code,id=>{
       close();if(id==='pc')s.computer.use();else if(id==='off')s.computer.power(false);
       else if(id==='bag')bag();else if(id==='stand')hero.stand()
    });return true
 }
 function detect(hit,near){
    const p=player.position,f=hit.floor;
    const onBridge=['footbridges','pier_links'].includes(f.pack)||['MCW','MCB','MCE'].includes(f.id);
    const region=onBridge?'skywalk':'room';
    s.place=region;
    s.ui.location(f.label||'中環天橋',String(f.level||'L1')+'　/　'+(onBridge?'WALKWAY':f.pack==='exchange_inside'?'EXCHANGE SQUARE':'CENTRAL'));
    const inform=hit.rise?(f.kind==='escalator'?'乘扶手電梯':'沿階梯前行'):onBridge?'步行往下一個路口':f.id?.startsWith('IFCM')?'逛商店，或沿中庭往上層':'探索這一層';
    s.ui.objective(2,onBridge?'中區行人系統':f.label,inform,hit.rise?'W　前進　／　S　後退':'E　互動　／　M　地圖');
    for(let a of mesh.lifts)if(Math.abs(a.pos.y-p.y)<.42)near(a.pos,2.267,'升降機　'+a.lift.label,()=>elevator(a),1.311,'E',.457);
    for(let d of mesh.actions)if(Math.abs(p.y-d.pos.y)<1.53){
       const label=d.kind==='shop'?'選購　'+d.label:d.label;
       near(d.pos,2.062,label,()=>d.kind==='shop'?stall(d):s.say(d.label,d.note||d.label,4.5),1.106)
    }
    for(let a of mesh.seats){
       if(Math.abs((p.y+.472)-a.pos.y)>.478||p.distanceToSquared(a.pos)>2.71)continue;
       // Refuse interactions from the far side of the partition.
       const dx=a.pos.x-p.x,dn=p.z-a.pos.z;
       if(!mesh.test(p.x+dx*.49,-p.z+dn*.49,p.y,.014,.28))continue;
       const chair={world:a.at,node:a.computer?'Remote_Work':'Lounge',computer:a.computer,
         location:f.label||'中環',level:f.level,yaw:a.yaw,monitor:a.monitor};
       near(a.pos,1.471,a.computer?'坐到辦公桌前':'坐下',()=>hero.sit(chair),.613)
    }
    if(hit.rise&&f.kind==='escalator'){
       const r=hit.rise,d=r.d*(1-hit.t),dir=vec(r.dx,0,-r.dy);
       if(d>.38)near(p,.254,'乘扶手電梯',()=>{
         const start=player.position.clone();
         const end=start.clone().addScaledVector(dir,d+.39);end.y=r.z+r.dz;
         const ok=s.ground.valid(end.clone());
         if(!ok)return toast('請站到梯級中央');
         s.animate(Math.max(1.52,d/.82),q=>{
            const t=q<.12?q*q/.2112:q>.88?1-(1-q)**2/.2112:(q-.06)/.88;
            player.position.lerpVectors(start,end,t);
            player.position.y=r.z+r.dz*clamp(hit.t+(d+.39)*t/r.d,0,1);
            player.rotation.y=Math.atan2(-r.dx,r.dy);s.walkWeight=0;
         },()=>player.position.copy(end))
       },1.053)
    }
 }
 return {detect,seated,deskMenu,bag}
}
