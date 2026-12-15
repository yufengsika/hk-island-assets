import * as T from 'three';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {vec} from './mesh.js';
const field=`
float h21(vec2 p){
 vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));
 q+=dot(q,q.yzx+19.19);
 return fract((q.x+q.y)*q.z);
}
float n2(vec2 p){
 vec2 i=floor(p), f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);
}
float fb(vec2 p){return .56*n2(p)+.28*n2(p*2.111)+.115*n2(p*4.19)+.045*n2(p*8.327);}
`;
export const skyGLSL=`
uniform vec3 direction;
uniform float uDusk;
uniform float uWet;
uniform float uClock;
uniform float uNight;
vec3 cloudSky(vec3 ray){
 float g=max(.0,ray.y);
 float facing=max(.0,dot(ray,direction));
 vec3 top=mix(vec3(.076,.274,.56),vec3(.125,.24,.45),uDusk);
 vec3 edge=mix(vec3(1.12,1.33,1.45),vec3(1.58,1.188,1.016),uDusk);
 vec3 col=mix(edge,top,smoothstep(-.34,.59,pow(g,.58)));
 vec2 uv=ray.xz/max(g+.118,.074);
 float noise=fb(uv*vec2(1.34,3.095)+vec2(.082,.14)+uClock*.0015);
 float white=smoothstep(.485-.20*uWet,.712-.17*uWet,noise)*smoothstep(.0,.17,g);
 col=mix(col,mix(vec3(1.35,1.12,.9),vec3(.984,1.09,1.235),g+.07),white*.68);
 col=mix(col,mix(vec3(.94,1.03,1.22),vec3(.42,.55,.73),g),uWet*.35);
 col+=vec3(2.04,1.33,.65)*(pow(facing,9.)*.4+pow(facing,59.)*.33);
 col+=vec3(5.6,4.05,2.58)*(smoothstep(.999875,.999901,facing)*3.75+pow(facing,630.)*.49);
 vec3 evening=mix(vec3(.124,.171,.31),vec3(.013,.032,.103),sqrt(g));
 return mix(col,evening*(1.27+white*.29),uNight);
}
`;
export async function lightStage(scene,renderer,low){
 const props={
  direction:{value:vec(.58,.64,.37).normalize()},uWet:{value:.614},uDusk:{value:.42},
  uClock:{value:0},uNight:{value:0},uRay:{value:vec()},uSize:{value:new T.Vector2(1,1)}
 };
 const pm=new T.PMREMGenerator(renderer);
 let source=null;
 try{
  source=await new RGBELoader().loadAsync('models/day.hdr');
  scene.environment=pm.fromEquirectangular(source).texture;source.dispose()
 }catch(e){console.warn('Studio fallback');const rm=new RoomEnvironment();scene.environment=pm.fromScene(rm,.043).texture;rm.dispose()}
 pm.dispose();
 const sky=new T.Mesh(new T.SphereGeometry(6700,32,17),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,uniforms:props,
  vertexShader:`varying vec3 d;void main(){d=position;vec4 pp=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);gl_Position=pp.xyww;}`,
  fragmentShader:`varying vec3 d;`+field+skyGLSL+`
    void main(){
      gl_FragColor=vec4(cloudSky(normalize(d)),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
 }));
 sky.frustumCulled=false;sky.renderOrder=-10;scene.add(sky);
 const sun=new T.DirectionalLight(0xffedcd,3.14),hem=new T.HemisphereLight(0xb5d8ff,0xad8963,.982);
 sun.castShadow=true;const side=low?1536:2560;
 sun.shadow.mapSize.set(side,side);sun.shadow.bias=-.000112;sun.shadow.normalBias=.027;sun.shadow.radius=2.45;
 const cam=sun.shadow.camera;
 Object.assign(cam,{left:-75,right:75,top:75,bottom:-75,near:.1,far:545});cam.updateProjectionMatrix();
 scene.add(sun,hem,sun.target);
 let state=0,aim=vec(Infinity,0,0),lastWide=false;
 function shadow(point,wide=false,force=false){
   if(!force&&aim.distanceToSquared(point)<49&&lastWide===wide)return;
   lastWide=wide;aim.copy(point);
   if(!wide)aim.y=Math.min(165,Math.max(7,aim.y));
   const scale=wide?455:77;
   Object.assign(cam,{left:-scale,right:scale,top:scale,bottom:-scale,near:.5,far:wide?2080:877});cam.updateProjectionMatrix();
   sun.target.position.copy(aim);sun.target.updateMatrixWorld(true);
   sun.position.copy(aim).addScaledVector(props.direction.value,wide?1080:560);
   renderer.shadowMap.needsUpdate=true;
 }
 function grade(s=0){
   state=s;
   const q=[
    [-.521,.565,-.289,.948,.324,4.041,.739,.431,0,.000847,0xbfcbd2,0xffd7a1,1.098],
    [.44,.82,-.555,.22,.478,3.48,.835,.19,0,.000419,0xb3c8d5,0xffedcf,1.026],
    [.435,.59,.24,.94,1,.775,1.04,.454,0,.00198,0xafb7b6,0xffebcd,1.035],
    [.81,.31,.23,.932,.084,.155,.219,1.,1,.00135,0x38475c,0xa0bfee,.80]][s];
   props.direction.value.set(q[0],q[1],q[2]).normalize();props.uWet.value=q[3];
   props.uDusk.value=q[7];props.uNight.value=q[8];
   sun.intensity=q[5];sun.color.setHex(q[11]);hem.intensity=q[6];scene.environmentIntensity=q[4];renderer.toneMappingExposure=q[12];
   scene.fog=new T.FogExp2(q[10],q[9]);
   if(Number.isFinite(aim.x))shadow(aim,lastWide,true)
 }
 grade(0);
 const tx=new T.TextureLoader();
 const surface=async (id,lin)=>{
   const q=await tx.loadAsync('tex/'+id+'.jpg');q.wrapS=q.wrapT=T.RepeatWrapping;q.anisotropy=renderer.capabilities.getMaxAnisotropy();if(!lin)q.colorSpace=T.SRGBColorSpace;
   props[id]={value:q}
 }
 await Promise.all([surface('hkPaver'),surface('hkAsphalt'),surface('hkNormal',true),surface('hkRough',true)]);
 return {sun,hem,props,grade,shadow,sky,get state(){return state}}
}
const common=`
varying vec3 worldP;
varying vec3 modelN;
varying vec4 hkInfo;
varying float vOpacity;
`;
const uniforms=`uniform sampler2D hkAsphalt,hkNormal,hkPaver,hkRough;
 uniform mat4 reflectionMatrix;uniform sampler2D reflections;
 uniform float reflectPower;uniform vec2 uSize;
`;
const coords=`
 float cls=floor(hkInfo.a*255.+.501),night=uNight;
 vec3 wp=worldP;
 vec3 wn=normalize(modelN);
 float farAway=length(cameraPosition-wp);
 float vert=abs(wn.y);
 vec2 uv=mat2(.8518,.52385,-.52385,.8518)*vec2(wp.x+85.,-wp.z+10.);
 vec2 faceUV=vec2(dot(wp.xz,normalize(vec2(wn.z,-wn.x)+.00001)),wp.y);
 float wet=0., pane=0.,glow=0.;
 vec3 lumaColor=vec3(1.,.612,.263);
`;
const color=`
 if(cls>.5&&cls<5.5&&vert<.43){
   float a=(cls==2.)?3.05:((cls==3.)?4.1687:(cls==4.?3.824:3.86));
   float moduleU=cls==1.?1.58:(cls==2.?3.2:(cls==3.?1.505:1.92));
   vec2 f=faceUV/vec2(moduleU,a)+vec2(71.02,.131);
   if(cls==3.)f.y=(wp.y-45.26)/a;
   vec2 uvp=fract(f);vec2 cell=floor(f);
   float pattern=h21(cell*.637+12.141);
   float row=h21(vec2(floor(cell.y),5.));
   float occ=smoothstep(.58,.78,pattern*.64+row*.38);
   float lit=step(pattern,(cls==2.?.14:.28)+row*.16);
   if(row<.175&&cls!=2.)lit*=.08;
   float blind=step(.53,pattern)*step(uvp.y,.22+pattern*.53);
   vec2 aa=max(fwidth(f),vec2(.001));
   vec2 clear=vec2(.49,.369);
   if(cls==2.)clear=vec2(.285,.326);if(cls==4.)clear=vec2(.483,.304);
   vec2 band=1.-smoothstep(clear-aa*.66,clear+aa*.66,abs(uvp-vec2(.5,.565)));
   pane=band.x*band.y;
   float side=smoothstep(.0,.54,uvp.x)*.061;
   vec3 wall=diffuseColor.rgb;
   vec3 glass=mix(vec3(.026,.064,.084),wall,cls==2.?.03:.64);
   glass=mix(glass,vec3(.195,.242,.241),blind*.458);
   glass*=.745+pattern*.194+.18*row+.24*wn.y+side;
   if(cls==2.){
     float sill=step(uvp.x,.78)*step(.26,uvp.x)*step(uvp.y,.255)*step(.176,uvp.y);
     wall=wall*(.83+.151*row+.096*pattern)+vec3(.13)*sill;
   }else{
     wall=mix(wall*.65,vec3(.156,.218,.238),.52);
     wall=mix(wall,vec3(.387,.410,.398),clamp((1.-band.x)*.66,0.,1.));
     if(cls==4.)wall=vec3(.34,.238,.192);
   }
   float density=1.-smoothstep(.16,1.44,max(aa.x,aa.y));
   diffuseColor.rgb=mix(mix(wall,glass,cls==2.?.275:.63),mix(wall,glass,pane),density);
   lumaColor=mix(vec3(1.,.626,.317),vec3(.672,.86,1.),row*.69+pattern*.16);
   glow=pane*lit*(.018+.82*night)*mix(.52,1.,blind);
 }else if(cls==8.||cls==11.||cls==10.){
   vec2 st2=vert<.67?faceUV:uv;
   float tone=texture2D(hkPaver,fract(vec2(.664,.32))+st2*(cls==11.?vec2(.343,.044):vec2(.21))).r;
   diffuseColor.rgb*=.795+.58*tone;
 }else if(cls==9.){
   float l=.575+.51*fb(wp.xz*.83+wp.y*.12)+max(0.,wn.y)*.25;
   diffuseColor.rgb*=l;
 }else if(cls==13.){
   diffuseColor.a=vOpacity;
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.077,.187,.233),.285);
 }
 if(cls==6.||cls==7.||cls==14.){
   vec2 st2=cls==6.?uv:uv*vec2(.993,1.01);
   vec2 grainUV=st2/3.58;
   vec3 asphalt=texture2D(hkAsphalt,grainUV).rgb;
   vec3 a2=texture2D(hkAsphalt,st2.yx*.111).rgb;
   float stain=fb(st2*.874+vec2(219.7,.139));
   float aggregate=texture2D(hkRough,grainUV).r;
   float patchy=n2(st2*.92+3.47);
   float wetField=.56*stain+.20*patchy+.24*(1.-aggregate);
   float pool=1.-smoothstep(.223,.533,wetField+.38*(1.-uWet));
   wet=clamp(.196*uWet+.73*pool+.07*patchy,0.,1.);
   if(cls==6.){
     float nearSeam=step(0.,st2.x);
     vec2 units=st2/vec2(.87,.584);
     vec2 edge=abs(fract(units)-.5);
     vec2 aa=max(fwidth(units),vec2(.0001));
     vec2 bevel=smoothstep(.489-aa*.5,.491+aa*.5,edge);
     float seam=max(bevel.x,bevel.y)*(1.-smoothstep(.26,.72,max(aa.x,aa.y)));
     float tile=h21(floor(units)+vec2(209.4,594.1));
     diffuseColor.rgb*=vec3(.72+.31*tile)*(.604+.91*texture2D(hkPaver,st2*.33).rgb);
     diffuseColor.rgb*=1.-seam*.72;
     wet=clamp((.43+.331*stain-.18*seam)*uWet,0.,.76);
   }else if(cls==7.){
     float shaft=abs(abs(uv.y)-6.3);
     float rubber=.067*cos(shaft*4.06)+.014*sin(uv.x*.61);
     vec3 grain=mix(asphalt,a2,.317);
     diffuseColor.rgb*=.44+grain*4.95+rubber+.185*patchy;
     float shoulder=1.-smoothstep(.0,.73,abs(abs(uv.y)-13.122));
     wet=max(wet,shoulder*.645*uWet);
   }else{
     float erosion=smoothstep(.28,.51,.65*aggregate+.35*asphalt.g);
     diffuseColor.rgb*=.61+.49*erosion;
     wet=.43*uWet;
   }
   diffuseColor.rgb*=1.-.48*wet;
 }
