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
const page=await browser.newPage({viewport:{width:1280,height:720}}),faults=[];
page.setDefaultTimeout(230000);
page.on('pageerror',e=>{faults.push(e.message);console.log('PAGE ERROR',e.stack?.slice(0,350))});
page.on('console',m=>{if(m.type()==='error'){faults.push(m.text());console.log('CONSOLE',m.text().slice(0,235))}});
try{
 await page.goto('http://127.0.0.1:8686/central/?start=henderson&check=1',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem);
 const start=await page.evaluate(()=>[window.ready,window.problem,window.centralResolution?.()]);
 console.log('PUBLIC ENTRY',JSON.stringify(start));assert(start[0]&&!start[1]);assert(start[2].drawn>10000);
 const trace=await page.evaluate(()=>{
    const t=window.tour,a=[];
    for(const key of ['henderson','bankofchina','cheungkong','hsbc']){
      const src=t.jump(key),pos=t.walk(['W'],1.4);
      a.push({key,start:src.pos,end:pos.pos,change:Math.hypot(src.pos[0]-pos.pos[0],src.pos[2]-pos.pos[2])})
    }
    return a
 });
 for(let g of trace)console.log('USER WALK',JSON.stringify(g));
 for(let g of trace){assert(g.change>.52&&g.start[1]>3.1&&g.start[1]<28,JSON.stringify(g))}
 const s=await page.evaluate(()=>window.tour.jump('lobby'));
 await page.keyboard.down('w');
 const end=await page.evaluate(()=>window.tour.tick(5.12));
 await page.keyboard.up('w');
 console.log('EXTERIOR TO LOBBY',JSON.stringify(s.pos),JSON.stringify(end.pos),end.where);
 assert.equal(end.where,'lobby');assert(Math.hypot(s.pos[0]-end.pos[0],s.pos[2]-end.pos[2])>5.2);
 await page.keyboard.press('m');
 const pins=await page.locator('#panel [data-action]').evaluateAll(els=>els.map(el=>el.dataset.action));
 console.log('MAP STOPS',pins.join(' '));assert(['henderson','bankofchina','hsbc','cheungkong'].every(e=>pins.includes(e)));
 await page.keyboard.press('Escape');
 await page.evaluate(()=>window.tour.jump('counter'));await page.keyboard.press('e');
 assert.equal(await page.evaluate(()=>window.tour.snap().modal),'ticket');await page.keyboard.press('Escape');
 assert.equal(faults.length,0);
 const report={realGeometry:true,start,trace,lobby:{street:s.pos,end:end.pos},pins,faults};
 fs.writeFileSync('site/central/downtown-check.json',JSON.stringify(report));console.log('PASS LANDMARKS AND PORTAL');
}finally{await browser.close();server.close()}
