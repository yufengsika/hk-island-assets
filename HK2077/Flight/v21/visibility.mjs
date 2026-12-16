import * as T from 'three';
// Opaque geometry retains its normals, texture class and vertex colour. Split only
// large, unrigged, fine meshes into index lists referencing the original attributes.
// Bounding boxes rather than city-size spheres prevent processing the back of a block.
export function baseVisibility(items,renderer){
 const fr=new T.Frustum(),vp=new T.Matrix4(),parts=[];
 const rules={flora:[24,140],facades:[56,410],roads:[140,950],avenue:[38,290],
  central:[94,3500],skyline:[300,5300],ifc_mall:[30,116],footbridges:[56,420],
  one_inside:[25,90],two_office:[23,56],hongkong_station:[32,160],exchange_inside:[28,112],jardine_inside:[26,124],pier_links:[45,237]};
 for(const [name,[width,rest]] of Object.entries(rules)){
  const group=items['geo_'+name];if(!group)continue;
  for(const o of [...group.children]){
   if(!o.isMesh||o.geometry.index||o.position.lengthSq()>1e-6)continue;
   const geo=o.geometry,arr=geo.attributes.position.array;
   const split=arr.length>9000*9&&!o.userData.replaced2077;
   if(!split){
    if(!geo.boundingBox)geo.computeBoundingBox();
    parts.push([o,geo.boundingBox,rest]);continue;
   }
   const bins=new Map(),tier=new Uint16Array(arr.length/9);
   for(let i=0;i<arr.length;i+=9){
    const a=arr[i],b=arr[i+1],c=arr[i+2],d=arr[i+3],e=arr[i+4],f=arr[i+5],g=arr[i+6],h=arr[i+7],j=arr[i+8];
    const lo=Math.min(a,d,g),u=Math.min(b,e,h),lz=Math.min(c,f,j),hi=Math.max(a,d,g),v=Math.max(b,e,h),hz=Math.max(c,f,j);
    const span=Math.max(hi-lo,v-u,hz-lz);
    const range=span<.21?Math.min(rest,72):span<.87?Math.min(rest,210):span<2.95?Math.min(rest,630):rest;
    const step=span>width?width*3:width;
    const key=range+':'+Math.floor((hi+lo)/(2*step))+':'+Math.floor((hz+lz)/(2*step));
    let seg=bins.get(key);
    if(!seg){
     seg={n:0,num:bins.size,box:new T.Box3(),range};bins.set(key,seg);
    }
    const box=seg.box;
    box.min.x=Math.min(box.min.x,lo);box.min.y=Math.min(box.min.y,u);box.min.z=Math.min(box.min.z,lz);
    box.max.x=Math.max(box.max.x,hi);box.max.y=Math.max(box.max.y,v);box.max.z=Math.max(box.max.z,hz);
    seg.n+=3;tier[i/9]=seg.num;
   }
   if(bins.size>65534)throw Error('cell index exhausted '+name);
   const all=[...bins.values()],Word=arr.length/3<65535?Uint16Array:Uint32Array;
   for(const seg of all){seg.idx=new Word(seg.n);seg.n=0}
   for(let i=0;i<tier.length;i++){
    const seg=all[tier[i]],x=i*3;
    seg.idx[seg.n++]=x;seg.idx[seg.n++]=x+1;seg.idx[seg.n++]=x+2;
   }
   for(const {idx,range,box} of all){
    const sub=new T.BufferGeometry();sub.attributes=geo.attributes;
    sub.setIndex(new T.BufferAttribute(idx,1));sub.boundingBox=box;sub.boundingSphere=box.getBoundingSphere(new T.Sphere());
    const m=new T.Mesh(sub,o.material);m.name=o.name;m.renderOrder=o.renderOrder;
    m.receiveShadow=o.receiveShadow;m.castShadow=o.castShadow;
    m.matrixAutoUpdate=false;m.matrixWorldAutoUpdate=false;
    group.add(m);parts.push([m,box,range]);
   }
   group.remove(o);
  }
 }
 // Each eye frustum is recomputed after camera movement. No state leaks to
 // the original culler, which still owns room/floor visibility.
 const v=new T.Vector3();
 console.log('[layer] base cells',parts.length);
 return cam=>{
  vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);fr.setFromProjectionMatrix(vp);
  for(let i=0;i<parts.length;i++){
   const [obj,box,range]=parts[i];
   const d=box.clampPoint(cam.position,v).distanceToSquared(cam.position);
   obj.layers.mask=d<=range*range&&(d<18*18||fr.intersectsBox(box))?1:0;
  }
 };
}
