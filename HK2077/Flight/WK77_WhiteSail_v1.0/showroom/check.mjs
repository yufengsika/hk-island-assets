import fs from 'node:fs'
import {createHash} from 'node:crypto'
import validator from 'gltf-validator'
const path=process.argv[2]||'WhiteSail.glb'
const b=fs.readFileSync(path)
const json=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));const sha256=createHash('sha256').update(b).digest('hex')
let tri=0,vertices=0,roots={},refs=[]
for(let node of json.nodes){
 if(node.mesh==null)continue
 let n=0
 for(let p of json.meshes[node.mesh].primitives){
  n+=json.accessors[p.indices].count/3;vertices+=json.accessors[p.attributes.POSITION].count
 }
 tri+=n
 let k=node.extras?.feature||node.name
 roots[k]=(roots[k]||0)+n
}
for(let o of [...json.images||[],...json.buffers])if(o.uri)refs.push(o.uri.slice(0,80))
const report=await validator.validateBytes(new Uint8Array(b),{maxIssues:500000})
let by={}
for(const x of report.issues.messages)by[x.code]=(by[x.code]||0)+1
let summary={file:path.split('/').pop(),sha256,bytes:b.byteLength,nodes:json.nodes.length,meshes:json.meshes.length,materials:json.materials.length,triangles:tri,vertices,embedded:json.images?.length||0,external:refs,extensions:json.extensionsUsed,errors:report.issues.numErrors,warnings:report.issues.numWarnings,info:report.issues.numInfos,by}
console.log(summary)
console.log(report.issues.messages.filter(x=>x.severity<2).slice(0,7))
console.log('Groups',Object.keys(roots).length, 'Mtl',json.materials.map(m=>m.name).join(' '))
fs.writeFileSync(path.replace(/\.glb$/,'.validation.json'),JSON.stringify({...summary,groups:roots,first:report.issues.messages.slice(0,8)},null,2))
if(summary.errors||summary.external.length)process.exitCode=1
