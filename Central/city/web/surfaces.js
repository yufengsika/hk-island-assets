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
uniform sampler2D hkSky;
uniform float hdrWeight;
uniform float uDusk;
uniform float uWet;
uniform float uClock;
uniform float uNight;
vec3 cloudSky(vec3 ray){
 float g=max(.0,ray.y);
 float facing=max(.0,dot(ray,direction));
 vec3 top=mix(vec3(.056,.224,.528),vec3(.125,.24,.45),uDusk);
 vec3 edge=mix(vec3(1.04,1.34,1.62),vec3(1.58,1.188,1.016),uDusk);
 vec3 col=mix(edge,top,smoothstep(-.08,.67,pow(g,.69)));
 vec2 uv=ray.xz/max(g+.118,.074);
 float noise=fb(uv*vec2(1.34,3.095)+vec2(.082,.14)+uClock*.0015);
 float white=smoothstep(.531-.072*uWet,.746-.058*uWet,noise)*smoothstep(.0,.17,g);
 col=mix(col,mix(vec3(1.35,1.12,.9),vec3(.984,1.09,1.235),g+.07),white*.68);
 col=mix(col,mix(vec3(.94,1.03,1.22),vec3(.42,.55,.73),g),uWet*.081);
 col+=vec3(2.04,1.33,.65)*(pow(facing,9.)*.4+pow(facing,59.)*.33);
 col+=vec3(5.6,4.05,2.58)*(smoothstep(.999875,.999901,facing)*3.75+pow(facing,630.)*.49);
 vec3 evening=mix(vec3(.124,.171,.31),vec3(.013,.032,.103),sqrt(g));
 if(hdrWeight>.0){
    float theta=atan(ray.z,ray.x);
    vec2 uvSky=vec2(fract(.5+.159154943*theta+.283),.5007+.318309886*asin(clamp(g,.0,.99999)));
    vec3 real=texture2D(hkSky,uvSky).rgb;
    real=min(real*vec3(.604,.742,.869),vec3(9.5));
    real=mix(vec3(.919,1.173,1.323),real,smoothstep(-.004,.108,g));
    real+=vec3(1.89,1.271,.674)*pow(facing,111.)+.39*vec3(20.,17.,13.)*smoothstep(.99988,.99991,facing);
    col=mix(col,real,hdrWeight*(1.-.942*uDusk));
 }
 return mix(col,evening*(1.27+white*.29),uNight);
}
`;
export async function lightStage(scene,renderer,low){
 const props={
  direction:{value:vec(.58,.64,.37).normalize()},uWet:{value:.614},uDusk:{value:.42},
  uClock:{value:0},uNight:{value:0},uRay:{value:vec()},uSize:{value:new T.Vector2(1,1)}
 };
 const pm=new T.PMREMGenerator(renderer);
 let source=null;props.hkSky={value:null};props.hdrWeight={value:0};
 try{
  source=await new RGBELoader().loadAsync('models/day.hdr');
  scene.environment=pm.fromEquirectangular(source).texture;source.dispose()
 }catch(e){console.warn('Studio fallback');const rm=new RoomEnvironment();scene.environment=pm.fromScene(rm,.043).texture;rm.dispose()}
 pm.dispose();
 try{
   const skybox=await new RGBELoader().loadAsync('tex/hkSky.hdr');skybox.wrapS=T.RepeatWrapping;skybox.magFilter=T.LinearFilter;skybox.minFilter=T.LinearFilter;
   props.hkSky.value=skybox;props.hdrWeight.value=.79
 }catch(e){console.warn('Weather fallback')}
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
 sun.castShadow=true;const side=Math.min(4096,renderer.capabilities.maxTextureSize);
 sun.shadow.mapSize.set(side,side);sun.shadow.bias=-.000051;sun.shadow.normalBias=.022;sun.shadow.radius=1.45;
 const cam=sun.shadow.camera;
 Object.assign(cam,{left:-75,right:75,top:75,bottom:-75,near:.1,far:545});cam.updateProjectionMatrix();
 scene.add(sun,hem,sun.target);
 let state=0,aim=vec(Infinity,0,0),lastWide=false;
 function shadow(point,wide=false,force=false){
   if(!force&&aim.distanceToSquared(point)<49&&lastWide===wide)return;
   lastWide=wide;aim.copy(point);
   if(!wide)aim.y=Math.min(165,Math.max(7,aim.y));
   const scale=wide?542:100;
   Object.assign(cam,{left:-scale,right:scale,top:scale,bottom:-scale,near:.5,far:wide?2080:877});cam.updateProjectionMatrix();
   sun.target.position.copy(aim);sun.target.updateMatrixWorld(true);
   sun.position.copy(aim).addScaledVector(props.direction.value,wide?1080:560);
   renderer.shadowMap.needsUpdate=true;
 }
 function grade(s=0){
   state=s;
   const q=[
    [.28,.74,.577,.776,.427,4.863,.78,.025,0,.000453,0xabbfcf,0xffe6c4,1.047],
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
 await Promise.all([surface('hkPaver'),surface('hkAsphalt'),surface('hkNormal',true),surface('hkRough',true),surface('hkStoneNormal',true),surface('hkStoneRough',true),surface('hkGranite'),surface('hkMineralNormal',true),surface('hkMineralRough',true),surface('hkSteel',true)]);
 return {sun,hem,props,grade,shadow,sky,get state(){return state}}
}
const common=`
varying vec3 worldP;
varying vec3 modelN;
varying vec4 hkInfo;
varying float vOpacity;
`;
const uniforms=`uniform sampler2D hkAsphalt,hkNormal,hkPaver,hkRough,hkStoneNormal,hkStoneRough,hkGranite,hkMineralNormal,hkMineralRough,hkSteel;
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
 float wet=0., pane=0.,glow=0.,micro=0.,standing=0.;
 vec2 slope=vec2(0.);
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
 }else if(cls==10.&&wp.y>22.){
    vec2 hills=wp.xz+vec2(wp.y*.729,-wp.y*.447);
    float woods=.341*fb(hills/96.4)+.408*fb(hills/21.97)+.251*fb(hills/3.465);
    float cool=fb(wp.xz/125.);
    vec3 hillside=mix(vec3(.011,.033,.03),vec3(.089,.152,.074),smoothstep(.19,.78,woods));
    hillside*=.912+.145*cool;
    diffuseColor.rgb=mix(diffuseColor.rgb,hillside,smoothstep(21.,61.5,wp.y));
 }else if(cls==8.||cls==10.||cls==11.||cls==17.){
   vec2 st=vert<.7?faceUV:uv;
   if(cls==17.){
     vec2 q=st/2.3;vec3 stone=texture2D(hkGranite,q).rgb;
     diffuseColor.rgb*=clamp(.66+stone*.95,vec3(.65),vec3(1.46));
     micro=(texture2D(hkMineralRough,q).r-.49)*.31;
     slope=(texture2D(hkMineralNormal,q).xy-.5)*.48;
   }else if(cls==11.){
     float grain=fb(vec2(st.x*.87,st.y*87.+n2(st*.74)*4.57));
     diffuseColor.rgb*=.703+.61*grain;
     micro=(grain-.42)*.153;
   }else{
     vec2 q=st/3.2;
     float tone=texture2D(hkPaver,q).r;
     diffuseColor.rgb*=.709+.841*tone;
     micro=(texture2D(hkStoneRough,q).r-.59)*.35;
     slope=(texture2D(hkStoneNormal,q).xy-.5)*.675;
     if(vert<.5){
        float tw=n2(vec2(st.x*3.91,st.y*.245)+.5);
        diffuseColor.rgb*=1.-.138*pow(tw,3.)-.206*(1.-smoothstep(4.08,4.48,wp.y));
     }
   }
 }else if(cls==9.){
   // Light passing through the crown on the back side, cooler beneath the canopy.
   float l=.6+.48*fb(wp.xz*.745+wp.y*.215)+max(0.,wn.y)*.222;
   diffuseColor.rgb*=vec3(1.117,1.141,.864)*l;
   float thru=pow(max(0.,dot(direction,normalize(wp-cameraPosition))),3.);
   glow=(.092+.562*thru)*abs(dot(wn,direction))*(1.-uNight);
   lumaColor=diffuseColor.rgb*vec3(1.721,1.322,.45);
 }else if(cls==18.){
   float furrow=fb(faceUV*vec2(16.,1.98)+vec2(3.,4.));
   diffuseColor.rgb*=.393+1.242*furrow;
   micro=(furrow-.436)*.21;
 }else if(cls==13.){
   vec2 glassUv=vert>.67?uv:faceUV;
   float streak=fb(glassUv*vec2(9.,.541))-.45;
   diffuseColor.a=vOpacity;
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.061,.185,.191),.22);
   micro=.022*streak+.016;
 }else if(hkInfo.g>.46){
   vec2 st=vert<.67?faceUV:uv;
   float grain=texture2D(hkSteel,st*vec2(.539,.937)).r;
   micro=(grain-.557)*.168;
   diffuseColor.rgb*=.939+.121*grain;
 }
 if(cls==6.||cls==7.||cls==14.){
   vec2 st2=uv;
   if(cls==6.){
     vec2 units=st2/vec2(.814,.532);
     vec2 edge=abs(fract(units)-.5);
     vec2 aa=max(fwidth(units),vec2(.0001));
     vec2 bevel=smoothstep(.491-aa*.5,.495+aa*.5,edge);
     float seam=max(bevel.x,bevel.y)*(1.-smoothstep(.203,.743,max(aa.x,aa.y)));
     float tile=h21(floor(units)+vec2(209.4,594.1));
     vec2 cover=st2/3.2;
     float rough=texture2D(hkStoneRough,cover).r;
     slope=(texture2D(hkStoneNormal,cover).xy-.5)*.41;
     diffuseColor.rgb*=vec3(.81+.271*tile)*(.541+.973*texture2D(hkPaver,cover).rgb);
     diffuseColor.rgb*=1.-seam*.611;
     wet=clamp((.353+.269*fb(st2*.677)-.162*seam-.228*(rough-.58))*uWet,0.,.817);
     micro=(rough-.622)*.302+.08*seam;
   }else{
     vec2 st3=st2/3.;
     float wear=fb(st2*vec2(.296,.463)+vec2(219.7,.139));
     vec2 detail=mat2(-.8944,.4472,-.4472,-.8944)*st2/3.47;
     float offset=smoothstep(.35,.685,wear);
     vec3 grain=mix(texture2D(hkAsphalt,st3).rgb,texture2D(hkAsphalt,detail).rgb,offset);
     float rough=mix(texture2D(hkRough,st3).r,texture2D(hkRough,detail).r,offset);
     vec2 bump=mix(texture2D(hkNormal,st3).xy-.5,texture2D(hkNormal,detail).xy-.5,offset);
     float cracks=clamp(1.41-3.6*grain.g,.0,1.);
     float lane=(uv.y>14.&&uv.x>110.)?uv.x:uv.y;
     float shoulders=1.-smoothstep(.035,.816,abs(abs(lane)-13.21));
     float wheel=.5+.5*cos(3.682*lane+.25*sin(uv.x*.249));
     float pool=fb(vec2(st2.x*.296,st2.y*.732)+171.7)*.63+fb(st2*2.37)*.152+grain.r*.186+.071*rough;
     float limit=.246+.227*uWet+.049*shoulders;
     standing=(1.-smoothstep(limit-.028,limit+.048,pool))*smoothstep(.285,.917,uWet);
     wet=clamp((.083+.197*wear+.065*wheel+.163*shoulders)*uWet+.836*standing,0.,.952);
     micro=(rough-.682)*.454-.065*wheel+.104*cracks;
     slope=bump*mix(1.91,.382,standing);
     if(cls==7.){
       diffuseColor.rgb*=clamp(.288+grain*3.296,vec3(.24),vec3(1.614))*(.816+wear*.42-.088*wheel);
       diffuseColor.rgb*=mix(vec3(.915,.963,1.),vec3(1.097,1.04,.982),wear);
     }else{
       diffuseColor.rgb*=.592+.474*smoothstep(.25,.875,rough+.24*grain.g);
       wet*=.656;
       slope*=.515;
     }
   }
   diffuseColor.rgb*=1.-.468*wet;
 }
