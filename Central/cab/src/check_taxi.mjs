// CI geometry check. No web server, canvas or GPU context.
import {readFile} from 'node:fs/promises';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {Vector3,Box3} from 'three';

const file = suffix => new URL('../build/'+suffix,import.meta.url);
const rig = JSON.parse(await readFile(file('taxi_points.json'),'utf8'));
const data = await readFile(file('Taxi_web.glb'));
const {scene} = await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
const car = scene.getObjectByName(rig.root);
const requireValue = (ok,message) => {if(!ok)throw new Error(message)};
requireValue(car,'Missing root');
const node = key => {
  const ob=car.getObjectByName(key);
  requireValue(ob && ob.parent===car,'Missing direct rigid child '+key);
  return ob;
};
let triangles=0,draws=0;
const names = new Set();
car.traverse(ob=>{
  if (!ob.isMesh) return;
  names.add(ob.material.name);
  triangles+=ob.geometry.index.count/3;
  draws++;
  const pos=ob.geometry.attributes.position;
  requireValue(pos.count>0 && ob.material.vertexColors,'Invalid mesh '+ob.name);
  requireValue(ob.geometry.attributes.normal.count===pos.count,'Bad vertex normals '+ob.name);
  if(ob.material.name==='Cab_Clear')requireValue(ob.material.transparent && ob.material.opacity<.5,'Opaque glazing');
});
for(const material of ['Cab_Red','Cab_Clear','Cab_PaintedSilver',...Object.values(rig.light_materials)]){
  requireValue(names.has(material),'Missing '+material);
}
for (const [name,part] of Object.entries({...rig.wheels,...rig.doors})){
  const ob=node(name);
  requireValue(ob.position.distanceTo(new Vector3(...part.pivot))<.00001,'Incorrect pivot '+name);
  if(!name.startsWith('Door_'))continue;
  // Verify hinge motion against a point on the trailing rim and reset the car.
  const sample = new Vector3(-.812,0,0);
  const p0=ob.localToWorld(sample.clone());
  ob.rotation.y=part.open_radians;
  const p1=ob.localToWorld(sample.clone());
  requireValue(Math.abs(p1.z)>Math.abs(p0.z)+.65 && (p1.z<0)===name.endsWith('L'),'Wrong side '+name);
  ob.rotation.y=0;
}
node('Steering_Wheel');node('Taxi_Body');car.updateMatrixWorld(true);
const bounds=new Box3().setFromObject(car,true);
const size=bounds.getSize(new Vector3());
requireValue(Math.abs(bounds.min.y)<.001 && Math.abs(size.x-4.695)<.012,'Out-of-tolerance ride height or length');
console.log(JSON.stringify({bytes:data.length,triangles,draws,dimensionsXYZ:size.toArray(),minimumY:bounds.min.y,rigTest:'passed',materials:[...names]}));

