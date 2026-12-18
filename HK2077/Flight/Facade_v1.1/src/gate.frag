// Linear values enter the same ACES and sRGB pipeline as the parent city.
varying vec3 localP, localN, eye;
varying float part;
uniform sampler2D illuminance,bronzeText,cityProbe,hkGranite,hkMineralNormal,hkMineralRough,hkSteel;
uniform float uWet,uNight,uDusk,lit,hasCity;
const vec3 warm=vec3(1.,.568,.258);
const vec3 sky=vec3(.55,.729,1.);
float randomCell(vec2 a){
  vec3 m=fract(vec3(a.xyx)*vec3(.1031,.11369,.13787));
  m+=dot(m,m.yzx+19.19);
  return fract((m.x+m.y)*m.z);
}
float stripe(float x,float w){
  float a=max(.00002,fwidth(x));
  return 1.-smoothstep(w-.48*a,w+.52*a,abs(x));
}
vec3 streetView(vec3 p,vec3 R,float blur){
  // Plane-correct rays to the opposite frontage. The probe faces local +Z.
  vec2 uv=.5+((p.xy-vec2(0.,2.72))*.01887+R.xy/max(.16,R.z))/vec2(5.777,2.8885);
  vec2 margin=min(uv,1.-uv);
  float available=smoothstep(.002,.087,min(margin.x,margin.y))*smoothstep(.13,.45,R.z)*hasCity;
  vec3 roof=mix(vec3(.033,.057,.089),vec3(.381,.58,.88),smoothstep(-.24,.44,R.y));
  roof*=1.-.864*uNight;
  vec3 city=texture2D(cityProbe,vec2(1.-uv.x,uv.y),blur).rgb;
  return mix(roof,city,available);
}
void main(){
  vec3 p=localP;
  vec3 V=normalize(eye-p);
  vec3 N=normalize(localN);
  if(dot(N,V)<0.)N=-N;
  float x=abs(p.x),h=p.y,z=p.z;
  float across=(x-1.399)/2.165;
  float bx=fract(across)-.5;
  float dx=bx*2.165;
  float inBay=step(1.399,x);
  float inCanopy=1.-smoothstep(4.132,4.33,h);
  float openSky=(1.-uNight*.82)*(1.-uDusk*.215);
  float ambient=mix(1.27,.813,inCanopy)*openSky;
  vec4 baked=texture2D(illuminance,vec2(bx+.5,clamp(h/4.23,.004,.996)));
  float cone=baked.r*baked.r;
  float indirect=baked.g*baked.g;
  float light=lit*(.47+.49*smoothstep(.25,.925,uWet)+.32*uNight);
  float k=light*inCanopy;
  float ao=mix(1.,.46+.73*baked.b,lit*inCanopy);
  float wash=k*(1.226*cone+.183*indirect)*inBay;
  vec2 grid=vec2(p.x,h);
  vec2 plate=vec2(floor((x-1.399)/1.0825),step(.854,h)+step(1.719,h)+step(2.648,h)+step(3.443,h));
  float rc=randomCell(plate*1.61);
  vec2 tex=grid*vec2(.691,.716)+.67*rc;
  vec3 grain=texture2D(hkGranite,tex).rgb;
  float rock=dot(grain,vec3(.29,.56,.15));
  vec3 groove=texture2D(hkMineralNormal,tex*1.31).rgb-.5;
  float rough=texture2D(hkMineralRough,tex).r;
  // Three independent stone scales. Drop sub-pixel grain in oblique shots.
  float scale=max(length(dFdx(grid)),length(dFdy(grid)));
  float fine=mix(.5,randomCell(floor(grid*490.)),1.-smoothstep(.002,.008,scale));
  float coarseGrain=randomCell(floor(grid*147.));
  vec2 chips=grid*101.;
  float speckle=(1.-smoothstep(.008,.024,scale))*exp(-dot(fract(chips)-.5,fract(chips)-.5)*30.)*step(.75,randomCell(floor(chips)));
  float stoneFleck=texture2D(hkGranite,tex*3.06+vec2(.391,.324)).r;
  vec2 brushUV=(abs(N.y)>.63?p.xz:vec2(p.x+p.z*.96,h));
  if(part<2.5)brushUV=brushUV.yx;
  float hair=texture2D(hkSteel,brushUV*vec2(.325,2.3)).r;
  float micro=texture2D(hkSteel,brushUV*vec2(.120,4.7)).g;
  vec3 R=reflect(-V,N);
  vec3 c=vec3(.04);
  if(part<1.5||part>10.5){
    // Polished granite. Seams are cut only in this facing, separate from old tile UVs.
    float upper=step(2.64,h);
    vec2 s=vec2(dx,(h-mix(1.719,3.443,upper)));
    float vline=stripe(s.x,.0046),hline=stripe(s.y,.0052);
    float bevel=max(stripe(s.x-.008,.0028),stripe(s.y+.009,.003));
    float gaps=max(vline,hline);
    float distJamb=.964-abs(dx);
    float distBar=min(abs(h-.854),abs(h-2.648))-.057;
    float contact=1.-.55*exp(-max(0.,distJamb)*11.)-.39*exp(-max(0.,distBar)*14.);
    contact*=1.-.48*exp(-abs(.108-h)*9.);
    vec3 base=mix(vec3(.126,.115,.121),vec3(.28,.249,.236),clamp(1.23*rock+.146*rc+.135,0.,1.));
    base*=.67+.235*rough+.422*groove.x+.125*fine+.177*rc+.19*coarseGrain+.253*stoneFleck;
    base*=1.-.333*speckle+.113*(rough-.5);
    base=mix(base,base*vec3(1.055,1.,.946),rc);
    vec3 bounce=ambient*vec3(.394,.572,.94)*ao;
    c=base*(bounce+warm*wash*4.61)*max(.16,contact);
    c+=wash*warm*.105+vec3(.008,.012,.018)*ambient;
    c*=1.+bevel*.424-gaps*.871;
    if(part>10.5)c*=.26;
  }
  else if(part<2.5||abs(part-4.)<.5||abs(part-9.)<.5){
    // Soft silver flutes, warm edge returns and the street reflected in a brushed lobe.
    float lip=step(8.5,part);
    float u=mix(p.x+p.z,h+p.z,lip);
    float g=mix(dx,p.x,1.-inBay);
    float key=mix(.5+.5*sin(53.*u+.413),.5+.5*cos(76.*u),lip);
    float brushed=.52+.53*hair+.30*(micro-.5)+.084*(fine-.5);
    float linear=clamp(brushed,.36,1.28);
    float lobes=.124+.49*pow(key,2.)+.38*pow(.5+.5*cos(121.*u+R.x*4.),5.);
    float fres=pow(clamp(1.-abs(dot(N,V)),0.,1.),3.);
    vec3 env=streetView(p,R,3.75);
    float under=mix(1.,.31,max(0.,-N.y));
    vec3 cool=(vec3(.039,.057,.082)+vec3(.205,.257,.363)*lobes)*ambient*under;
    cool+=min(env,vec3(1.55))*(.194+.31*fres);
    float reflectionTop=exp(-abs(3.87-h)*.82)*(.39+.61*key);
    float vertical=pow(.5+.5*cos(27.3*u+R.x*2.15),4.);
    c=cool+warm*(k*(.169*reflectionTop+.192*vertical+.018)+.255*wash);
    float seam=0.;
    if(part<2.5&&h<4.2){
      float pos=abs(x-(x<2.?1.536:1.399+2.165*floor(across+.5)));
      float arris=1.-smoothstep(.004,.044,abs(.107-pos));
      seam=1.-smoothstep(.001,.011,abs(pos-.072));
      c+=vec3(.135,.174,.21)*arris*(.64+openSky*.5);
      c+=k*warm*.177*exp(-pos*16.)*smoothstep(1.6,3.65,h);
    }
    c*=linear*(.78+.53*abs(N.x))*(1.-.248*seam);
    if(lip>.5){
      c*=.71+.22*max(0.,N.y);
      float rib=1.-smoothstep(.42,.84,fwidth(p.x)*174.);
      c*=1.-rib*(.14+.14*cos(p.x*970.));
    }
    if(abs(part-4.)<.5)c=c*vec3(1.03,.662,.324)+warm*light*.094;
  }
  else if(part<3.5)c=vec3(.007,.009,.013)+warm*.024*wash;
  else if(part<5.5) {
    vec2 uv=p.xz;
    float seam=max(stripe(fract(uv.x/1.622+.5)-.5,.0034),stripe(fract(uv.y/.683+.5)-.5,.006));
    float d=length(vec2(dx,min(abs(z-.61),abs(z-3.816))));
    if(x<1.4)d=length(vec2(x-.644,min(abs(z-1.517),abs(z-3.817))));
    float halo=exp(-d*2.86)*step(h,4.39);
    c=vec3(.046,.054,.072)*(.4+.6*ambient)*(.63+.69*hair);
    c+=warm*light*(.014+.304*halo);
    c*=1.-seam*.611;
  }
  else if(part<6.5) {
    c=vec3(.155)+light*vec3(6.89,4.03,1.69);
  }
  else if(part<7.5) {
    // Thin transparent film. Actual occupants and lobby meshes remain behind it.
    float area=clamp(dot(V,N),0.,1.);
    float f=pow(1.-area,3.);
    vec2 cell=vec2(floor(across),floor(h/2.56));
    vec2 wave=vec2(sin(p.x*3.76+.49*h),sin(h*5.01+p.x*.6))*.003;
    wave+=(vec2(randomCell(cell),randomCell(cell.yx+.79))-.5)*.013;
    wave+=groove.xy*.021*uWet;
    vec3 rad=streetView(p,normalize(R+vec3(wave,.0)),.40);
    float side=step(2.1,x)*step(.01,eye.z);
    float bevel=1.-smoothstep(.0,.065,.96-abs(dx));
    float upper=step(4.27,h);
    float alpha=clamp(.35+.345*side+.056*upper+.214*f,.23,.91);
    c=rad*vec3(.335,.610,.986)*(.56+.71*f)+vec3(.007,.022,.055)*(.61+.39*openSky);
    c+=vec3(.018,.064,.114)*smoothstep(.12,1.,R.y);
    c+=warm*k*.057*(1.-upper)*pow(clamp((h-1.59)*.9,0.,1.),3.);
    c*=1.-.43*bevel*side;
    c+=vec3(.004,.012,.026)*pow(hair,2.);
    // Narrow silver light tracks seen through upper lights. Intersect the
    // view ray with the actual inner reveal so they shift with the viewer.
    if(eye.z>0.&&V.y<-.017){
      float hCeil=mix(3.126,9.35,upper);
      vec3 reveal=p-V*((hCeil-h)/max(.017,-V.y));
      float dep=step(-11.,reveal.z)*step(reveal.z,-.5);
      float tube=max(stripe(abs(reveal.x)-3.891,.028),stripe(abs(reveal.x)-1.433,.026));
      c+=k*vec3(1.,.665,.31)*dep*(tube*.87+.19*stripe(reveal.z+2.96,.023));
    }
    float dotline=max(stripe(h-1.074,.008),stripe(h-1.094,.004));
    c+=dotline*.17*side;
    gl_FragColor=vec4(c,alpha);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    return;
  }
  else if(part<8.5) {
    vec2 uv=vec2(p.x/5.383+.5,(p.y-3.518)/.611+.5);
    vec4 letters=texture2D(bronzeText,uv);
    float grooveMetal=.5+.5*sin(297.*p.x);
    c=vec3(.022,.019,.021)*(.66+.43*grooveMetal)+warm*(.018+.026*hair)*light;
    c=mix(c,vec3(1.,.793,.437)*(.32+light*1.34),letters.a);
  }
  else c=vec3(.024,.038,.052)*openSky;
  gl_FragColor=vec4(max(c,vec3(.0)),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}