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
 await page.goto('http://127.0.0.1:8686/play/?check=1',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem,null,{timeout:180000});
 if(await page.evaluate(()=>window.problem))throw Error(await page.evaluate(()=>window.problem));
 const cmd=async (...series)=>page.evaluate(series=>{let f=window.tour;let ret;for(let [name,...args]of series)ret=f[name](...args);return ret},series);
 const snap=async(id,draw=true)=>{
   let v=await cmd([draw?'show':'snap']);frames[id]=v;
   const b=await page.screenshot({path:dir+'lite-'+id+'.jpg',type:'jpeg',quality:93,timeout:180000});
   console.log('FRAME COST',id,await page.evaluate(()=>window.budget));console.log('shot',id,v.where,v.target,v.modal,v.cash,v.rig,b.length);
   if(b.length<19000)err.push('blank '+id)
 };
 const check=async (id,expected,...series)=>{
    const v=await cmd(...series,['snap']);let bad=Object.keys(expected).filter(k=>JSON.stringify(expected[k])!==JSON.stringify(v[k]));
    console.log('CHECK',id,JSON.stringify(!bad.length?'pass':{bad,v}));
    if(bad.length)err.push(id+' '+JSON.stringify({bad,v}));return v
 };
 const key=k=>['act',k],go=k=>['jump',k],wait=t=>['tick',t],click=k=>['choose',k];
 console.log('DETAIL',JSON.stringify(await cmd(['inspect'])));
 await page.evaluate(()=>document.fonts.ready);
 await snap('arrival',false);
 await check('enter cab',{cab:true,modal:'fare'},key('F'),wait(6.82));
 await check('taxi to pier',{ratio:1},click('pier'),wait(51.1));
 await check('exit cab',{cab:false},key('Q'),wait(2.1));
 await check('free driving',{cab:true},go('curb'),key('E'),click('drive'),wait(2.92),['walk','W',1.04]);
 await check('buy',{modal:'ticket'},go('counter'),key('E'));
 await snap('purchase');
 await check('paid',{issued:0},click('pay'),wait(1.32));
 await check('collect',{ticket:1},key('E'),wait(1.03));
 await check('pass',{gate:1,ticket:0},go('gate'),key('E'),wait(1.521),wait(2.55));
 await check('boarding',{where:'boat'},key('N'),wait(.104),key('E'),wait(16.1));
 await check('boat seat',{board:true},key('N'),wait(1.14));
 await check('sail',{moving:true},key('E'),click('sail'),wait(14));
 await snap('passage');
 await check('back',{travel:0},wait(28));
 await check('machine',{modal:'vending'},go('vendor'),key('E'));
 await check('drop',{drinks:'Tea'},click('Tea'),wait(1.62));
 await check('collect tea',{bag:{Tea:1,Soda:0,Water:0}},key('E'),click('collect'),wait(.82));
 await check('unticketed gate',{gate:0,ticket:0},go('gate'),key('E'),wait(1.441));
 await check('atrium',{where:'lobby'},go('lobby'),['walk','W',6.23],wait(.1));
 await snap('foyer');
 await check('up',{modal:'lift'},go('lift'),key('E'),wait(1.036));
 await check('office',{where:'office',above:1},click('28'),wait(10.433));
 await check('seat',{chair:'Chair_Work'},go('desk'),key('E'),wait(1.23));
 await check('power',{modal:'terminal'},key('E'),wait(.05),key('E'));
 if(await page.evaluate(()=>!!document.querySelector('.terminal-glass canvas'))){
   const monitor=page.locator('.terminal-glass canvas');
   const hit=async(x,y)=>{let r=await monitor.boundingBox();await page.mouse.click(r.x+r.width*x/1536,r.y+r.height*y/864)};
   await page.waitForTimeout(263);await hit(123,411);await hit(1106,387);await hit(473,718);await hit(826,710);
   await snap('archive');
   const v=await cmd(['snap']);console.log('ARCHIVE',JSON.stringify(v.computer));if(!v.quest.record)err.push('record not archived')
 }
 await check('return to G',{above:0,where:'lobby'},go('office'),key('E'),wait(1.032),click('G'),wait(10.33));
 await check('upper stairs',{where:'pier'},go('stairs'),['walk','W',7.52]);
 await check('window',{where:'pier'},go('counter'));
 await check('upper stair climb',{where:'pier'},go('stairs'),['walk','W',7.52]);
 const climb=await cmd(['snap']);if(climb.pos[1]<7.41)err.push('stairs '+JSON.stringify(climb));
 await check('buy upper',{ticket:1},go('counter'),key('E'),click('deck2'),click('pay'),wait(1.45),key('E'),wait(.804));
 await check('upper gate',{gate:2},go('gate'),key('E'),wait(3.96));
 await check('upper board',{where:'boat'},key('N'),wait(.103),key('E'),wait(15.45));
 await cmd(go('street'),key('M'));await snap('central-map');
 console.log('VERDICT',JSON.stringify(err).slice(0,3108));fs.writeFileSync('site/play/checks.json',JSON.stringify({err,frames},null,2));
 assert.equal(err.length,0,err[0]);
}finally{await browser.close();server.close()}
