import * as T from 'three';
import {decode} from '../src/codec.mjs';
import {createWorld} from './light.mjs';
import {fitActor} from './actor.mjs';
import {controls} from './controls.mjs';
import {fleet} from './registry.mjs';
import overlayHTML from './panel.html';
const repo='yufengsika/hk-island-assets',ref='b3dabe1eaf0dfe0edd6c072db121756465c52275',dir='/HK2077/Flight/data_v2.1/';
const host=location.hostname,qa=host==='127.0.0.1'||host==='localhost';
const roots=qa?['../data_v2.1/']:['https://raw.githubusercontent.com/'+repo+'/'+ref+dir,'https://raw.githack.com/'+repo+'/'+ref+dir,'https://cdn.jsdelivr.net/gh/'+repo+'@'+ref+dir];
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function file(id,expected){
 let err;
 for(const base of roots){
  try{
   const res=await fetch(base+id,{cache:'default',credentials:'omit',signal:AbortSignal.timeout(id.includes('Ching')?75000:26000)});
   if(!res.ok)throw Error('HTTP '+res.status);
   const raw=await res.arrayBuffer();
   if(!expected)return JSON.parse(new TextDecoder().decode(raw));
   if(raw.byteLength!==expected.bytes)throw Error('文件大小不符');
   if(crypto.subtle){
    const dig=new Uint8Array(await crypto.subtle.digest('SHA-256',raw));
    if(Array.from(dig,v=>v.toString(16).padStart(2,'0')).join('')!==expected.sha)throw Error('模型校验失败');
   }
   return new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  }catch(e){err=e;console.warn(id,e.message)}
 }
 throw Error(id+' · '+err.message);
}

