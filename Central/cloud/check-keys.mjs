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
const folder='site/previews/';
for(const [k,width,height]of [['central',1440,810]]){
 const p=await browser.newPage({viewport:{width,height}});
 let faults=[];
 p.on('pageerror',e=>faults.push(e.message));p.on('console',e=>{if(e.type()==='error')faults.push(e.text().slice(0,340))});
 p.setDefaultTimeout(150000);
 await p.goto('http://127.0.0.1:8686/'+k+'/?check=1',{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.ready||window.problem||document.getElementById('phase').innerText.includes('Error'));
 if(faults.length)throw Error(faults[0]);
 await p.evaluate(()=>window.tour.show());await p.waitForTimeout(410);
 const photo=async(n)=>{await p.screenshot({path:folder+n+'.jpg',type:'jpeg',quality:96});console.log('PHOTO',n)};
 await photo(k+'-keyboard');
 const check=async (w,h)=>{
  const r=await p.evaluate(()=>({
   noTouch:!document.querySelector('#touch,#pad,#act,#advance')&&!document.body.textContent.includes('搖桿'),
   keys:document.getElementById('keys').innerText.trim(),kb:document.getElementById('keys').getBoundingClientRect().toJSON()
  }));
  console.log('KEYS',k,w,h,r.keys.replaceAll('\n',' '),r.noTouch,r.kb.left,r.kb.right);
  assert(r.noTouch&&r.keys.includes('W')&&r.keys.includes('E')&&r.kb.left>=0&&r.kb.right<=w)
 };
 await check(width,height);
 const raster=await p.evaluate(()=>window.centralResolution());console.log('RASTER',JSON.stringify(raster));assert(raster.pixels[0]===width&&raster.pixels[1]===height);
 
 const loc=async()=>p.evaluate(()=>window.tour.snap());
 const a=await loc();await p.keyboard.down('w');await p.evaluate(()=>window.tour.tick(.48));await p.keyboard.up('w');const b=await loc();assert(Math.hypot(b.pos[0]-a.pos[0],b.pos[2]-a.pos[2])>.32);
 await p.mouse.move(115,124);await p.mouse.down();await p.mouse.move(237,124);await p.mouse.up();
 await p.keyboard.press('p');assert.equal((await loc()).modal,'phone');
 await p.keyboard.press('Escape');await p.keyboard.press('m');assert.equal((await loc()).modal,'map');await p.keyboard.press('Escape');
 await p.evaluate(()=>{window.tour.jump('counter');window.tour.tick(.04)});
 await p.keyboard.press('e');assert.equal((await loc()).modal,'ticket');await p.keyboard.press('Escape');
 await p.setViewportSize({width:530,height:315});await p.evaluate(()=>{window.tour.jump('street');window.tour.show()});await p.waitForTimeout(430);
 await check(530,315);await photo(k+'-small');
 console.log('DESKTOP',k,'walk phone map ticket pass',faults.length);assert.equal(faults.length,0);
 await p.close()
}
await browser.close();server.close();
