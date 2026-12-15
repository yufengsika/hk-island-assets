// Procedural stereo ambience and object sounds. Activated only by a gesture.
export function sound(s){
 let ctx,out,noise,rain,sea,motor,amp,hum,enabled=true,lastStep=0,since=0,master;
 function wake(){
   if(ctx){if(ctx.state==='suspended')ctx.resume().catch(()=>{});return}
   const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
   ctx=new AC();out=ctx.createGain();out.gain.value=.48;
   const compressor=ctx.createDynamicsCompressor();compressor.threshold.value=-19;compressor.ratio.value=4;
   out.connect(compressor);compressor.connect(ctx.destination);
   noise=ctx.createBuffer(1,3*ctx.sampleRate,ctx.sampleRate);
   const a=noise.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=2*Math.random()-1;
   function air(cut,type){
     let gen=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain();
     gen.buffer=noise;gen.loop=true;filter.type=type;filter.frequency.value=cut;gain.gain.value=0;
     gen.connect(filter);filter.connect(gain);gain.connect(out);gen.start(0,Math.random()*2);return gain
   }
   rain=air(2636,'highpass');sea=air(612,'lowpass');hum=air(213,'lowpass');
   motor=ctx.createOscillator();motor.type='triangle';motor.frequency.value=42; amp=ctx.createGain();amp.gain.value=0;motor.connect(amp);amp.connect(out);motor.start()
 }
 function tick(hz=420,d=.102,vol=.051,delay=0,stop=hz,type='sine'){
   if(!ctx||!enabled)return;
   const q=ctx.currentTime+delay,noiseMode=type==='air';
   const a=noiseMode?ctx.createBufferSource():ctx.createOscillator(),gain=ctx.createGain();
   let f=a;
   if(noiseMode){a.buffer=noise;f=ctx.createBiquadFilter();f.type='bandpass';f.Q.value=.52;a.connect(f)}
   else a.type=type;
   f.frequency.setValueAtTime(hz,q);f.frequency.exponentialRampToValueAtTime(Math.max(stop,10),q+d);
   gain.gain.setValueAtTime(.0001,q);gain.gain.exponentialRampToValueAtTime(vol,q+Math.min(.024,d/5));gain.gain.exponentialRampToValueAtTime(.0001,q+d);
   f.connect(gain);gain.connect(out);a.start(q);a.stop(q+d+.006)
 }
 function tone(id){
   if(!ctx||!enabled)return;
   switch(id){
    case 'tap':tick(1420,.046,.031);tick(711,.06,.037,.014);break;
    case 'boot':case 'record':case 'chime':
     [523.25,659.25,783.99,1046.5].slice(0,id==='chime'?2:4).forEach((n,i)=>tick(n,.897,.086,i*.155));if(id==='record'){tick(344,.739,.052,.142,392,'air');horn(.53)}break;
    case 'meter':case 'pay':tick(996,.167,.11);tick(1617,.254,.082,.084);break;
    case 'deny':tick(217,.34,.093,0,143,'triangle');tick(257,.29,.07,.29,168,'triangle');break;
    case 'lift':case 'start':tick(64,1.381,.17,0,122,'triangle');tick(175,1.76,.103,0,595,'air');break;
    case 'static':tick(2150,.82,.122,0,3320,'air');break;
    case 'hull':tick(245,.61,.09,0,58,'triangle');tick(438,.57,.052,.1,169,'air');break;
    case 'horn':horn(0);break;
    case 'phone':tick(587,.3,.11);tick(880,.323,.107,.197);tick(587,.311,.108,.614);break;
    case 'paper':tick(2500,.511,.047,0,1213,'air');tick(232,.36,.024,.065,224,'triangle');break;
    case 'can':tick(1341,.061,.164,0,854,'air');tick(718,.17,.062,.04,631);tick(120,.231,.122,.07,52);break;
    case 'land':tick(147,.21,.21,0,53);tick(741,.145,.138,.014,133,'air');break;
    case 'door':tick(233,.147,.133,0,452,'air');tick(2222,.143,.096,.066,1341,'air');tick(109,.33,.112,.06,73);break;
    case 'curb':case 'shut':tick(110,.286,.225,0,49);tick(220,.293,.307,.015,72,'air');tick(891,.112,.121,.027,373,'air');break;
   }
 }
 function horn(delay){for(let [n,v]of [[131,.132],[196,.072],[261,.039]])tick(n,2.66,v,delay,n*.979,'triangle')}
 function update(dt){
   if(!ctx||!enabled)return;
   const t=ctx.currentTime;
   const water=s.place==='pier'||s.place==='boat',outside=!['office','lobby'].includes(s.place);
   function set(o,x){o.gain.setTargetAtTime(x,t,.093)}
   if(!s.air&&s.walkWeight>.13&&s.clock-lastStep>.485/Math.max(.53,s.gait)){
      lastStep=s.clock;
      tick(129+Math.random()*21,.163,.123,0,48);tick(593,.159,.131,0,183,'air');if(outside)tick(4140,.144,.05,.043,1873,'air')
   }
   if(s.clock-since<.094)return;since=s.clock;
   set(rain,outside?s.stage.state===2?.057:.003:.0004);
   set(sea,water?.121+.031*Math.sin(1.47*s.clock):.009);set(hum,outside?.083:.011);
   let veh=s.ride.active;
   motor.frequency.setTargetAtTime(41+Math.abs(s.ride.speed)*2.63,t,.057);set(amp,veh?.114:s.sea.depart>0?.067:0)
 }
 return {tone,wake,update,get enabled(){return enabled},toggle(){enabled=!enabled;if(out)out.gain.setTargetAtTime(enabled?.48:0,ctx.currentTime,.054)}}
}