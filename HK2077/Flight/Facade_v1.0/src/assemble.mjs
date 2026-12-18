export function assemble(base,packed,parts){
  let html=base;
  const patch=(key,value)=>{
    const n=html.split(key).length-1;
    if(n!==1)throw Error('Unexpected v2.1 anchor ('+n+') '+key);
    html=html.replace(key,()=>value);
  };
  patch('v2.1</title>','v2.1 · 立面 v1.0</title>');
  patch('2077　　 v2.1</b>','2077　　 v2.1 · 立面 v1.0</b>');
  patch('[w,R,E]=d.o;(e==="island"',`[w,R,E]=d.o;
    if(hkNear.enabled&&!d.rig){
      const cooked=hkNear.cook(e,d,y,b,A,g);
      if(cooked){y=cooked.v;b=cooked.ix;A=cooked.ti;g=cooked.tags;m=A.length;}
    }
    (e==="island"`);
  patch('b[w]=V.alpha,w++','b[w]=V.upper?(V.upper.has(q)?255:0):V.alpha,w++');
  patch('o={...i.props,...r},a={};for(let p of["street"', 'o={...i.props,...r},a={};hkNear.bind(o.uWet);for(let p of["street"');
  patch('},a[p]=x}a.sea=new on',';hkNear.shader(y)},a[p]=x}a.sea=new on');
  patch('la(i.dock,e,"Pier"),la(i.vessel','la(i.dock,e,"Pier"),hkNear.dock(i.dock),la(i.vessel');
  patch('window.ready=!0,ty=1','hkNear.ready(),hkAttach?.(),window.ready=!0,ty=1');
  patch('})),f=new gt;f.matrixAutoUpdate=!1,f.matrixWorldAutoUpdate=!1,f.name="2077 / District additions"',
    '})),f=new gt;hkNear.districts(t,u,n.props.uWet);f.matrixAutoUpdate=!1,f.matrixWorldAutoUpdate=!1,f.name="2077 / District additions"');
  if(!/^[A-Za-z0-9+/=]+$/.test(packed))throw Error('Expected base64');
  const init=`
const hkNear=(${parts.runtime})({
  ArrayTexture:Co,hash:location.hash,renderer:ot,clock:()=>performance.now(),
  bytes:()=>Uint8Array.from(atob("${packed}"),c=>c.charCodeAt(0))
},${parts.reducer},${parts.shader});
window.hkFacade={stats:hkNear.stats,sample:hkNear.sample};
const hkAttach=(${parts.views})(hkNear,Id,he,re,Hi,wd);
`;
  patch('hy().catch(i=>',init+'hy().catch(i=>');
  return html;
}
