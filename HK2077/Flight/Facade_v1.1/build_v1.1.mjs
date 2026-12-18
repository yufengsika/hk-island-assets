// Node 18+. No external dependencies. Usage: node build_v1.1.mjs [--check]
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {bakeSill} from './src/bake.mjs';
import {assembleGate} from './src/assemble.mjs';
import {thresholdGeometry} from './src/entry.mjs';
import {strict as assert} from 'node:assert';
const path=p=>new URL(p,import.meta.url);
const read=p=>readFile(path(p),'utf8');
const original=await read('../Facade_v1.0/Flight_Facade_v1.0.html');
const hash=createHash('sha1').update('blob '+Buffer.byteLength(original)+'\0').update(original).digest('hex');
assert.equal(hash,'fa7a9814b9d1eec016ca798de9fbe3ff5894a2ff');
const source={runtime:await read('src/runtime.mjs'),mesh:await read('src/entry.mjs'),
  shader:{vertex:await read('src/gate.vert'),fragment:await read('src/gate.frag'),paving:await read('src/paving.frag')}};
const pixels=bakeSill();
const out=assembleGate(original,source,Buffer.from(pixels).toString('base64'));
const mesh=thresholdGeometry();
let total=2;
for(const batch of Object.values(mesh)){
  const {xyz,kind,index}=batch;
  assert(index.length%3===0&&index.every(i=>i>=0&&i<kind.length));
  for(let n=0;n<index.length;n+=3){
    const [a,b,c]=index.slice(n,n+3).map(i=>xyz.slice(i*3,i*3+3));
    const [x,y,z]=a.map((v,i)=>b[i]-v),[u,v,w]=a.map((v,i)=>c[i]-v);
    assert(Math.hypot(y*w-z*v,z*u-x*w,x*v-y*u)>1e-10,'zero area');
    assert(![a,b,c].some(p=>Math.abs(p[0])<1.375&&p[1]<3.14),'blocked entrance');
  }
  total+=index.length/3;
}
assert(pixels.length===73728);
assert(pixels[(163*96+48)*4]>pixels[(3*96+48)*4]*3);
assert(out.includes('hkPodium.refresh(i)'));
assert.doesNotThrow(()=>new Function(out.split('<script>')[1].split('</script>')[0]));
if(process.argv.includes('--check')){
  assert.equal(out,await read('Flight_Facade_v1.1.html'));
  assert.deepEqual(Buffer.from(pixels),await readFile(path('EntryLight_v1.1.rgba')));
}else{
  await writeFile(path('Flight_Facade_v1.1.html'),out);
  await writeFile(path('EntryLight_v1.1.rgba'),pixels);
}
console.log({triangles:total,bytes:pixels.length,hash:createHash('sha256').update(out).digest('hex')});