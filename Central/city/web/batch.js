import * as T from 'three';
// Consolidate immutable glTF primitives by material in the local space of each articulation.
// Moving subtrees keep their own origins. The Blender libraries stay unmodified.
export function fold(root,stop,tag){
 root.updateWorldMatrix(true,true);
 const ref=new T.Matrix4().copy(root.matrixWorld).invert(),batch=new Map();
 let count=0,added=0;
 function walk(o){
   if(o!==root&&stop(o))return;
   const g=o.geometry,m=o.material;
   if(o.isMesh&&!o.isSkinnedMesh&&!o.isInstancedMesh&&o.visible&&g.index&&!Array.isArray(m)&&g.attributes.normal&&!m.transparent&&!(m.map||m.normalMap||m.roughnessMap||m.vertexColors||m.emissiveMap||m.metalnessMap)){
      if(!batch.has(m))batch.set(m,[]);
      batch.get(m).push(o);count++
   }
   for(const c of o.children)walk(c);
 }
 walk(root);
 for(const [mat,parts]of batch){
   if(parts.length<2)continue;
   const nv=parts.reduce((n,m)=>n+m.geometry.attributes.position.count,0);
   const ni=parts.reduce((n,m)=>n+m.geometry.index.count,0);
   const positions=new T.BufferAttribute(new Float32Array(3*nv),3),normals=new T.BufferAttribute(new Float32Array(3*nv),3);
   const indices=nv>=65536?new Uint32Array(ni):new Uint16Array(ni);
   let v0=0,i0=0;
   const v=new T.Vector3(),to=new T.Matrix4(),nmat=new T.Matrix3();
   for(const p of parts){
     const g=p.geometry;
     to.multiplyMatrices(ref,p.matrixWorld);nmat.getNormalMatrix(to);
     const inv=to.determinant()<0;
     for(let i=0;i<g.attributes.position.count;i++){
       v.fromBufferAttribute(g.attributes.position,i).applyMatrix4(to);
       positions.setXYZ(i+v0,v.x,v.y,v.z);
       v.fromBufferAttribute(g.attributes.normal,i).applyNormalMatrix(nmat);normals.setXYZ(i+v0,v.x,v.y,v.z);
     }
     let ix=g.index.array;
     for(let j=0;j<ix.length;j+=3){
       indices[i0++]=ix[j]+v0;indices[i0++]=ix[j+(inv?2:1)]+v0;indices[i0++]=ix[j+(inv?1:2)]+v0
     }
     v0+=g.attributes.position.count;p.visible=false
   }
   let out=new T.BufferGeometry();
   out.setAttribute('position',positions);out.setAttribute('normal',normals);out.setIndex(new T.BufferAttribute(indices,1));out.computeBoundingSphere();
   const joined=new T.Mesh(out,mat);joined.name=tag+' · '+mat.name;joined.castShadow=true;joined.receiveShadow=true;root.add(joined);added++
 }
 console.log('batch',tag,count,added)
}
export function mergeHarbour(items){
 const dynamic=o=>/(Brow|Boarding|Swing|Validator|Tap_|Hinge|TVM|Glass_Swing|Ticket|Monitor|Tideway_Ferry|Marine_Ferry|Gate_|Flap|Button|Reader|Stream|Door_|LampSignal)/i.test(o.name);
 fold(items.dock,dynamic,'Pier');
 fold(items.vessel,dynamic,'Vessel');
 fold(items.room,o=>/(DeskLamp|Screen_Work|Drawer|Status|Chair_|PC_Work|Elevator_Call|Display|Monitor|Lamp_)/.test(o.name),'Office');
 fold(items.drinks,o=>/(Flap|Out_|Button|Numeric|Screen|Reader|Gate|Status)/.test(o.name),'Vendor')
}