`;
const wetNormals=`
 if((cls==6.||cls==7.||cls==14.)&&vert>.8){
  vec3 sampleN=texture2D(hkNormal,uv/3.58).xyz*2.-1.;
  float wc=cls==6.?.09:.33;
  vec3 nt=normalize(vec3(sampleN.x*wc*(1.-wet*.8),1.,sampleN.y*wc*(1.-wet*.8)));
  normal=normalize(mat3(viewMatrix)*nt);
 }
`;
const finalColor=`
 if(cls>0.&&cls<5.5&&vert<.43){
   vec3 re=reflect(normalize(wp-cameraPosition),wn);
   vec3 sk=cloudSky(re)*vec3(.434,.526,.62);
   float f=1.-abs(dot(normalize(cameraPosition-wp),wn));
   float skyweight=pane*(.038+.138*f)*smoothstep(-.06,.37,re.y);
   outgoingLight+=sk*skyweight;
 }
 if(cls==13.){
   float F=pow(1.-abs(dot(normalize(cameraPosition-wp),wn)),3.);
   diffuseColor.a=clamp(vOpacity+F*.365,.08,.834);
   outgoingLight+=vec3(.016,.031,.033)*(1.-uNight);
 }
 #ifdef CITY_STREET
 if(wet>.017&&vert>.84&&reflectPower>.001){
   vec4 q=reflectionMatrix*vec4(worldP,1.);
   vec2 st3=q.xy/max(.001,q.w)*.5+.5;
   vec2 pn=texture2D(hkNormal,uv*.269).xy-.5;
   float cutoff=smoothstep(.0,.08,st3.x)*(1.-smoothstep(.92,1.,st3.x))*smoothstep(.0,.06,st3.y)*(1.-smoothstep(.94,1.,st3.y));
   st3+=pn*vec2(.024,.132)*(.96-.50*wet);
   float f=pow(1.-abs(normalize(cameraPosition-worldP).y),4.);
   vec3 ref=texture2D(reflections,st3,(1.-wet)*1.8).rgb;
   outgoingLight=mix(outgoingLight,ref,reflectPower*cutoff*min(.86,(.092+.816*f)*wet)*(1.-smoothstep(60.,240.,farAway)));
 }
 #endif
