// Structural and physical scale checks, no rendering.
import fs from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Box3,Vector3 } from 'three';
const path = new URL('./Traffic.glb',import.meta.url);
const buffer = fs.readFileSync(path);
const {scene} = await new GLTFLoader().parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),'');
const expected=JSON.parse(fs.readFileSync(new URL('./manifest.json',import.meta.url),'utf8'));
const report={};
for (const root of scene.children){
  const {name}=root;
  const v=new Box3().setFromObject(root).getSize(new Vector3());
  const dims=[v.x,v.z,v.y];
  if(!expected[name] || !dims.every((m,i)=>Math.abs(m-expected[name].bounds_size_m[i])<.005))throw Error('size '+name+' '+dims);
  let n=0,diodes={},draw=0;
  root.traverse(m=>{
    if(m.isMesh){
      n+=m.geometry.index.count/3*(m.isInstancedMesh?m.count:1);
      draw++;
      if(/^TR_(Stop|Wait|Go|PedStop|PedWalk)$/.test(m.material.name))diodes[m.material.name]={emission:m.material.emissive.toArray(),intensity:m.material.emissiveIntensity};
      if(!m.geometry.attributes.position || !m.geometry.attributes.normal || !m.material.vertexColors)throw Error('invalid: '+m.name)
    }
  });
  report[name]={dimensions:dims,triangles:n,draw_calls:draw,emitters:diodes};
  if(!n)throw Error('Missing '+name);
  console.log(name,n,draw,Object.keys(diodes).join(','))
}
if(Object.keys(report).length!==Object.keys(expected).length)throw Error('Unexpected roots');
fs.writeFileSync(new URL('./web_check.json',import.meta.url),JSON.stringify(report,null,2))

