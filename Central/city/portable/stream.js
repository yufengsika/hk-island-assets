import {gunzipSync} from 'fflate';
const url=new URL(location.href);let total=0,loaded=0,units=0,state=0;
const progress=(value,label)=>{const bar=document.getElementById('netbar'),hint=document.getElementById('phase');if(!bar||!hint||state===2)return;
    bar.value=Math.max(value,bar.value);hint.textContent=label};
export function phase(value,label){state=value>.8?1:0;progress(value,label)}
function note(n){loaded+=n;if(state||!total)return;progress(Math.min(.8,.02+.78*loaded/total), '載入中環　'+(loaded/1e6).toFixed(1)+' / '+(total/1e6).toFixed(1)+' MB')}
export async function file(key,compressed=true){
 let last;
 for(let attempt=0;attempt<3;attempt++){
  const ctrl=new AbortController();let timer;const set=()=>{clearTimeout(timer);timer=setTimeout(()=>ctrl.abort(),12000)};
  let size=0;
  try{
   set();let r=await fetch('lite/'+key+(attempt?'?try='+attempt:''),{signal:ctrl.signal,cache:attempt?'reload':'default'});
   if(!r.ok)throw Error(String(r.status));
   const reader=r.body.getReader(),arr=[];
   for(;;){const {done,value}=await reader.read();if(done)break;arr.push(value);size+=value.length;note(value.length);set()}
   clearTimeout(timer);let buf=new Uint8Array(size),i=0;for(let a of arr){buf.set(a,i);i+=a.length}
   if(compressed&&buf[0]===31&&buf[1]===139)buf=gunzipSync(buf);
   units++;return buf.byteOffset||buf.byteLength!==buf.buffer.byteLength?buf.slice().buffer:buf.buffer;
  }catch(e){clearTimeout(timer);last=e;loaded=Math.max(0,loaded-size);if(attempt<2)progress(.035,'重新連接　·　'+key)}
 }
 throw Error(key+' · '+(last?.message||'連線已中斷'))
}
export async function survey(){
 const obj=JSON.parse(new TextDecoder().decode(await file('city.json.gz')));total=obj.transfer;
 return obj
}
