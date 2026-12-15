import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=id=>document.getElementById(id), v=(...a)=>new T.Vector3(...a),D=Math.PI/180;
const spec={
ferry:['雙層小輪','HARBOUR FERRY','維多利亞港',[-1.18,.37,-.696],'收起艙門','雙層客艙以木條長椅、深綠窗框和白色上蓋分層。沿舷側靠近扶手，檢查乘客門的摺疊方向。','原生工程包含小輪、七號碼頭和海面。GLB 為獨立船體。'],
taxi:['市區的士','URBAN TAXI','民祥街',[.95,.43,-1.16],'打開車門','銀色車頂、紅漆車身，銀色皇冠鑲在水平格柵上。四扇門各有一個鉸位，門內側保留扶手、縫線和車窗膠邊。','前後軸距 2.785 米。車頭朝局部 +X，方向盤在車身右側。'],
bus:['雙層巴士','DOUBLE DECKER','交易廣場',[.85,.32,-1.16],'打開車門','雙層客艙、上落車梯級、分離車門和輪組。轉至上層窗邊觀察座椅與扶杆。','BLEND 另附街道設施、客貨車等原型。'],
pier:['七號碼頭','CENTRAL PIER 7','中環海旁',[.99,.68,.96],'打開閘機','從售票處到上下兩層登船口。棧橋兩側均有立柱、欄杆、燈具和獨立玻璃閘翼。','建築底圖採用地政總署分體輪廓。內部為藝術重建。'],
vendor:['自動售賣機','COLD DRINKS','候船大堂',[.56,.185,1.6],'買一罐茶','壓下選擇鍵，沿貨道落罐。取貨蓋以獨立轉軸揭開，可見貨槽內的飲料。','三種包裝各有獨立 GLB。機內售價為虛構遊戲數值。'],
hero:['阿澄','CHING','人物習作',[-.42,.11,-1.6],'步行','深色外套、圓框眼鏡與隨身斜袋。切換待機和原地步行，從側面觀察膝蓋及足部。','依角色設定製作的原創網格，沒有嵌入人物照片。'],
office:['海景辦公室','HARBOUR OFFICE','國金二期 · 28 樓',[.05,.02,-1],'坐到工位','從入口看向臨海一側的工位。走近座椅可看到屏幕支架、桌燈、抽屜和電腦。','辦公室屬虛構內景，並非現有公司的實地平面圖。'],
crowd:['候船乘客','COMMUTERS','中環海旁',[.32,.18,-1.6],'暫停動作','上班族、打傘行人、候船乘客、背袋行人與司機各自帶有獨立骨架和動作。','此處將角色並排展示。載入單一角色時保留其完整骨架。'],
tea:['凍茶','ICED TEA','飲品系列',[.44,.24,1.25],'轉到背面','從鋁質捲邊、印刷瓶身到罐頂拉環，獨立檢查看得見的接合位。','BLEND 含售賣機和其他飲品。'],
soda:['汽水','SODA','飲品系列',[.44,.24,1.25],'轉到背面','獨立的罐裝飲品，可與售賣機出貨口連動。','BLEND 含售賣機和其他飲品。'],
water:['樽裝水','SPRING WATER','飲品系列',[.44,.24,1.25],'轉到背面','瓶身的環紋、商標帶、瓶肩和瓶蓋分開建模。','BLEND 含售賣機和其他飲品。'],
traffic:['街道設施','STREET FURNITURE','民耀街',[.77,.45,-1.58],'切換燈號','路牌、信號燈、路燈、行人圍欄及排水溝均有各自的根節點。','為便於查看，這裡將各類原型分開排列，獨立 GLB 保留共用基準點。']
}
const keys=Object.keys(spec),params=new URLSearchParams(location.search), shot=params.has('shot'),single=params.has('still');
const number=n=>String(n).padStart(2,'0');
if(shot)document.body.classList.add('clean');
if(location.pathname.includes('/models-')||location.pathname.includes('/gallery/'))$('world').hidden=false;
const renderer=new T.WebGLRenderer({canvas:$('screen'),antialias:true,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:single});
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.outputColorSpace=T.SRGBColorSpace;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate=false;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(31,1,.001,3000),ctl=new OrbitControls(cam,renderer.domElement);
ctl.enableDamping=!single;ctl.dampingFactor=.115;ctl.zoomSpeed=1.13;ctl.maxPolarAngle=.56*Math.PI;
const gltf=new GLTFLoader(),pmrem=new T.PMREMGenerator(renderer);
const hemi=new T.HemisphereLight(0xe3efff,0xffe1c3,.72),key=new T.DirectionalLight(0xffefcc,3.1),rim=new T.DirectionalLight(0xc2e6ff,1.14);
key.castShadow=true;key.shadow.mapSize.setScalar(single?2048:Math.min(2048,renderer.capabilities.maxTextureSize));
key.shadow.bias=-.00016;key.shadow.radius=3.3;scene.add(key,hemi,rim);
const floor=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShadowMaterial({color:0x192222,transparent:true,opacity:.32,polygonOffset:true,polygonOffsetFactor:1,depthWrite:false}));
floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
const backdrop=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{night:{value:0},office:{value:0}},vertexShader:'varying vec2 st; void main(){st=uv;gl_Position=vec4(position.xy,.99999,1.);}',fragmentShader:`
varying vec2 st; uniform float night; uniform float office;
void main(){
 float s=smoothstep(0.,1.,st.y);
 vec3 paper=mix(vec3(.735,.733,.683),vec3(.93,.949,.93),s);
 paper+=.082*exp(-6.*length((st-vec2(.22,.52))*vec2(.82,1.5)));
 paper+=.03*(.6-st.x);vec3 navy=mix(vec3(.098,.146,.174),vec3(.17,.279,.329),s);
 navy+=.16*exp(-3.*length(st-vec2(.34,.6)));
 vec3 c=mix(paper,navy,night);
 c=mix(c,mix(vec3(.62,.8,.89),vec3(.117,.208,.3),night),office);
 c+=(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5)*.007;
 gl_FragColor=vec4(c,1.);
}`}));
backdrop.frustumCulled=false;backdrop.renderOrder=-100;scene.add(backdrop);
const plane=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{opacity:{value:.2}},vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 st;uniform float opacity;void main(){vec2 p=(st-.5)*2.;float o=max(0.,1.-dot(p,p));gl_FragColor=vec4(.03,.10,.11,o*o*opacity);}'}));
plane.rotation.x=-Math.PI/2;plane.renderOrder=-1;scene.add(plane);
let idx=0,obj,raw,bbox,center,size,dist,radius,night=false,disposed=0,toggle=false,prog=0,animating=0,mode='ferry',time=0,ready=false,stage=0,mix,actions=[],data,marine,vending,lights=[],triggers=[],chair,token=0,dirty=true,busy=false;
const mark=()=>{dirty=true;renderer.shadowMap.needsUpdate=true};
const contactRT=new T.WebGLRenderTarget(512,512,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
const contactCamera=new T.OrthographicCamera(-1,1,1,-1,.001,150),umax={value:1};
const matte=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide});
matte.onBeforeCompile=shader=>{
 shader.uniforms.uMax=umax;
 shader.vertexShader='varying float gap;\n'+shader.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ngap = -mvPosition.z;');
 shader.fragmentShader='uniform float uMax; varying float gap;\n'+shader.fragmentShader.replace('#include <opaque_fragment>','#include <opaque_fragment>\ngl_FragColor=vec4(vec3(1.-smoothstep(0.,uMax,gap)),1.);')
};
plane.material.fragmentShader=`varying vec2 st;uniform sampler2D mask;uniform float opacity;
void main(){vec2 pt=vec2(st.x,1.-st.y);float m=.0;
for(int i=0;i<12;i++){float t=6.2831853*float(i)/12.;vec2 d=vec2(cos(t),sin(t));m+=.54*texture2D(mask,pt+d*.007,1.25).r+.46*texture2D(mask,pt+d*.026,3.38).r;}
gl_FragColor=vec4(.043,.065,.063,opacity*m/12.);}`;
plane.material.uniforms.mask={value:contactRT.texture};plane.material.uniforms.opacity.value=.61;
function contact(){
 if(mode==='office')return;
 const W=Math.max(size.x*1.56,radius*.81),H=Math.max(size.z*1.56,radius*.81);
 Object.assign(contactCamera,{left:-W/2,right:W/2,bottom:-H/2,top:H/2,near:.0002,far:radius*6});
 contactCamera.position.set(0,-size.y*.5-.0009,0);contactCamera.up.set(0,0,1);contactCamera.lookAt(0,0,0);contactCamera.updateProjectionMatrix();
 umax.value=mode==='ferry'?4.7:mode==='pier'?7.1:radius*.36;
 plane.scale.set(W,H,1);plane.visible=floor.visible=backdrop.visible=false;
 scene.overrideMaterial=matte;renderer.setRenderTarget(contactRT);renderer.setClearColor(0);renderer.render(scene,contactCamera);
 renderer.setRenderTarget(null);scene.overrideMaterial=null;plane.visible=floor.visible=backdrop.visible=true;
}
function displays(){
 if(mode==='office'){
 const target=obj.getObjectByName('Screen_Work');
 if(!target)throw Error('找不到顯示器');
 const c=document.createElement('canvas');c.width=1280;c.height=720;
 const ctx=c.getContext('2d'),map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.flipY=false;map.anisotropy=4;
 const m=new T.MeshBasicMaterial({map,toneMapped:false,side:T.DoubleSide});
 target.traverse(n=>{if(n.isMesh)n.material=m});
 const offset=1+Math.round(time/1000)%5;
 const text=(s,x,y,p=24,color='#e6e8d9',w=600)=>{ctx.fillStyle=color;ctx.font=w+' '+p+'px system-ui, Harbour';ctx.fillText(s,x,y)};
 const bg=ctx.createLinearGradient(0,0,1250,730);bg.addColorStop(0,'#122d32');bg.addColorStop(1,'#0f1d24');ctx.fillStyle=bg;ctx.fillRect(0,0,1280,720);
 text('▰▰   維港調度所',52,65,28,'#ffca67');text('船務系統     /     中環',342,64,23);text('18 : 42     HKT',1000,64,24);
 ctx.fillStyle='#55716f';ctx.fillRect(48,94,1184,2);
 text('中環  →  尖沙咀',48,194,52,'#f1ecde',800);text('七號碼頭     07',940,189,36,'#86cbbb');
 let xs=[56,284,632,886,1070];
 ['開航','船名','月台','狀態','登船'].forEach((a,i)=>text(a,xs[i],286,23,'#82a49d'));
 [['18 : 45','海風  07','上層','登船中','03 min'],['18 : 55','晨光  11','下層','候船','13 min'],['19 : 05','映月  04','上層','預定','23 min']].forEach((r,j)=>{
 let y=360+j*93;ctx.fillStyle=j?'#1a3438':'#28534f';ctx.fillRect(44,y-47,1189,76);
 r.forEach((a,i)=>text(a,xs[i],y+4,31,j===0?'#f9ce78':'#cfdfd9'))
 });
 text('85.2    /    頻道正常',54,663,24,'#6ebfac');text('AFTERWAVE      //      運作示例',830,663,22,'#aebab1');
 }
 if(mode==='vendor'){
 const root=obj.getObjectByName('Vending')||raw.scene;
 for(const [w,h,x,y,z,str] of [[.208,.064,.424,1.537,.432,'凍飲   READY'],[.142,.040,.424,1.406,.437,'$ 10.0']]){
 const c=document.createElement('canvas');c.width=384;c.height=116;const ct=c.getContext('2d');const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;
 const q=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tx,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-2}));
 q.position.set(x,y,z);root.add(q);let prev='';
 triggers.push(t=>{const name=(t>.56&&y>1.45)?'請取貨':str;if(name===prev)return;prev=name;
 ct.fillStyle='#092322';ct.fillRect(0,0,384,116);ct.fillStyle=y>1.45?'#a3f7d6':'#ffc774';ct.textAlign='center';ct.font=y>1.45?'bold 51px system-ui, Harbour':'bold 83px monospace';ct.fillText(name,192,y>1.45?79:86);tx.needsUpdate=true})
 }
 }
}
function resize(){
 const W=innerWidth,H=innerHeight;
 cam.aspect=W/H;renderer.setPixelRatio(single?1:Math.min(2,devicePixelRatio));renderer.setSize(W,H,false);
 cam.clearViewOffset();
 if(!shot){const width=W<=900||H<476;
 cam.setViewOffset(W,H,Math.round(width?0:.049*W),Math.round(width?-.025*H:-.015*H),W,H)}
 cam.updateProjectionMatrix();if(ready){align();if(single)render()}dirty=true
}
function align(){
 if(mode==='office'){
  const dest=toggle?[3.55,1.218,-8.267]:[.11,1.57,-.55],target=toggle?[3.55,1.19,-9.01]:[1.74,1.37,-8.27];
  cam.fov=toggle?50:65;cam.near=.016;cam.far=380;
  cam.position.set(...dest);ctl.target.set(...target);ctl.minDistance=.065;ctl.maxDistance=23;
 }else{
  cam.fov=mode==='pier'?34:30;let dir=v(...spec[mode][3]).normalize();
  if(params.get('angle')==='back')dir.set(-dir.x,dir.y*1.33,-dir.z);
  const right=v().crossVectors(v(0,1,0),dir).normalize(),up=v().crossVectors(dir,right).normalize();
  const tan=Math.tan(cam.fov*Math.PI/360),fW=shot?.90:innerWidth<901?.892:.712,fH=shot?.87:innerWidth<901?.515:.662;
  dist=0;
  for(let i=0;i<8;i++){
    const p=v((i&1?1:-1)*size.x,(i&2?1:-1)*size.y,(i&4?1:-1)*size.z).multiplyScalar(.5);
    dist=Math.max(dist,p.dot(dir)+Math.max(Math.abs(p.dot(right))/(tan*cam.aspect*fW),Math.abs(p.dot(up))/(tan*fH)));
  }
  if(['bus','ferry','taxi','hero','pier'].includes(mode))dist*=mode==='pier'?.87:mode==='ferry'?.912:mode==='hero'?.925:.936;
  cam.near=Math.max(.00034,radius*.002);cam.far=radius*42+20;
  cam.position.copy(dir).multiplyScalar(dist);ctl.target.set(0,0,0);
  ctl.minDistance=.033*radius;ctl.maxDistance=Math.max(8*radius,dist*3.5);
 }
 ctl.update();cam.updateProjectionMatrix();dirty=true
}
function lighting(){
 const room=mode==='office';
 document.body.classList.toggle('room',room);document.documentElement.classList.toggle('night',night);
 $('time').textContent=night?'藍調':'日光';
 renderer.toneMappingExposure=night?1.08:1.016;
 scene.environmentIntensity=room?(night?.23:1.03):(night?.42:.70);
 hemi.intensity=night?.84:room?.65:.6;key.color.setHex(night?0xffc683:0xffedcf);rim.color.setHex(night?0x94ceff:0xc4e3fa);
 key.intensity=night?1.35:2.64;rim.intensity=night?1.47:1.03;floor.material.opacity=['ferry','pier'].includes(mode)?(night?.12:.075):(night?.32:.205);
 backdrop.material.uniforms.night.value=+night;backdrop.material.uniforms.office.value=+room;floor.visible=plane.visible=!room;
 for(const l of lights)l.intensity=night?14:9;
 mark()
}
function msg(x){$('notify').textContent=x;$('notify').classList.add('on');clearTimeout(token);token=setTimeout(()=>$('notify').classList.remove('on'),1800)}
function refresh(){
 const group=spec[mode],d=data[mode];idx=keys.indexOf(mode);
 for(const [k,j] of Object.entries({name:0,eng:1,series:2,verb:4,tit:0,descr:5,notes:6}))$(k).textContent=group[j];
 $('version').textContent='v'+d.version;$('glb').href=d.src;$('blend').href=d.blend;
 $('index').textContent='№ '+number(idx+1);$('idx').textContent=number(idx+1)+' / '+number(keys.length);
 $('params').replaceChildren();for(const [row,value] of [['三角面',d.triangles.toLocaleString('en-US')],['材質',d.materials],['節點',d.nodes],['GLB',(d.bytes/1048576).toFixed(2)+' MB'],['動作片段',d.clips.length]]){
  const t=document.createElement('dt'),c=document.createElement('dd');t.textContent=row;c.textContent=value;$('params').append(t,c)
 }
 Array.from($('catalog').children).forEach((c,i)=>{c.setAttribute('aria-current',String(i===idx));if(i===idx&&innerWidth<901)c.scrollIntoView({block:'nearest',inline:'center'})});
 $('details').hidden=true;$('action').classList.remove('active')
}
function bind(){
 let lever=(name,deg,axis='y')=>{
  const ob=obj.getObjectByName(name);if(!ob){console.warn('MISSING',mode,name);return}
  const initial=ob.rotation[axis];triggers.push(s=>{ob.rotation[axis]=initial+deg*D*s});
 };
 if(mode==='ferry'){
  for(const door of marine.vessel_doors.filter(d=>d.side==='port'))for(const h of door.hinges)lever(h.node,-h.swing_deg);
 }
 if(mode==='pier')for(const g of marine.gates)for(const h of g.hinges)lever(h.node,h.swing_deg);
 if(mode==='taxi')for(const [n,d] of Object.entries({FL:-66,FR:66,RL:-61,RR:61}))lever('Door_'+n,d);
 if(mode==='bus')for(let d of ['Board','Exit'])for(let i of [1,2])lever('B_'+d+'_leaf_'+i,i===1?-86:86);
 if(mode==='vendor'){
  const flap=obj.getObjectByName('Vend_Flap'),can=obj.getObjectByName('Vend_Out_Tea'),btn=obj.getObjectByName('Vend_Button_Tea');
  if(!flap||!can||!btn)throw Error('售賣機的部件缺失');
  const origin=can.position.clone(),z=btn.position.z;
  triggers.push(s=>{const fall=Math.min(1,s*1.7);can.position.copy(origin);can.position.y-=.288*fall*fall;can.position.z+=.092*Math.min(1,Math.max(0,(s-.49)*2.3));btn.position.z=z-.006*Math.sin(Math.min(1,s*3)*Math.PI);flap.rotation.x=-102*D*T.MathUtils.smoothstep(s,.49,1)})
 }
 if(['tea','water','soda'].includes(mode))triggers.push(s=>obj.rotation.y=s*Math.PI);
 if(mode==='traffic'){
  obj.traverse(o=>{if(o.isMesh)for(const m of [o.material].flat())if(m.emissive&&/TR_(Stop|Wait|Go|PedStop|PedWalk)/.test(m.name)){
    let e=m.emissive.clone();if(e.r+e.g+e.b===0)e.copy(m.color);
    triggers.push(s=>{m.emissive.copy(e);m.emissiveIntensity=/Wait/.test(m.name)?0:(/Go|Walk/.test(m.name)===(s>.5)?4:.01)})
  }})
 }
 if(mode==='hero'||mode==='crowd'){
   mix=new T.AnimationMixer(raw.scene);
   const clips=raw.animations;
   if(mode==='hero'){
    actions=['01_Idle','03_WalkInPlace'].map(n=>mix.clipAction(T.AnimationClip.findByName(clips,n)).play());
    actions[1].weight=0;triggers.push(s=>{actions[0].setEffectiveWeight(1-s);actions[1].setEffectiveWeight(s)})
   }else{actions=clips.map(c=>mix.clipAction(c).play());triggers.push(s=>mix.timeScale=1-s)}
 }
 triggers.forEach(f=>f(0));
}
function arrange(){
 if(mode==='crowd') {
   for(let [j,name] of ['OfficeWalk','FerryWait','Umbrella','SatchelWalk','Driver'].entries()){
     const q=obj.getObjectByName('Crowd_'+name);
     if(q)q.position.x=(j-2)*1.29
   }
 }
 if(mode==='traffic'){
  let props=['TR_Van','TR_TrafficLight','TR_PedSignal','TR_RoadSign','TR_NoEntry','TR_KeepLeft','TR_StreetName','TR_StreetLamp','TR_StreetLampSingle','TR_Gully','TR_Fence','TR_Zebra','TR_LineDoubleYellow','TR_LaneArrow','TR_BoxJunction','TR_StopLine','TR_LaneDash'];
  const q=obj.getObjectByName('TR_Bus12M');if(q)q.visible=false;
  let locs=[[4,0,1],[-1.8,0,1],[-3,0,1],[.1,0,1],[-4,0,1],[-5.1,0,1],[-6.5,0,1],[-8,0,2],[8,0,2],[.6,0,-2],[-2.6,0,-1.5],[3,0,-3],[0,0,-6],[-3.4,0,-4],[0,0,10],[2,0,-1.35],[2,0,-5.2]];
  props.forEach((p,i)=>{const a=obj.getObjectByName(p);if(a)a.position.fromArray(locs[i])})
 }
 obj.updateMatrixWorld(true);bbox=new T.Box3();
 obj.traverseVisible(o=>{if(!o.isMesh)return;if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingBox()}if(o.isInstancedMesh)o.computeBoundingBox();if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
 const b=(o.boundingBox||o.geometry.boundingBox).clone().applyMatrix4(o.matrixWorld);bbox.union(b)});
 center=bbox.getCenter(v());size=bbox.getSize(v());radius=.5*size.length();
 if(!isFinite(radius)||radius<.02)throw Error('模型尺寸無效');
 if(mode!=='office')obj.position.sub(center);else{
  for(let x of [-4.4,.15,4.3])for(let z of [-2,-7,-11.4]){
    let l=new T.PointLight(0xffe8cb,8,7.5,1.55);l.position.set(x,2.94,z);obj.add(l);lights.push(l)
  }
 }
 plane.scale.set(Math.max(size.x*1.45,size.z*.36),Math.max(size.z*1.33,size.x*.38),1);plane.position.y=-size.y*.5-radius*.0011;
 floor.scale.setScalar(radius*38);floor.position.y=-size.y*.5-radius*.001;
 key.position.set(3.3,5,-2.1);if(['vendor','water','tea','soda','office'].includes(mode))key.position.z=2.8;
 key.position.normalize().multiplyScalar(radius*3.7);rim.position.set(-2,2.7,-key.position.z/radius*2.7);
 let r=radius*1.23;
 key.shadow.normalBias=.00068*radius;Object.assign(key.shadow.camera,{left:-r,right:r,bottom:-r,top:r,near:.1*radius,far:7*radius});key.shadow.camera.updateProjectionMatrix();
 obj.traverse(o=>{if(!o.isMesh)return;const mats=[o.material].flat();o.receiveShadow=true;o.castShadow=!mats.every(m=>m.transparent&&m.opacity<.52);for(let m of mats){
 if(m.transparent&&m.opacity<.82)m.depthWrite=false;
 if(m.name==='Cab_Red'){m.roughness=.222;m.metalness=.27}
 }});
}
function free(group){
 const all=new Set();group.traverse(o=>{if(o.geometry)all.add(o.geometry);if(o.skeleton)all.add(o.skeleton);
 if(o.isInstancedMesh)all.add(o);
 for(const m of [o.material].flat())if(m){all.add(m);for(const p of Object.values(m))if(p?.isTexture)all.add(p)}});
 all.forEach(x=>x.dispose?.());group.removeFromParent()
}
const label={ferry:'打開艙門',taxi:'關上車門',bus:'關上車門',pier:'關上閘機',vendor:'取走飲品',hero:'停下',crowd:'播放動作',office:'退回入口',traffic:'切換燈號'};
function front(kind='crest'){
 if(mode!=='taxi'||!ready)return;
 const pos=kind==='crest'?[2.684,.623,-.091]:kind==='grille'?[3.984,.726,-.15]:[6.52,1.11,-.08];
 const target=kind==='crest'?[2.326,.595,0]:kind==='grille'?[2.32,.585,0]:[2,.82,0];
 cam.position.set(...pos).sub(center);ctl.target.set(...target).sub(center);cam.fov=kind==='crest'?33:kind==='grille'?32:29;
 cam.near=.002;ctl.minDistance=.046;cam.updateProjectionMatrix();ctl.update();mark();render()
}
function act(){
 if(!ready||busy)return;toggle=!toggle;
 $('verb').textContent=toggle?(label[mode]||'回到正面'):spec[mode][4];$('action').classList.toggle('active',toggle);
 if(mode==='office')align();
 if(mode==='pier'){if(toggle){cam.fov=63;cam.near=.016;cam.position.set(-1.56,1.59,18.55).sub(center);ctl.target.set(0,1.02,13.41).sub(center);ctl.minDistance=.08;ctl.update();cam.updateProjectionMatrix()}else align()}
 animating=1;
 if(single){prog=+toggle;triggers.forEach(f=>f(prog));mix?.update(.25);animating=0;contact();mark();render()}
}
function reset(){
 if(!ready)return;toggle=false;prog=0;animating=0;triggers.forEach(f=>f(0));mix?.setTime(0);refresh();align();contact();mark();if(single)render()
}
function render(){renderer.render(scene,cam);dirty=false}
async function select(k){
 if(!keys.includes(k))k='ferry';
 const id=++stage;ready=false;window.ready=false;busy=true;mode=k;toggle=false;prog=0;animating=0;
 $('status').textContent='載入 '+spec[k][0];$('progress').style.setProperty('--p','6%');$('progress').hidden=false;
 $('action').disabled=true;
 const url=new URL(location.href);url.searchParams.set('asset',k);history.replaceState(null,'',url);
 refresh();
 try{
  const res=await gltf.loadAsync(data[k].src,e=>{if(id===stage&&e.total)$('progress').style.setProperty('--p',(95*e.loaded/e.total)+'%')});
  if(id!==stage){free(res.scene);return}
  mix?.stopAllAction();mix=null;triggers=[];actions=[];lights=[];if(obj)free(obj);
  raw=res;obj=new T.Group();obj.add(res.scene);scene.add(obj);arrange();bind();displays();triggers.forEach(f=>f(0));align();lighting();mix?.update(shot?.27:0);contact();
  ready=true;busy=false;$('badge').hidden=k!=='taxi';if(k==='taxi'&&['crest','front','grille'].includes(params.get('angle')))front(params.get('angle'));
  if(params.has('active'))act();mark();render();$('action').disabled=false;$('progress').hidden=true;
  window.ready=true;window.modelInfo={key:mode,triggers:triggers.length,clips:actions.length,bounds:size.toArray(),calls:renderer.info.render.calls,triangles:renderer.info.render.triangles};
 }catch(e){console.error(e);window.problem=e.message;$('status').textContent='載入失敗 · 點選另一項或重試';busy=false}
}
ctl.addEventListener('change',()=>{dirty=true});
function update(t){
 requestAnimationFrame(update);
 let dt=Math.min(.079,(t-time)/1000);time=t;if(!ready||document.hidden||single)return;ctl.update();
 if(animating){
 const inc=dt*(mode==='vendor'?1.05:mode==='hero'?3.8:1.4);
 prog=T.MathUtils.clamp(prog+(toggle?inc:-inc),0,1);let s=prog*prog*(3-2*prog);triggers.forEach(f=>f(s));if(prog===+toggle){animating=0;contact()}mark()
 }
 if(mix&&mix.timeScale!==0){mix.update(dt);mark()}
 if(dirty)render()
}
function gesture(e){if(['ArrowLeft','ArrowRight','KeyE','KeyF','KeyR','KeyL','Escape'].includes(e.code))e.preventDefault();
 if(e.repeat)return;
 if(e.code==='ArrowLeft')$('prev').click();if(e.code==='ArrowRight')$('next').click();
 if(e.code==='KeyG')front();if(e.code==='KeyE')act();if(e.code==='KeyR')reset();if(e.code==='KeyL')$('light').click();if(e.code==='KeyF')$('expand').click();if(e.code==='Escape')$('details').hidden=true
}
async function init(){
 resize();const json=async x=>{const f=await fetch('models/'+x+'.json');if(!f.ok)throw Error('缺少 '+x);return f.json()};
 const illuminate=async()=>{
  try{const img=await new RGBELoader().loadAsync('models/day.hdr');scene.environment=pmrem.fromEquirectangular(img).texture;img.dispose()}catch(e){const room=new RoomEnvironment();scene.environment=pmrem.fromScene(room,.04).texture;room.dispose()}
  pmrem.dispose()
 };
 [data,marine]=await Promise.all([json('index'),json('marine_points'),illuminate(),document.fonts.load('700 34px Harbour','逆潮中環')]);
 keys.forEach((k,i)=>{let b=document.createElement('button');b.innerHTML='<small>'+number(i+1)+'</small>'+spec[k][0]+'<i></i>';b.onclick=()=>select(k);$('catalog').appendChild(b)});
 addEventListener('resize',resize);addEventListener('keydown',gesture);
 $('next').onclick=()=>select(keys[(idx+1)%keys.length]);$('prev').onclick=()=>select(keys[(idx+keys.length-1)%keys.length]);
 $('reset').onclick=reset;$('action').onclick=act;$('light').onclick=()=>{night=!night;lighting();if(single)render()};$('info').onclick=()=>$('details').hidden=!$('details').hidden;$('close').onclick=()=>$('details').hidden=true;
 $('expand').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>msg('請以瀏覽器開啟全屏'));else msg('請以瀏覽器開啟全屏')};
 window.badgeView=front;$('badge').onclick=()=>front();window.switchModel=select;window.triggerAsset=act;window.renderNow=render;
 window.switchShot=(s)=>{document.body.classList.toggle('clean',s);render()};
 night=params.has('night');if(!single)requestAnimationFrame(update);await select(params.get('asset'))
}
init().catch(e=>{console.error(e);window.problem=e.message;$('status').textContent='載入失敗 · '+e.message})
