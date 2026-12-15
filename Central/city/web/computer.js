import * as T from 'three';
import {ave,vec,A} from './mesh.js';
import {office,clamp,ease} from './nav.js';
// The desktop is drawn into the UVs on Screen_Work. Every button uses the same
// hit test on the mesh and in the accessible close view. No page is embedded.
export function terminal(s){
 const {items,ui,zones,sfx}=s;
 let root=items.office,disp=root.getObjectByName('Screen_Work');
 if(!disp)throw Error('Screen_Work');
 let screen=disp.isMesh?disp:null;disp.traverse(o=>{if(o.isMesh&&!screen)screen=o});
 const def=zones.office.interactions,screenPt=office(...def.Screen_Work.center.blender);
 const eye=office(...def.Screen_Work.front_center_seated_eye.blender);
 const size=def.Screen_Work.size_m;
 let canvas=document.createElement('canvas');canvas.width=1536;canvas.height=864;
 const c=canvas.getContext('2d',{alpha:false}),map=new T.CanvasTexture(canvas);
 map.flipY=false;map.colorSpace=T.SRGBColorSpace;
 const off=screen.material,lit=new T.MeshBasicMaterial({map,toneMapped:false});
 const floorName=()=>s.seat?.seat?.world?String(s.seat.seat.level):'28 F';
 let powered=false,tab=0,over='',dial=851,record=false,selected=0,arrows=[],uptime=0;
 const dials=['調低頻率','調高頻率'];
 const led=root.getObjectByName(def.PC_Work.indicator);
 const warm=new T.PointLight(0xffcd8b,0,2.78,1.712);warm.position.copy(office(...def.DeskLamp.light.blender));s.scene.add(warm);
 const glow=new T.PointLight(0x94cbdb,0,1.452,1.9);glow.position.copy(screenPt).add(vec(.094,.164,.144));s.scene.add(glow);
 let lamp=true;warm.intensity=1.13;
 function emit(mesh,on){if(!mesh)return;mesh.traverse(m=>{if(!m.material)return;for(let x of [m.material].flat())if(x.emissive){
    if(!x.userData.checked){x.userData.checked=true;x.userData.level=x.emissiveIntensity}
    x.emissiveIntensity=on?Math.max(x.userData.level,.834):0
 }})}
 function deskLamp(){lamp=!lamp;warm.intensity=lamp?1.93:0;emit(root.getObjectByName(def.DeskLamp.emitter),lamp);sfx.tone('tap');ui.toast('枱燈　'+(lamp?'開':'關'))}
 function rect(x,y,w,h,b){c.fillStyle=b;c.fillRect(x,y,w,h)}
 function line(x,y,X,Y,b,w=1){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.strokeStyle=b;c.lineWidth=w;c.stroke()}
 function text(t,x,y,n,k='#e6eeea',bold=false,align='left'){
    c.textAlign=align;c.fillStyle=k;c.font=(bold?'700 ':'500 ')+n+'px Arial, Harbour, sans-serif';c.fillText(t,x,y)
 }
 function button(id,t,x,y,w,h,style=''){
   arrows.push({id,x,y,w,h});
   let yellow=style==='on',flag=over===id||yellow,alert=style==='off';
   rect(x,y,w,h,yellow?'#f6b94f':flag?'#accfc9':alert?'#492c30':'#294448');
   text(t,x+w*.5,y+h*.5+10,28,flag?'#112125':alert?'#ffb4ad':'#e1eee8',true,'center')
 }
 const tabs=['船務總覽','渡輪紀錄','短波錄音','收件箱'];
 function paint(){
   arrows=[];rect(0,0,1536,864,'#102128');
   rect(0,0,1536,93,'#163239');rect(0,93,288,730,'#112932');
   for(let i=0;i<3;i++)line(54,35+11*i,84,35+11*i,'#ffbf53',5);
   text('潮汐通訊',107,58,33,'#fff6dc',true);
   text('CENTRAL   /   STATION   07',345,56,24,'#8fafac',true);
   text(s.quest.record?'已歸檔　●':'本機連線　●',1212,56,24,'#81d2b7',true,'right');
   text('18 : 52',1468,57,33,'#f1f3df',true,'right');
   text('值班工作站',40,162,24,'#719b9d',true);
   tabs.forEach((v,i)=>button('t'+i,v,30,202+i*91,227,70,tab===i?'on':''));
   button('off','關閉電源',30,702,227,69,'off');
   text('07   /   '+tabs[tab],350,188,55,'#f6f3e2',true);
   line(350,227,1466,227,'#415559',2);
   if(tab===0){
      text('當值人　 阿澄',352,296,34);
      text('中環　⟶　尖沙咀',352,406,57,'#f6be56',true);
      text('最後一份未完成的交班紀錄裡，有段訊號一直在重播。',352,483,31,'#bccbc9');
      text('先查看渡輪紀錄，再把錄音機調到相同頻率。',352,537,31,'#bccbc9');
      button('t1','查看紀錄   →',352,663,379,84,'on');
      text('檔案 17 / '+(s.quest.record?'歸檔完成':'等待修復'),1463,720,28,'#acc7c5',false,'right')
   }else if(tab===1){
      const cols=[362,555,884,1222];
      ['編號','開出時間','訊號代碼','紀錄狀態'].forEach((t,i)=>text(t,cols[i],296,25,'#8babae'));
      [['15','18 : 21','90.7','已歸檔'],['16','18 : 36','78.9','已歸檔'],['17','18 : 51','85.2',s.quest.record?'已歸檔':'缺少錄音']].forEach((row,j)=>{
        const y=384+j*89;row.forEach((v,i)=>text(v,cols[i],y,36,j===2?'#fac461':'#dfebe7',j===2));line(350,y+30,1466,y+30,'#2d474d')
      });
      button('t2','檢查 17 號錄音   →',354,667,444,82,'on')
   }else if(tab===2){
      let ok=dial===852;
      text('接收頻率',356,304,27,'#aac2c3');
      button('-','− 0.1',351,357,175,74);button('+','+ 0.1',1042,357,175,74);
      text((dial/10).toFixed(1),781,434,138,ok?'#96dfc3':'#f1bd61',true,'center');
      text('MHz',936,436,29);
      for(let i=0;i<184;i++){
        let x=352+i*6.0,h=14+28*Math.sin(i*1.65+2.2)**2+(ok?40*Math.abs(Math.sin(i*.172))*Math.sin(i*.321)**2:0);
        line(x,560-h,x,560+h,ok?'#57d2b2':'#749398',3)
      }
      button('tune',record?'再次播放':'試聽錄音',351,680,306,77,'on');
      button('archive',s.quest.record?'已歸檔':'歸檔到手機',698,680,316,77,record&&ok?'on':'');
      text(ok?'17   /   清晰':'需要校準',1466,732,27,ok?'#89e0b9':'#e3b253',true,'right');
   }else{
      text('寄件人　阿舟',352,306,31,'#d7e4d9');text('未送出　/　七年前',1460,306,26,'#a0b9b5',false,'right');
      text('阿澄，錄音我留在 17 號船。',351,423,39,'#f9c261',true);
      text('上一回我們在甲板上，只顧著看對岸。',352,504,32);
      text('這次上船，記得把耳機摘下來。',352,563,32);
      button('t2','打開錄音機',352,678,334,78,'on')
   }
   rect(0,820,1536,44,'#25434a');
   text('AFTERWAVE   ／   HARBOUR ARCHIVE     '+floorName(),41,849,21,'#c1dbd0',true);
   text('阿澄　 /　 內部資料',1474,849,21,'#c1dbd0',false,'right');
   map.needsUpdate=true
 }
 function click(id){
    sfx.tone('tap');
    if(id==='off'){power(false);ui.close();return}
    if(id[0]==='t'&&id.length===2){tab=+id[1];selected=0}
    if(id==='-'||id==='+'){dial=clamp(dial+(id==='+'?1:-1),844,859);record=false}
    if(id==='tune'){
       if(dial!==852){sfx.tone('static');ui.toast('只有雜訊。查閱 17 號紀錄上的頻率。')}
       else{record=true;sfx.tone('record');ui.toast('阿舟　「聽到了嗎？是那晚的船笛。」',4.11)}
    }
    if(id==='archive'){
       if(record&&dial===852){
         s.quest.record=true;s.save();sfx.tone('pay');ui.toast('已傳到手機　·　到船上打開錄音',4.5)
       }else ui.toast('先調到正確頻率並試聽')
    }
    paint()
 }
 function power(flag){
    powered=flag;screen.material=flag?lit:off;emit(led,flag);glow.intensity=flag?.39:0;
    s.quest.power=flag||s.quest.power;s.save();if(flag)paint();sfx.tone(flag?'boot':'shut')
 }
 function enter(){
   if(!powered)power(true);
   ui.open('terminal','<div class="terminal-glass"></div><div class="term-foot">'+floorName()+'　 /　 辦公桌 <span>方向鍵選擇　·　Enter 確定　·　Esc 離開</span></div>',click);
   const slot=document.querySelector('.terminal-glass');slot.append(canvas);
   const remote=s.seat?.seat?.world;
   if(remote){
      const p=s.player.position.clone(),a=s.seat.seat.yaw;p.y+=1.616;
      const aim=p.clone();aim.x-=Math.sin(a)*.934;aim.z-=Math.cos(a)*.934;aim.y-=.169;
      s.focus={eye:p,at:aim,fov:42};
   }else s.focus={eye,at:screenPt,fov:36};
   const test=e=>{const r=canvas.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*canvas.width,y=(e.clientY-r.top)/r.height*canvas.height;
     return arrows.find(b=>x>=b.x&&y>=b.y&&x<b.x+b.w&&y<b.y+b.h)?.id||''};
   canvas.onpointermove=e=>{let v=test(e);if(over!==v){over=v;canvas.style.cursor=v?'pointer':'auto';paint()}};
   canvas.onclick=e=>{let id=test(e);if(id)click(id)};paint()
 }
 function key(k){
   if(k==='ENTER'||k==='E'){if(over)click(over);return}
   if(!k.startsWith('ARROW'))return;
   selected=(selected+arrows.length+(k==='ARROWRIGHT'||k==='ARROWDOWN'?1:-1))%arrows.length;over=arrows[selected].id;paint()
 }
 function use(){
    if(!powered){power(true);ui.toast('電腦已開啟　·　E 使用工作站');return}
    enter()
 }
 return {power,use,enter,screen,canvas,key,exitView(){s.focus=null;over=''},deskLamp,eye,at:screenPt,get powerOn(){return powered},get current(){return tab},get dial(){return dial},get status(){return {powered,lamp,tab,dial,record}}}
}