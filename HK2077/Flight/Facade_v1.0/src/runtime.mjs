export function createFacade({ArrayTexture,bytes,hash,clock,renderer}, makeReducer, makeFinish) {
  const match=/^#(mall|gallery|south|tower|pier|pier7|street)(?:-(base|materials|full))?(?:-([0-3]))?$/.exec(hash);
  const mode=match?.[2]||(hash==='#baseline'?'base':'full');
  const enabled=mode!=='base';
  const stats={mode,groups:{},packs:{},textureBytes:0,assetBytes:0,prepareMs:0,dockBatches:0};
  const weather={value:0};
  const start=clock();
  let tex=null,finish=null;
  if(enabled) {
    const size=88,pixels=size*size;
    const packed=bytes();
    if(packed.length!==4*(4*pixels+6*size))throw Error('Facade data length');
    const data=new Uint8Array(10*pixels*4);
    data.set(packed.subarray(0,16*pixels));
    const scan=new Uint32Array(packed.buffer,packed.byteOffset+16*pixels,6*size);
    const tile=new Uint32Array(data.buffer,16*pixels);
    for(let y=0;y<scan.length;y++)tile.fill(scan[y],y*size,(y+1)*size);
    tex=new ArrayTexture(data,size,size,10);
    tex.name='HK2077 / Facade v1.0 / linear';
    tex.wrapS=tex.wrapT=1000;tex.magFilter=1006;tex.minFilter=1008;
    tex.generateMipmaps=true;tex.colorSpace='';tex.needsUpdate=true;
    stats.assetBytes=packed.length;
    for(let n=size;n>0;n>>=1)stats.textureBytes+=n*n*40;
    finish=makeFinish(tex,weather);
  }
  const reduce=makeReducer(mode,stats);
  stats.prepareMs=clock()-start;
  const state={
    enabled,stats,match,
    cook(pack,d,v,ix,ti,tags) {
      const t=clock(), item=reduce(pack,d,v,ix,ti,tags);
      stats.prepareMs+=clock()-t;
      return item;
    },
    bind(wet) { if(enabled)finish=makeFinish(tex,wet); },
    shader(shader){finish?.patch(shader);},
    dock(obj){if(enabled)stats.dockBatches=finish.dock(obj);},
    districts(t,m,w){if(enabled)stats.districtMaterials=finish.districts(t,m,w);},
    ready() {stats.loadMs=clock()-start;},
    sample(frames=120) {
      // Explicit request only. Measures animation-frame intervals, not GPU time.
      return new Promise(resolve=>{
        const intervals=[];let prev;
        function tick(now){
          if(prev!==undefined)intervals.push(now-prev);
          prev=now;
          if(intervals.length<frames){requestAnimationFrame(tick);return;}
          intervals.sort((a,b)=>a-b);
          const pct=q=>intervals[Math.floor((intervals.length-1)*q)];
          resolve({frames:intervals.length,p50ms:pct(.5),p95ms:pct(.95),calls:renderer.info.render.calls,
            triangles:renderer.info.render.triangles,textures:renderer.info.memory.textures});
        }
        requestAnimationFrame(tick);
      });
    }
  };
  return state;
}
