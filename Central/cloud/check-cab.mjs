import {chromium} from 'playwright-core';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {resolve,extname,sep} from 'node:path';
const base=resolve('site');
const server=createServer((req,res)=>{
 const route=decodeURIComponent(req.url.split('?')[0]),file=resolve(base,'.'+route+(route.endsWith('/')?'index.html':''));
 if(!file.startsWith(base+sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
 res.writeHead(200,{'Content-Type':({'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.json':'application/json','.glb':'model/gltf-binary','.jpg':'image/jpeg'})[extname(file)]||'application/octet-stream','Content-Length':fs.statSync(file).size});
 fs.createReadStream(file).pipe(res)
});
await new Promise(r=>server.listen(8686,'127.0.0.1',r));
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const page=await browser.newPage({viewport:{width:1536,height:864}}),faults=[];
page.setDefaultTimeout(400000);
page.on('pageerror',e=>{faults.push(e.message);console.log('PAGE ERROR',e.stack?.slice(0,350))});
page.on('console',m=>{if(m.type()==='error'){faults.push(m.text());console.log('CONSOLE',m.text().slice(0,235))}});
try{
 await page.goto('http://127.0.0.1:8686/central/?view=taxinose&check=1',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem);
 const start=await page.evaluate(()=>[window.ready,window.problem,window.centralResolution?.()]);
 console.log('PUBLIC ENTRY',JSON.stringify(start));assert(start[0]&&!start[1]);assert(start[2].drawn>10000);
 fs.mkdirSync("site/previews",{recursive:true});
 for(const key of ['taxinose','taxitail','taxiprofile','taxibadge','taxidrive','taxifold']){
   const info=await page.evaluate(k=>{let r=window.justView(k,0);return [r.view,r.draws,r.triangles]},key);
   console.log('CAMERA',JSON.stringify(info));assert(info[0]===key&&info[2]>200000);
   const data=await page.evaluate(()=>document.querySelector('#viewport').toDataURL('image/jpeg',.96).split(',')[1]);
   fs.writeFileSync('site/previews/'+key+'.jpg',Buffer.from(data,'base64'));
 }
 assert.deepEqual(faults,[]);console.log('PASS CROWN ON MAN CHEUNG STREET');
}finally{await browser.close();server.close()}
