export function decode(bytes,offset,nv,ni){
 const v=new Float32Array(nv*4),bits=new Uint32Array(v.buffer);
 for(let a=0;a<4;a++){
  let cur=0,s=offset+a*nv*4;
  for(let i=0;i<nv;i++,s++){
   cur^=bytes[s]|(bytes[s+nv]<<8)|(bytes[s+nv*2]<<16)|(bytes[s+nv*3]<<24);
   bits[i*4+a]=cur;
  }
 }
 let pos=offset+v.byteLength,idx=nv<=65535?new Uint16Array(ni):new Uint32Array(ni),prev=0;
 for(let i=0;i<ni;i++){
  let u=0,k=0,w;
  do{w=bytes[pos++];u|=(w&127)<<k;k+=7;if(k>35)throw Error('index too large')}while(w&128);
  prev+=(u>>>1)^-(u&1);if(prev<0||prev>=nv)throw Error('invalid vertex index');idx[i]=prev;
 }
 if(pos>bytes.length)throw Error('short model packet');
 return [v,idx,pos]
}
