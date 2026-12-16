import * as T from 'three';
import {decode} from './codec.mjs';
import {createWorld} from './light.mjs';
import {fitActor} from './actor.mjs';
import {controls} from './controls.mjs';
const $=k=>document.getElementById(k),host=location.hostname;
const repo='yufengsika/hk-island-assets',ref='bd211a3883a175b02023b82ee2e9abacf118ea32',dir='/HK2077/Flight/data_v2.0/';
const qa=host==='127.0.0.1'||host==='localhost';
const roots=qa?['../data_v2.0/']:['https://raw.githubusercontent.com/'+repo+'/'+ref+dir,'https://raw.githack.com/'+repo+'/'+ref+dir,'https://cdn.jsdelivr.net/gh/'+repo+'@'+ref+dir];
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
async function launch(){
 const canvas=$('view'),gl=canvas.getContext('webgl2',{alpha:false,powerPreference:'high-performance',antialias:true});
 if(!gl)throw Error('请用启用硬件加速并支持 WebGL 2 的桌面浏览器打开');
 if(!window.DecompressionStream)throw Error('请使用新版桌面浏览器打开');
 const renderer=new T.WebGLRenderer({canvas,context:gl,antialias:true,logarithmicDepthBuffer:true});
 renderer.debug.onShaderError=(gl,p,v,f)=>{const s=gl.getShaderInfoLog(v)+' '+gl.getShaderInfoLog(f);console.error('GLSL',s);window.failFly('显卡材质编译失败')};
 renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04;
 const cam=new T.PerspectiveCamera(60,1,.036,13600),scene=new T.Scene();
 function resize(){cam.aspect=innerWidth/innerHeight;cam.fov=T.MathUtils.clamp(2*Math.atan(Math.tan(84*Math.PI/360)/cam.aspect)*180/Math.PI,52,86);cam.updateProjectionMatrix();renderer.setPixelRatio(Math.min(devicePixelRatio,1.65,Math.sqrt(4194304/(innerWidth*innerHeight))));renderer.setSize(innerWidth,innerHeight,false)}
 resize();window.addEventListener('resize',resize);canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();window.failFly('显卡暂时失去连接，请重新连接')});
 const mf=await file('Harbour_v2.0.json'),ctl=controls(canvas,cam,mf),world=createWorld(renderer,scene,cam,mf.materials);
 let then=0,time=0,fps=60,frames=0,ready=false,remaining=0,show=false,uploaded=0,all=0,done=0,actorReady=false;
 const loaded=new Set(),problems=new Map();
 const boot=f=>['coast','sw','icc'].includes(f.tag);
 const initial=mf.files.filter(boot),n=initial.reduce((a,f)=>a+f.bytes,0);
 $('progress').max=n;$('progress').value=0;$('message').textContent='西九龙 · 正在载入城市轮廓';
 const status={get state(){return {...ctl.view,ready,frames,loaded:loaded.size,packets:mf.files.length,total:mf.counts.visible,errors:[...problems.keys()],draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,fps,actorReady,progress:all}}};
 Object.defineProperty(window,'flight2077',{value:status});
 let lastCheck=0,samples=0,quality=1;
 document.addEventListener('visibilitychange',()=>{then=0;lastCheck=0;samples=0});
 function frame(t){
   const dt=then?(t-then)*.001:.016;then=t;time=t*.001;
   fps+=.07*(1/Math.max(.001,dt)-fps);
   if(lastCheck===0)lastCheck=t;
   samples++;
   if(t-lastCheck>1800&&samples>=6){
    const f=samples*1000/(t-lastCheck);
    if(f<43)quality=Math.max(.37,quality*.78);
    if(f>57)quality=Math.min(1,quality+.025);
    world.detail(quality);
    if(f<40&&renderer.getPixelRatio()>1.01)renderer.setPixelRatio(Math.max(1,renderer.getPixelRatio()-.21));
    lastCheck=t;samples=0;
   }
   ctl.tick(dt,time,fps,renderer);world.tick(time);renderer.render(scene,cam);frames++;
   if(!ready){
    ready=true;$('osd').hidden=false;$('boot').hidden=true;canvas.focus();
    setTimeout(()=>{$('keys').hidden=true},13800);
   }
   requestAnimationFrame(frame);
 }
 function progress(){
   const p=$('progress');p.value=uploaded;$('size').textContent=(uploaded/1e6).toFixed(1)+' / '+(n/1e6).toFixed(1)+' MB';
   const left=mf.files.length-loaded.size;
   $('stream').textContent=left?('城区 '+loaded.size+' / '+mf.files.length+(actorReady?'':'　·　角色载入中')):actorReady?'':'角色载入中…';
   if(!left&&actorReady&&!problems.size){$('stream').hidden=true;$('issue').hidden=true}
 }
 function problem(task,e){
   console.warn('packet failure',e);problems.set(task.id,task);$('issue').hidden=false;$('problem').textContent='有 '+problems.size+' 个资源未加载，点击重试。';
   $('retry').textContent='重试未加载项';$('retry').onclick=async()=>{
    if(!problems.size)return;
    const todo=Array.from(problems.values());problems.clear();$('issue').hidden=true;
    await Promise.all(todo.map(t=>t===mf.hero?avatar():packet(t)));progress();
   }
 }
 async function avatar(){
   try{
    const data=await file(mf.hero.id,mf.hero),a=await fitActor(data,scene);
    ctl.ready(a);actorReady=true;
    if(ready&&ctl.view.third)ctl.announce('角色就绪　·　V 切换第一人称');
    progress();
   }catch(e){problem(mf.hero,e)}
 }
 async function packet(meta){
   if(loaded.has(meta.id))return;
   try{
    const bytes=await file(meta.id,meta),draws=[];let pos=0;
    for(const d of meta.draws){let [v,idx,end]=decode(bytes,pos,d[0],d[1]);pos=end;draws.push([v,idx,d])}
    if(pos!==bytes.length)throw Error('packet decode failed');
    for(const args of draws)world.insert(...args);
    loaded.add(meta.id);all+=meta.bytes;if(boot(meta))uploaded+=meta.bytes;
    progress();
    if(!show&&(initial.every(f=>loaded.has(f.id))||loaded.size>=initial.length+1)){
      show=true;requestAnimationFrame(frame);
    }
   }catch(e){problem(meta,e)}
 }
 function score(meta){
   const eye=ctl.p;
   let min=Infinity;
   for(const d of meta.draws){
    if(d[7]){min=Math.min(min,Math.abs(eye.y-5)+70);break}
    const lo=d[2],hi=d[3];
    min=Math.min(min,Math.hypot(Math.max(lo[0]-eye.x,eye.x-hi[0],0),Math.max(lo[1]-eye.y,eye.y-hi[1],0),Math.max(lo[2]-eye.z,eye.z-hi[2],0)));
   }
   return min+(['kgrid','hgrid','deck'].includes(meta.tag)?-150:0);
 }
 async function service(q,k){
    async function worker(){
      while(q.length){if(q.length>1&&!boot(q[0]))q.sort((a,b)=>score(a)-score(b));await packet(q.shift());if(ready)await wait(35)}
    }
    await Promise.all(Array.from({length:k},worker));
 }
 progress();
 const hero=avatar();
 await service([...initial],4);
 if(!show&&loaded.size){show=true;requestAnimationFrame(frame)}
 await Promise.all([hero,service(mf.files.filter(f=>!boot(f)),3)]);
}
launch().catch(e=>{console.error(e);window.failFly('载入中断　'+e.message)});
