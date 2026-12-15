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
 const athletic=await page.evaluate(()=>{
   const q=window.tour;
   let a=q.jump('henderson'),b=q.walk(['SHIFT','W'],.5),c=q.walk(['SHIFT','W'],1.);
   q.act('SPACE');let d=q.walk(['SHIFT','W'],.49),e=q.tick(1.25);
   const delta=Math.hypot(c.pos[0]-b.pos[0],c.pos[2]-b.pos[2]);
   const spots={};for(let k of ['mall','bridge','gallery','lobby','pier','office']){
      const root=q.jump(k);q.act('SPACE');const v=q.tick(.45),back=q.tick(1.08);
      spots[k]=[v.hop,back.hop,Math.abs(root.pos[1]-back.pos[1])];
   }
   return {pace:c.pace,delta,takeoff:d.hop,landing:e.hop,visual:d.visualY-d.pos[1],spots};
 });
 console.log('ATHLETICS',JSON.stringify(athletic));
 assert.equal(athletic.pace,5);
 assert(athletic.takeoff>.30&&athletic.landing===0&&Math.abs(athletic.visual-athletic.takeoff)<.002);
 assert(Object.values(athletic.spots).every(v=>v[0]>.22&&v[1]===0&&v[2]<.002));
 fs.writeFileSync('site/central/athletics-check.json',JSON.stringify(athletic));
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
 const account=await page.evaluate(()=>{
    const t=window.tour,rooms=t.spaces(),tests={},brief=a=>[a.where,a.storey,a.pos.map(v=>+v.toFixed(2)),a.target,a.modal];
    const attempt=(label,f)=>{try{tests[label]=f()}catch(e){tests[label]=['Error',String(e?.stack||e).slice(0,164)]}}
    attempt('streetMall',()=>{
       let a=t.jump('mall'),b=t.walk(['W'],7.078),c=t.walk(['S'],7.046);
       return [brief(a),brief(b),brief(c)]
    });
    attempt('roof',()=>{
       t.jump('malllift');let start=t.snap(),call=t.act('E');t.choose('go3');
       const cabin=t.tick(4.14),top=t.tick(14.);
       t.act('E');t.choose('go0');const back=t.tick(20.);
       return [brief(start),call.modal,cabin.cabMotion,brief(top),brief(back)]
    });
    attempt('shop',()=>{
       t.jump('mall');const shop=rooms.ifc_mall.actions.find(a=>a.kind==='shop'&&a.id==='IFCM1'&&a.sku===0);
       const a=t.setPoint('zone',...shop.at);
       const b=t.act('E');t.choose('item0');
       let c=t.tick(.68);
       return [brief(a),b.modal,a.cash,c.cash]
    });
    attempt('officeSeat',()=>{
       t.jump('office');
       const chair=rooms.two_office.seats.find(r=>r.computer);
       const {at,yaw}=chair;
       let s=t.setPoint('zone',at[0]+Math.sin(yaw)*.923,at[1]-Math.cos(yaw)*.923,126.);
       t.act('E');const sit=t.tick(1.39);t.act('E');t.act('E');const pc=t.tick(.5);
       t.act('ESC');t.act('Q');const stand=t.tick(1.097);
       return [brief(s),sit.chair,pc.modal,!!stand.chair]
    });
    attempt('bridges',()=>['gallery','bridge','oneifc','exchange','station','finance','terrace'].map(k=>[k,brief(t.jump(k)),brief(t.walk(['W'],1.01))]));
    attempt('allLifts',()=>{
       const ls=[];
       for(const[pack,r] of Object.entries(rooms))for(const l of r.lifts){
         for(let [i,u]of l.stops.entries()){
           let j=(i+1)%l.stops.length,v=l.stops[j];
           if(!u.cabin||!u.panels?.length)continue;
           t.jump('street');t.setPoint('zone',...u.at);
           const a=t.act('E');t.choose('go'+j);let b=t.tick(18);
           ls.push([l.id,u.level,v.level,a.modal,b.storey,Math.round(Math.abs(b.pos[1]-v.at[2])*1000)])
         }
       }return ls
    });
    t.jump('mall');
    return tests
 });
 for(let [k,v]of Object.entries(account))console.log('INSIDE',k,JSON.stringify(v));
 assert.equal(faults.length,0);
 assert.equal(account.streetMall[1][1],'IFCM1');
 assert.equal(account.streetMall[2][1],'HOK-G');
 assert(Math.abs(account.streetMall[2][2][1]-4.115)<.015);
 assert.equal(account.roof[3][1],'IFCM4');
 assert.equal(account.roof[4][1],'IFCM1');
 assert.equal(account.shop[1],'options');assert(account.shop[2]>account.shop[3]);
 assert.equal(account.officeSeat[2],'terminal');assert(!account.officeSeat[3]);
 assert(account.allLifts.every(r=>r[5]<10));
 fs.writeFileSync('site/central/activities-check.json',JSON.stringify(account));
 console.log('PASS INTERIOR ACTIONS');
 const report={realGeometry:true,start,trace,lobby:{street:s.pos,end:end.pos},pins,faults};
 fs.writeFileSync('site/central/downtown-check.json',JSON.stringify(report));console.log('PASS LANDMARKS AND PORTAL');
}finally{await browser.close();server.close()}
