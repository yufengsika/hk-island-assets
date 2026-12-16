import {build} from 'esbuild';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {strict as assert} from 'node:assert';
const v='v2.1',dir='HK2077/Flight/',dist=dir+'web_'+v+'/',base='Central/city/web/',root='https://yufengsika.github.io/hk-island-assets/';
fs.mkdirSync(dist,{recursive:true});
const source=f=>fs.readFileSync(base+f,'utf8');
const dep=JSON.stringify(root);
const rules={
 'mesh.js':[
  ["import {captureGrade}","import {replaced} from '../../../HK2077/Flight/v21/overlap.mjs';\nconst ROOT="+dep+";\nimport {captureGrade}"],
  ['await fetch(p)','await fetch(new URL(p,ROOT).href)'],
  ["await fetch('geo/'+k","await fetch(ROOT+'geo/'+k"],
  ["const id=(item.rig||","const id=(k==='skyline'&&replaced(item,c)?'prior/':'')+(item.rig||"],
  ["mesh.name=k+' '+id;","mesh.name=k+' '+id;mesh.userData.replaced2077=id.includes('|prior/');"]
 ],
 'main.js':[
  ["renderer.setPixelRatio(devicePixelRatio || 1);", "const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info');renderer.cpu=!!(debug&&/SwiftShader|llvmpipe|Software Rasterizer/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)));console.log('[layer] software raster',renderer.cpu);view.addEventListener('webglcontextlost',()=>{window.problem='WebGL context lost';console.error(window.problem)});renderer.setPixelRatio(devicePixelRatio || 1);"],
  ['const $=id=>document.getElementById(id);',"import {createLayer} from '../../../HK2077/Flight/v21/integrate.mjs';\nimport {baseVisibility} from '../../../HK2077/Flight/v21/visibility.mjs';\nlet future,trim;\nconst $=id=>document.getElementById(id);\nT.DefaultLoadingManager.setURLModifier(u=>/^(?:models|tex|geo)\\//.test(u)?"+dep+"+u:u);"],
  ['cam.updateMatrixWorld(true);\n const near=pier.local','cam.updateMatrixWorld(true);trim?.(cam);future?.cull();\n const near=pier.local'],
  ['sim=play(params);render(true);','sim=play(params);trim=baseVisibility(items,renderer);future=createLayer(params,sim);'],
  ['if(sim)sim.tick(dt);else','if(future?.active)future.tick(dt);else if(sim)sim.tick(dt);else'],
  ["mt.reflect(cam,plane,force);","mt.reflect(cam,(future?.active||renderer.cpu)?0:plane,force);"],
  ["if(plane&&renderer.shadowMap.needsUpdate)","if(!renderer.cpu&&!future?.active&&plane&&renderer.shadowMap.needsUpdate)"]
 ],
 'walk.js':[
   ["addEventListener('keydown',e=>{","addEventListener('keydown',e=>{if(ctx.flightActive)return;"],
   ["let drag=null;","let drag=null;ctx.stopDrag=()=>{drag=null};"],
   ["view.addEventListener('pointerdown',e=>{","view.addEventListener('pointerdown',e=>{if(ctx.flightActive)return;"],
   ["view.addEventListener('pointermove',e=>{","view.addEventListener('pointermove',e=>{if(ctx.flightActive)return;"],
   ["view.addEventListener('wheel',e=>{","view.addEventListener('wheel',e=>{if(ctx.flightActive)return;"]
 ],
 'visibility.js':[
   ["const blocks=[],radius={flora:256","const blocks=[],radius={roads:1420,hongkong_station:210,flora:256"],
   ["addEventListener('keydown',e=>{if(e.code==='F3'","addEventListener('keydown',e=>{if(window.hk2077?.state.active)return;if(e.code==='F3'"]
 ],
 'surfaces.js':[
   ['const side=Math.min(4096','const side=Math.min(renderer.cpu?1024:4096'],
   ['q.anisotropy=renderer.capabilities.getMaxAnisotropy()','q.anisotropy=renderer.cpu?2:renderer.capabilities.getMaxAnisotropy()'],
   ["const elapsed=performance.now()-last;","const elapsed=performance.now()-last;if(!force&&on&&level===height&&extra.reflectPower.value>0&&elapsed<60)return;"]
 ]
};
const hashes={};
const merge={name:'2077-over-central',setup(api){
 api.onLoad({filter:/Central\/city\/web\/[^/]+\.js$/},arg=>{
   const file=arg.path.split('/').pop();let code=source(file);
   hashes[file]=createHash('sha256').update(code).digest('hex');
   for(const [a,b] of rules[file]||[]){
     assert.equal(code.split(a).length,2,'Base contract changed in '+file+' at '+a);
     code=code.replace(a,()=>b);
   }
   return {contents:code,loader:'js'};
 });
}};
const b=await build({entryPoints:[base+'main.js'],plugins:[merge],format:'iife',bundle:true,write:false,loader:{'.html':'text'},minify:true,target:'es2022',legalComments:'inline'});
for(const f of Object.keys(rules))assert(hashes[f],f+' not patched');
const js=b.outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
const css=source('city.css').replaceAll('url(harbour.woff2)','url('+root+'harbour.woff2)')+
 '#tools button b{color:#ffcf65}#tools button:disabled{opacity:.65}#tools{flex-wrap:wrap;max-width:59vw;justify-content:flex-end}#load>div{width:min(410px,70vw)}';
const src=source('index.html').replace('<base href="../">','').replace('逆潮　｜　中環','逆潮　｜　中環 × 2077　v2.1')
 .replace('href="mark.svg"','href="'+root+'mark.svg"').replace(/<link rel="stylesheet"[^>]*>/,()=>'<style>'+css+'</style>')
 .replace('中環　 /　 CENTRAL','中環　×　2077　　 v2.1').replace(/<script type="module"[^>]+><\/script>/,()=>'<script>'+js+'</script>');
fs.writeFileSync(dist+'Flight_'+v+'.html',src);
fs.writeFileSync(dist+'Three_'+v+'.txt',fs.readFileSync('node_modules/three/LICENSE'));
fs.writeFileSync(dist+'Base_'+v+'.json',JSON.stringify({source:process.env.GITHUB_SHA,root,hashes},null,2));
console.log('[layer] build',Buffer.byteLength(src),'bytes. Original source modules',Object.keys(hashes).length);
