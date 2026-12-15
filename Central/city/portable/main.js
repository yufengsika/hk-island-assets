import {survey,phase,file} from './stream.js';
import {play} from './walk.js';
import {occlusion} from './ambient.js';
import {mergeHarbour} from './batch.js';
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as cloneSkin} from 'three/addons/utils/SkeletonUtils.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {ave,pier,zone,vec,RAD,A,H,readJSON,getTown,loadTown} from './mesh.js';
import {lightStage,materials} from './surfaces.js';
const $=id=>document.getElementById(id);
const q=new URLSearchParams(location.search),test=q.has('check'),low=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(55,1,.055,5800),view=$('viewport');
const renderer=new T.WebGLRenderer({canvas:view,alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:test});
const gl=renderer.getContext(),device=gl.getExtension('WEBGL_debug_renderer_info'),cpu=device&&/SwiftShader|llvmpipe|software/i.test(gl.getParameter(device.UNMASKED_RENDERER_WEBGL));
const pixelBudget=cpu?480*270:1100*632;
let density=1;
function resolution(){renderer.setPixelRatio(Math.min(1.12,devicePixelRatio,Math.sqrt(pixelBudget*density/(innerWidth*innerHeight))))}
resolution();renderer.setSize(innerWidth,innerHeight,false);
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.outputColorSpace=T.SRGBColorSpace;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
renderer.debug.onShaderError=(gl,program,vs,fs)=>{let err=gl.getShaderInfoLog(vs)+' '+gl.getShaderInfoLog(fs);console.error('GLSL '+err);window.problem=err};
const ctl=new OrbitControls(cam,view);ctl.enabled=false;ctl.enableDamping=true;
const gltf=new GLTFLoader(),assets={},model={},rigs={},items={},zones={},mixers=[],folks=[],dirty={};
let stage,mt,shot='',mobile=low,ready=0,report={},cameramode=0;
const progress=phase;
function resize(){resolution();cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false)}
addEventListener('resize',resize);resize();
function place(obj,pos,a=0,scale=1,parent=scene){
 obj.position.copy(pos);obj.rotation.y=a;
 if(scale!==1)obj.scale.multiplyScalar(scale);parent.add(obj);return obj
}
function paint(root,casts=true){
 root.traverse(o=>{
  if(o.isMesh){
    const arr=[o.material].flat();
    o.castShadow=casts&&arr.some(m=>!m.transparent||m.opacity>.65);
    o.receiveShadow=true;
    for(let m of arr){
      if(m.transparent&&m.opacity<.8)m.depthWrite=false;
      if(m.name==='Cab_Red')m.roughness=.232;
      if(m.name==='Cab_Headlamp')m.roughness=.178;
    }
  }
 });return root
}
async function load(id){
 const g=await gltf.parseAsync(await file(id+'.glb.gz'),'');
 model[id]=g;return g
}
function spawn(id,pt,rot=0,parent=scene){
 let g=model[id],group=new T.Group();group.add(g.scene);place(group,pt,rot,1,parent);paint(group);
 return items[id]=group
}
function proto(key){return model.traffic.scene.getObjectByName(key)}
function streetObject(key,pt,rot=0){
 let p=proto(key);if(!p){console.warn('PROTOTYPE',key);return}
 let g=new T.Group();g.add(p.clone(true));paint(g);g.userData.radius=240;return place(g,pt,rot)
}
function initCast(){
 let hero=spawn('hero',ave(-31,11.98,3.985),A-Math.PI*.5);items.avatar=hero;
 let mixer=new T.AnimationMixer(hero),clips=model.hero.animations;
 const select=pat=>{const clip=clips.find(c=>c.name.includes(pat));if(!clip)throw Error(pat);return mixer.clipAction(clip)};
 let idle=select('01_Idle').play(),walk=select('03_WalkInPlace').play(),hand=select('05_RightHand');walk.setEffectiveWeight(0);
 mixers.push(mixer);items.heroMove={mixer,idle,walk,hand};
 let roster=[['OfficeWalk','Office_Walk',ave(-15.7,17.225,4.124),A-Math.PI/2],['Umbrella','Rain_Walk',ave(5.8,15.71,4.124),A+Math.PI/2],
 ['SatchelWalk','Satchel_Walk',ave(13.44,18.29,4.124),A-Math.PI/2],['FerryWait','Ferry_Wait',pier(-2.105,-20,.088),H-.3],
 ['OfficeWalk','Office_Walk',pier(1.8,-7.72,.088),H],['FerryWait','Ferry_Wait',ave(44.6,-29.78,4.115),A],
 ['FerryWait','Ferry_Wait',ave(53.49,18.22,4.115),A+1.1]];
 for(let [i,[name,clip,pos,rot]]of roster.entries()){
    let root=model.crowd.scene.getObjectByName('Crowd_'+name);if(!root)throw Error(name);
    let copy=cloneSkin(root);let wrap=new T.Group();wrap.add(copy);place(wrap,pos,rot);paint(wrap);
    let m=new T.AnimationMixer(copy);let a=m.clipAction(model.crowd.animations.find(x=>x.name===clip));a.play();m.setTime(i*.2537);
    mixers.push(m);folks.push({obj:wrap,pos:pos.clone(),rot,name,m})
 }
}
function initAvenue(){
 let taxi=spawn('taxi',ave(-24.47,11.69,3.978),A);items.cab=taxi;
 taxi.userData.radius=270;const dress=zones.avenue;
 for(let [key,x,y,z,r] of dress.objects)streetObject(key,ave(x,y,z),A+r);
 items.bus=streetObject('TR_Bus12M',ave(47.51,-6.683,3.976),A+Math.PI);
 items.van=streetObject('TR_Van',ave(11.11,-23.45,3.974),A+Math.PI);
 items.trafficTaxi=place(taxi.clone(true),ave(32.1,6.16,3.979),A);
 items.standTaxi=place(taxi.clone(true),ave(-4.2,-26.8,3.978),A+Math.PI);
}
function initPier(){
 let marine=spawn('pier',pier(0,0,0),H);
 items.vessel=marine.getObjectByName('Tideway_Ferry');items.vesselRest=items.vessel.position.clone();
 items.dock=marine.getObjectByName('Marine_Pier');items.drinks=spawn('vendor',pier(5.385,-21.86,.088),H);
}
function initRoom(){
 items.pool=Array.from({length:4},()=>{let l=new T.PointLight(0xffca81,17.497,8.94,1.59);scene.add(l);return l});
 const room=spawn('office',ave(61.7,85.75,126),A);items.room=room;
 for(let u of [-3.8,3.8])for(let v of [-3,-9]){
  let l=new T.PointLight(0xffdbb4,20.4,7.1,1.71);l.position.set(u,2.94,v);room.add(l)
 }
}
function grade(v){
 stage.grade(v);for(let k of ['pier','office','vendor'])if(items[k])items[k].visible=true
}
const cameraList={
 'skyline':[zone(623,735,291),zone(-27,4,144),37],
 'towers':[zone(340,-667,202),zone(-73,12,190),45],
 'aerial':[ave(-59,2.18,41.8),ave(35,-3.96,10.26),47],
 'street':[ave(-36.185,10.59,5.541),ave(20.42,12.14,8.895),54],
 'promenade':[ave(-34.56,16.62,5.735),ave(-4.72,13.05,9.05),58],
 'ferry':[pier(61,50,8.1),pier(14,12,.96),36],
 'counter':[pier(2.831,-25.476,1.61),pier(.85,-15.849,1.378),63],
 'machine':[pier(4.29,-24.11,1.43),pier(5.38,-21.86,1.108),53],
 'lobby':[ave(60.225,23.672,5.713),ave(63.62,44.442,7.923),59],
 'entrance':[ave(56.43,9.193,5.46),ave(61.7,24.35,8.43),61],
 'lift':[ave(60.67,80.428,5.656),ave(61.823,84.11,5.52),56],
 'liftcar':[ave(61.336,84.043,5.578),ave(62.107,85.806,5.417),73],
 'ticket':[pier(2.261,-23.504,1.55),pier(3.218,-21.97,1.09),56],
 'gate':[pier(-1.273,-18.91,1.604),pier(.096,-13.38,1.008),54],
 'quay':[pier(4.71,-51.77,2.144),pier(3.2,-29.26,5.2),55],
 'desk':[ave(61.72,86.55,127.56),ave(63.33,94.25,127.14),60]
};
function figureCam(key,light=0){
 const rec=cameraList[key];cam.near=['skyline','aerial','towers'].includes(key)?.58:.066;
 const [from,to,fov]=rec;cam.position.copy(from);cam.lookAt(to);cam.fov=fov;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
 ctl.target.copy(to);shot=key;
 grade(light);
 items.hero.visible=key!=='street'?key!=='aerial'&&key!=='promenade':true;
 stage.shadow(key==='street'?ave(-12,4,7):to,['skyline','towers','aerial'].includes(key),true);
 render(true);window.sampleReport={view:key,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,loaded:report};
 return window.sampleReport
}
function limitView(){
 const camera=cam.position;
 const a=ave.local(camera),b=pier.local(camera);
 const cabin=(a[2]>111&&a[2]<134&&Math.abs(a[0]-61.7)<11.35&&a[1]>81.5&&a[1]<99.1);
 const marineRange=Math.hypot(b[0],b[1],b[2]);
 const harbour=marineRange<185||items.vessel.getWorldPosition(vec()).distanceTo(camera)<176;
 items.office.visible=cabin||camera.distanceToSquared(items.office.position)<4100;
 items.vendor.visible=marineRange<90;items.pier.visible=harbour;
 for(let p of scene.children)if(p.userData.radius)p.visible=p.position.distanceToSquared(camera)<Math.min(p.userData.radius,p===items.cab?145:83)**2;
 const high=cam.position.y>84,above=cam.position.y>32;
 items.standTaxi.visible=items.standTaxi.position.distanceToSquared(camera)<42**2;
 items.trafficTaxi.visible=items.trafficTaxi.position.distanceToSquared(camera)<70**2;
 items.bus.visible=items.bus.position.distanceToSquared(camera)<90**2;
 items.van.visible=items.van.position.distanceToSquared(camera)<56**2;
 const hidden=!high&&a[1]>24.42&&a[1]<85&&Math.abs(a[0]-61.7)<8.9;
 function range(root,far){
   root.visible=far>0;if(!root.visible)return;
   for(let m of root.children)if(m.geometry?.boundingSphere){const s=m.geometry.boundingSphere;let x=s.center.x+m.position.x-camera.x,z=s.center.z+m.position.z-camera.z;
    m.visible=x*x+z*z<(far+s.radius)**2}
 }
 range(items.geo_central,hidden?0:high?1370:345);
 range(items.geo_island,hidden?0:high?3900:760);
 range(items.geo_facades,hidden?0:above?864:321);
 range(items.geo_roads,hidden||cabin?0:above?740:138);
 range(items.geo_avenue,hidden?42:above?368:104);
 range(items.geo_flora,above?163:59);
 
 for(let o of folks)o.obj.visible=o.obj.position.distanceToSquared(camera)<95**2;
 if(items.geo_flora)items.geo_flora.visible=camera.y<137&&!cabin;
 if(items.geo_interior)items.geo_interior.visible=camera.y<175&&a[1]>-102&&a[1]<225;
 items.geo_avenue.visible=!cabin&&camera.y<187&&Math.abs(a[0])<360&&a[1]<265;
 if(cabin)items.geo_roads.visible=false;
 items.geo_skyline.visible=(above||marineRange<95)&&!(Math.abs(b[0])<12&&b[1]<30&&b[1]>-39&&cam.position.y<15&&Math.abs(b[0])<5);
 if((shot==='skyline'||shot==='towers')&&cam.position.y>160)items.pier.visible=true;
 if(cabin)items.pier.visible=false;
 for(const [i,o] of (items.pool||[]).entries()){
   if(cabin){o.intensity=0;continue}
   if(marineRange<74){
      const x=[-3.95,3.91,2.1,6.1][i];
      o.position.copy(pier(x,[-18.51,-18.66,-27.66,-26.971][i],(b[2]>3.67?3.55:.088)+2.809));o.intensity=[28.01,25.2,20.3,18.4][i];o.distance=8.241;
   }else if(a[1]>=11.25&&a[0]>49&&a[0]<76.35){
      o.position.copy(ave([57.626,65.948,63.05,61.697][i],[27.,39.,56.863,81.445][i],[10.031,10.13,8.017,7.577][i]));
      o.distance=[17.,17.,13.,9.474][i];o.intensity=[101.,108.,69.,35.][i];
   }else{
      const u=Math.floor(a[0]/9)*9;
      o.position.copy(ave(u+[-3.12,8.61,19.27,13.8][i],[20.75,20.15,20.86,-33.76][i],7.154));
      o.distance=10.82;o.intensity=stage.state===3?48.63:27.03;
   }
 }
}

