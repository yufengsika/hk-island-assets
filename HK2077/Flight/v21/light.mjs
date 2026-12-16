import * as T from 'three';
export const vec=(...p)=>new T.Vector3(...p);
const atmosphere=/*glsl*/`
uniform vec3 sun;
uniform float clockT;
float salt(vec2 p){vec3 f=fract(p.xyx*.1031);f+=dot(f,f.yzx+33.33);return fract((f.x+f.y)*f.z);}
float grit(vec2 v){vec2 i=floor(v);vec2 f=fract(v);f=f*f*(3.-2.*f);return mix(mix(salt(i),salt(i+vec2(1,0)),f.x),mix(salt(i+vec2(0,1)),salt(i+vec2(1,1)),f.x),f.y);}
vec3 air(vec3 d){
 float h=pow(clamp(d.y*1.42+.01,0.,1.),.49),l=max(0.,dot(sun,d));
 vec3 sky=mix(vec3(.755,.827,.882),vec3(.077,.274,.54),h);
 sky+=vec3(.42,.268,.132)*pow(l,7.);
 return sky;
}
vec3 day(vec3 d){
 float a=max(0.,dot(d,sun));
 vec2 p=d.xz*2.2/max(.052,d.y+.13)+vec2(9.41,14.871);
 float c=grit(p)+.52*grit(p*2.07)+.25*grit(p*4.36)+.14*grit(p*9.8)+.07*grit(p*21.83);
 vec3 sky=mix(air(d),mix(vec3(.59,.685,.78),vec3(1.,.965,.882),smoothstep(.8,1.36,c)),smoothstep(.82,1.4,c)*smoothstep(.0,.17,d.y)*.74);
 return sky+vec3(1.,.89,.71)*(pow(a,65.)*.49+pow(a,630.)*.87+smoothstep(.99992,.999968,a)*4.);
}
`;
const vertexShader=/*glsl*/`
attribute float surface;
uniform sampler2D palette;
varying vec3 wp;
varying vec4 base;
varying vec4 prop;
varying vec3 glow;
void main(){
 vec4 p=vec4(position,1.);
 #ifdef USE_INSTANCING
 p=instanceMatrix*p;
 #endif
 vec4 w=modelMatrix*p;wp=w.xyz;
 int m=int(surface+.5);
 base=texelFetch(palette,ivec2(0,m),0);
 prop=texelFetch(palette,ivec2(1,m),0);
 glow=texelFetch(palette,ivec2(2,m),0).rgb;
 gl_Position=projectionMatrix*(viewMatrix*w);
 #include <logdepthbuf_vertex>
}
`;
const fragmentShader=/*glsl*/`
varying vec3 wp;
varying vec4 base;
varying vec4 prop;
varying vec3 glow;
uniform float below;
uniform float uNight;
uniform float uDusk;
uniform float hdrWeight;
uniform sampler2D hkSky;
void main(){
 #include <logdepthbuf_fragment>
 vec3 d=wp-cameraPosition;
 float dist=max(.0001,length(d)); d/=dist;
 vec3 c=base.rgb,n=normalize(cross(dFdx(wp),dFdy(wp)));
 if(dot(n,d)>.0)n*=-1.;
 float metal=prop.x,rough=prop.y,kind=prop.z;float alpha=base.a;
 bool water=false;
 #ifdef SEA
 water=true;
 #endif
 if(water){
  vec2 p=wp.xz;float t=clockT*.69;
  float f=sin(dot(p,vec2(.75,1.16))+t)+.7*sin(dot(p,vec2(-1.23,1.63))-t*1.2);
  float q=grit(p*.067+vec2(t*.04,0.))-.5;
  float k=sin(p.y*5.+p.x*1.4+f+t*1.15)*.35;
  n=normalize(vec3(.04*(f+k)+.14*q,1.,.027*f+.055*k+.17*q));
  if(d.y>.0)n=-n;
  metal=.28;rough=.155;alpha=1.;
  c=mix(vec3(.014,.092,.113),vec3(.052,.185,.21),clamp(.46+q+.11*f,0.,1.));
 }
 float ndl=max(0.,dot(n,sun));
 float L=1.-.96*uNight;
 float fres=pow(max(0.,1.-abs(dot(n,d))),4.);
 vec3 reflected=reflect(d,n);
 vec3 sky=air(reflected);
 vec3 amb=mix(vec3(.31,.306,.293),vec3(.709,.81,.944),n.y*.45+.54);
 vec3 sunColor=vec3(1.14,1.002,.835);
 float occ=mix(.84,1.,smoothstep(-7.,69.,wp.y));
 vec3 col=c*(amb*occ+sunColor*ndl*L*1.04);
 float shin=max(.02,rough*rough);
 float spec=pow(max(.0,dot(reflected,sun)),max(3.,1.98/shin));
 float reflective=clamp((1.-rough)*(.045+.60*metal+.6*fres),.0,.88);
 if(!water&&kind>.5&&kind<1.5){
  float ix=dot(wp.xz,normalize(n.zx*vec2(1.,-1.)+vec2(.0001)));
  float row=floor((wp.y+prop.w)/4.03);
  float tile=salt(vec2(floor(ix/2.32),row));
  float broad=grit(vec2(ix*.018,wp.y*.011));
  float h=reflected.y+.023*(tile-.5);
  float canyon=smoothstep(-.2,.4,h+wp.y*.00096-(broad-.5)*.53);
  vec3 geom=mix(vec3(.026,.054,.076),vec3(.166,.216,.259),broad)*(.73+.39*tile);
  if(hdrWeight>0.&&reflected.y>.0){
   vec2 uvSky=vec2(fract(.783+.159154943*atan(reflected.z,reflected.x)),.5007+.318309886*asin(clamp(reflected.y,0.,.99999)));
   vec3 hdr=min(texture2D(hkSky,uvSky).rgb*vec3(.604,.742,.869),vec3(9.5));
   sky=mix(sky,hdr,hdrWeight*(1.-.942*uDusk)*smoothstep(.0,.13,reflected.y));
  }
  sky=mix(geom,sky*(.82+.14*tile),canyon);
  col*=.83+.17*tile;
  reflective=mix(.255,.68,fres)*(.8+.24*L);
  if(alpha<.997)alpha=clamp(alpha+.19*fres,.12,.90);
 }else if(kind>1.5&&kind<2.5&&dist<145.){
  vec2 uv=abs(n.y)>.6?wp.xz:(abs(n.x)>.61?wp.zy:wp.xy);
  float speck=grit(uv*37.)-.5;
  col*=1.+(.096*speck+.085*(grit(uv*.315)-.5))*(1.-smoothstep(55.,145.,dist));
 }
 if(water){
  reflective=.095+.64*fres;sky=air(reflected)*.88;
  spec=pow(max(.0,dot(reflected,sun)),370.)*(.3+.92*grit(wp.xz*.69));
 }
 col=mix(col,sky,reflective)+sunColor*spec*(.055+.55*metal)*L+glow*.86;
 if(below>.05){
  vec3 sub=vec3(.014,.083,.115);
  col=mix(col,sub,below*(1.-exp(-dist*.023))*.92);
  col+=glow*.22*below;
 }
 float haze=1.-exp(-max(0.,dist-75.)*.000213);
 col=mix(mix(col,air(d)*.92,haze),col*vec3(.12,.17,.23)+glow*1.22+vec3(.013,.027,.06)*haze,uNight);
 gl_FragColor=vec4(max(vec3(0.),col),alpha);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
`;
function makePalette(materials){
 const width=3,h=materials.length,data=new Float32Array(width*h*4);
 for(const [i,[name,r,g,b,alpha,metal,rough,er,eg,eb]] of materials.entries()){
  const glass=/glass|curtain|vitri|pane|reflect|glaz|tint|icc_(gulf|glacier|sea|air|pond|clear)|wind[os]|vision|clear|low.?e|lacquerglass/i.test(name)||alpha<.997;
  const stone=/pave|stone|concrete|tarma|road|asphalt|paving|brick|render|limestone|tile|walk|granite|stucco|plaster/i.test(name);
  data.set([r,g,b,alpha,metal,rough,glass?1:stone?2:0,i*.031,er,eg,eb,0],i*12);
 }
 const tex=new T.DataTexture(data,width,h,T.RGBAFormat,T.FloatType);tex.needsUpdate=true;return tex
}
export function createWorld(scene,camera,materials,stage,registry){
 const {direction:sun,hkSky,hdrWeight,uDusk,uNight}=stage.props;
 const params={sun,hkSky,hdrWeight,uDusk,uNight,palette:{value:makePalette(materials)},clockT:{value:0},below:{value:0}};
 const mats=[0,1,2].map(i=>new T.ShaderMaterial({side:T.DoubleSide,transparent:i===1,depthWrite:i!==1,forceSinglePass:true,uniforms:params,defines:i===2?{SEA:1}:{},vertexShader:'#include <common>\n#include <logdepthbuf_pars_vertex>\n'+vertexShader,fragmentShader:'#include <logdepthbuf_pars_fragment>\n'+atmosphere+fragmentShader}));
 const fixed=new T.Group();fixed.matrixAutoUpdate=false;fixed.matrixWorldAutoUpdate=false;fixed.name='2077 / District additions';fixed.visible=false;scene.add(fixed);
 let reduction=1;
 const bit=[],loc=vec(),rot=new T.Quaternion(),scale=vec(),clip=new T.Frustum(),vp=new T.Matrix4(),sphere=new T.Sphere();
 function insert(v,idx,desc){
   const [nv,ni,lo,hi,range,glass,water,inst,id]=desc;
   const geo=new T.BufferGeometry(),ib=new T.InterleavedBuffer(v,4);
   geo.setAttribute('position',new T.InterleavedBufferAttribute(ib,3,0));geo.setAttribute('surface',new T.InterleavedBufferAttribute(ib,1,3));
   geo.setIndex(new T.BufferAttribute(idx,1));
   geo.boundingBox=new T.Box3(vec(...lo),vec(...hi));geo.boundingSphere=geo.boundingBox.getBoundingSphere(new T.Sphere());
   const mat=mats[water?2:glass?1:0],o=inst?new T.InstancedMesh(geo,mat,inst.length):new T.Mesh(geo,mat);
   o.name=id;o.visible=false;o.matrixAutoUpdate=false;o.matrixWorldAutoUpdate=false;o.frustumCulled=false;
   const s={mesh:o,range,box:geo.boundingBox,glass,water};
   if(inst){
    s.list=inst.map(p=>{loc.fromArray(p);rot.fromArray(p,3);scale.fromArray(p,7);const m=new T.Matrix4().compose(loc,rot,scale);return {m,sphere:geo.boundingSphere.clone().applyMatrix4(m)}});
    o.count=0;
   }
   bit.push(s);fixed.add(o);
   if(id.startsWith('unit/'))registry.bind(id.slice(5),s);
 }
 function cull(cam,isLight=false){
  vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);clip.setFromProjectionMatrix(vp);
  const eye=camera.position;
  for(let i=0;i<bit.length;i++){
    const a=bit[i],obj=a.mesh;
    if(isLight&&(a.water||a.glass)){obj.visible=false;continue}
    if(!a.list){
      obj.visible=a.box.distanceToPoint(eye)<=a.range*(a.range>3000?1:reduction)&&clip.intersectsBox(a.box);
    }else{
      let n=0;
      for(const e of a.list)if(e.sphere.center.distanceToSquared(eye)<a.range*a.range*reduction*reduction&&clip.intersectsSphere(e.sphere)){obj.setMatrixAt(n++,e.m)}
      obj.count=n;obj.visible=n!==0;if(n)obj.instanceMatrix.needsUpdate=true;
    }
  }
 }
 function tick(t){
  params.clockT.value=t;params.below.value=T.MathUtils.clamp(-camera.position.y/9,0,1);
  cull(camera,false);
 }
 return {insert,tick,bit,fixed,detail(x){reduction=x}};
}
