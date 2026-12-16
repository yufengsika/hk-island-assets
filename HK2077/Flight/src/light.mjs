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
uniform sampler2D sunDepth;
uniform mat4 lightVP;
uniform vec2 shadeScale;
uniform float shadeOn;
uniform float below;
float illumination(vec3 p,float facing){
 if(shadeOn<.5)return 1.;
 vec4 q=lightVP*vec4(p,1.);vec3 s=q.xyz/q.w*.5+.5;
 vec2 z=abs(s.xy*2.-1.);float edge=max(z.x,z.y);
 if(edge>.998||s.z<.0||s.z>1.)return 1.;
 float h=s.z-shadeScale.y*(.64+1.26*(1.-facing)),stepSize=shadeScale.x*.62;
 float a=0.;
 for(int x=0;x<2;x++)for(int y=0;y<2;y++){
 vec2 t=vec2(float(x)*2.-1.,float(y)*2.-1.);
 a+=step(h,texture2D(sunDepth,s.xy+t*stepSize).r);
 }
 return mix(a*.25,1.,smoothstep(.75,.998,edge));
}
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
 float L=illumination(wp,ndl);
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
 col=mix(col,air(d)*.92,haze);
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
export function createWorld(renderer,scene,camera,materials){
 const sun=vec(-.597,.691,.404).normalize(),close=new T.OrthographicCamera(-1,1,1,-1,.2,3900);
 const dim=2048,shadow=new T.WebGLRenderTarget(dim,dim,{depthBuffer:true,depthTexture:new T.DepthTexture(dim,dim,T.UnsignedIntType),minFilter:T.NearestFilter,magFilter:T.NearestFilter});
 const params={sun:{value:sun},palette:{value:makePalette(materials)},clockT:{value:0},shadeOn:{value:0},sunDepth:{value:shadow.depthTexture},lightVP:{value:new T.Matrix4()},shadeScale:{value:new T.Vector2(1/dim,.00016)},below:{value:0}};
 const depth=new T.MeshBasicMaterial({side:T.DoubleSide,colorWrite:false,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:2});
 const mats=[0,1,2].map(i=>new T.ShaderMaterial({side:T.DoubleSide,transparent:i===1,depthWrite:i!==1,forceSinglePass:true,uniforms:params,defines:i===2?{SEA:1}:{},vertexShader:'#include <common>\n#include <logdepthbuf_pars_vertex>\n'+vertexShader,fragmentShader:'#include <logdepthbuf_pars_fragment>\n'+atmosphere+fragmentShader}));
 const sky=new T.Mesh(new T.SphereGeometry(12700,32,18),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:params,
  vertexShader:'varying vec3 ray; void main(){ray=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);gl_Position.z=gl_Position.w*.99999;}',
  fragmentShader:atmosphere+'\nvarying vec3 ray;uniform float below;void main(){gl_FragColor=vec4(mix(day(normalize(ray)),vec3(.014,.083,.115),below),1.); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));
 sky.renderOrder=-100;sky.frustumCulled=false;scene.add(sky);
 scene.add(new T.HemisphereLight(0xcce6ff,0xf5dec8,1.87));
 const sunLight=new T.DirectionalLight(0xffe8c6,2.15);sunLight.position.copy(sun);scene.add(sunLight);
 const fixed=new T.Group();fixed.matrixAutoUpdate=false;fixed.matrixWorldAutoUpdate=false;scene.add(fixed);
 let reduction=1;
 const bit=[],temp=new T.Matrix4(),loc=vec(),rot=new T.Quaternion(),scale=vec(),clip=new T.Frustum(),vp=new T.Matrix4(),sphere=new T.Sphere();
 const mvp=new T.Matrix4();
 let dirty=true,last=vec(1e6,1e6,1e6),shadeTime=-Infinity,span=0;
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
   bit.push(s);fixed.add(o);dirty=true;
 }
 function cull(cam,isLight=false){
  vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);clip.setFromProjectionMatrix(vp);
  const eye=camera.position;
  for(let i=0;i<bit.length;i++){
    const a=bit[i],obj=a.mesh;
    if(isLight&&(a.water||a.glass)){obj.visible=false;continue}
    if(!a.list){
      obj.visible=clip.intersectsBox(a.box)&&a.box.distanceToPoint(eye)<=a.range*reduction;
    }else{
      let n=0;
      for(const e of a.list)if(e.sphere.center.distanceToSquared(eye)<a.range*a.range*reduction*reduction&&clip.intersectsSphere(e.sphere)){obj.setMatrixAt(n++,e.m)}
      obj.count=n;obj.visible=n!==0;if(n)obj.instanceMatrix.needsUpdate=true;
    }
  }
 }
 function tick(t,force=false){
  params.clockT.value=t;params.below.value=T.MathUtils.clamp(-camera.position.y/9,0,1);
  camera.updateMatrixWorld();
  const site=camera.position,R=site.y>400?950:site.y>172?482:site.y<1?58:165;
  if(force){
   last.copy(site);dirty=false;span=R;shadeTime=t;
   close.left=close.bottom=-R;close.top=close.right=R;close.updateProjectionMatrix();
   close.position.copy(site).addScaledVector(sun,1960);close.lookAt(site);close.updateMatrixWorld();cull(close,true);
   params.lightVP.value.multiplyMatrices(close.projectionMatrix,close.matrixWorldInverse);params.shadeScale.value.y=R/2048/3900*1.86;
   const prev=renderer.getRenderTarget();renderer.setRenderTarget(shadow);renderer.clear();
   fixed.overrideMaterial=depth;
   const sm=scene.overrideMaterial;scene.overrideMaterial=depth;sky.visible=false;
   renderer.render(scene,close);
   scene.overrideMaterial=sm;sky.visible=true;renderer.setRenderTarget(prev);params.shadeOn.value=1;
  }
  cull(camera,false);
 }
 return {insert,tick,bit,fixed,detail(x){reduction=x}};
}
