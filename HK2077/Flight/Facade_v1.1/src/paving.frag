varying vec3 localP,eye;
uniform sampler2D pavementMirror,hkPaver,hkNormal,hkRough;
uniform mat4 wetMatrix;
uniform float uWet,uDusk,uNight,lit,wetReady;
void main(){
  vec3 p=localP;
  vec3 v=normalize(eye-p);
  vec2 uv=p.xz*vec2(.341,.349);
  vec2 rain=texture2D(hkNormal,uv*.39).xy-.5;
  vec2 grain=texture2D(hkNormal,uv*1.43).xy-.5;
  float coarse=texture2D(hkRough,uv).r;
  float pools=smoothstep(.16,.63,(1.-coarse)*.62+texture2D(hkRough,uv*.38).r*.38);
  float wet=clamp((uWet-.49)*2.31,0.,1.)*(.68+.32*pools);
  float shelter=.61+.39*smoothstep(.45,5.84,p.z);
  wet*=shelter;
  vec4 st=wetMatrix*vec4(p,1.);
  vec2 q=st.xy/max(.001,st.w)*.5+.5;
  float fres=pow(clamp(1.-v.y,0.,1.),3.);
  vec2 mask=min(q,1.-q);
  float screen=smoothstep(.001,.051,min(mask.x,mask.y));
  q+=(rain*.82+grain*.59)*vec2(.049,.222)*(.98-.34*pools);
  vec4 r=texture2D(pavementMirror,q,1.35-.96*pools);
  vec3 diffuse=texture2D(hkPaver,uv).rgb;
  float occlusion=.53+.47*smoothstep(.084,4.92,p.z);
  float rainSky=clamp(.24+uDusk*.78,0.,1.);
  vec3 c=(diffuse*.74+.041)*mix(vec3(.89,.89,.932),vec3(.311,.517,.868),rainSky);
  c*=occlusion*(1.-.81*uNight)*(1.-.61*wet);
  vec3 reflection=mix(vec3(.084,.168,.285)*(1.-.72*uNight),r.rgb,clamp(r.a*1.92,0.,1.));
  float energy=smoothstep(.0,.88,uWet)*(.165+fres*.835)*screen*wetReady;
  c+=reflection*energy*wet;
  float dx=(fract((abs(p.x)-1.399)/2.165)-.5)*2.165;
  float spec=exp(-3.7*dx*dx-1.19*abs(p.z-2.25));
  c+=vec3(.091,.052,.026)*lit*spec*wet;
  float strength=(1.-smoothstep(10.2,12.24,abs(p.x)))*(1.-smoothstep(6.91,8.39,p.z));
  strength*=smoothstep(.008,.159,p.z);
  gl_FragColor=vec4(c,strength);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}