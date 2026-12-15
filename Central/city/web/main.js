import {visibility,hudTiming} from './visibility.js';
import {initStreetLife} from './streetlife.js';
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
const q=new URLSearchParams(location.search),test=q.has('check'),low=false;
if(q.has('eco')){q.delete('eco');history.replaceState(null,'',location.pathname+(q.size?'?'+q:'')+location.hash)}
const scene=new T.Scene(),cam=new T.PerspectiveCamera(55,1,.055,5800),view=$('viewport');
const renderer=new T.WebGLRenderer({canvas:view,alpha:false,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:test});
renderer.setPixelRatio(devicePixelRatio || 1);renderer.setSize(innerWidth,innerHeight,false);
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.outputColorSpace=T.SRGBColorSpace;
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
renderer.debug.onShaderError=(gl,program,vs,fs)=>{let err=gl.getShaderInfoLog(vs)+' '+gl.getShaderInfoLog(fs);console.error('GLSL '+err);window.problem=err};
const ctl=new OrbitControls(cam,view);ctl.enabled=false;ctl.enableDamping=true;
const gltf=new GLTFLoader(),assets={},model={},rigs={},items={},zones={},mixers=[],folks=[],dirty={};
let cull,stage,mt,shot='',mobile=low,ready=0,report={},cameramode=0;
const progress=(value,label)=>{$('phase').textContent=label;$('gauge').value=value};
function resize(){if(renderer.getPixelRatio()!==devicePixelRatio)renderer.setPixelRatio(devicePixelRatio);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false)}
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
 const variants={hero:'models/Ching_v1.2.glb',crowd:'models/Commuters_v1.1.glb',office:'models/Office_28_v1.3.glb',pier:'models/Pier7_v1.3.glb'};
 const g=await gltf.loadAsync(variants[id]||assets[id].src);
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
 const run=select('06_RunInPlace').play(),jumpPose=select('07_Jump').play();
 run.setEffectiveWeight(0);jumpPose.setEffectiveWeight(0);jumpPose.setLoop(T.LoopOnce,1);jumpPose.clampWhenFinished=true;
 mixers.push(mixer);items.heroMove={mixer,idle,walk,hand,run,jumpPose};
 let roster=[['OfficeWalk','Office_Walk',ave(-15.7,17.52,4.124),A-Math.PI/2],['Umbrella','Rain_Walk',ave(5.8,16.42,4.124),A+Math.PI/2],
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
 'taxinose':[ave(-20.12,14.78,5.10),ave(-24.03,11.82,4.765),33],
 'taxitail':[ave(-29.62,13.18,5.34),ave(-24.97,11.88,4.82),36],
 'taxiprofile':[ave(-24.5,5.28,5.04),ave(-24.47,11.69,4.744),29],
 'taxibadge':[ave(-21.388,11.495,4.644),ave(-22.141,11.68,4.574),28],
 'taxidrive':[ave(-31.15,11.69,5.862),ave(-9.,11.69,6.71),50],
 'taxifold':[ave(-28.67,8.00,4.91),ave(-24.91,11.53,4.701),32],
 'buslane':[zone(-142.454,-91.097,5.702),zone(-159.277,-114.877,6.16),38.4921],
 'substructure':[zone(-129.4,-99.439,5.83),zone(-139.668,-107.129,6.03),44.0959],
 'islandbay':[zone(-139.224,-120.135,5.832),zone(-128.629,-114.107,6.026),45.7473],
 'concourse':[zone(-129.675,-74.86,5.79),zone(-141.595,-93.565,6.11),37.2991],
 'garden2':[zone(-258.773,295.534,38.49),zone(-274.747,342.954,14.09),29.8394],
 'promenade2':[zone(-278.221,330.125,14.675),zone(-273.378,347.992,15.46),45.7473],
 'garden3':[zone(-165.13,293.713,27.79),zone(-180.37,315.397,13.79),28.4093],
 'goods5':[zone(-38.283,216.728,6.24),zone(-27.202,224.049,5.381),36.1754],
 'wheelgate':[zone(232.29,34.57,6.1),zone(261.46,21.36,8.73),45.7473],
 'wheelbooth':[zone(238.9,42.65,5.78),zone(248.64,37.09,5.91),32.2688],
 'anchor':[zone(326.74,55.94,11.93),zone(300.63,43.09,7.97),32.2688],
 'eastshore':[zone(368.3,25.67,25.18),zone(261.46,21.36,28.65),39.7607],
 'henderson':[zone(160.4,-449.2,35),zone(297.7,-553.3,89.7),51],
 'boc':[zone(207.9,-262,66),zone(221,-681,153.42),51.8],
 'murray':[zone(194.6,-309,28),zone(335,-477,86),48.6],
 'bow':[zone(449,-25,58),zone(240.75,-650.125,199),35.1154],
 'fold':[zone(260,-812,304),zone(238,-660,324),37.2991],
 'door':[zone(228.06,-683.95,15.62),zone(233.67,-675.14,16),51.4814],
 'porch':[zone(246.16,-616.32,9),zone(246.74,-628.96,10),45.7473],
 'opposite':[zone(205,373,17),zone(233,1996,178),22.9982],
 'eastbank2':[zone(232,456,18),zone(1180,1110,84),29.0359],
 'foreshore':[zone(129,631,62),zone(-20,-36,105),42.5542],
 'centralwest':[zone(-521,410,141),zone(-64,-258,65),37.2991],
 'banknorth':[zone(80.668,-362.898,15),zone(37.438,-516.947,81),45.7473],
 'atrium':[zone(35.472,-505.347,6.15),zone(35.454,-535.286,10.2),44.0959],
 'lion':[zone(49.777,-509.894,5.68),zone(52.501,-514.284,5.3),27.1075],
 'undercroft':[zone(32.732,-545.112,6.92),zone(33.099,-529.341,11.18),45.7473],
 'shoreline':[zone(265,889,169),zone(-32,-149,161),36.18],
 'ifcnorth':[zone(-70.371,151.23,28),zone(-88.502,93.115,17.4),41.11],
 'financeroad':[zone(-106.125,140.816,7.27),zone(-96.266,98.243,18.5),38.49],
 'financestairs':[zone(-126.186,144.466,19.4),zone(-148.332,131.554,9.9),36.15],
 'season':[zone(-192.759,188.93,11),zone(-249.029,171.881,17),32.27],
 'hotel':[zone(-162.128,151.308,6.14),zone(-196.873,142.153,10.42),38.49],
 'pair':[zone(505.342,8.599,107),zone(335.664,68.883,6.1),36.1],
 'landing':[zone(343.087,124.962,3.36),zone(341.563,107.158,4.68),30.2],
 'roofwalk':[zone(316.174,92.525,5.736),zone(346.542,101.94,6.18),45.74],
 'canopy':[zone(51.28,99.22,5.862),zone(73.53,86.13,6.11),58],
 'forecourt':[ave(114.44,59.3,5.798),ave(103,98.2,6.761),54],
 'terminus':[zone(107.11,131.93,17.62),zone(57.72,87.47,5.07),51],
 'dispatch':[zone(141.50,180.14,5.93),zone(133.04,177.09,5.75),52], 
 'guideboard':[zone(129.74,172.39,5.82),zone(124.59,165.00,5.76),51],
 'pierrow':[zone(-500,581,70),zone(57,184,34),41],
 'trade':[zone(101,-179,68),zone(-222,-381,92),48],
 'garden':[zone(399.6,-176.3,79),zone(103.,-476.,72),53],
 'publicpiers':[zone(445,168,28),zone(295,60,12),42],
 'harbourfront':[zone(482,373,194),zone(-76,-87,33),40],
 'centralnorth':[zone(132.,510.,95),zone(1,-132.,95),52],
 'servicebays':[zone(141,193,45),zone(65.,38.,13.25),45],
 'return':[ave(140.7,169.1,8.17),ave(103.,62.11,17.01),56],
 'crossing':[ave(121.96,43.3,6.233),ave(123.,118.02,13.1),49.5],
 'eastbank':[ave(112.1,55.291,6.42),ave(155.526,84.771,17.741),53.5],
 'ifcEast':[ave(107.75,11.57,6.1),ave(68.4,2.61,12.44),50.5],
 'mancheung':[ave(-39.135,10.472,5.917),ave(27.433,10.175,7.521),47],
 'bay7':[pier(-7.127,-98.165,1.897),pier(4.41,-68.58,5.77),48],
 'centralroof':[zone(297.1,-52,187.9),zone(-100,-132,59),60],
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
 const rec=cameraList[key];cam.near=['skyline','aerial','towers','harbourfront','centralnorth','centralroof','pierrow','shoreline','trade','garden','pair','bow','fold','opposite','eastbank2','foreshore','centralwest'].includes(key)?1.52:.128;
 const [from,to,fov]=rec;cam.position.copy(from);cam.lookAt(to);cam.fov=fov;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
 ctl.target.copy(to);shot=key;
 grade(light);items.streetlife?.update(0);
 items.hero.visible=!key.startsWith('taxi')&&key!=='aerial'&&key!=='promenade';
 stage.shadow(key==='street'?ave(-12,4,7):to,['skyline','towers','aerial','harbourfront','centralnorth','centralroof','pierrow','shoreline','trade','garden','pair','bow','fold','opposite','eastbank2','foreshore','centralwest'].includes(key),true);
 render(true);window.sampleReport={view:key,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,loaded:report};
 return window.sampleReport
}
function limitView(){
 const camera=cam.position;
 const a=ave.local(camera),b=pier.local(camera);
 const cabin=(a[2]>111&&a[2]<134&&Math.abs(a[0]-61.7)<11.35&&a[1]>81.5&&a[1]<99.1);
 const marineRange=Math.hypot(b[0],b[1],b[2]);
 items.office.visible=cabin||camera.distanceToSquared(items.office.position)<4100;
 items.vendor.visible=marineRange<90;items.pier.visible=true;
 for(let p of scene.children)if(p.userData.radius)p.visible=p.position.distanceToSquared(camera)<p.userData.radius**2;
 for(let o of folks)o.obj.visible=o.obj.position.distanceToSquared(camera)<95**2;
 if(items.geo_flora)items.geo_flora.visible=true;
 if(items.geo_interior)items.geo_interior.visible=camera.y<175&&a[1]>-102&&a[1]<225;
 items.geo_avenue.visible=true;
 const liftHeight=camera.y;
 if(items.geo_ifc_mall)items.geo_ifc_mall.visible=liftHeight<115&&a[0]>-316&&a[0]<310&&a[1]>-241&&a[1]<281;
 if(items.geo_two_office)items.geo_two_office.visible=liftHeight>47&&camera.distanceToSquared(items.office.position)<92000;
 if(items.geo_one_inside)items.geo_one_inside.visible=a[0]>-406&&a[0]<168&&a[1]>-377&&a[1]<232&&liftHeight<218;
 if(items.geo_exchange_inside)items.geo_exchange_inside.visible=a[0]>-275&&a[0]<275&&a[1]>-380&&a[1]<125&&liftHeight<174;
 if(items.geo_roads)items.geo_roads.visible=true;
 items.geo_skyline.visible=true;
 for(const [i,o] of (items.pool||[]).entries()){
   if(cabin){o.intensity=0;continue}
   if(a[0]>-126&&a[0]<105&&a[1]>29&&a[1]<77&&camera.y>4.31&&camera.y<23.05){
      const z=camera.y>=19?22.46:camera.y>=14.44?17.93:camera.y>=10?13.56:8.614;
      const x=3.833+Math.floor(a[0]/7.666)*7.666,y=3.477+Math.floor(a[1]/6.954)*6.954;
      o.position.copy(ave(x+(i>1?3.833:-3.833),y+(i%2?3.477:-3.477),z));o.distance=12.316;o.intensity=i===1?31.351:24.205;continue
   }
   const stop=zones.avenue?.exchange;
   if(stop&&a[1]>-157&&a[1]<-72&&a[2]<12.91&&Math.abs(a[0])<51){
      const bays=stop.axes;
      let order=bays.map(([,w,axis])=>{
        const [u,v]=axis[0],[r,s]=axis[1],l=r-u,d=s-v;
        const f=T.MathUtils.clamp(((camera.x-u)*l+(-camera.z-v)*d)/(l*l+d*d),.08,.94);
        const x=u+l*f,y=v+d*f;
        return [Math.hypot(camera.x-x,camera.z+y),x,y,l,d]
      }).sort((a,b)=>a[0]-b[0]);
      const [,x,y,l,d]=order[i%3];
      o.position.copy(zone(x+(i===3?l*.24:0),y+(i===3?d*.24:0),7.983));
      o.distance=10.41;o.intensity=i===0?39.22:27.14;
   }else if(marineRange<74){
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
 limitView();cull?.(cam);
 cam.updateMatrixWorld(true);
 const near=pier.local(cam.position);
 const l=ave.local(cam.position),ar=cam.position.y<20&&(
   (Math.abs(l[0])<145&&Math.abs(l[1])<41&&l[1]<21.1)||
   (l[0]>81&&l[0]<216&&l[1]>13&&l[1]<272));
 const afloat=Math.abs(near[0])<395&&near[1]>-251&&cam.position.y<50&&!ar&&!(Math.abs(near[0])<13.6&&near[1]<37)&&(near[1]>-34.||cam.position.x>303.);
 const plane=afloat?1.4:ar?(l[1]>20?3.94:3.95):0;
 if(plane&&renderer.shadowMap.needsUpdate){const sc=renderer.getScissorTest();renderer.setScissorTest(true);renderer.setScissor(0,0,1,1);renderer.render(scene,cam);renderer.setScissorTest(sc);renderer.setScissor(0,0,innerWidth,innerHeight)}
 mt.reflect(cam,plane,force);
 renderer.render(scene,cam)
}
async function boot(){
 progress(.012,'連接資源　／　中環');
 const mats=lightStage(scene,renderer,low);
 let pre=0;
 const step=()=>{pre++;progress(.015+pre*.026,'載入模型與街道　'+pre+' / 18')};
 const streets=['avenue','interior','footprints','roads','coast'].map(async k=>{zones[k]=await getTown(k);step()});
 const pts=['marine','office','taxi','vending'].map(async k=>{zones[k]=await readJSON('models/'+k+'_points.json?v=1.3.1');step()});
 const sources=['hero','taxi','traffic','crowd','pier','vendor','office'];
 const g=readJSON('models/index.json?v=1.3.1').then(a=>{Object.assign(assets,a);step();return Promise.all(sources.map(async k=>{await load(k);step()}))});
 await Promise.all([g,...streets,...pts,mats.then(v=>{stage=v;step()})]);mt=materials(stage,renderer,scene,low);
 progress(.487,'維港地形　／　建築輪廓');
 let count=0;
 const packages=['central','island','facades','avenue','skyline','flora','roads','interior',...new Set(Object.values(zones.interior.rooms||{}).map(r=>r.pack).filter(Boolean))];
 await Promise.all(packages.map(async k=>{
  const o=await loadTown(scene,k,mt,rigs);items['geo_'+k]=o;report[k]=o.children.length;
  count++;progress(.487+count/packages.length*.264,'建造街區　／　'+count+' · '+packages.length);
 }));
 await g;progress(.77,'車輛與行人');initAvenue();initPier();initCast();initRoom();
 mergeHarbour(items);occlusion({scene,items,folks,zones});
 const taxi=items.taxi;
 const d=cloneSkin(model.crowd.scene.getObjectByName('Crowd_Driver')),seat=new T.Group();seat.add(d);place(seat,vec(-.144,0,.401),-Math.PI/2,1,taxi);paint(seat);
 const drv=new T.AnimationMixer(d);drv.clipAction(model.crowd.animations.find(c=>c.name==='Driver_Idle')).play();mixers.push(drv);items.driver=seat;
 mixers.forEach(m=>m.update(.115));scene.updateMatrixWorld(true);progress(.89,'日光與反射');
 const params={scene,cam,view,renderer,stage,items,folks,model,assets,mixers,rigs,zones,low,test,render};
 items.streetlife=params.streetlife=initStreetLife({...params,streetObject,paint,place,spawn});
 params.streetlife.update(0);scene.updateMatrixWorld(true);cull=visibility(items,scene);
 let sim=null;
 const inspect=q.get('view');
 if(inspect){figureCam(cameraList[inspect]?inspect:'street',Number(q.get('light'))||0);ctl.enabled=true}
 else {
    stage.grade(Math.max(0,Math.min(3,Number(q.get('light'))||0)));
    sim=play(params);render(true);
 }
 window.justView=(a,b)=>{if($('hud'))$('hud').style.display='none';return figureCam(a,b)};
 window.ready=true;ready=1;window.centralResolution=()=>({screen:[view.clientWidth,view.clientHeight],pixels:[view.width,view.height],scale:renderer.getPixelRatio(),batches:renderer.info.render.calls,drawn:renderer.info.render.triangles});$('load').hidden=true;
 if(test){
    const clay=new T.MeshStandardMaterial({color:0xc6bfb4,roughness:.77,metalness:0,side:T.DoubleSide});
    window.checkModel=(on)=>{
      if(on){
        scene.overrideMaterial=clay;stage.sky.visible=false;scene.fog=null;
        scene.background=new T.Color(0xa6b8c2);$('hud').style.visibility='hidden';
        renderer.render(scene,cam);
      }else{
        scene.overrideMaterial=null;stage.sky.visible=true;scene.background=null;
        $('hud').style.visibility='';stage.grade(stage.state);render(true)
      }
    };
    return;
 }
 const perf=hudTiming(renderer);let last=performance.now();renderer.setAnimationLoop(t=>{perf(t);
   let dt=Math.min(.08,(t-last)/1000);last=t;if(document.hidden)return;
   if(sim)sim.tick(dt);else{stage.props.uClock.value=t*.001;ctl.update();params.streetlife.update(dt);mixers.forEach(m=>m.update(dt));render()}
 })
}
boot().catch(e=>{console.error(e.stack||e);$('phase').textContent=e.message;window.problem=e.message})
