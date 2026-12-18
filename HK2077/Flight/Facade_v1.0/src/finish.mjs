export function createFinish(texture,weather) {
  const head='uniform highp sampler2DArray hkFacadeMap;\n';
  // Coordinates are metric ENU converted to Three's E, Z, -N.
  // Regular finishes fade out at walking distance. Profile masks must persist
  // in the distance because they replace actual geometry.
  const detail=`
    float hkK=hkLayer>=11.?4.:hkLayer;
    bool hkBlade=hkK>=5.;
    float hkNearFade=1.-smoothstep(19.,42.,farAway);
    vec3 hkT=vert>.70?vec3(.8518,0.,.52385):normalize(vec3(wn.z+.00001,0.,-wn.x));
    vec3 hkB=vert>.70?vec3(.52385,0.,-.8518):vec3(0.,1.,0.);
    vec2 hkUV=vec2(dot(wp,hkT),dot(wp,hkB));
    vec2 hkPitch=hkK==1.?vec2(1.28,.64):hkK==2.?vec2(.43,.21):
                 hkK==3.?vec2(1.16):vec2(1.37,1.83);
    hkUV=hkBlade?vec2(.5,vOpacity*floor(hkInfo.b*255.+.5)):hkUV/hkPitch;
    vec2 hkDx=dFdx(hkUV),hkDy=dFdy(hkUV);
    if(hkK>.5 && (hkBlade || hkNearFade>0.)){
      vec4 hkBake=textureGrad(hkFacadeMap,vec3(hkUV,hkK-1.),hkDx,hkDy);
      vec2 hkN=(hkBake.rg*255.-128.)/127.;
      float hkR=hkBake.b;
      if(hkBlade){
        // Backing, lip and grille colours are linear. No emission in these layers.
        vec3 hkLow=vec3(.029,.052,.061),hkHigh=diffuseColor.rgb;
        if(hkK==6.)hkLow=vec3(.018,.032,.041);
        if(hkK==7.){
          hkLow=vec3(.016,.074,.117);
          float hkOdd=mod(floor(hkUV.y),2.);
          hkHigh=mix(vec3(.287,.371,.388),vec3(.491,.515,.480),mix(.5,hkOdd,1.-smoothstep(.13,.54,max(abs(hkDx.y),abs(hkDy.y)))));
        }
        if(hkK==8.)hkLow=vec3(.087,.13,.141);
        if(hkK>8.5){
          hkLow=diffuseColor.rgb;
          hkHigh=hkK==9.?vec3(.546,.546,.497):vec3(.377,.429,.434);
        }
        diffuseColor.rgb=mix(hkLow,hkHigh,hkR)*hkBake.a;
        roughnessFactor=mix(.54,hkK==8.?.28:.335,hkR);
        metalnessFactor=mix(.26,hkK==8.?.74:.52,hkR);
        hkN*=hkK==8.?.59:.93;
        if(hkK==8.)hkB=vec3(.94608,0.,-.32396);
      } else {
        float hkSeam=1.-smoothstep(.57,.86,hkBake.a);
        float hkWater=clamp(hkRain,0.,1.)*(hkK==3.?(.27+.46*hkSeam):hkK==4.?.075:0.);
        float hkTone=clamp(hkBake.a*1.079,.31,1.14);
        if(hkK==1.||hkK==3.) {
          float hkGrain=hkR-.46;
          diffuseColor.rgb*=mix(vec3(1.),vec3(1.+hkGrain*.09,1.,1.-hkGrain*.105),hkNearFade);
        }
        diffuseColor.rgb*=mix(1.,hkTone*(1.-hkWater*.17),hkNearFade);
        float hkD=(hkR-.45)*(hkK==4.?.24:.56);
        float hkDry=clamp(roughnessFactor+hkD,.068,.92);
        roughnessFactor=mix(roughnessFactor,mix(hkDry,.107,hkWater),hkNearFade);
        hkN*=hkNearFade*(hkK==4.?.35:hkK==2.?1.2:.93)*(1.-.42*hkWater);
      }
      vec3 hkPert=hkT*hkN.x+hkB*hkN.y;
      normal=normalize(normal+faceDirection*mat3(viewMatrix)*hkPert);
    }
  `;
  function patch(s) {
    if(!texture)return;
    s.uniforms.hkFacadeMap={value:texture};
    s.fragmentShader=head+s.fragmentShader.replace(
      'float cls=floor(hkInfo.a*255.+.501),night=uNight;',
      `float hkRaw=floor(hkInfo.a*255.+.5),hkLayer=floor(hkRaw/20.);
       float cls=hkRaw-20.*hkLayer,night=uNight;
       float hkRain=uWet;`
    ).replace('#include <emissivemap_fragment>',detail+'\n if(hkK==4.&&hkNearFade>0.)wn=normalize((normal*mat3(viewMatrix))*faceDirection);\n#include <emissivemap_fragment>')
    .replace('(.81+.39*uNight)+lumaColor*glow;',`(.81+.39*uNight)+lumaColor*glow;
      if(hkBlade)totalEmissiveRadiance=vec3(0.);
      if(hkLayer>=11.){
        float hkFloor=hkLayer==12.?floor((wp.y-45.30)*(83./346.)):floor((wp.y-36.60)*(39./158.2));
        bool hkPlant=hkFloor==10.||hkFloor==11.||hkFloor==36.;
        if(hkLayer==12.) hkPlant=hkPlant||hkFloor==35.||hkFloor==52.||hkFloor==53.||hkFloor==74.||hkFloor==75.;
        else hkPlant=hkPlant||hkFloor==26.||hkFloor==27.;
        if(hkPlant)totalEmissiveRadiance=vec3(0.);
      }`);
  }
  function dock(root) {
    if(!texture||!root)return 0;
    let count=0;
    for(const obj of root.children) {
      const mat=obj.material;
      if(!obj.name.startsWith('Pier · ')||!mat?.isMeshStandardMaterial||mat.map||mat.transparent||
         mat.normalMap||mat.emissiveMap||mat.emissive?.getHex())continue;
      const key=mat.name;
      const k=/Terrazzo|Tile/i.test(key)?3:/Granite|Concrete|Calcite|Sandstone|Pearl|Stucco/i.test(key)?1:
        /Steel|Aluminium|Chrome|Brass|Silver|Gunmetal|Verdigris/i.test(key)?2:0;
      if(!k)continue;
      const m=mat.clone();
      m.customProgramCacheKey=()=> 'hk-pier-v1.0-'+k;
      m.onBeforeCompile=s=>{
        const varying='varying vec3 hkDockP,hkDockN;\n';
        s.uniforms.hkFacadeMap={value:texture};s.uniforms.hkRain=weather;
        s.vertexShader=varying+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
          hkDockP=(modelMatrix*vec4(position,1.)).xyz;
          hkDockN=normalize(mat3(modelMatrix)*normal);`);
        s.fragmentShader=head+varying+'uniform float hkRain;\n'+s.fragmentShader.replace(
          '#include <emissivemap_fragment>',`
          vec3 wp=hkDockP,wn=normalize(hkDockN);
          float vert=abs(wn.y),farAway=distance(wp,cameraPosition);
          float hkLayer=${k}.,vOpacity=1.;
          vec4 hkInfo=vec4(0.);
          `+detail+'\n#include <emissivemap_fragment>');
      };
      obj.material=m;count++;
    }
    return count;
  }
  function districts(materials,mats,wet) {
    if(!texture)return 0;
    const data=mats[0].uniforms.palette.value.image.data;
    let count=0;
    // Use only the unused alpha component of the static material palette.
    for(const [i,[name,,,,,,,r,g,b]] of materials.entries()) {
      if(r+g+b>0||/taxi|cab_|vehicle|craft|wheel|signal|lamp|sign|screen|water|sea_|pooltile/i.test(name))continue;
      const k=/steel|alum|brass|gunmetal|nickel|ph_iron/i.test(name)?2:
        /paving|pave|tile|_walk|brick|joint_floor/i.test(name)?3:
        /stone|granite|basalt|concrete|kerb|plaster|ph_wall|ph_fawn/i.test(name)?1:
        /glass|glaz|curtain/i.test(name)?4:0;
      data[12*i+11]=k;
      if(k)count++;
    }
    for(const m of mats.slice(0,2)) {
      m.uniforms.hkFacadeMap={value:texture};m.uniforms.hkRain=wet;
      m.vertexShader='varying float hkLayer;\n'+m.vertexShader.replace('glow=texelFetch(palette,ivec2(2,m),0).rgb;',
        'vec4 entry=texelFetch(palette,ivec2(2,m),0);glow=entry.rgb;hkLayer=entry.a;');
      m.fragmentShader=head+'uniform float hkRain; varying float hkLayer;\n'+m.fragmentShader.replace(
        'float ndl=max(0.,dot(n,sun));',`{
           vec3 wn=n,normal=mat3(viewMatrix)*n;
           float vert=abs(n.y),farAway=dist,vOpacity=1.,roughnessFactor=rough,metalnessFactor=metal;
           vec4 hkInfo=vec4(0.),diffuseColor=vec4(c,alpha);
           float faceDirection=1.;
         `+detail+`
           c=diffuseColor.rgb;
           n=normalize(normal*mat3(viewMatrix));
           rough=roughnessFactor;
         }
         float ndl=max(0.,dot(n,sun));`);
    }
    return count;
  }
  return {patch,dock,districts};
}
