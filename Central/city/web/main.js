import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as cloneSkin} from 'three/addons/utils/SkeletonUtils.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {ave,pier,zone,vec,RAD,A,H,readJSON,getTown,loadTown} from './mesh.js';
import {lightStage,materials} from './surfaces.js';
const $=id=>document.getElementById(id);
const q=new URLSearchParams(location.search),test=q.has('check'),low=(matchMedia('(max-width:830px)').matches||q.has('eco'))&&!test;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(55,1,.055,5800),view=$('viewport');
const renderer=new T.WebGLRenderer({canvas:view,alpha:false,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:test});
renderer.setPixelRatio(test?1:Math.min(devicePixelRatio,low?1.22:1.65));renderer.setSize(innerWidth,innerHeight,false);
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.outputColorSpace=T.SRGBColorSpace;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
renderer.debug.onShaderError=(gl,program,vs,fs)=>{let err=gl.getShaderInfoLog(vs)+' '+gl.getShaderInfoLog(fs);console.error('GLSL '+err);window.problem=err};
const ctl=new OrbitControls(cam,view);ctl.enabled=false;ctl.enableDamping=true;
const gltf=new GLTFLoader(),assets={},model={},rigs={},items={},zones={},mixers=[],folks=[],dirty={};
let stage,mt,shot='',mobile=low,ready=0,report={},cameramode=0;
const progress=(value,label)=>{$('phase').textContent=label;$('gauge').value=value};
function resize(){cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false)}
addEventListener('resize',resize);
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
 const g=await gltf.loadAsync(assets[id].src);
 model[id]=g;return g
}
function spawn(id,pt,rot=0,parent=scene){
 let g=model[id],group=new T.Group();group.add(g.scene);place(group,pt,rot,1,parent);paint(group);
 return items[id]=group
}
function proto(key){return model.traffic.scene.getObjectByName(key)}
function streetObject(key,pt,rot=0){
 let p=proto(key);if(!p){console.warn('PROTOTYPE',key);return}
 let g=new T.Group();g.add(p.clone(true));paint(g);return place(g,pt,rot)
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
 const dress=zones.avenue;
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
 const room=spawn('office',ave(61.7,85.75,126),A);items.room=room;
 for(let u of [-4.5,.1,4.22])for(let v of [-2,-7,-11]){
  let l=new T.PointLight(0xffdbb4,9.3,7.1,1.71);l.position.set(u,2.94,v);room.add(l)
 }
}
function grade(v){
 stage.grade(v);for(let k of ['pier','office','vendor'])if(items[k])items[k].visible=true
}
const cameraList={
 'skyline':[zone(620,871,369),zone(-58,4,143),39],
 'towers':[zone(340,-667,202),zone(-73,12,190),45],
 'aerial':[ave(-117,.18,48.8),ave(16,-3.96,10.26),48],
 'street':[ave(-35.85,11.19,5.715),ave(13.47,2.52,10.98),52],
 'promenade':[ave(-34.56,16.62,5.735),ave(-4.72,13.05,9.05),58],
 'ferry':[pier(61,50,8.1),pier(14,12,.96),36],
 'counter':[pier(.05,-32.04,1.71),pier(.13,-11.34,1.655),57],
 'machine':[pier(4.29,-24.11,1.43),pier(5.38,-21.86,1.108),53],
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
function render(force=false){
 cam.updateMatrixWorld(true);
 const near=pier.local(cam.position);
 const l=ave.local(cam.position),ar=Math.abs(l[0])<145&&Math.abs(l[1])<41&&cam.position.y<20&&l[1]<21.1;
 const afloat=Math.abs(near[0])<225&&near[1]>-41&&cam.position.y<50&&!(Math.abs(near[0])<13.6&&near[1]<37);
 const plane=afloat?1.4:ar?3.95:0;
 if(force&&renderer.shadowMap.needsUpdate){renderer.render(scene,cam)}
 mt.reflect(cam,plane,force);
 renderer.render(scene,cam)
}
async function boot(){
 progress(.04,'香港島　／　1 : 1');
 Object.assign(assets,await readJSON('models/index.json'));
 const mats=lightStage(scene,renderer,low);
 await Promise.all(['avenue'].map(async k=>zones[k]=await getTown(k)));
 const sources=['pier','taxi','hero','crowd','traffic','vendor','office'];
 const g=Promise.all(sources.map(k=>load(k)));
 stage=await mats;mt=materials(stage,renderer,scene,low);
 progress(.17,'維港地形　／　建築輪廓');
 let count=0;
 const packages=['central','island','facades','avenue','skyline'];
 await Promise.all(packages.map(async k=>{
  const o=await loadTown(scene,k,mt,rigs);items['geo_'+k]=o;report[k]=o.children.length;
  count++;progress(.17+count/packages.length*.54,'建造街區　／　'+count+' · '+packages.length);
 }));
 await g;progress(.77,'車輛與行人');initAvenue();initPier();initCast();initRoom();
 mixers.forEach(m=>m.update(.115));scene.updateMatrixWorld(true);progress(.89,'日光與反射');
 figureCam(q.get('view')||'street',Number(q.get('light'))||0);
 window.justView=figureCam;window.ready=true;ready=1;$('load').hidden=true;
 if(test)return;
 ctl.enabled=true;let last=0;renderer.setAnimationLoop(t=>{let dt=Math.min(.08,(t-last)/1000);last=t;stage.props.uClock.value=t*.001;ctl.update();
 mixers.forEach(m=>m.update(dt));render()})
}
boot().catch(e=>{console.error(e.stack||e);$('phase').textContent=e.message;window.problem=e.message})
