import {chromium} from 'playwright-core';
import fs from 'node:fs';
const url=process.env.CITY_URL || 'https://yufengsika.github.io/hk-island-assets/play/';
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const dir='site/previews/';
fs.mkdirSync(dir,{recursive:true});
let fail=false
for(const [id,path,w,h] of [['deskboot','',1060,600],['mobileboot','?walk=1&start=counter',680,402]]){
 const ctx=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:w<700});
 const page=await ctx.newPage(); const a=Date.now();
 let n=0,bytes=0;
 page.on('pageerror',e=>{console.log('CRASH',id,String(e.stack).slice(0,700));fail=true});
 page.on('console',e=>{if(['error','warning'].includes(e.type()))console.log('BROWSER',id,e.text().slice(0,330))});
 page.on('requestfailed',req=>console.log('NETERR',req.url(),req.failure()));
 page.on('response',res=>{
  if(!res.ok())console.log('HTTP',res.status(),res.url());
  n++;bytes+=Number(res.headers()['content-length']||0)
 });
 await page.addInitScript(()=>{window.framesTest=0;const on=()=>{window.framesTest++;requestAnimationFrame(on)};requestAnimationFrame(on)});
 try{
  await page.goto(url+path,{waitUntil:'domcontentloaded',timeout:60000});
  console.log('COLD',id,await page.title(),Date.now()-a);
  if(!path){
   await page.locator('#enter').waitFor({timeout:18000});
   await page.waitForFunction(()=>document.getElementById('photo').naturalWidth>100);
   console.log('LANDING',Date.now()-a,bytes,n,await page.evaluate(()=>document.querySelector('h1')?.innerText));
   await page.screenshot({path:dir+'landing.jpg',type:'jpeg',quality:90,timeout:16000});
   await page.locator('#enter').click()
  }
  await page.waitForFunction(()=>window.ready||window.problem,null,{timeout:175000});
  const v=await page.evaluate(()=>({load:document.getElementById('load')?.hidden,phase:document.getElementById('phase')?.textContent,hud:document.getElementById('hud')?.innerText?.slice(0,80),err:window.problem,frames:window.framesTest,ready:window.ready,size:performance.getEntriesByType('resource').reduce((m,x)=>m+x.encodedBodySize,0),lost:document.getElementById('viewport')?.getContext('webgl2')?.isContextLost()}));
  console.log('LIVE',id,Date.now()-a,n,bytes,JSON.stringify(v));
  if(!v.ready||!v.load||v.err||v.lost)fail=true;
  await page.waitForFunction(f=>window.framesTest>f+2,v.frames,{timeout:60000});
  console.log('PLAYING',id,Date.now()-a,await page.evaluate(()=>window.framesTest));
  if(w>700){
    await page.keyboard.down('w');await page.waitForTimeout(650);await page.keyboard.up('w');
    await page.mouse.move(w/2,h/2);await page.mouse.down();await page.mouse.move(w*.62,h*.49);await page.mouse.up();
    await page.keyboard.press('p');await page.waitForFunction(()=>document.body.innerText.includes('錢包'),null,{timeout:16000});console.log('KEYBOARD',id,'pass');await page.keyboard.press('Escape')}else{await page.locator('#act').tap({timeout:24000});await page.waitForFunction(()=>document.body.innerText.includes('拍卡付款'),null,{timeout:30000});console.log('TOUCH INPUT',id,'pass')}
 }catch(e){fail=true;console.log('FAIL',id,e.message.slice(0,330),n,bytes,await page.evaluate(()=>document.body.innerText.slice(0,110)).catch(()=>'-'))}
 try{await page.screenshot({path:dir+id+'.jpg',type:'jpeg',quality:91,timeout:44000})}catch(e){console.log('NO PHOTO',e.message.slice(0,90))}
 await ctx.close();
}
await browser.close();if(fail)process.exitCode=1;