`;
const wetNormals=`
 if((cls==6.||cls==7.||cls==14.||cls==17.||cls==8.)&&vert>.8){
   vec2 sl=mat2(.8518,-.52385,.52385,.8518)*slope;
   vec3 nt=normalize(vec3(sl.x,1.,-sl.y));
   normal=normalize(mat3(viewMatrix)*nt);
 }else if((cls==8.||cls==17.)&&vert<.2){
   vec3 tn=normalize(vec3(wn.z,.0,-wn.x));
   normal=normalize(normal+mat3(viewMatrix)*(slope.x*tn+vec3(.0,slope.y,.0)));
 }
`;
const finalColor=`
 if(((cls>0.&&cls<5.5)||cls==15.)&&vert<.43){
   vec3 re=reflect(normalize(wp-cameraPosition),wn);
   vec3 sk=cloudSky(re)*vec3(.434,.526,.62);
   float f=1.-abs(dot(normalize(cameraPosition-wp),wn));
   float skyweight=(cls==15.?1.:pane)*(.073+.325*f)*smoothstep(-.146,.338,re.y);
   outgoingLight+=sk*skyweight;
 }
 if(cls==13.){
   float F=pow(1.-abs(dot(normalize(cameraPosition-wp),wn)),3.);
   diffuseColor.a=clamp(.948*vOpacity+F*.432,.1,.88);
   vec3 reflected=reflect(normalize(wp-cameraPosition),wn);
   vec3 skyLight=cloudSky(reflected);
   outgoingLight+=min(vec3(1.87),skyLight)*(.076+.248*F)*smoothstep(-.19,.26,reflected.y);
   outgoingLight+=vec3(.008,.021,.022)*(1.-uNight);
 }
 #ifdef CITY_STREET
 if(wet>.017&&vert>.84&&reflectPower>.001){
   vec4 q=reflectionMatrix*vec4(worldP,1.);
   vec2 st3=q.xy/max(.001,q.w)*.5+.5;
   vec2 pn=texture2D(hkNormal,uv*.269).xy-.5;
   float cutoff=smoothstep(.0,.08,st3.x)*(1.-smoothstep(.92,1.,st3.x))*smoothstep(.0,.06,st3.y)*(1.-smoothstep(.94,1.,st3.y));
   st3+=pn*vec2(.009,.056)*(.912-.662*standing);
   float f=pow(1.-abs(normalize(cameraPosition-worldP).y),4.);
   vec3 ref=texture2D(reflections,st3,(1.-wet)*1.19).rgb;
   outgoingLight=mix(outgoingLight,ref,reflectPower*cutoff*min(.81,(.065+.75*f)*wet)*(1.-smoothstep(60.,240.,farAway)));
 }
 #endif
