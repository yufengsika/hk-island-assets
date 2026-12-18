// Browser check for the released HTML. Run only in the chosen cloud environment
// with Playwright and a WebGL2-capable Chromium. This does not start CI or deploy.
import {chromium} from 'playwright';
import {strict as assert} from 'node:assert';
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve,join} from 'node:path';
const dir=resolve(process.argv[2]||'captures_v1.1');
await mkdir(dir,{recursive:true});
const url=new URL('Flight_Facade_v1.1.html',import.meta.url);
const targets=[['portico',4],['close',4]];
const extra=[['gate',4],['under',4],['inside',4],['gate',3],['gate',0]];
const browser=await chromium.launch({headless:true,args:['--enable-webgl','--ignore-gpu-blocklist','--disable-dev-shm-usage',
  ...(process.env.LIBGL_ALWAYS_SOFTWARE==='1'?['--use-gl=angle','--use-angle=gl','--ozone-platform=x11','--disable-gpu-watchdog']:[])]});
const frames=[];
try{
  const context=await browser.newContext({viewport:{width:1920,height:864},deviceScaleFactor:1});
  for(const mode of ['full','legacy','finish']){
    const page=await context.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('console',e=>{if(e.type()==='error'&&/GLSL|INVALID_|WebGL/.test(e.text()))errors.push(e.text());});
    await page.goto(url.href+'?check=1#portico-'+mode+'-4',{waitUntil:'domcontentloaded',timeout:150000});
    await page.waitForFunction(()=>window.ready||window.problem,null,{timeout:330000,polling:900});
    for(const [name,grade] of mode==='full'?targets.concat(extra):targets){
      const result=await page.evaluate(([name,grade])=>{
        if(window.problem)throw Error(window.problem);
        const draw=name==='portico'&&grade===4?window.sampleReport:window.justView('hk_'+name,grade);
        const canvas=document.getElementById('viewport');
        const pixels=canvas.toDataURL('image/png').split(',')[1];
        if(window.problem)throw Error(window.problem);
        return {draw,pixels,width:canvas.width,height:canvas.height,entry:window.hkFacade.entrance};
      },[name,grade]);
      const {pixels,...stats}=result;
      const {entry,draw}=stats;
      assert.equal(entry.mode,mode);
      assert.equal(entry.installed,mode!=='legacy');
      if(entry.installed)assert(entry.sliders.every(Boolean)&&entry.probes>0&&entry.reflections>0);
      assert(draw.view==='hk_'+name&&draw.triangles>0);
      assert.equal(stats.width,1920);assert.equal(stats.height,864);
      const png=Buffer.from(pixels,'base64');
      const file=name+'_'+mode+'_'+grade+'_v1.1.png';
      await writeFile(join(dir,file),png,{flag:'wx'});
      frames.push({name,mode,grade,file,sha256:createHash('sha256').update(png).digest('hex'),...stats});
      console.log(file,draw.triangles,draw.draws);
    }
    await page.close();assert.deepEqual(errors,[]);
  }
  for(const [name] of targets){
    const get=mode=>frames.find(f=>f.name===name&&f.mode===mode);
    const a=get('legacy'),b=get('finish'),c=get('full');
    assert.equal(a.draw.triangles-c.draw.triangles,c.entry.replaced-c.entry.added);
    assert.equal(b.draw.triangles,c.draw.triangles);
    assert.equal(b.draw.draws,c.draw.draws);
    assert.notEqual(b.sha256,c.sha256);
  }
  await writeFile(join(dir,'capture_v1.1.json'),JSON.stringify(frames,null,2),{flag:'wx'});
} finally {await browser.close();}
