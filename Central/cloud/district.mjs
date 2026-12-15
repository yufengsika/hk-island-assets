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
const cameras=(process.env.SHOTS||'harbourfront mancheung crossing eastbank bay7 return centralroof').split(' ');
try{
 const a=Date.now();
 await page.goto(base+'?check=1&view='+cameras[0],{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.ready||window.problem);
 const record=await page.evaluate(()=>[window.problem,window.sampleReport,window.centralResolution?.()]);
 assert(!record[0],String(record[0]));console.log('ENV',JSON.stringify(record),Date.now()-a);
 for(let [i,id]of cameras.entries()){
    console.log('VIEW',id);
    let info=i>0?await page.evaluate(u=>window.justView(u,0),id):record[1];
    const shot=async (k)=>{
        let img=await page.screenshot({path:dir+k+'.jpg',type:'jpeg',quality:97,timeout:180000});
        console.log('CAPTURE',k,img.length,JSON.stringify(info),Date.now()-a);
        if(img.length<18000)err.push('empty '+k)
    };
    await shot('district-'+id);
    if(['crossing','mancheung'].includes(id)){
       await page.evaluate(()=>window.checkModel(true));await shot('district-'+id+'-clay');
       await page.evaluate(()=>window.checkModel(false));
    }
    rows.push(info)
 }
 assert.equal(err.length,0,err.join(' ').slice(0,500));
}finally{fs.writeFileSync(dir+'district-'+cameras[0]+'.json',JSON.stringify({rows,err},null,2));await browser.close()}
