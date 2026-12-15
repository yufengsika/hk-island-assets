import {chromium} from 'playwright-core';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const base=process.env.ENTRY||'https://yufengsika.github.io/hk-island-assets/central/';
const dir='site/previews/';
fs.mkdirSync(dir,{recursive:true});
let err=[],rows=[];
const page=await browser.newPage({viewport:{width:1440,height:810},deviceScaleFactor:1});
page.setDefaultTimeout(180000);
page.on('crash',()=>console.log('TAB CRASH'));
page.on('pageerror',e=>{err.push(e.message);console.log('FAIL',String(e.stack).slice(0,320))});
page.on('console',m=>{if(m.type()==='error'){err.push(m.text());console.log('GLERROR',m.text().slice(0,340))}});
try{
 await page.goto(base+'?check=1',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem);
 const ready=await page.evaluate(()=>[window.ready,window.problem]);assert(ready[0],String(ready[1]));assert(!err.length,err.join(' / ').slice(0,360));
 const tick=sec=>page.evaluate(v=>window.tour.tick(v),sec);
 const snap=()=>page.evaluate(()=>window.tour.snap());
 async function shot(name,dx=0){
    if(dx!==0){await page.mouse.move(717,402);await page.mouse.down();await page.mouse.move(717+dx,402);await page.mouse.up()}
    let v=await page.evaluate(()=>window.tour.show());
    let vals=[name,+(v.ratio*100).toFixed(2),...v.pos.map(a=>+a.toFixed(2)),v.where,v.cab,v.modal];
    rows.push(vals);let data=await page.locator('body').screenshot({path:dir+name+'.jpg',type:'jpeg',quality:96,timeout:180000});
    console.log('RUN THROUGH',JSON.stringify(vals),data.length);
    if(['ride-street','ride-north','ride-bays'].includes(name)&&await page.evaluate(()=>!!window.checkModel)){
      await page.evaluate(()=>window.checkModel(true));
      await page.screenshot({path:dir+name+'-clay.jpg',type:'jpeg',quality:96});
      await page.evaluate(()=>window.checkModel(false));
    }
    if(data.length<17000)err.push(name);
 }
 await page.keyboard.down('w');await tick(.82);await page.keyboard.up('w');
 await page.keyboard.press('f');let v=await tick(7);
 console.log('BOARD',v.cab,v.modal);assert(v.cab&&v.modal==='fare');
 await page.evaluate(()=>window.tour.show());
 await page.screenshot({path:dir+'ride-board.jpg',type:'jpeg',quality:95});
 const pickup=page.locator('button[data-action="pier"]');
 console.log('BUTTON',JSON.stringify(await pickup.boundingBox()));
 await pickup.click({timeout:150000});
 let trace=[];
 for(const [id,goal]of [['out',.014],['street',.173],['span',.29],['turn',.396],['empty',.488],['north',.578],['trees',.707],['junction',.795],['sea',.90],['bays',1]]){
    v=await page.evaluate(target=>{let s=window.tour.snap();for(let j=0;j<3500&&s.ratio<target;j++)s=window.tour.tick(.024);return s},goal);
    assert(v.ratio>=goal-.001,'Cannot reach '+goal);
    await shot('ride-'+id);
    if(id==='north'||id==='trees'){
       await shot('ride-'+id+'-left',-245);
       await shot('ride-'+id+'-right',490);
       await page.mouse.move(717,402);await page.mouse.down();await page.mouse.move(472,402);await page.mouse.up();
    }
 }
 await page.keyboard.press('q');v=await tick(3);await shot('ride-walk');
 console.log('RASTER',JSON.stringify(await page.evaluate(()=>window.centralResolution())));
 console.log('FINISH',v.cab,v.where,v.quest.ride,err.length);
 assert(!v.cab&&err.length===0)
}finally{fs.writeFileSync(dir+'route.json',JSON.stringify({url:base,rows,err},null,2));await browser.close()}
