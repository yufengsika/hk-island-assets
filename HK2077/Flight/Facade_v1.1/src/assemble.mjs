// Deterministic insertions into a pinned Flight_Facade_v1.0.html. Abort on drift.
export function assembleGate(html,source,b64){
  function patch(anchor,replacement){
    if(html.split(anchor).length!==2)throw Error('Missing or duplicated anchor '+anchor);
    html=html.replace(anchor,()=>replacement);
  }
  if(!/^[a-zA-Z0-9+/]+=*$/.test(b64)||b64.length!==96*192*4/3*4)throw Error('Light data size');
  if(html.split('v2.1 · 立面 v1.0').length!==3)throw Error('Unexpected base title');
  html=html.replaceAll('v2.1 · 立面 v1.0','v2.1 · 立面 v1.1');
  patch('if(d.native||d.blenderOnly)continue;', 'if(d.native||d.blenderOnly||hkPodium.take(e,d))continue;');
  // The retained doors now run inside the stone pocket instead of through the new post.
  patch('Me("lobbyGlass",Qe(H)*1.381),',
    'hkPodium.stat.installed?hkPodium.leaf(v["lobbyGlass"+Pe],ae,H,Ye):Me("lobbyGlass",Qe(H)*1.381),');
  patch('Ed=Lf(Xe,Ot);','Ed=Lf(Xe,Ot);hkPodium.install(Rn,Xe,Sd);');
  patch('Ed?.(Ct),Ct.updateMatrixWorld(!0),Td?.(Ct),lr?.cull();','Ed?.(Ct),Ct.updateMatrixWorld(!0),Td?.(Ct),lr?.cull(),hkPodium.refresh(i);');
  patch('(mall|gallery|south|tower|pier|pier7|street)','(gate|window|under|inside|close|portico|mall|gallery|south|tower|pier|pier7|street)');
  patch('(base|materials|full)','(base|materials|legacy|finish|full)');
  // A fifth camera-only weather state. The gameplay cycle remains the original four states.
  patch('(?:-([0-3]))?$/.exec(hash)','(?:-([0-4]))?$/.exec(hash)');
  patch('3688284,10534894,.8]][x];','3688284,10534894,.8],[.65,.29,.44,.974,.38,.413,.59,.797,.556,.00118,7047313,13819135,1.034]][x];');
  patch('<option>夜景</option>', '<option>夜景</option><option>雨後入夜</option>');
  patch("const reduce=mode==='full';","const reduce=['full','legacy','finish'].includes(mode);");
  patch("labels={mall:'IFC 金融街'", "labels={portico:'IFC 2 · 門前',close:'IFC 2 · 窗邊',gate:'IFC 2 · 入口全景',window:'IFC 2 · 側窗',under:'IFC 2 · 雨棚',inside:'IFC 2 · 大堂',mall:'IFC 金融街'");
  patch('Object.assign(views,{',`Object.assign(views,{
    hk_portico:[ave(64.39,12.83,5.748),ave(62.467,21.88,6.912),45.75],
    hk_close:[ave(64.93,18.78,5.74),ave(65.83,21.88,6.09),58.4],
    hk_gate:[ave(67.0,9.61,5.73),ave(62.88,21.88,7.56),43.8],
    hk_window:[ave(64.11,18.39,5.735),ave(66.13,21.88,6.193),48.2],
    hk_under:[ave(53.81,16.76,5.755),ave(62.05,21.85,6.50),54],
    hk_inside:[ave(64.21,26.23,5.76),ave(61.6,21.74,5.958),61],`);
  patch('let scene=id,light=Number(s??0);',"let scene=id,light=Number(s??(['portico','close'].includes(id)?4:['gate','window','under','inside'].includes(id)?2:0));");
  patch('<button data-q="full">減面＋烘焙</button>', '<button data-q="legacy">立面 1.0</button><button data-q="finish">新入口 · 關閉燈光烘焙</button><button data-q="full">立面 1.1</button>');
  patch('el.querySelector(\'small\').textContent=n?', `const info=window.hkFacade.entrance;
    if(info.installed)el.querySelector('small').textContent='入口 '+info.replaced.toLocaleString()+' → '+info.added.toLocaleString()+' 面';
    else el.querySelector('small').textContent=n?`);
  patch('const hkAttach=',`const hkPodium=(${source.runtime.replace('export function','function')})({
    mode:hkNear.stats.mode,camera:Ct,world:Ot,renderer:ot,frame:he,Geometry:Rt,Attribute:pt,Mesh:je,
    Material:on,Texture:fi,Canvas:js,Group:gt,Scene:qs,Target:On,Perspective:Pt,Matrix:ze,Vector:B
  },${source.mesh.replace('export function','function')},
  ()=>Uint8Array.from(atob("${b64}"),c=>c.charCodeAt(0)),${JSON.stringify(source.shader)});
  window.hkFacade.entrance=hkPodium.stat;
  const hkAttach=`);
  return html;
}