`;
export function materials(stage,renderer,scene,low=false){
 const rt=new T.WebGLRenderTarget(1280,720,{type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 const extra={reflectionMatrix:{value:new T.Matrix4()},reflections:{value:rt.texture},reflectPower:{value:0}},props={...stage.props,...extra};
 const out={};
 for(let kind of ['street','wall','glass']){
  const m=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,transparent:kind==='glass',depthWrite:kind!=='glass',envMapIntensity:kind==='glass'?1.47:.843});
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
      roughnessFactor=clamp((hkInfo.r+micro)*(1.-wet)+wet*.144,.061,1.);
      roughnessFactor=mix(roughnessFactor,.18,pane*.658);
    `).replace('#include <metalnessmap_fragment>',`
      #include <metalnessmap_fragment>
      metalnessFactor=clamp(hkInfo.g*(1.-.6*wet)+pane*.038,0.,.976);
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
  q.y+=.028*sin(dot(q.xz,vec2(.105,.256))+1.21*uClock)+.013*sin(q.x*.371-.21*q.z-1.83*uClock);
  sea=q;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);
 }`,fragmentShader:field+skyGLSL+uniforms+`
 varying vec3 sea;
 float wave(vec2 q){
   float t=uClock;
   vec2 wp=vec2(n2(q*.052+vec2(t*.021,0.)),n2(q*.041+vec2(91.7,t*.036)));
   q+=wp*7.83;
   mat2 rot=mat2(.814115,.5807,-.5807,.814115);
   vec2 a=rot*q;
   float surface=(n2(a*vec2(.178,.354)+vec2(-.122,.066)*t)-.46)*.272;
   a=rot*a;
   surface+=(n2(a*vec2(.355,.757)+vec2(-.015,.281)*t)-.51)*.198;
   a=rot*a;
   surface+=(n2(a*vec2(.942,2.361)+vec2(.321,.317)*t)-.54)*.064;
   surface+=(n2((rot*a)*vec2(2.14,6.31)+t*vec2(-.81,.976))-.5)*.029;
   surface+=.009*(n2(a*vec2(7.427,15.82)+t*vec2(1.7,-2.01))-.5);
   return surface;
 }
 void main(){
   vec3 e=normalize(cameraPosition-sea);
   float d=length(cameraPosition-sea);
   float dh=clamp(.03+.000875*d,.03,1.74);
   vec2 q=sea.xz;
   float s=wave(q);
   vec3 N=normalize(vec3((s-wave(q+vec2(dh,0.)))*.652,dh,(s-wave(q+vec2(0.,dh)))*.571));
   float view=clamp(dot(e,N),.001,1.);
   vec3 refl=reflect(-e,N);
   vec3 env=min(vec3(3.95),cloudSky(refl))*.49;
   if(refl.y<.035)env=mix(vec3(.053,.128,.136),env,smoothstep(-.144,.035,refl.y));
   vec4 clip=reflectionMatrix*vec4(sea,1.);
   vec2 uv=(clip.xy/max(.01,clip.w)*.5+.5)+N.xz*vec2(.074,.15);
   float fall=smoothstep(.0,.064,min(uv.x,uv.y))*(1.-smoothstep(.93,1.,max(uv.x,uv.y)));
   vec3 rr=texture2D(reflections,uv,.85).rgb;
   env=mix(env,rr,min(.95,fall*reflectPower));
   vec3 salt=mix(vec3(.008,.048,.056),vec3(.028,.163,.174),.083+.984*fb(q*.031)+.61*N.z+.214*N.x);
   salt+=vec3(.012,.024,.026)*(fb(q*.789)-.55);
   salt*=mix(1.,.212,uNight);
   float F=.111+.456*pow(1.-view,3.81);
   vec3 c=mix(salt,env,F);
   c+=vec3(2.9,2.27,1.5)*pow(max(.0,dot(direction,refl)),490.)*(1.-uNight);
   c=mix(c,cloudSky(normalize(vec3(e.x,.013,e.z)))*.482,smoothstep(734.,3980.,d)*.73);
   gl_FragColor=vec4(c,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
 }`});
 const twin=new T.PerspectiveCamera();const look=vec(),u=vec();const clip=new T.Plane(new T.Vector3(0,1,0),-3.95);
 let last=0;let on=false;let level=NaN;
 const p0=new T.Vector3(1e6,1e6,1e6),rot0=new T.Quaternion();
 out.reflect=function(cam,height,force=false){
   if(!height||cam.position.y<height+.065){extra.reflectPower.value=0;return}
   const elapsed=performance.now()-last;
   if(!force&&on&&level===height&&extra.reflectPower.value>0&&elapsed<92&&p0.distanceToSquared(cam.position)<.231&&Math.abs(rot0.dot(cam.quaternion))>.99974)return;
   p0.copy(cam.position);rot0.copy(cam.quaternion);level=height;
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
