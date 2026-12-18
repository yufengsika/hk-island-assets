export function entranceDetail(lib,build,baked,shader) {
  const {camera,renderer,world,frame,Geometry,Attribute,Mesh,Material,Texture,Canvas,Group,Scene,Target,Perspective,Matrix,Vector}=lib;
  const arm=lib.mode==='full'||lib.mode==='finish';
  const stat={version:'1.1',mode:lib.mode,installed:false,replaced:0,added:0,probes:0,reflections:0,probeMs:0};
  let update=null;
  function take(pack,d) {
    // Only replace the signed static v2.1 mesh. Do not touch the two door rigs.
    if(!arm||pack!=='interior'||d.rig||stat.replaced||!/^01\.01 Glass fins/.test(d.name||''))return false;
    if(!d.tags.includes('WarmTube')||!d.tags.includes('Clear')||!d.tags.includes('Armour'))return false;
    stat.original=d.name;
    stat.replaced=d.nf;
    return true;
  }
  function plaque(){
    const c=document.createElement('canvas');
    c.width=2048;c.height=240;
    const ctx=c.getContext('2d');
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#fff';
    // Lettering is drawn once at native sign resolution, never as a screen overlay.
    ctx.font='500 80px "Times New Roman", "Liberation Serif", serif';
    const line='HONG KONG MONETARY AUTHORITY';
    const cjk='"Noto Serif CJK TC","Songti TC","PingFang HK","Microsoft JhengHei",serif';
    function run(s,spacing,mid){
      const w=[...s].map(t=>ctx.measureText(t).width);
      let pos=1024-(w.reduce((a,b)=>a+b,0)+spacing*(w.length-1))/2;
      [...s].forEach((t,i)=>{ctx.fillText(t,pos+w[i]*.5,mid);pos+=spacing+w[i];});
    }
    ctx.font='500 66px '+cjk;
    const ideograms=ctx.measureText('港').width>60;
    ctx.font='500 80px "Times New Roman", "Liberation Serif", serif';
    run(line,9,ideograms?69:124);
    if(ideograms){ctx.font='500 68px '+cjk;run('香港金融管理局',49,175);}
    const map=new Canvas(c);map.anisotropy=4;map.needsUpdate=true;return map;
  }
  function install(stage,items,rigs) {
    if(!stat.replaced||update)return;
    const shell=build();
    const at=frame(61.7,21.88,4.115);
    const root=new Group(),copyRoot=new Scene();
    root.name='Two IFC / 01.01 / lit threshold';
    for(const g of [root,copyRoot]){g.position.copy(at);g.rotation.y=frame.yaw;g.updateMatrixWorld(true);}
    world.add(root);
    const radiance=new Texture(baked(),96,192);radiance.magFilter=1006;radiance.minFilter=1006;
    radiance.generateMipmaps=false;radiance.needsUpdate=true;
    const props=stage.props;
    const u={illuminance:{value:radiance},bronzeText:{value:plaque()},hasCity:{value:0},cityProbe:{value:null},
      wetMatrix:{value:new Matrix()},wetReady:{value:0},pavementMirror:{value:null},lit:{value:lib.mode==='finish'?0:1}};
    for(const k of ['uNight','uDusk','uWet','hkPaver','hkSteel','hkGranite','hkNormal','hkRough','hkMineralNormal','hkMineralRough'])u[k]=props[k];
    function add(batch,glass=false,floor=false) {
      const g=new Geometry();
      for(const [k,a,n] of [['position',batch.xyz,3],['normal',batch.nor,3],['kind',batch.kind,1]])
        g.setAttribute(k,new Attribute(new Float32Array(a),n));
      g.setIndex(batch.index);g.computeBoundingSphere();
      const mat=new Material({name:floor?'Podium / pavement':glass?'Podium / film':'Podium / shell',
        vertexShader:shader.vertex,fragmentShader:floor?shader.paving:shader.fragment,uniforms:u,
        side:floor?0:2,transparent:glass||floor,depthWrite:!(glass||floor)});
      mat.forceSinglePass=true;
      const obj=new Mesh(g,mat);obj.name=mat.name;
      obj.renderOrder=glass?3:floor?1:0;root.add(obj);
      if(!floor){const mirror=new Mesh(g,mat);mirror.renderOrder=obj.renderOrder;copyRoot.add(mirror);}
      stat.added+=batch.index.length/3;
    }
    add(shell.opaque);add(shell.clear,true);
    add({xyz:[-12.24,.004,0,-12.24,.004,8.42,12.24,.004,8.42,12.24,.004,0],
      nor:[0,1,0,0,1,0,0,1,0,0,1,0],kind:[0,0,0,0],index:[0,1,2,0,2,3]},false,true);
    root.updateMatrixWorld(true);copyRoot.updateMatrixWorld(true);
    stat.installed=true;stat.sliders=['lobbyGlassL','lobbyGlassR'].map(k=>!!rigs[k]);
    stat.lightBytes=96*192*4;stat.cameraOrigin=at.toArray();
    const eye=new Perspective(110.6,2,.31,1180);
    eye.position.copy(frame(61.7,21.29,6.835));
    eye.lookAt(frame(61.7,-32,6.835));eye.updateMatrixWorld(true);
    let city,wet,grade=-1,last=-1e5;
    const probe=new Perspective(),dir=new Vector(),prev=new Vector(1e6,1e6,1e6);
    let prevDir=new Vector();
    function pass(target,scene,which,hidden) {
      const old=renderer.getRenderTarget(),shadow=renderer.shadowMap.needsUpdate,saved=root.visible;
      const alpha=renderer.getClearAlpha();
      try{
        renderer.shadowMap.needsUpdate=false;
        if(hidden)root.visible=false;
        renderer.setRenderTarget(target);renderer.setClearAlpha(0);renderer.clear();
        renderer.render(scene,which);
      } finally {
        renderer.setRenderTarget(old);renderer.setClearAlpha(alpha);root.visible=saved;renderer.shadowMap.needsUpdate=shadow;
      }
    }
    update=force=>{
      const dist=camera.position.distanceTo(at);
      root.visible=dist<121;
      if(!root.visible)return;
      const loc=frame.local(camera.position);
      const outside=loc[1]<22.5&&camera.position.y>4.119;
      if(dist>49){u.wetReady.value=0;return;}
      const dirty=grade!==stage.state;
      if(dirty){
        city??=new Target(1024,512,{generateMipmaps:true,minFilter:1008});
        const t=performance.now();
        pass(city,world,eye,true);
        u.cityProbe.value=city.texture;u.hasCity.value=1;grade=stage.state;
        stat.probes++;stat.probeMs=performance.now()-t;
      }
      if(!outside||props.uWet.value<.50||dist>32){u.wetReady.value=0;return;}
      const t=performance.now();
      camera.getWorldDirection(dir);
      if(!force&&!dirty&&u.wetReady.value&&((t-last<62)||(dir.dot(prevDir)>.999997&&prev.distanceToSquared(camera.position)<.000036)))return;
      wet??=new Target(768,384,{generateMipmaps:true,minFilter:1008});
      probe.copy(camera);
      probe.position.y=2*4.119-camera.position.y;
      prev.copy(camera.position);prevDir.copy(dir);dir.y*=-1;
      probe.up.set(0,1,0).applyQuaternion(camera.quaternion);probe.up.y*=-1;
      probe.lookAt(dir.add(probe.position));probe.updateMatrixWorld(true);
      u.wetMatrix.value.multiplyMatrices(probe.projectionMatrix,probe.matrixWorldInverse).multiply(root.matrixWorld);
      pass(wet,copyRoot,probe,false);
      u.pavementMirror.value=wet.texture;u.wetReady.value=1;stat.reflections++;last=t;
    };
  }
  function leaf(apply,side,progress,yaw){
    // Measured closed extents, including brass frames: x <= 1.390 m,
    // z <= .173 m. Rear of stone shoe at -.0665 m. Run behind by >= 30 mm.
    function ease(t){t=Math.min(1,Math.max(0,t));return t*t*t*(t*(6*t-15)+10);}
    const depth=.274*ease(progress/.295);
    const slide=side*1.381*ease((progress-.295)/.705);
    const c=Math.cos(yaw),s=Math.sin(yaw);
    apply(slide*c-depth*s,0,-slide*s-depth*c);
    if(side>0){stat.doorOffset=slide;stat.doorInset=depth;}
  }
  return {stat,take,install,leaf,refresh(force){update?.(force);}};
}