export function createLayer(ctx,sim){
 const {cam,view,renderer,scene,stage,model,items}=ctx;
 const parent=document.createElement('section');parent.id='air2077';document.body.append(parent);
 const root=parent.attachShadow({mode:'open'});root.innerHTML=overlayHTML;
 const tools=document.getElementById('tools'),hud=document.getElementById('hud');
 const travel=document.createElement('button'),switcher=document.createElement('button');
 const $=id=>root.getElementById(id);
 const button=(b,title,fn)=>{b.type='button';b.title=title;b.addEventListener('click',e=>{e.stopPropagation();fn();view.focus()});tools.prepend(b)};
 button(switcher,'Y　切換原版與 2077',()=>select());
 button(travel,'G　飛行巡覽 / 返回街道',()=>flip());
 const hidden=[...items.geo_skyline.children].filter(m=>m.userData.replaced2077);
 let world,manifest,registry,pilot,unitGroups=[],ctrl,active=false,enabled=true,complete=false,failed='',pending=false;
 let phase=0,frames=0,fps=0,last=0,prev=0,old,interval=0,grade=1;
 function label(){
   const n=manifest?.files?.length;
   travel.innerHTML='<b>G</b>　飛行';travel.disabled=!ctrl;
   switcher.textContent=failed?'重試 2077':(enabled?'2077':'原版')+(complete?'　Y':n?' · '+phase+'/'+n:' …');
   switcher.setAttribute('aria-pressed',String(enabled));switcher.style.color=enabled?'#ffcf65':'#d9e4df';
   $('stream').textContent='G  返回街道　/　Y  '+(enabled?'2077':'原版')+(complete?'　 ·　v2.1':'　 ·　'+phase+' / '+(n||'…'));
 }
 function sync(){
   if(world)world.fixed.visible=enabled&&phase>0;
   for(const m of hidden)m.visible=!(enabled&&complete);
   label();
 }
 function select(){
  if(failed){failed='';enabled=true;load();return}
  enabled=!enabled;sync();
  if(active)ctrl.announce(enabled?'2077　·　擴建層已開啟':'原版　·　同位置對照',1100);
 }
 function flip(initial=''){
  if(sim.modal)return;
  if(!ctrl){pending=!pending;return}
  sim.keys.clear();ctx.stopDrag?.();
  active=ctx.flightActive=!active;
  if(active){
   old={vis:sim.player.visible,far:cam.far,near:cam.near,fov:cam.fov,pos:cam.position.clone(),quat:cam.quaternion.clone()};
   const from=sim.ride.active?items.taxi.position:sim.player.position;
   const start=from.clone();start.y+=sim.ride.active?2.8:1.73;
   const forward=cam.getWorldDirection(new T.Vector3());
   cam.near=.065;cam.far=8900;cam.fov=60;cam.updateProjectionMatrix();
   hud.style.display='none';sim.player.visible=false;
   ctrl.enter(start,forward,initial);sync();
  }else{
   ctrl.leave();pilot.root.visible=false;sim.player.visible=old.vis;
   hud.style.display='';cam.near=old.near;cam.far=old.far;cam.fov=old.fov;
   cam.position.copy(old.pos);cam.quaternion.copy(old.quat);cam.updateProjectionMatrix();
   sim.camera(0,true);stage.props.uClock.value=sim.clock;view.focus();
  }
 }
 window.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||sim.modal||!['KeyG','KeyY'].includes(e.code))return;
  e.preventDefault();e.stopImmediatePropagation();if(e.repeat)return;
  if(e.code==='KeyG')flip();else select();
 },true);
 function cull(){
   const now=performance.now(),dt=now-last;last=now;frames++;
   if(dt>0&&dt<3000)fps=fps ? .92*fps+80/dt : 1000/dt;
   if(!world||!world.fixed.visible)return;
   if(now-prev>1650&&frames-interval>=6){
     const rate=(frames-interval)*1000/(now-prev);
     // Preserve the native framebuffer and long-range skyline. Only defer distant fine elements.
     if(rate<39)grade=Math.max(.55,grade*.85);
     if(rate>54)grade=Math.min(1,grade+.035);
     world.detail(grade);interval=frames;prev=now;
   }
   world.tick(now*.001);
 }
 function tick(dt){
   stage.props.uClock.value+=dt;
   ctrl.tick(dt,performance.now()*.001,fps,renderer);
   ctx.render();
 }
 function snapshot(){
   const visible=enabled&&world?.fixed.visible?world.bit.reduce((s,o)=>s+(o.mesh.visible?1:0),0):0;
   return {version:'2.1',active,enabled,complete,failed,frames,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,
    mode:active?'air':sim.ride.active?'taxi':'ground',player:sim.player.position.toArray(),clock:sim.clock,
    originalVisible:sim.player.visible,original:sim.place,modal:sim.modal,cash:sim.wallet,ticket:sim.ticket.count,
    camera:cam.position.toArray(),overlayDraws:visible,legacyBatches:hidden.length,legacyShown:hidden.filter(x=>x.visible).length,
    anchors:unitGroups,vehicles:registry?.groups.size||0,loaded:phase,packets:manifest?.files.length||0,air:ctrl?.view,
    geo:Object.keys(items).filter(k=>k.startsWith('geo_')).sort(),pilot:!!pilot?.root.visible};
 }
 const done=new Set();
 const next=()=>new Promise(resolve=>setTimeout(resolve,0));
 let running=false;
 async function load(){
  if(running)return;
  running=true;
  try{
   if(!manifest){
    manifest=await file('Harbour_v2.1.json');
    registry=fleet(manifest);world=createWorld(scene,cam,manifest.materials,stage,registry);
    ctrl=controls(view,cam,manifest,root,()=>active);
    pilot=fitActor(model.hero,scene);ctrl.ready(pilot);
    const hash=location.hash.slice(1);
    if(pending||hash==='fly'||hash==='icc'||hash.split(',').length===7)flip(hash==='icc'?'icc':'restore');
    pending=false;
   }
   sync();
   const queue=manifest.files.filter(m=>!done.has(m.id));
   async function worker(){
    while(queue.length){
     const m=queue.shift();
     const bytes=await file(m.id,m),draws=[];
     let off=0;
     for(const d of m.draws){
       let [v,idx,end]=decode(bytes,off,d[0],d[1]);off=end;draws.push([v,idx,d]);
     }
     if(off!==bytes.length)throw Error(m.id+' packet decode failed');
     for(const args of draws)world.insert(...args);
     done.add(m.id);phase=done.size;sync();await next();
    }
   }
   const work=await Promise.allSettled([worker(),worker(),worker()]);
   const bad=work.find(t=>t.status==='rejected');if(bad)throw bad.reason;
   if(done.size!==manifest.files.length)throw Error('尚有模型待載入');
   unitGroups=registry.check();complete=true;sync();
   console.log('[layer] READY',JSON.stringify({regions:phase,legacy:hidden.length,units:registry.groups.size}));
  }catch(e){
    failed=String(e.message||e);console.error('[layer]',e);enabled=false;sync();
    if(active)ctrl.announce('擴建層載入失敗 · Y 重試',5400);
  }finally{running=false}
 }
 const read={get state(){return snapshot()}};
 Object.defineProperty(window,'hk2077',{value:read});
 label();load();
 return {cull,tick,get active(){return active},vehicles:()=>registry};
}
