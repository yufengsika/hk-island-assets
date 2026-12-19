
// Route instruments are native controls over a live perspective viewport.
function transitDisplay(service,actions){
 let host=document.createElement('div');host.id='transit22';document.body.append(host);
 const root=host.attachShadow({mode:'open'});
 root.innerHTML=`<style>
 :host{--ink:#f7f3e8;--gold:#ffd15d;--aqua:#7aded5;position:fixed;z-index:16;inset:0;pointer-events:none;display:block;color:var(--ink);font:500 15px/1.4 Harbour,"PingFang HK","Microsoft JhengHei",sans-serif;font-variant-numeric:tabular-nums}
 *{box-sizing:border-box}button{cursor:pointer;border:0;color:inherit;pointer-events:auto;background:none;font:inherit}button:focus-visible{outline:2px solid var(--gold)}b{font-weight:750}
 [hidden]{display:none!important}.hud{position:absolute;inset:0;text-shadow:0 2px 5px #050e13,0 0 12px #050e135c;background:linear-gradient(160deg,#04162863,transparent 24%),linear-gradient(354deg,#020c1685,transparent 25%)}
 .start{position:absolute;top:4.5%;left:3.2%;max-width:54%} .meta{font:bold 12px/1.5 Harbour,system-ui;letter-spacing:2px;color:var(--gold)}
 .location{font-size:clamp(17px,1.5vw,28px);font-weight:750;margin-top:6px} .location:before{content:'';display:inline-block;background:var(--gold);width:10px;height:10px;margin:0 11px 3px 2px;transform:rotate(45deg)}
 .top{position:absolute;top:4.3%;right:3.2%;display:flex;background:rgba(5,19,24,.78);border-radius:4px;gap:0;font-size:13px}
 .top button{padding:9px 14px}.top button:hover,.act:hover{background:#122d32}.top button b{color:var(--aqua);padding-right:6px}
 .telemetry{position:absolute;bottom:5%;right:3.2%;text-align:right}.loc{font-weight:800;font-size:clamp(20px,2.3vw,44px);font-style:italic}.metric{font:600 12px/1.6 system-ui;letter-spacing:1.5px;white-space:pre;color:#fff7e3}
 .mode{position:absolute;left:3.2%;bottom:5.2%;font-size:13px}.strip{width:clamp(130px,17vw,265px);height:4px;background:#c5d2cf59;margin:9px 0 1px;overflow:hidden}.strip div{background:var(--aqua);height:100%;transform-origin:left}.hint{position:absolute;left:50%;bottom:4.6%;transform:translateX(-50%);display:flex;gap:9px;white-space:nowrap;align-items:center;font-size:13px}
 .hint b,.act b{padding:2px 6px;border:1px solid #faf2e393;border-radius:3px;background:#04151ab3;font:750 12px system-ui}
 .act{position:absolute;left:50%;bottom:22%;transform:translateX(-50%);background:#07181fee;box-shadow:0 4px 20px #0004;padding:12px 18px;border-radius:5px;color:white;white-space:nowrap}
 .act b{color:#071519;background:var(--gold);text-shadow:none;font-size:15px;margin-right:12px}.act span{margin-left:17px;color:#8de4da}
 .menu{position:absolute;pointer-events:auto;inset:0 0 0 auto;background:linear-gradient(130deg,#10272bfa,#061517fc);width:min(492px,96vw);display:flex;flex-direction:column;padding:34px 25px 16px;box-shadow:-23px 0 56px #0003}
 .menu header{display:flex;align-items:center;justify-content:space-between;margin-bottom:6px}.menu h2{margin:0;font-size:25px}.menu header button{font-size:23px;line-height:28px;padding:5px 11px}
 .menu p{margin:8px 0 16px;font-size:13px;color:#bccdca}.menu .list{flex:1;min-height:0;overflow:auto;scrollbar-width:thin}
 .row{width:100%;text-align:left;padding:11px 6px;display:grid;grid-template-columns:40px 1fr auto;align-items:center;border-top:1px solid #e8faff19}.row:hover,.row.on{background:#75dcc91a}.row.on{border-left:3px solid var(--gold)}
 .row small{font:600 10px/1.8 system-ui;display:block;color:#a7bfbe;letter-spacing:1.2px}.row span{font:600 12px system-ui;color:#9ac7c3}.row.on span{color:var(--gold)}
 footer{padding:14px 5px 7px;display:flex;justify-content:space-between;gap:8px;border-top:1px solid #e8faff24;font-size:13px}footer button{color:var(--aqua);padding:5px 2px}
 @media(max-width:860px){.hint{font-size:12px;bottom:10%}.top button{font-size:11px;padding:7px}.mode,.metric{font-size:10px}.loc{font-size:18px}.meta{font-size:10px}.act{font-size:13px}}
 </style>
 <section class="hud"><div class="start"><div class="meta" id="route"></div><div class="location" id="chapter"></div></div>
 <div class="top"><button id="open"><b>M</b>路線</button><button id="fly"><b>G</b>飛行</button><button id="street"><b>T</b>自由行</button></div>
 <button id="do" class="act" hidden></button>
 <div class="mode"><div id="mode"></div><div class="strip"><div id="fill"></div></div></div>
 <div class="hint" id="hint"></div>
 <div class="telemetry"><div class="loc" id="district"></div><div id="metric" class="metric"></div></div></section>
 <section class="menu" id="menu" hidden><header><h2>維港環線</h2><button id="close" aria-label="關閉">×</button></header>
 <div class="meta">HONG KONG　 /　 TRANSIT　 2.2</div>
 <p>選擇上車點或街區切換章節。按 X 可自動走完全程，按 G 離開路線自由飛行。</p>
 <div class="list" id="list"></div><footer><button id="fx">環境聲　開</button><button id="rate">速度　1×</button><button id="restart">回起點</button><button id="back">自由行　T</button></footer></section>`;
 const $=s=>root.getElementById(s),ui=root.querySelector('.hud'),pad=x=>String(x).padStart(2,'0'),s=service;
 const regions={'CENTRAL':'中環','WEST KOWLOON':'西九龍','ADMIRALTY':'金鐘','TSIM SHA TSUI':'尖沙咀','VICTORIA HARBOUR':'維港','SHEUNG WAN':'上環','WAN CHAI':'灣仔','KOWLOON':'九龍','CENTRAL / ADMIRALTY':'中環 → 金鐘'};
 const row=s.chap.map((ch,i)=>{let b=document.createElement('button');b.className='row';b.innerHTML='<span>'+pad(i+1)+'</span><b>'+ch.cn+'<small>'+ch.en+'</small></b><span>'+(s.dist[s.starts[i]]/1000).toFixed(1)+' km</span>';b.onclick=()=>{actions.seek(i);menu(false)};$('list').append(b);return b});
 function menu(v=$('menu').hidden){$('menu').hidden=!v;actions.clear();if(v){row.forEach((b,i)=>b.classList.toggle('on',s.ch===i));row[s.ch].scrollIntoView({block:'center'})}}
 $('open').onclick=()=>menu(true);$('close').onclick=()=>menu(false);$('fly').onclick=actions.fly;$('street').onclick=$('back').onclick=actions.street;
 $('do').onclick=actions.use;$('restart').onclick=()=>{actions.seek(0);menu(false)};$('rate').onclick=()=>{$('rate').textContent='速度　'+s.rate()+'×'};$('fx').onclick=()=>{$('fx').textContent='環境聲　'+(actions.audio()?'開':'關')};
 let last='',help='',lastTime=0;
 const tips={move:'<b>W S</b> 沿線移動　<b>Shift</b> 跑　<b>X</b> 自動　<b>拖曳</b> 環視',ride:'<b>拖曳</b> 環視　<b>V</b> 視角　<b>空格</b> 暫停',auto:'<b>X</b> 接手　<b>V</b> 視角　<b>空格</b> 暫停',fly:'<b>W A S D</b> 飛行　<b>空格 / Q</b> 高度　<b>G</b> 返回'};
 function update(e){
   let ch=s.chap[s.ch],m=s.hold,head=e.flight?'fly':s.auto?'auto':s.ride?'ride':'move',key=[s.ch,m?.at,s.ride?.at,head,s.paused,s.ended,s.speed,e.outside].join('/');
   if(last!==key){
    last=key;$('route').textContent='逆潮　 /　 2.2　　'+pad(s.ch+1)+'　/　57';$('chapter').textContent=e.flight?'自由飛行':s.ride?s.ride.label:ch.cn;
    $('district').textContent=e.flight?'維港空域':regions[ch.zone]||ch.zone;
    $('mode').textContent=(e.flight?'飛行巡覽':s.ended?'已完成全程':s.paused?'已暫停':s.auto?'全程自動':s.ride?'乘搭中':m?'等候操作':'沿線步行')+'　·　'+s.speed+'×';
    $('hint').innerHTML=tips[head];
    let b=$('do');b.hidden=e.flight||!(m&&!s.auto||s.paused||s.ended);
    if(!b.hidden)b.innerHTML=s.ended?'<b>E</b>重新出發':s.paused?'<b>Space</b>繼續':'<b>E</b>'+m.action+'<span>'+m.label+'</span>';
   }
   if(performance.now()-lastTime>90||s.ended){
    $('metric').textContent=(s.dist[s.i]/1000).toFixed(2)+' KM    '+Math.round(e.z)+' M    '+Math.round(e.speed*3.6)+' KM/H';
    $('fill').style.transform='scaleX('+s.i/(s.N-1)+')';lastTime=performance.now()
   }
 }
 return {host,update,menu,get opened(){return !$('menu').hidden},hide(v){ui.hidden=v}}
}
