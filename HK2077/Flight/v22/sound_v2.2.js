// Transit POV 2.2. Self-contained classic script, metres/second. The city's existing
// pedestrian mix owns walk mode. Only call unlock() from a real user interaction.
function makeTransitSound(){
  let ac=null,bus=null,room=null,noise=null,motor=null;
  let disposed=false,active=false,enabled=true,volume=.65,inside=false;
  let kind='walk',speed=0,next=0;
  const doc=typeof document==='object'?document:null;
  const live=new Set(),last=new Map();
  // nominal speed; fundamental and rise; upper tone and rise; wash band and rise;
  // idle, moving, overtone and wash gains. One motor rig is retuned for all modes.
  const fleet=new Map([
    ['taxi',   [22, 51,53, 104,104, 330,670, .034,.041,.026,.098]],
    ['shuttle',[18, 63,59, 221,177, 385,640, .019,.044,.014,.077]],
    ['sky',    [29, 54,92, 208,276, 570,940, .012,.044,.016,.103]],
    ['metro',  [25, 42,73, 134,190, 265,545, .022,.058,.023,.156]],
    ['lift',   [10, 56,26, 283,157, 245,275, .007,.033,.010,.066]],
    ['air',    [62, 63,47, 251,182, 530,825, .035,.046,.022,.129]],
    ['boat',   [16, 59,61, 119,123, 795,1550,.027,.052,.023,.133]],
    ['ferry',  [10, 43,29,  87,58,  454,822, .042,.043,.027,.113]]
  ]);
  function pending(p){if(p&&typeof p.catch==='function')p.catch(()=>{});}
  function resume(){try{pending(ac.resume());}catch(_){}}
  function gain(to){
    const g=ac.createGain();g.gain.value=0;g.connect(to);return g;
  }
  function filter(to,hz,q=.72){
    const f=ac.createBiquadFilter();f.type='bandpass';
    f.frequency.value=hz;f.Q.value=q;f.connect(to);return f;
  }
  function source(type){
    if(type!=='noise'){
      const o=ac.createOscillator();o.type=type;return o;
    }
    if(!noise){
      // One small shared mono buffer, allocated only on the first noisy cue or ride.
      noise=ac.createBuffer(1,38371,16000);
      const a=noise.getChannelData(0);
      let r=20977;
      for(let i=0;i<a.length;i++){
        r=(Math.imul(r,1664525)+1013904223)>>>0;a[i]=r/2147483648-1;
      }
    }
    const n=ac.createBufferSource();n.buffer=noise;n.loop=true;return n;
  }
  function release(v,stop){
    const [s,g,f]=v;
    s.onended=null;
    if(stop)try{s.stop();}catch(_){}
    s.disconnect();g.disconnect();if(f)f.disconnect();live.delete(v);
  }
  function hush(){
    if(!ac)return;
    active=false;
    bus.gain.cancelScheduledValues(ac.currentTime);
    bus.gain.setValueAtTime(0,ac.currentTime);
    for(const v of live)release(v,true);
    motor=null;last.clear();next=0;
    try{pending(ac.suspend());}catch(_){}
  }
  function visible(){return !doc||!doc.hidden;}
  function visibility(){if(!visible()&&active)hush();}
  function apply(){
    if(!ac||disposed)return;
    if(!enabled||volume<=0||!visible()){
      if(active)hush();
      return;
    }
    const t=ac.currentTime;
    if(!active){active=true;resume();next=0;}
    bus.gain.setTargetAtTime(.32*volume*(inside ? .80 : 1),t,.035);
    room.frequency.setTargetAtTime(inside?1650:7400,t,.09);
  }
  function unlock(){
    if(disposed)return;
    const host=typeof window==='object'?window:globalThis;
    const AC=host.AudioContext||host.webkitAudioContext;
    if(!AC)return;
    if(!ac){
      try{
        ac=new AC();
        bus=gain(ac.destination);
        room=ac.createBiquadFilter();room.type='lowpass';
        room.frequency.value=inside?1650:7400;room.Q.value=.57;room.connect(bus);
        if(doc)doc.addEventListener('visibilitychange',visibility);
      }catch(_){
        if(ac)try{pending(ac.close());}catch(_){}
        ac=bus=room=null;return;
      }
      if(!enabled||volume<=0||!visible()){hush();return;}
    }
    if(active&&ac.state!=='running')resume();
    if(!active)apply();
  }
  function voice(type,hz){
    const s=source(type),g=gain(room),f=type==='noise'?filter(g,hz):null;
    if(!f)s.frequency.value=hz;
    s.connect(f||g);
    const v=[s,g,f];live.add(v);return v;
  }
  function drive(force){
    if(!active)return;
    const a=fleet.get(kind),t=ac.currentTime;
    if(!a){
      if(motor){
        for(const [s,g] of motor){
          g.gain.setTargetAtTime(0,t,.016);s.stop(t+.095);
        }
        motor=null;
      }
      return;
    }
    if(motor&&!force&&t<next)return;
    next=t+.085;
    const p=Math.sqrt(Math.min(1,speed/a[0])),v=Math.min(1,speed/1.15);
    const sail=kind==='boat'||kind==='ferry';
    const r=sail?1+.047*Math.sin(t*2.37)+.018*Math.sin(t*4.19):1;
    const air=kind==='air';
    const f0=(a[1]+a[2]*p)*r, f1=(a[3]+a[4]*p)*r,hz=a[5]+a[6]*p;
    if(!motor){
      motor=[voice('sine',f0),voice('triangle',f1),voice('noise',hz)];
      for(const w of motor){w[0].onended=()=>release(w,false);w[0].start();}
    }
    const [lo,hi,sea]=motor;
    lo[0].frequency.setTargetAtTime(f0,t,.17);
    hi[0].frequency.setTargetAtTime(f1,t,.18);
    sea[2].frequency.setTargetAtTime(hz,t,.24);
    sea[0].playbackRate.setTargetAtTime(.83+.19*p+.044*Math.sin(.49*t),t,.31);
    lo[1].gain.setTargetAtTime((a[7]+p*a[8])*(air?1+.079*Math.sin(t*4.31):r),t,.105);
    hi[1].gain.setTargetAtTime(a[9]*(.12+.24*v+.64*p),t,.14);
    sea[1].gain.setTargetAtTime(a[10]*(.089+.911*p)*(sail?r*r:1),t,.18);
  }
  // Frequency sweep or moving noise band, with a short attack and tapered release.
  function hit(type,start,end,amp,delay,len,rise=.012,hold=.024){
    if(live.size>=15)return;
    const w=voice(type,start),[s,g,f]=w,t=ac.currentTime+delay;
    const freq=f?f.frequency:s.frequency;
    freq.setValueAtTime(start,t);
    freq.exponentialRampToValueAtTime(end,t+len);
    g.gain.setValueAtTime(0,t);
    g.gain.linearRampToValueAtTime(amp,t+rise);
    if(hold>0)g.gain.setValueAtTime(amp,t+rise+hold);
    g.gain.exponentialRampToValueAtTime(.00005,t+len);
    s.onended=()=>release(w,false);
    if(f)s.start(t,Math.random()*1.7);else s.start(t);
    s.stop(t+len+.004);
  }
  function cue(name){
    if(!active||disposed||!visible())return;
    const t=ac.currentTime;
    if(t-(last.get(name)??-10)<(name==='horn'?1.2:name==='takeoff'?1.8:.18))return;
    switch(name){
      case 'open':
        hit('noise',530,1550,.16,0,.64,.087,.17);
        hit('sine',115,69,.082,.49,.172);break;
      case 'close':
        hit('noise',1380,460,.144,0,.54,.083,.112);
        hit('sine',141,65,.126,.389,.201);
        hit('noise',1920,420,.105,.405,.093,.006,.003);break;
      case 'arrival':
        hit('sine',784,783,.121,0,.71);
        hit('sine',587,586,.093,.21,.87);break;
      case 'tap':
        hit('sine',1230,1320,.112,0,.108,.005,.008);
        hit('sine',1620,1630,.076,.077,.104,.004,.006);break;
      case 'horn':{
        const marine=kind==='boat'||kind==='ferry';
        const hz=kind==='ferry'?134:marine?176:kind==='metro'||kind==='sky'?277:371;
        const r=marine?1.496:1.245,d=marine?1.31:.54;
        hit('triangle',hz*.983,hz,.135,0,d,.039,d*.32);
        hit('sine',hz*r,hz*r*.996,.089,.022,d,.054,d*.32);break;
      }
      case 'takeoff':
        hit('sine',55,157,.103,0,2.68,.76,.41);
        hit('triangle',161,482,.050,0,2.93,.87,.29);
        hit('noise',267,1240,.168,.08,2.96,1.14,.41);break;
      case 'latch':
        hit('noise',2830,530,.152,0,.094,.004,.005);
        hit('triangle',195,87,.111,.043,.141,.006,.006);break;
      case 'complete':
        hit('sine',440,440,.084,0,.81);
        hit('sine',659,659,.071,.16,.89);
        hit('sine',880,880,.058,.346,1.09);break;
      default:return;
    }
    last.set(name,t);
  }
  function tick(dt,state){
    if(disposed||!state)return;
    const k=fleet.has(state.kind)?state.kind:'walk';
    const v=Number.isFinite(state.volume)?Math.min(1,Math.max(0,state.volume)):.65;
    const on=state.enabled!==false&&dt>0&&Number.isFinite(dt);
    const changed=k!==kind||!!state.inside!==inside;
    const update=changed||volume!==v||enabled!==on;
    kind=k;inside=!!state.inside;volume=v;enabled=on;
    speed=Number.isFinite(state.speed)?Math.abs(state.speed):0;
    if(!ac)return;
    if(update||!active&&on&&v>0&&visible())apply();
    if(active)drive(changed);
  }
  function dispose(){
    if(disposed)return;
    disposed=true;
    if(doc)doc.removeEventListener('visibilitychange',visibility);
    if(ac){
      hush();room.disconnect();bus.disconnect();
      try{pending(ac.close());}catch(_){}
    }
    ac=bus=room=noise=null;
  }
  return {unlock,cue,tick,dispose};
}
