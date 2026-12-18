export function setupViews(state,views,ave,zone,params,render) {
  if(!state.match)return;
  const [,id,,s]=state.match, labels={mall:'IFC 金融街',gallery:'商場玻璃幕牆',south:'IFC 民祥街',tower:'IFC 2 設備層',pier:'9 號碼頭',pier7:'7 號碼頭',street:'步行街'};
  const rad=Math.atan2(-173.792,59.508),c=Math.cos(rad),d=Math.sin(rad);
  const deck=(x,y,h)=>zone(300.416+(37.004+x)*c-y*d,125.519+(37.004+x)*d+y*c,h);
  Object.assign(views,{
    hk_mall:[ave(-73.11,92.85,5.76),ave(-79.36,85.37,8.14),53],
    hk_gallery:[ave(-13.51,101.8,13.87),ave(-26.72,89.91,15.2),49],
    hk_south:[ave(-23.43,14.28,6.1),ave(-17.54,21.15,10.2),58],
    hk_tower:[ave(98.3,84.83,91.22),ave(87.33,81.95,91.9),53],
    hk_pier:[deck(2.41,13.24,5.75),deck(3.47,15.26,4.16),54],
    hk_pier7:views.quay,hk_street:views.promenade
  });
  let scene=id,light=Number(s??0);
  params.set('view','hk_'+id);params.set('light',String(light));
  return function attach() {
    const el=document.createElement('aside');
    el.id='hkLook';
    el.innerHTML=`<style>
#hkLook{position:fixed;z-index:40;bottom:16px;left:50%;transform:translateX(-50%);display:flex;align-items:center;justify-content:center;gap:6px;flex-wrap:wrap;width:max-content;max-width:96vw;background:#111d23ed;color:#f9f8ed;padding:8px;border:1px solid #ffffff30;border-radius:10px;font:500 13px/1.5 system-ui,sans-serif;box-shadow:0 4px 20px #0811173d}
#hkLook select,#hkLook button{font:inherit;cursor:pointer;color:inherit;background:#26353d;border:1px solid #ffffff12;border-radius:5px;padding:6px 8px}#hkLook button:hover,#hkLook select:hover{border-color:#e7bf85}#hkLook button[aria-pressed=true]{color:#172527;background:#f4cd91}#hkLook small{padding:0 6px;color:#bfccc9;font-size:12px}
</style><select aria-label="機位"></select><select aria-label="天氣"><option>日間</option><option>斜陽</option><option>雨天</option><option>夜景</option></select><button data-q="base">原版</button><button data-q="materials">只加材質</button><button data-q="full">減面＋烘焙</button><small></small><button data-play>進入遊戲</button>`;
    const [places,sky]=el.querySelectorAll('select');
    for(const [key,title] of Object.entries(labels)) places.add(new Option(title,key));
    places.value=id;sky.selectedIndex=light;
    const hash=q=>'#'+scene+'-'+q+'-'+light;
    const setHash=value=>history.replaceState(null,'',location.pathname+location.search+value);
    places.onchange=sky.onchange=()=>{
      scene=places.value;light=sky.selectedIndex;
      render('hk_'+scene,light);setHash(hash(state.stats.mode));
    };
    for(const btn of el.querySelectorAll('button[data-q]')){
      const mode=btn.dataset.q;
      btn.setAttribute('aria-pressed',String(mode===state.stats.mode));
      btn.onclick=()=>{
        if(mode===state.stats.mode)return;
        setHash(hash(mode));location.reload();
      };
    }
    el.querySelector('[data-play]').onclick=()=>{setHash('');location.reload();};
    const n=Object.values(state.stats.groups).reduce((a,g)=>a+g.before-g.after,0);
    el.querySelector('small').textContent=n?'已載入模型共減 '+n.toLocaleString()+' 面':'保留原幾何';
    document.body.appendChild(el);
  };
}
