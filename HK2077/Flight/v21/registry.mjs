import * as T from 'three';
import traces from './anchors.json';
// Coordinates in the scene graph are [east, mPD, -north]. Each parked car has ONE
// pivot shared by glazing and opaque parts. No routes are scheduled in v2.1.
export const corridors=[
 ['WK09','WK.01.Line09.', ['01_NorthRail','01_Platform']],
 ['SOUTH','WK.01.SouthExpress.', ['01_ExpressWell','01_GroundCab']],
 ['AIR','WK.03.', ['03_Apron','03_Jetway']],
 ['MID','HK.05.Gondola.', ['05.up_line_clearance','05.down_line_clearance','05.Central_platform','05.MidLevels_platform']],
 ['SQUARE','HK.06.Line_', ['06_Platform_W','06_Platform_E']],
 ['ADM','HK.07.Train.', ['07.glass_to_platform','07.B1']],
 ['P7','VH.08.Train.', ['08_empty_track','08_concourse']],
 ['B9','VH.10.Express.', ['10_north_bore','10_south_bore','10_B9_walk']]
];
export function fleet(manifest){
 const groups=new Map(),lines=new Map();
 for(const [id,prefix,keys] of corridors){
  const refs=keys.map(k=>{const tr=traces[k];if(!tr)throw Error(k);
   return {id:k,type:tr.kind,points:tr.points_m.map(([e,n,z])=>new T.Vector3(e,z,-n))}});
  lines.set(id,{prefix,refs,parked:new Set()});
 }
 for(const id of Object.keys(manifest.unitsReady)){
   const match=[...lines].find(([,l])=>id.startsWith(l.prefix));
   if(!match)throw Error('Unknown rig '+id);
   match[1].parked.add(id);
   groups.set(id,{id,line:match[0],parts:[],local:new T.Box3(),origin:new T.Vector3(),state:'parked'});
 }
 const transform=new T.Matrix4(),back=new T.Matrix4(),scale=new T.Vector3(1,1,1),identity=new T.Quaternion();
 function bind(id,part){
  const g=groups.get(id);if(!g)throw Error('Unassigned vehicle: '+id);
  part.box=part.mesh.geometry.boundingBox.clone();
  g.local.union(part.box);g.parts.push(part);g.local.getCenter(g.origin);
 }
 // Deliberately no runtime movement controller here. A later provider can supply
 // a pose measured relative to the authored orientation, without rebuilding geometry.
 function pose(id,center,rotation=identity){
  const group=groups.get(id);if(!group?.parts.length)throw Error(id);
  const p=group.origin;
  transform.compose(center,rotation,scale).multiply(back.makeTranslation(-p.x,-p.y,-p.z));
  for(const part of group.parts){
   part.mesh.matrix.copy(transform);part.mesh.matrixWorld.copy(transform);
   part.box.copy(part.mesh.geometry.boundingBox).applyMatrix4(transform);
  }
 }
 function reset(id){pose(id,groups.get(id).origin)}
 function check(){
  for(const r of groups.values()){
   if(!r.parts.length||r.local.isEmpty())throw Error('Missing parked mesh: '+r.id);
   reset(r.id);
   if(!r.parts.every(p=>p.mesh.matrixWorld.equals(new T.Matrix4())&&p.box.equals(p.mesh.geometry.boundingBox)))throw Error('Origin changed: '+r.id);
  }
  return [...lines].map(([id,l])=>[id,l.parked.size,l.refs.map(r=>r.id)]);
 }
 return {bind,groups,lines,pose,reset,check};
}
