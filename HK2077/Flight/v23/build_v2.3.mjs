import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
const cwd=dirname(fileURLToPath(import.meta.url));
const names={kit:'districts',audio:'sound'};
function read(n){return readFileSync(join(cwd,n==='base'?'../web_v2.1/Flight_v2.1.html':(names[n]||n)+'_v2.3.js'),'utf8')}
function bundle(read){
 const worker=read('kit')+'\n'+read('worker');
 let scripts=['audio','travel','interiors','actors','panel','runtime'].map(read).join('\n');
 let run='window.transit22=(function(){\n"use strict";\n'+scripts+'\nreturn bootTransit22('+JSON.stringify(worker)+');\n})();\n';
 let app=read('base');
 function patch(a,b){if(app.split(a).length!==2)throw Error('Base contract mismatch: '+a);app=app.replace(a,()=>b)}
 patch('v2.1</title>','v2.3　維港環線（優化版）</title>');
 patch('v2.1</b><progress','v2.3　/　維港環線</b><progress');
 patch('window.justView=','window.transit22.attach(d,g,lr,{V:B,Group:gt,Geo:Rt,Attr:pt,Mesh:je,Std:gn,Basic:Ft,Canvas:js,GLTF:Qx,PL:wn}),window.justView=');
 patch('lr?.active?lr.tick(y):g?g.tick(y)','window.transit22.active?window.transit22.tick(y):lr?.active?lr.tick(y):g?g.tick(y)');
 patch('lr?.cull();let','lr?.cull();window.transit22.before();let');
 patch('Ch.reflect(Ct,lr?.active||ot.cpu?0:r,i),ot.render(Ot,Ct)','Ch.reflect(Ct,lr?.active||ot.cpu||window.transit22.active&&(Ct.position.y<2||Ct.position.y>160)?0:r,i),ot.render(Ot,Ct),window.transit22.after()');
 patch('version:"2.1",active:', 'version:"2.3",active:');
 patch('<script>(()=>{','<script>'+run.replace(/<\/script/gi,'<\\/script')+'(()=>{');
 return app
}
const dir=join(cwd,'../web_v2.3');mkdirSync(dir,{recursive:true});
writeFileSync(join(dir,'Flight_v2.3.html'),bundle(read));
