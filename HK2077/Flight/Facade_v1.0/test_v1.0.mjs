import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
import { build } from './build_v1.0.mjs';

const text=path=>readFileSync(new URL(path,import.meta.url),'utf8');

function sourceRows(harbour,frontage) {
  // Only fixed literal endpoint lists in the recorded Central generator.
  const rows={finance:[],manCheung:[],drains:28};
  for(const [key,step,phase] of [['base',3.5,0],['edges',2.884,1]]) {
    const literal=harbour.split('    '+key+'=[((')[1].split(']')[0];
    if(!/^[0-9.(),\n\s-]+$/.test(literal))throw Error('Not an endpoint list');
    const spans=JSON.parse('[[['+literal.replace(/\.(?=,|\))/g,'.0').replaceAll('(','[').replaceAll(')',']')+']');
    for(const [j,[[a,b],[x,y]]] of spans.entries()){
      const w=Math.hypot(x-a,y-b),n=Math.max(2,Math.round(w/step));
      for(let i=0;i<n;i++)if((i+j+phase)%5<2)rows.finance.push([w/n-.319,Math.atan2(y-b,x-a)-.55147,phase]);
    }
  }
  if(!frontage.includes('NORTH=(-151.,110.75,21.84,1,42)')||
    !frontage.includes('if b> -85.08:_airside(m,max(a,-85.16),b)'))throw Error('Frontage changed');
  const at=i=>-151+i*261.75/42;
  for(const [x,b] of [[-109.822,-98.18],[-87.809,at(12)],[at(21),-16.679],[-11.641,at(24)-.052],[at(30)+.052,42.372],[98.368,107.691]]){
    if(b<=-85.08)continue;
    const a=Math.max(x,-85.16),n=Math.max(1,Math.round((b-a)/2.011));
    for(let j=0;j<n;j++) {
      for(const z of j%7===1?[8.67,26.07]:[26.07])
        rows.manCheung.push([(b-a)/n-.064,(Math.min(z+4.309,30.206)-z-.132)/14]);
    }
  }
  return rows;
}

function fixture(kind,width=2.051,pitch=.286,yaw=-.5514) {
  // Small binary packets in meshkit ordering, including rotated faces.
  const p=[],idx=[],ti=[],mats={}, tags=[];
  const rot=(x,y,z)=>[x*Math.cos(yaw)-y*Math.sin(yaw),x*Math.sin(yaw)+y*Math.cos(yaw),z];
  function add(points,indices,k) {
    const offset=p.length/3;
    if(!tags.includes(k)){tags.push(k);mats[k]=['8c948f',.35,.52,0,1,''];}
    for(const pt of points)p.push(...rot(...pt));
    for(const i of indices)idx.push(offset+i);
    for(let j=0;j<indices.length;j+=3)ti.push(tags.indexOf(k));
  }
  function box(y,z,w,d,h,k,a=0) {
    const pts=[];
    for(const l of [-h/2,h/2])
      for(const [u,v] of [[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]])
        pts.push([u,y+v*Math.cos(a)-l*Math.sin(a),z+v*Math.sin(a)+l*Math.cos(a)]);
    add(pts,[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7],k);
  }
  function sheet(z,h,k,y=0,d=0) {
    add([[0,y,z],[width,y,z],[width,y+d,z+h],[0,y+d,z+h]],[0,1,2,0,2,3],k);
  }
  let name,pack='facades';
  if(kind==='finance'){
    name='Finance St · Service level 02';
    sheet(3.92,8.359,'HN_Baffle',.082);
    for(let i=0;i<21;i++)box(.233,7.55+.197*i,width,.162,.109,'HN_Pelmet',-.51);
  }else if(kind==='manCheung'){
    name='MC 04 | IFC | return ventilation and fritted end walls';pack='avenue';
    for(let i=0;i<14;i++)box(21.107,26.184+i*pitch,width,.218,.156,'MC_Fold',-.351);
    box(21.262,28,width,.051,4.136,'MC_Ink');
  }else if(kind==='drains'){
    name='P9 · 登岸台 / tidal platform';pack='roads';
    box(0,4.135,.298,.692,.022,'CP joints');
    for(let i=0;i<11;i++)box((i-5)*.06,4.151,.27,.023,.012,'CP anode');
  }else if(kind==='quayside'){
    name='Quay';sheet(0,3.4,'CQP_Hague',-.019);
    for(let i=0;i<9;i++){
      const z=.15+i*pitch,k=i%2?'CQP_Zinc':'CQP_Shell';
      sheet(z,-.079,k,-.041,-.131);sheet(z-.079,-.022,k,-.172,-.01);
    }
  }else if(kind==='transoms'){
    name='F2 · Transom and spandrel bands';
    const h=346/83*.157;
    sheet(45.3,h,'Transom');sheet(45.3+h-.087,.10,'Clad',.054);
    box(0,45.18,2,.31,.20,'Clad');
  }else if(kind==='registers'){
    name='CE | F2 | surveyed bay returns';
    const h=346/83*.843-.147;
    sheet(87.676,h,'CE_Vent',.037);
    for(let i=0;i<4;i++)sheet(87.826+i*(h-.31)/4,.104,'CE_Metal',.056);
  }else throw Error(kind);
  const v=new Float32Array(p),ix=new Uint16Array(idx),ids=new Uint16Array(ti);
  const buf=new ArrayBuffer(v.byteLength+ix.byteLength+ids.byteLength);
  new Float32Array(buf,0,p.length).set(v);
  new Uint16Array(buf,v.byteLength,idx.length).set(ix);
  new Uint16Array(buf,v.byteLength+ix.byteLength).set(ids);
  const obj={name,nv:v.length/3,nf:ids.length,o:[0,0,0],min:[-3,-3,0],max:[3,3,111],off:0,tags};
  return {raw:[{objs:[obj],mats},buf,0],pack,obj,v,ix,ti:ids};
}

