
// The gateway is installed before the v2.1 input listeners. The old game and
// its camera are suspended during a journey, and restored together on exit.
function bootTransit22(workerSource){
 let game,requested=false,loaded=false,failed=false,kit,host=null,worker;
 const query=new URLSearchParams(location.search),entry=location.hash.slice(1);
 const normal=query.has('view')||query.has('street')||entry==='fly'||entry==='icc'||entry.includes(',')||entry==='street';
 let want=!normal;
 const load=()=>{
  if(requested)return;requested=true;
  let u=URL.createObjectURL(new Blob([workerSource],{type:'text/javascript'}));
  try{
   worker=new Worker(u);worker.onmessage=e=>{kit=e.data;worker.terminate();worker=null;loaded=true;install()};
   worker.onerror=e=>{fail(Error(e.message||'無法載入轉乘模型'));worker?.terminate();worker=null};
  }catch(e){fail(e)}finally{URL.revokeObjectURL(u)}
 };
 function fail(e){
  failed=true;window.transitProblem=String(e.stack||e);console.error(e);
  if(host){host.textContent='轉乘載入失敗 · 重試';host.disabled=false;host.onclick=()=>location.reload()}
 }
 function install(){
  if(!game||!loaded||game.live||failed)return;
  const {ctx,sim,layer,T}=game;
  const {cam,view,stage,items,scene}=ctx;
  const S=makeService(kit),sound=makeTransitSound(),keys=new Set(),P=kit.poses;
  const pi=Math.PI,cl=(x,l,h)=>Math.min(h,Math.max(l,x)),mix=(a,b,u)=>a+(b-a)*u,delta=(b,a)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
  const flightPosition=new T.V(),hud=document.getElementById('hud');
  let model,ui;
  try{model=makeDistrict(T,ctx,kit)}catch(e){fail(e);return}
  if(!query.has('noglb'))model.preloadHeroes?.();
  let enabled=false,flight=false,drag=null,yaw=0,tilt=0,spareYaw=0,spareTilt=0,side=0,outside=false,muted=false,lastSpeed=0,lastTime=0,prior=null,effectAt=0,conceal=false,first=true,lastShadowHigh=false;
  const lastShadowPos=new T.V();
  const fx=kit.effects.map(([k,t])=>[k,t*24]).sort((a,b)=>a[1]-b[1]);
  const cue={bell:'arrival',tap:'tap',meter:'tap',shut:'close',open:'open',avionics:'takeoff',ship:'horn',latch:'latch'};
  const clear=()=>{keys.clear();drag=null};
  const use=()=>{sound.unlock();if(flight){fly();return}S.act()};
  function fly(){
   if(ui.opened)return;clear();flight=!flight;
   if(flight){flightPosition.copy(cam.position);let dir=cam.getWorldDirection(new T.V());spareYaw=Math.atan2(-dir.z,dir.x);spareTilt=Math.asin(cl(dir.y,-1,1))}
   lastSpeed=0
  }
  function seek(i){
   clear();S.seek(i);flight=false;side=yaw=tilt=0;outside=false;lastSpeed=0;effectAt=fx.findIndex(a=>a[1]>=S.t);if(effectAt<0)effectAt=fx.length;
   first=true;
  }
  function toggle(){
   if(!enabled&&(layer?.active||sim.modal||sim.ride.active))return;
   clear();sim.keys.clear();ctx.stopDrag?.();enabled=!enabled;ctx.flightActive=enabled;
   if(enabled){
    prior={eye:cam.position.clone(),q:cam.quaternion.clone(),near:cam.near,far:cam.far,fov:cam.fov,visible:sim.player.visible,hud:hud.style.display,light:stage.state,time:stage.props.uClock.value};
    hud.style.display='none';sim.player.visible=false;cam.near=.045;cam.far=9400;cam.fov=68;cam.updateProjectionMatrix();model.show();first=true;
    ui.host.style.display='block';ui.menu(false);host.textContent='T　維港環線';
   }else{
    ui.host.style.display='none';flight=false;model.hide();sound.tick(0,{enabled:false});
    sim.player.visible=prior.visible;hud.style.display=prior.hud;stage.props.uClock.value=prior.time;stage.grade(prior.light);
    cam.position.copy(prior.eye);cam.quaternion.copy(prior.q);cam.near=prior.near;cam.far=prior.far;cam.fov=prior.fov;cam.updateProjectionMatrix();
    sim.camera(0,true);view.focus();
   }
  }
  ui=transitDisplay(S,{clear,seek,fly,use,street:toggle,audio:()=>{muted=!muted;sound.unlock();return !muted}});ui.host.style.display='none';
  function input(e){
   if(e.metaKey||e.altKey||e.ctrlKey)return;
   let k=e.code;
   if(!enabled&&(k!=='KeyT'||sim.modal||layer?.active))return;
   if(!['KeyT','KeyW','KeyS','KeyA','KeyD','ShiftLeft','ShiftRight','KeyM','KeyX','KeyE','KeyF','KeyG','KeyR','KeyQ','KeyV','KeyY','KeyH','Space','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Escape','BracketRight','BracketLeft','KeyL','KeyP','KeyC','Enter','Digit1','Digit2','Digit3','Digit4','Digit5','Digit6','Digit7','Digit8','Digit9','Digit0'].includes(k))return;
   e.preventDefault();e.stopImmediatePropagation();if(e.repeat)return;
   sound.unlock();
   if(k==='KeyT'){toggle();return}
   if(k==='KeyM'){ui.menu();return}
   if(k==='Escape'){if(ui.opened)ui.menu(false);else if(flight)fly();else ui.menu(true);return}
   if(ui.opened)return;
   keys.add(k);
   if(k==='KeyG'){fly();return}
   if(k==='KeyH'){conceal=!conceal;ui.hide(conceal);return}
   if(k==='KeyL'){stage.grade((stage.state+1)%4);return}
   if(k==='KeyC'){tilt=yaw=0;outside=false;return}
   if(flight)return;
   if(k==='KeyX')S.toggle();
   if(k==='KeyE'||k==='KeyF'||k==='Enter')use();
   if(k==='KeyV')outside=!outside;
   if(k==='Space')S.pause();
   if(k==='KeyR')seek(S.ch);
   if(k==='BracketRight')seek(S.ch+1);
   if(k==='BracketLeft')seek(S.ch-1);
   if(/^Digit/.test(k))seek([0,3,10,19,22,24,30,38,44,49][+k.slice(-1)])
  }
  function look(x,y){
   if(flight){spareYaw-=x;spareTilt=cl(spareTilt-y,-1.54,1.54)}
   else{yaw-=x;tilt=cl(tilt-y,-1.44,1.44)}
  }
  function event(event){
    if(event.type==='keydown')return input(event);
    if(!enabled)return;
    if(event.type==='keyup'){keys.delete(event.code);return}
    if(event.type==='blur'){clear();return}
    if(event.type==='pointerup'||event.type==='pointercancel'){drag=null;return}
    if(ui.opened)return;
    if(event.type==='pointerdown'&&event.target===view){sound.unlock();drag=[event.clientX,event.clientY];view.setPointerCapture?.(event.pointerId)}
    else if(event.type==='pointermove'&&drag){look((event.clientX-drag[0])*.0041,(event.clientY-drag[1])*.0041);drag=[event.clientX,event.clientY]}
    else if(event.type==='wheel'&&event.target===view){event.preventDefault();cam.fov=cl(cam.fov+Math.sign(event.deltaY)*3,34,89);cam.updateProjectionMatrix()}
  }
  const has=k=>+keys.has(k);
  function tick(dt){
    if(!Number.isFinite(dt)||dt<0)dt=0;
    dt=Math.min(dt,.08);
    const before=S.t,idx=S.i,forward=has('KeyW'),back=has('KeyS'),fast=!!(has('ShiftLeft')||has('ShiftRight')),right=has('KeyD')-has('KeyA');
    if(!ui.opened){
      look((has('ArrowRight')-has('ArrowLeft'))*dt*1.7,(has('ArrowDown')-has('ArrowUp'))*dt*1.2);
      if(!flight)S.tick(dt,{forward,back,fast})
    }
    const t=S.t,i=S.i,j=i*8,r=Math.min(i+1,S.N-1)*8,k=t-i;
    const read=a=>mix(P[j+a],P[r+a],k),az=P[j+3]+delta(P[r+3],P[j+3])*k;
    if(!flight){
      const limit=S.ride||S.hold||S.mode!==1?0:([0,4,22,24,34,38,46,55].includes(S.ch)?1.15:.39);
      let nudge=cl(side+right*dt*2,-limit,limit);
      if(!right&&(S.ride||S.hold||S.auto))nudge=0;
      side=mix(side,nudge,cl(18*dt,0,1));
      let x=read(0)+Math.sin(az)*side,y=read(1)-Math.cos(az)*side,z=read(2);
      let angle=az+yaw,pitch=cl(read(4)+tilt,-1.525,1.525),bank=read(5);
      if(outside){
       const vehicle=kit.departures.find(d=>d[2]<=t&&d[3]>=t);
       if(vehicle){
        const name=vehicle[0],size=name==='Star'?39:/Pearl/.test(name)?16:name.startsWith('Taxi')?6.8:12;
        const target=model.docks.get(name)||items.cab;
        if(!/Lift|\.Cab|\.Car/.test(name)){
         let d=target.rotation.y+yaw;
         x-=Math.cos(d)*size;y-=Math.sin(d)*size;z+=size*.297;
         angle=d;pitch=-.219+tilt;bank=0
        }
       }
      }
      cam.position.set(x,z,-y);cam.rotation.set(pitch,angle-pi/2,bank,'YXZ');
      let elapsed=Math.abs(t-before)/24;
      const speed=elapsed>.0001&&idx!==i?Math.abs(S.dist[i]-S.dist[idx])*24/Math.abs(i-idx):t===before?0:lastSpeed;
      lastSpeed=mix(lastSpeed,Math.min(speed,118),cl(10*dt,0,1));
    }else{
      const a=spareYaw,h=spareTilt,scale=dt*(fast?134:18),f=forward-back;
      flightPosition.x+=(Math.cos(a)*Math.cos(h)*f+Math.sin(a)*right)*scale;
      flightPosition.z-=(Math.sin(a)*Math.cos(h)*f-Math.cos(a)*right)*scale;
      flightPosition.y+=(f*Math.sin(h)+has('Space')-has('KeyQ'))*scale;
      cam.position.copy(flightPosition);cam.rotation.set(h,a-pi/2,0,'YXZ');
      lastSpeed=(f||right||has('Space')||has('KeyQ'))?scale/Math.max(.00001,dt):0
    }
    model.setTime(S);
    while(effectAt<fx.length&&fx[effectAt][1]<=t){
      let [name,at]=fx[effectAt++];if(!muted&&cue[name]&&at>before-1)sound.cue(cue[name])
    }
    const run=!ui.opened&&!S.paused&&!flight, kind=S.ride?.kind||'walk';
    sound.tick(dt,{kind,speed:lastSpeed,enabled:run&&!muted,inside:kind!=='walk'||cam.position.y<0,volume:.58});
    stage.props.uClock.value+=dt;
    ctx.streetlife?.update(dt);ctx.mixers.forEach(m=>m.update(dt));
    const shadowHigh=lastShadowHigh?cam.position.y>110:cam.position.y>130,now=performance.now();
    if(first||shadowHigh!==lastShadowHigh||cam.position.distanceToSquared(lastShadowPos)>144&&now-lastTime>(ctx.renderer.cpu?2400:800)){
      stage.shadow(cam.position,shadowHigh,first);lastShadowPos.copy(cam.position);lastShadowHigh=shadowHigh;lastTime=now;first=false
    }
    ui.update({flight,z:cam.position.y,speed:lastSpeed,outside});
    ctx.render()
  }
  function snapshot(){return {version:'2.3',active:enabled,chapter:S.ch+1,title:S.chap[S.ch].cn,flight,hold:S.hold?.action||'',riding:S.ride?.label||'',auto:S.auto,paused:S.paused,km:S.dist[S.i]/1000,stops:S.stops.length,departures:S.departures.length,objects:model.docks.size,heroGLBs:model.heroGLBs,pose:cam.position.toArray(),finished:S.ended}}
  host.disabled=false;host.textContent='T　維港環線';host.onclick=toggle;
  game.live={event,tick,toggle,snapshot,loadHeroGLB:(k,u)=>model.loadHeroGLB(k,u),get active(){return enabled},before:()=>model.maskBase(cam.position,S.ch),after:()=>model.unmask()};
  let firstChapter=Number(query.get('stop')||entry.match(/^stop-(\d+)$/)?.[1]||1);
  if(Number.isInteger(firstChapter)&&firstChapter>1)seek(firstChapter-1);
  if(query.has('tour')||entry==='tour')S.toggle();
  if(want&&!sim.modal&&!sim.ride.active&&!layer.active)toggle()
 }
 for(let name of ['keydown','keyup','blur','pointerdown','pointermove','pointerup','pointercancel','wheel'])window.addEventListener(name,e=>game?.live?.event(e),{capture:true,passive:false});
 function attach(ctx,sim,layer,T){
  if(!sim||!layer)return;
  game={ctx,sim,layer,T};host=document.createElement('button');host.type='button';host.disabled=true;host.textContent='環線 2.3　…';document.getElementById('tools')?.prepend(host);
  load();install()
 }
 if(!query.has('view'))load();
 return {attach,loadHeroGLB:(k,u)=>game?.live?.loadHeroGLB?.(k,u),get active(){return !!game?.live?.active},get state(){return game?.live?.snapshot()||{version:'2.3',loaded,failed}},tick(d){game.live.tick(d)},before(){if(game?.live?.active)game.live.before()},after(){if(game?.live?.active)game.live.after()}}
}
