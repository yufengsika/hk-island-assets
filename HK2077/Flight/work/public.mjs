import fs from 'node:fs';
import {chromium} from 'playwright-core';
import {strict as assert} from 'node:assert';
const v='v2.0',dir='HK2077/Flight/web_'+v+'/',file=dir+'Flight_'+v+'.html',isPublic=true;
const ref='d804b09f30d1e6f71cb885ecdf37e310364118cd',path='yufengsika/hk-island-assets/'+ref+'/'+file;
const url=[ 'https://raw.githack.com/yufengsika/hk-island-assets/2077/'+file, 'https://rawcdn.githack.com/'+path,'https://htmlpreview.github.io/?https://raw.githubusercontent.com/'+path][Number(process.argv[2])];
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--ignore-gpu-blocklist','--no-sandbox']});
const page=await browser.newPage({viewport:{width:900,height:528}}),issues=[];
const log=(...a)=>console.log('[flight]',...a);
page.on('pageerror',e=>{issues.push(e.message);console.error('PageError',e)});
page.on('console',m=>{if(m.type()==='error'||m.type()==='warning'){console.log('Chrome',m.text().slice(0,1600));if(m.text().includes('GLSL')||m.text().includes('WebGL: INVALID'))issues.push(m.text())}});
const s=()=>page.evaluate(()=>window.flight2077?.state),wait=async n=>{await page.waitForFunction(n,null,{timeout:98000,polling:240})};
const step=async(k,n=2)=>{
 const before=await s();if(k)await page.keyboard.press(k);
 await page.waitForFunction(([f])=>window.flight2077.state.frames>=f,[before.frames+n],{timeout:42000,polling:120});return await s();
};
const shot=async name=>{await page.screenshot({path:dir+'Flight_'+name+'_'+v+'.jpg',type:'jpeg',quality:92,timeout:52000})};
const out={mode:'Chrome WebGL 2 · GitHub hosted Linux · SwiftShader (function test only)',v,steps:[]};
try{
 const res=await page.goto(url,{waitUntil:'domcontentloaded',timeout:65000});
 log('GET',res.status(),res.headers()['content-type'],page.url());assert(res.ok());
 await page.waitForTimeout(2200);
 let txt=await page.locator('body').innerText({timeout:8000});log("LANDING",txt.slice(0,180));
 if(txt.includes("One more step")&&txt.includes("Open the page")){
  log("interstitial",page.url());
  await page.getByText("Open the page",{exact:true}).first().click({timeout:12000});
  await page.waitForTimeout(2200);log("opened",page.url(),(await page.locator('body').innerText()).slice(0,100));
 }
 await wait(()=>window.flight2077?.state?.ready||!document.getElementById('issue')?.hidden);
 await wait(()=>{const v=window.flight2077?.state;return v?.actorReady&&v.loaded>=7||v?.errors.length>0});
 let a=await step(null);log('SPAWN',JSON.stringify(a));assert(a.shown&&a.bones>0&&a.triangles>0&&!a.errors.length);out.start=a;
 if(isPublic){
  await page.keyboard.down('Space');const up=await step(null);await page.keyboard.up('Space');assert(up.pt[1]>a.pt[1]);log('REMOTE ASCENT',up.pt);
  const b=await step('2');assert(b.spawn==='01.ICC_Mall');assert((await step('v')).shown===false);
  await wait(()=>{const v=window.flight2077.state;return v.loaded===v.packets||v.errors.length});
  const e=await s();assert.equal(e.errors.length,0);assert.equal(e.loaded,e.packets);assert.deepEqual(issues,[]);log('PUBLIC VERIFIED',url,e.loaded);
 }else{
  for(const key of ['w','Space','q','d','s','a','ArrowRight','ArrowUp']){
   const origin=await s();await page.keyboard.down(key);const move=await step(null,2);await page.keyboard.up(key);
   let travel=Math.hypot(...move.pt.map((n,i)=>n-origin.pt[i]));
   if(key==='ArrowRight')assert(move.yaw>origin.yaw);else if(key==='ArrowUp')assert(move.pitch>origin.pitch);else assert(travel>.0001);
   if(key==='Space')assert(move.pt[1]>origin.pt[1]);if(key==='q')assert(move.pt[1]<origin.pt[1]);
   log('INPUT',key,travel,move.pt);out.steps.push([key,travel]);
  }
  const stable=await step('r');assert.deepEqual(stable.pt,a.pt);
  await wait(()=>{const v=window.flight2077.state;return v.loaded===v.packets||v.errors.length>0});
  const full=await step(null);assert.equal(full.loaded,full.packets);assert.equal(full.errors.length,0);
  assert.equal(await page.locator('#issue').isVisible(),false);out.full=full;
  await shot('ICC');
  assert(!(await step('v')).shown);assert((await step('v')).shown);
  await page.keyboard.press('m');await page.locator('#all').click();assert((await page.locator('#list button').count())>=112);
  await page.keyboard.press('Escape');
  for(const k of ['2','3','4','5','6','7','8','9','0']){
   const b=await step(k);assert(b.shown);assert(b.triangles>0);log('LANDMARK',k,b.spawn,b.draws,b.triangles);out.steps.push([b.spawn,b.triangles,b.pt]);
   if(k==='2')await shot('Elements');if(k==='3')await shot('Deck');
  }
  let b=await step('Shift+r');assert.deepEqual(b.pt,a.pt);
  await page.keyboard.press('F3');assert(await page.locator('#perf').isVisible());
  await page.keyboard.press('h');assert(!await page.locator('#osd').isVisible());
  assert.deepEqual(issues,[]);fs.writeFileSync(dir+'Check_'+v+'.json',JSON.stringify(out,null,2));log('QA PASS');
 }
} catch(error){console.error('QA ERROR',error);try{log('error state',await s(),(await page.locator('body').innerText({timeout:4000})).slice(0,500))}catch{}process.exitCode=1}
finally{await browser.close()}
