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
const page=await browser.newPage({viewport:{width:1366,height:768}}),err=[];
page.on('console',msg=>{if(['error','warning'].includes(msg.type())||msg.text().startsWith('town')){if(msg.type()==='error')err.push(msg.text());console.log('browser',msg.text().slice(0,1300))}});
page.on('pageerror',e=>{err.push(e.message);console.log('script',e.stack?.slice(0,820))});
const dir='site/previews/';fs.mkdirSync(dir,{recursive:true});
let frames={};
try{
 page.setDefaultTimeout(120000);
 await page.goto('http://127.0.0.1:8686/central/?check=1',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem,null,{timeout:180000});
 if(await page.evaluate(()=>window.problem))throw Error(await page.evaluate(()=>window.problem));
 for(let [k,s] of [["street",0],["lobby",0],["lift",0],["desk",0],["counter",0],["ferry",0],["entrance",0],["quay",0],["street",3]]){
  let id=k+(s===3?'-night':'');
  let data=await page.evaluate(([k,s])=>k==='street'&&!s?window.sampleReport:window.justView(k,s),[k,s]);
  console.log('shot',id,JSON.stringify(data));frames[id]=data;
  const b=await page.screenshot({path:dir+id+'.jpg',type:'jpeg',quality:95,timeout:120000});
  if(b.length<19000){console.warn('blank '+id);err.push('blank '+id)}
 }
 assert.equal(err.length,0,err[0]);fs.writeFileSync('site/central/checks.json',JSON.stringify({err,frames},null,2))
}finally{await browser.close();server.close()}
