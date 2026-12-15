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
page.on('console',m=>{if(m.type()==='error'||m.text().includes('MISSING')){err.push(m.text());console.log('browser',m.text().slice(0,640))}});
page.on('pageerror',e=>{err.push(e.message);console.log('script',e.stack?.slice(0,500))});
const dir='site/previews/';fs.mkdirSync(dir,{recursive:true});
async function snap(id,publish=false){
 const b=await page.screenshot({path:dir+id+'.jpg',type:'jpeg',quality:94,timeout:70000});console.log('frame',id,b.byteLength);
 assert.ok(b.length>(id==='mobile'?25500:11000),'empty frame '+id);
}
try{
 await page.goto('http://127.0.0.1:8686/?still&asset=ferry',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem,null,{timeout:110000});
 const error=await page.evaluate(()=>window.problem);if(error)throw Error(error);
 await snap('desktop');const report={};
 for(const id of ['ferry','taxi','bus','pier','vendor','hero','office','crowd','tea','soda','water','traffic']){
  const q=await page.evaluate(async id=>{if(id!=='ferry')await window.switchModel(id);if(window.problem)throw Error(window.problem);window.switchShot(true);return window.modelInfo},id);
  console.log('loaded',id,JSON.stringify(q));report[id]=q;
  assert(q.triangles>1000&&q.key===id);
  await snap(id);
  if(id==='taxi'){
    for (const shot of ['front','grille','crest']){
     await page.evaluate(name=>window.badgeView(name),shot);await snap(shot)
    }
    await page.keyboard.press('r')
  }
  await page.keyboard.press('e');
  if(['taxi','vendor','hero','office','bus','ferry','pier'].includes(id))await snap(id+'-action');
  await page.keyboard.press('r');
 }
 await page.evaluate(async()=>{await window.switchModel('taxi');window.switchShot(false)});
 await page.setViewportSize({width:393,height:852});await page.waitForFunction(()=>innerWidth===393&&document.querySelector('canvas').width===393);await page.waitForTimeout(160);await page.evaluate(()=>window.renderNow());await snap('mobile');
 await page.setViewportSize({width:1366,height:768});
 await page.evaluate(async()=>{await window.switchModel('bus')});await page.keyboard.press('l');await snap('blue');
 fs.writeFileSync('site/qa.json',JSON.stringify({report,err},null,2));assert.equal(err.length,0,err.join(' ').slice(0,750))
}finally{await browser.close();server.close()}