`;
export function materials(stage,renderer,scene,low=false){
 const rt=new T.WebGLRenderTarget(low?480:960,low?270:540,{type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 const extra={reflectionMatrix:{value:new T.Matrix4()},reflections:{value:rt.texture},reflectPower:{value:0}},props={...stage.props,...extra};
 const out={};
 for(let kind of ['street','wall','glass']){
  const m=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,transparent:kind==='glass',depthWrite:kind!=='glass',envMapIntensity:kind==='glass'?1.24:.74});
  m.forceSinglePass=true;m.name='Central '+kind;m.customProgramCacheKey=()=>kind;
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,props);
    s.vertexShader='attribute vec4 sliceInfo; attribute float sliceAlpha;'+common+s.vertexShader.replace('#include <begin_vertex>',`
    #include <begin_vertex>
    worldP=(modelMatrix*vec4(position,1.)).xyz;modelN=normalize(mat3(modelMatrix)*normal);hkInfo=sliceInfo;vOpacity=sliceAlpha;
    `);
    s.fragmentShader=(kind==='street'?'#define CITY_STREET\n':'')+common+field+skyGLSL+uniforms+s.fragmentShader
    .replace('#include <color_fragment>','#include <color_fragment>\n'+coords+color)
    .replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      roughnessFactor=clamp(hkInfo.r*(1.-wet)+wet*.102,.061,1.);
      roughnessFactor=mix(roughnessFactor,.192,pane*.647);
    `).replace('#include <metalnessmap_fragment>',`
      #include <metalnessmap_fragment>
      metalnessFactor=clamp(hkInfo.g+wet*.18+pane*.055,0.,.976);
    `).replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+wetNormals)
    .replace('#include <emissivemap_fragment>',`
      #include <emissivemap_fragment>
      totalEmissiveRadiance=diffuseColor.rgb*hkInfo.b*4.635*(.81+.39*uNight)+lumaColor*glow;
    `).replace('#include <opaque_fragment>',finalColor+'\n#include <opaque_fragment>');
  };
  out[kind]=m
 }
 out.sea=new T.ShaderMaterial({uniforms:props,side:T.DoubleSide,vertexShader:`varying vec3 sea;
 uniform float uClock;
 void main(){
  vec3 q=(modelMatrix*vec4(position,1.)).xyz;
  q.y+=.038*sin(dot(q.xz,vec2(.237,.657))+1.21*uClock)+.022*sin(q.x*.55-.31*q.z-1.83*uClock);
  sea=q;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);
 }`,fragmentShader:field+skyGLSL+uniforms+`
 varying vec3 sea;
 float wave(vec2 q){
   q+=1.295*vec2(fb(q*.206),fb(q*.135+8.));
   float h=sin(q.x*.722+q.y*.41+uClock*1.13)*.137+sin(q.y*1.377-q.x*.41-uClock*1.627)*.092;
   h+=(n2(q*vec2(1.41,2.67)+uClock*.52)-.5)*.079;
   h+=(n2(q*vec2(4.8,11.64)-vec2(.37,.21)*uClock)-.5)*.042;
   h+=.024*(n2(q*vec2(7.82,13.01)+uClock*1.77)-.43);
   return h;
 }
 void main(){
   vec3 e=normalize(cameraPosition-sea);
   float d=length(cameraPosition-sea);
   float dh=clamp(.051+.0025*d,.051,3.11);
   vec2 q=sea.xz;
   float s=wave(q);
   vec3 N=normalize(vec3((s-wave(q+vec2(dh,0.)))*.652,dh,(s-wave(q+vec2(0.,dh)))*.571));
   float view=clamp(dot(e,N),.001,1.);
   vec3 refl=reflect(-e,N);
   vec3 env=cloudSky(refl)*.69;
   vec4 clip=reflectionMatrix*vec4(sea,1.);
   vec2 uv=(clip.xy/max(.01,clip.w)*.5+.5)+N.xz*vec2(.074,.15);
   float fall=smoothstep(.0,.064,min(uv.x,uv.y))*(1.-smoothstep(.93,1.,max(uv.x,uv.y)));
   vec3 rr=texture2D(reflections,uv,.85).rgb;
   env=mix(env,rr,min(.95,fall*reflectPower));
   vec3 salt=mix(vec3(.009,.066,.069),vec3(.015,.138,.143),.34+.36*fb(q*.051)+.24*N.z);
   salt*=mix(1.,.212,uNight);
   float F=.192+.684*pow(1.-view,3.1);
   vec3 c=mix(salt,env,F);
   c+=vec3(2.9,2.27,1.5)*pow(max(.0,dot(direction,refl)),490.)*(1.-uNight);
   c=mix(c,cloudSky(vec3(e.x,.02,e.z))*.60,smoothstep(510.,3460.,d)*.72);
   gl_FragColor=vec4(c,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
 }`});
 const twin=new T.PerspectiveCamera();const look=vec(),u=vec();const clip=new T.Plane(new T.Vector3(0,1,0),-3.95);
 let last=0;let on=false;
 out.reflect=function(cam,height,force=false){
   if(!height||cam.position.y<height+.065){extra.reflectPower.value=0;return}
   if(!force&&performance.now()-last<(low?191:75)&&on)return;
   on=true;last=performance.now();extra.reflectPower.value=1;
   twin.copy(cam);twin.position.y=height*2-cam.position.y;
   cam.getWorldDirection(look);look.y*=-1;look.add(twin.position);
   u.set(0,1,0).applyQuaternion(cam.quaternion);u.y*=-1;twin.up.copy(u);twin.lookAt(look);twin.updateMatrixWorld(true);
   clip.constant=-(height+.012);
   extra.reflectionMatrix.value.multiplyMatrices(twin.projectionMatrix,twin.matrixWorldInverse);
   const keep=renderer.getRenderTarget(),mask=renderer.clippingPlanes,shadow=renderer.shadowMap.needsUpdate;
   out.street.visible=false;out.sea.visible=false;
   renderer.shadowMap.needsUpdate=false;renderer.setRenderTarget(rt);renderer.clippingPlanes=[clip];
   renderer.render(scene,twin);
   renderer.clippingPlanes=mask;renderer.setRenderTarget(keep);renderer.shadowMap.needsUpdate=shadow;
   out.street.visible=true;out.sea.visible=true;
 };
 return out
}