function simulate(html,hash,decode) {
  // Exercise the pinned Three.js r170 loaders, arrays and shader hooks in JS.
  // Skip DOM setup, GPU construction, network requests and the animation loop.
  const script=html.split('<script>')[1].split('</script>')[0];
  new Function(script);
  const take=(a,b)=>{const i=script.indexOf(a),j=script.indexOf(b,i+1);if(i<0||j<=i)throw Error(a);return script.slice(i,j);};
  const test='return '+take('(()=>{','var Hi=new URLSearchParams')+
    'function wd(){}var ot={extensions:{has:()=>false}},Hi=new Map;'+
    take('var Id={','function wd(')+take('const hkNear=','hy().catch')+
    'const mats=hd({props:{uWet:{value:.4}}},ot,{});return {mats,hkNear,fd,chunks:tt,Hi,Id,Mesh:je,Group:gt,Mat:gn,town:(mock,pack)=>{nx=async()=>mock;return Pf(new gt,pack,mats)}};})();';
  return new Function('window','document','atob','location','performance','console',test)(
    {},{},decode,{hash,hostname:'localhost'},{now:()=>Date.now()},{log:()=>{},warn:()=>{}});
}

async function verify(html,decode,materials,rows,simulate,fixture) {
  let checks=0;
  function ok(v,why){if(!v)throw Error('assertion failed '+why);checks++;}
  const sizes={finance:[252,26,5],manCheung:[168,26,6],quayside:[36,10,7],
    drains:[132,2,8],transoms:[4,2,9],registers:[10,2,10]};
  const results={};
  for(const mode of ['base','materials','full']) {
    const sim=simulate(html,'#mall-'+mode+'-2',decode);
    const {hkNear:hk,mats,chunks}=sim,full=mode==='full',active=mode!=='base';
    ok(sim.Hi.get('view')==='hk_mall'&&sim.Hi.get('light')==='2','view');
    ok(hk.stats.mode===mode,'mode');
    for(const key of ['mall','gallery','south','tower','pier','pier7','street']){
      const [a,b,f]=sim.Id['hk_'+key];ok(a.distanceTo(b)>1&&f>0,'camera '+key);
    }
    let shared;
    const checkShader=m=>{
      const sh={vertexShader:chunks.meshphysical_vert,fragmentShader:chunks.meshphysical_frag,uniforms:{}};
      m.onBeforeCompile(sh);
      const f=sh.fragmentShader;
      ok(f.includes('hkFacadeMap')===active,'texture presence');
      if(!active)return;
      const t=sh.uniforms.hkFacadeMap.value;
      shared??=t;
      ok(t===shared&&t.isDataArrayTexture&&t.generateMipmaps&&t.image.depth===10&&t.image.width===88,'texture reuse');
      ok(f.indexOf('float hkK=')>f.indexOf('#include <normal_fragment_maps>')&&f.indexOf('float hkK=')<f.indexOf('#include <lights_physical_fragment>'),'normal stage');
      ok(f.includes('float hkRain=uWet')?f.includes('if(hkPlant)')&&f.includes('float hkRaw='):f.includes('uniform float hkRain'),'wet and emission guards');
      ok((f.match(/float hkK=/g)||[]).length===1,'one injection');
    };
    for(const m of [mats.wall,mats.glass,mats.street])checkShader(m);
    const dock=new sim.Group(),mat=new sim.Mat(),a=new sim.Mesh(undefined,mat),b=new sim.Mesh(undefined,mat);
    mat.name='Sandstone';a.name='Pier · Sandstone';b.name='Gate_1';dock.add(a,b);
    hk.dock(dock);
    ok((a.material!==mat)===active&&b.material===mat,'static dock, shared dynamic material untouched');
    if(active)checkShader(a.material);
    const world=sim.fd(new sim.Group(),{},materials,{props:{uWet:{value:.6}}},{});
    for(let j=0;j<3;j++){
      world.insert(new Float32Array(12),new Uint16Array([0,1,2]),[3,3,[0,0,0],[1,1,1],100,j===1,j===2,null,'test']);
      const m=world.fixed.children[j].material;
      ok(m.fragmentShader.includes('hkPert')===(active&&j!==2),'future / sea');
      ok(m.vertexShader.includes('hkLayer=entry.a')===(active&&j!==2),'future palette');
      if(active&&j<2)ok(m.uniforms.hkFacadeMap.value===shared,'texture in future');
    }
    if(active)ok(hk.stats.districtMaterials>0&&hk.stats.textureBytes===412600,'footprint');
    const totals={};
    async function run(key,args=[],mutate=false,rig=false) {
      const f=fixture(key,...args),[before,after,k]=sizes[key];
      if(mutate)new Uint16Array(f.raw[1],f.v.byteLength)[6*3+1]=f.ix[6*3+2];
      if(rig) {f.obj.rig='gate';f.obj.pivot=[0,0,0];}
      const mesh=await sim.town(f.raw,f.pack);
      const obj=rig?mesh.children[0].children[0]:mesh.children[0];
      const a=obj.geometry.attributes,n=a.position.count/3;
      const reduced=full&&!mutate&&!rig;
      ok(n===f.obj.nf-(reduced?before-after:0),'triangle count '+[key,n,f.obj.nf,mutate,rig]);
      ok(a.position.array.every(Number.isFinite)&&a.normal.array.every(Number.isFinite),'valid positions');
      ok(mesh.children.length===1,'same draw groups');
      const uv=[];
      for(let i=0;i<a.position.count;i++)if(a.sliceInfo.array[i*4+3]===20*k)uv.push(a.sliceAlpha.array[i]);
      ok(reduced?uv.join(',')==='0,0,255,0,255,255':!uv.length,'profile UV '+key);
      if(!rig&&!mutate){
        const rec=totals[key]??={runs:0,before:0,after:0};rec.runs++;rec.before+=before;rec.after+=n-f.obj.nf+before;
      }
    }
    for(const [w,a] of rows.finance)await run('finance',[w,.197,a]);
    for(const [w,step] of rows.manCheung)await run('manCheung',[w,step]);
    for(let i=0;i<rows.drains;i++)await run('drains',[.27,.06,Math.atan2(-173.792,59.508)]);
    for(const key of ['quayside','transoms','registers'])await run(key);
    await run('finance',[],true);await run('finance',[],false,true);
    if(full){results.groups=totals;results.textureBytes=hk.stats.textureBytes;results.assetBytes=hk.stats.assetBytes;results.districtMaterials=hk.stats.districtMaterials;}
  }
  const game=simulate(html,'',decode);
  ok(game.Hi.size===0&&game.hkNear.enabled,'ordinary game entry');
  return {checks,...results};
}

const {html,pixels}=build();
assert.equal(html,text('Flight_Facade_v1.0.html'));
assert.ok(pixels.equals(readFileSync(new URL('Relief_v1.0.rgba',import.meta.url))));
const rows=sourceRows(text('../../../Central/city/src/harbour_returns.py'),text('../../../Central/city/src/frontage.py'));
const {materials}=JSON.parse(text('../data_v2.1/Harbour_v2.1.json'));
const out=await verify(html,str=>Buffer.from(str,'base64').toString('latin1'),materials,rows,simulate,fixture);
assert.deepEqual(out,JSON.parse(text('Checks_v1.0.json')));
console.log(out);
