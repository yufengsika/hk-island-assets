import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
export async function fitActor(data,scene){
 const gltf=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
 const pilot=new T.Group(),pivot=new T.Group(),body=gltf.scene;scene.add(pilot);pilot.add(pivot);pivot.add(body);pivot.position.y=-.61;body.position.y=-.99;
 const bones={};let num=0;
 body.traverse(o=>{
  if(o.isBone)bones[o.name.replace(/[^a-zA-Z]/g,'')]=o;
  if(o.isMesh){o.frustumCulled=false;num++}
 });
 const mixer=new T.AnimationMixer(body),idle=gltf.animations.find(c=>c.name.includes('01_Idle'));
 if(!idle||!num)throw Error('找不到角色动作');
 mixer.clipAction(idle).play();
 const v=new T.Vector3(),u=new T.Vector3(),q=new T.Quaternion(),w=new T.Quaternion();
 const find=n=>bones[n]||Object.entries(bones).find(([k])=>k.endsWith(n))?.[1];
 function aim(n,m,x,y,z,a){
  const root=find(n),end=find(m);if(!root||!end)return;
  const p=root.getWorldPosition(new T.Vector3()),d=end.getWorldPosition(v).sub(p).normalize();
  u.set(x,y,z).normalize().applyQuaternion(pivot.getWorldQuaternion(w));
  q.setFromUnitVectors(d,u).multiply(root.getWorldQuaternion(w));
  w.copy(root.parent.getWorldQuaternion(w)).invert().multiply(q);
  root.quaternion.slerp(w,a);root.updateWorldMatrix(true,true);
 }
 let forward=0,side=0,lift=0;
 function pose(p,yaw,dt,t,f,r,l,vis){
  pilot.visible=vis;if(!vis)return;
  const k=1-Math.exp(-dt*5.4);forward+=(f-forward)*k;side+=(r-side)*k;lift+=(l-lift)*k;
  pilot.position.copy(p);pilot.position.y+=.058+.04*Math.sin(t*2.42);
  pilot.rotation.y=-yaw;
  const effort=Math.min(1,Math.abs(forward)+Math.abs(side)*.68);
  pivot.rotation.set(-.43*forward-.055+.022*Math.sin(t*1.75),0,-.23*side-.018*Math.cos(t*1.74),'YXZ');
  mixer.update(dt*.88);pilot.updateMatrixWorld(true);
  for(const c of ['L','R']){
    const s=c==='L'?-1:1,a=s*.095+.037*Math.sin(t*2.41+s);
    aim('UpperArm'+c,'Forearm'+c,s*(.37+.42*effort),-.93+.3*effort,.23+effort*.32,.72);
    aim('Forearm'+c,'Hand'+c,s*.28,-.76,.08-.37*(1-effort)+.16*lift,.66);
    aim('Thigh'+c,'Shin'+c,.126*s,-.93,-.19+a+.18*effort-.085*lift,.89);
    aim('Shin'+c,'Foot'+c,.09*s,-.86,.44+a+.43*effort+.08*lift,.88);
  }
 }
 return {pose,meshes:num,bones:Object.keys(bones).length,root:pilot};
}
