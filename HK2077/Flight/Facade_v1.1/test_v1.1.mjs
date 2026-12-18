import {strict as assert} from 'node:assert';
import {entranceDetail} from './src/runtime.mjs';
import {readFile} from 'node:fs/promises';
import {bakeSill} from './src/bake.mjs';
import {thresholdGeometry} from './src/entry.mjs';
const match={name:'01.01 Glass fins • sliding lobby threshold',tags:['Clear','WarmTube','Armour'],nf:8456};
for(const mode of ['legacy','base','materials','finish','full']){
  const pod=entranceDetail({mode});
  const active=mode==='full'||mode==='finish';
  assert.equal(pod.take('avenue', match),false);
  assert.equal(pod.take('interior',{...match,name:'01.02 Automatic door R'}),false);
  assert.equal(pod.take('interior',{...match,rig:'lobbyGlassL'}),false);
  assert.equal(pod.take('interior',{...match,tags:['Clear']}),false);
  assert.equal(pod.take('interior',match),active);
  assert.equal(pod.take('interior',match),false);
  assert.equal(pod.stat.replaced,active?match.nf:0);
}
// The full door leaf must have cleared the wall before moving sideways.
const movement=entranceDetail({mode:'full'});
const theta=-Math.atan2(.52385,.8518),c=Math.cos(theta),s=Math.sin(theta);
for(const side of [-1,1])for(let step=0;step<=200;step++){
  movement.leaf((x,y,z)=>{
    const along=(x*c-z*s)*side,back=-x*s-z*c;
    assert.equal(y,0);
    assert(along>=-1e-7&&along<1.38101);
    assert(along<.008||.173-back<-.0965,'door occupies the new cladding');
    if(step===0)assert(Math.hypot(x,z)<1e-7);
    if(step===200)assert(Math.abs(along-1.381)<1e-6);
  },side,step/200,theta);
}
const b=bakeSill();
assert.deepEqual(b,bakeSill());
const pixel=(x,y,c)=>b[(y*96+x)*4+c];
assert(pixel(48,162,0)>pixel(4,162,0)*2);
assert(pixel(48,162,0)>pixel(48,24,0)*3);
assert(pixel(48,162,2)>pixel(1,162,2));
assert(pixel(48,128,1)>0);
const {opaque,clear}=thresholdGeometry();
assert.equal((opaque.index.length+clear.index.length)/3+2,4016);
for(const mesh of [opaque,clear]){
  for(let i=0;i<mesh.kind.length;i++){
    const [x,y,z]=mesh.xyz.slice(i*3,i*3+3);
    assert(Math.abs(x)<12.5&&y>=0&&y<9.74&&z<5.7);
    assert(Math.abs(Math.hypot(...mesh.nor.slice(i*3,i*3+3))-1)<1e-7);
  }
}
const html=await readFile(new URL('Flight_Facade_v1.1.html',import.meta.url),'utf8');
for(const key of ['hk_portico:','hk_close:','hk_gate:','hk_window:','hk_under:','hk_inside:','hk_mall:','hk_tower:','hk_pier:','hkPodium.install(Rn,Xe,Sd)','hkPodium.refresh(i)']){
  assert.equal(html.split(key).length,2,key);
}
console.log('Gate selection, baked field, geometry, sliding clearance, normals and camera hooks passed.');
