import fs from 'node:fs';
import {chromium} from 'playwright-core';
import {strict as assert} from 'node:assert';
const v='v2.1',dir='HK2077/Flight/web_'+v+'/',file=dir+'Flight_'+v+'.html',isPublic=process.argv[2]==='public';
const url=isPublic?'https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/'+process.argv[3]+'/'+file:'http://127.0.0.1:8129/'+file;
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',headless:true,args:['--use-angle=swiftshader','--disable-gpu-watchdog','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--ignore-gpu-blocklist','--no-sandbox']});
const page=await browser.newPage({viewport:{width:960,height:540}}),issues=[];
const log=(...a)=>console.log('[flight]',...a);
page.on('pageerror',e=>{issues.push(e.message);console.error('PageError',e)});
page.on('console',m=>{if(m.type()==='error'||m.type()==='warning'||m.text().includes('[layer]')||m.text().startsWith('town ')){console.log('Chrome',m.text().slice(0,1600));if(m.text().includes('GLSL')||m.text().includes('WebGL: INVALID'))issues.push(m.text())}});
const start=Date.now();
const elapsed=()=>Math.round((Date.now()-start)/1000);
const s=()=>page.evaluate(()=>window.hk2077?.state);
const test=async(fn,arg=null,timeout=135000)=>{
 await page.waitForFunction(fn,arg,{timeout,polling:280});
 if(await page.evaluate(()=>window.problem||window.hk2077?.state.failed))throw Error('Reported error');
};
const show=async(name)=>{
 const a=await s();log(name,elapsed(),a.mode,a.air?.spawn,'draws',a.draws,'tris',a.triangles,'overlay',a.overlayDraws,'loaded',a.loaded);
 if(!isPublic)await page.screenshot({path:dir+'Flight_'+name+'_'+v+'.jpg',type:'jpeg',quality:94,timeout:110000});
 return a;
};
const step=async(k,condition)=>{
 const a=await s();log('input',k,elapsed(),a.frames);await page.keyboard.press(k);
 const next=(await s()).frames;await test(n=>window.hk2077.state.frames>n,next);
 const b=await s();if(condition)assert(condition(b),k+' unexpected state '+JSON.stringify(b));return b;
};
const move=async(key,air=false)=>{
 const a=await s();await page.keyboard.down(key);
 try{await test(([x,air])=>{const st=window.hk2077.state;const p=air?st.air.pt:st.player;return Math.hypot(...p.map((v,i)=>v-x[i]))>.025},[air?a.air.pt:a.player,air])}
 finally{await page.keyboard.up(key)}
};
page.on('response',r=>{if(r.status()>=400)log('HTTP',r.status(),r.url().slice(0,176))});
let fetching=new Set();
page.on('request',r=>fetching.add(r.url()));for(const event of ['requestfinished','requestfailed'])page.on(event,r=>fetching.delete(r.url()));
page.on('requestfailed',r=>log('fetch',r.url().slice(0,176),r.failure()?.errorText));
let heartbeat;
try{
 log('starting',url);
 await page.goto(url,{waitUntil:'domcontentloaded',timeout:100000});
 heartbeat=setInterval(()=>{log('age',elapsed(),'outstanding',fetching.size,[...fetching].slice(-2));},30000);
 await test(()=>window.problem||window.hk2077?.state.complete||window.hk2077?.state.failed,null,360000);
 await test(()=>window.hk2077.state.overlayDraws>0||window.hk2077.state.frames>=10);
 const ground=await show('Central');
 assert(ground.complete&&ground.enabled&&!ground.active&&ground.originalVisible);
 for(const k of ['ifc_mall','two_office','hongkong_station','exchange_inside','footbridges','flora','skyline'])assert(ground.geo.includes('geo_'+k),k);
 assert.equal(ground.vehicles,61);assert.equal(ground.anchors.length,8);assert(ground.anchors.every(([,n])=>n>0));
 assert(ground.legacyBatches>0&&ground.legacyShown===0);
 if(!isPublic)await move('w');
 const air=await step('g',t=>t.active&&t.pilot&&t.air.rig&&!t.originalVisible);
 const icc=await step('1',t=>t.air.spawn==='01.ICC_Outline'&&t.overlayDraws>0);
 const west=await show('ICC');
 if(!isPublic){
   const disabled=await step('y',t=>!t.enabled&&!t.overlayDraws&&t.legacyShown===t.legacyBatches);
   assert.deepEqual(disabled.camera,west.camera);
   await show('Original');
   await step('y',t=>t.enabled&&t.overlayDraws>0&&!t.legacyShown);
   await move('Space',true);
   const inside=await step('v',t=>!t.air.third&&!t.pilot);
   await step('2',t=>t.air.spawn==='01.ICC_Mall');await show('Elements');
   const choose=async(id,name)=>{
    await page.keyboard.press('m');
    const button=page.locator('#air2077').locator('button[data-at="'+id+'"]');
    await button.click({timeout:80000});
    await test(n=>window.hk2077.state.air.spawn===n,id);
    const st=await show(name);assert(st.overlayDraws>0);
   };
   await choose('01.IGC_Overview','IGC');await choose('01.Elements_East','Atrium');
   await step('3',t=>t.air.spawn==='01.WK09_HarbourStreet');
   await show('Sky');
   await step('7',t=>t.air.spawn==='08e.P7_Ticket_Hall');await show('Pier');
 }
 const end=await step('g',t=>!t.active&&t.originalVisible&&!t.pilot);
 assert.equal(end.cash,air.cash);assert.equal(end.ticket,air.ticket);
 assert(Math.hypot(...end.player.map((v,i)=>v-air.player[i]))<.6,'Return point changed');
 await move('w');const after=await s();
 if(!isPublic){await step('p',t=>t.modal==='phone');await step('Escape',t=>!t.modal)}
 assert.equal(issues.length,0);assert.equal(after.failed,'');
 const report={url,secondsOnSoftwareRenderer:elapsed(),ground,air,west,end,after,issues,source:process.env.GITHUB_SHA};
 if(!isPublic)fs.writeFileSync(dir+'Check_'+v+'.json',JSON.stringify(report,null,2));
 log('VERIFIED',url,elapsed(),'s',after.packets,'packets',after.vehicles,'bound units');
}catch(e){
 log('failure',e.stack);
 log('where',await page.evaluate(()=>[document.title,location.href,document.querySelector('#phase')?.textContent,window.problem,window.hk2077?.state,document.body.innerText.slice(0,300)]).catch(()=>null));
 throw e;
}finally{clearInterval(heartbeat);await browser.close()}