function render(force=false){
 limitView();
 cam.updateMatrixWorld(true);
 const near=pier.local(cam.position);
 if(low){
    renderer.render(scene,cam);
    window.budget={calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,pixels:view.width*view.height,frames:renderer.info.render.frame};
    return
 }
 const l=ave.local(cam.position),ar=Math.abs(l[0])<145&&Math.abs(l[1])<41&&cam.position.y<20&&l[1]<21.1;
 const afloat=Math.abs(near[0])<225&&near[1]>-41&&cam.position.y<50&&!(Math.abs(near[0])<13.6&&near[1]<37);
 const plane=afloat?1.4:ar?3.95:0;
 if(plane&&renderer.shadowMap.needsUpdate){const sc=renderer.getScissorTest();renderer.setScissorTest(true);renderer.setScissor(0,0,1,1);renderer.render(scene,cam);renderer.setScissorTest(sc);renderer.setScissor(0,0,innerWidth,innerHeight)}
 mt.reflect(cam,plane,force);
 renderer.render(scene,cam)
}
async function boot(){
 progress(.02,'啟動 3D　·　讀取街區');
 const detail=survey();const mats=lightStage(scene,renderer,low);
 Object.assign(zones,(await detail).zones);
 const g=Promise.all(['hero','taxi','traffic','crowd','pier','vendor','office'].map(k=>load(k)));
 const packages=['avenue','flora','central','facades','roads','interior','island','skyline'];
 const env=Promise.resolve(mats).then(async sky=>{
    stage=sky;mt=materials(stage,renderer,scene,low);
    for(let pass of [packages.slice(0,4),packages.slice(4)]){
      await Promise.all(pass.map(async k=>{let o=await loadTown(scene,k,mt,rigs);items['geo_'+k]=o;report[k]=o.children.length}))
    }
 });
 await Promise.all([g,env]);
 progress(.82,'車輛與行人');await new Promise(r=>requestAnimationFrame(r));initAvenue();initPier();initCast();initRoom();
  mergeHarbour(items);occlusion({scene,items,folks,zones});
 const taxi=items.taxi;
 const d=cloneSkin(model.crowd.scene.getObjectByName('Crowd_Driver')),seat=new T.Group();seat.add(d);place(seat,vec(-.144,0,.401),-Math.PI/2,1,taxi);paint(seat);
 const drv=new T.AnimationMixer(d);drv.clipAction(model.crowd.animations.find(c=>c.name==='Driver_Idle')).play();mixers.push(drv);items.driver=seat;
 mixers.forEach(m=>m.update(.115));scene.updateMatrixWorld(true);progress(.89,'日光與反射');
 const params={scene,cam,view,renderer,stage,items,folks,model,assets,mixers,rigs,zones,low,test,render};
 let sim=null;
 const inspect=q.get('view');
 if(inspect){figureCam(cameraList[inspect]?inspect:'street',Number(q.get('light'))||0);ctl.enabled=true}
 else {
    stage.grade(Math.max(0,Math.min(3,Number(q.get('light'))||0)));
    sim=play(params);render(true);
 }
 window.justView=(a,b)=>{if($('hud'))$('hud').style.display='none';return figureCam(a,b)};
 window.ready=true;ready=1;$('load').hidden=true;window.harbourReady?.();
 if(test)return;
 let last=performance.now(),samples=0,elapsed=0;renderer.setAnimationLoop(t=>{
   if(document.hidden||t-last<24)return;
   const span=t-last;let dt=Math.min(.105,span/1000);last=t;
   if(!cpu&&span<300){elapsed+=span;samples++;if(samples>21){const ms=elapsed/samples;let d=density;if(ms>43)d=Math.max(.37,d*.76);else if(ms<30)d=Math.min(1,d+.085);if(d!==density){density=d;resolution()}elapsed=0;samples=0}}
   if(sim)sim.tick(dt);else{stage.props.uClock.value=t*.001;ctl.update();mixers.forEach(m=>m.update(dt));render()}
 })
}
boot().catch(e=>{console.error(e.stack||e);window.harbourFail?.('未能載入　·　'+String(e.message).slice(0,110));window.problem=e.message})
