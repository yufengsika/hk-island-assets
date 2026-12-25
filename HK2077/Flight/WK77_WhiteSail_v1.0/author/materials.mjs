// Deterministic, seamless architectural material maps. No supplied artwork
// is sampled. All optical channels are authored in the local metre grid.
import {deflateSync,crc32} from 'node:zlib'
import {mkdirSync,writeFileSync} from 'node:fs'
const base=new URL('../baked/',import.meta.url)
mkdirSync(base,{recursive:true})
function u32(n){const b=Buffer.alloc(4);b.writeUInt32BE(n>>>0,0);return b}
function chunk(name,buf){
 const body=Buffer.concat([Buffer.from(name),buf])
 return Buffer.concat([u32(buf.length),body,u32(crc32(body))])
}
function png(name,w,h,buf){
 const ihdr=Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])
 const lines=Buffer.alloc(h*(3*w+1))
 for(let y=0;y<h;y++){
   let row=y*3*w,head=y*(3*w+1);lines[head]=1
   for(let j=0;j<3*w;j++)lines[head+1+j]=buf[row+j]-(j>=3?buf[row+j-3]:0)
 }
 writeFileSync(new URL(name+'_v1.0.png',base),Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',ihdr),chunk('IDAT',deflateSync(lines,{level:8})),chunk('IEND',Buffer.alloc(0))]))
}
const {abs,floor,cos,sin,pow,sqrt,min,max,PI,round,exp,hypot}=Math
const clamp=(x,a=0,b=1)=>min(b,max(a,x)),frac=x=>x-floor(x)
function rand(a,b=0,c=0){
 let x=Math.imul(a,73856093)^Math.imul(b,19349663)^Math.imul(c,83492791)
 x=Math.imul(x^(x>>>16),0x7feb352d)
 x=Math.imul(x^(x>>>15),0x846ca68b)
 return ((x^(x>>>16))>>>0)/4294967296
}
function paint(name,w,h,normalPower,metallic,emission,shade){
 const C=Buffer.alloc(w*h*3),E=Buffer.alloc(w*h*3),R=Buffer.alloc(w*h*3),N=Buffer.alloc(w*h*3),H=new Float32Array(w*h)
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const t=(h-1-j)*w+i,k=t*3
  let [r,g,b,a,l=0,le=l,lr=l,height=0]=shade((i+.5)/w,(j+.5)/h,i,j)
  C[k]=clamp(round(r),0,255);C[k+1]=clamp(round(g),0,255);C[k+2]=clamp(round(b),0,255)
  E[k]=clamp(round(l),0,255);E[k+1]=clamp(round(le),0,255);E[k+2]=clamp(round(lr),0,255)
  R[k]=R[k+1]=R[k+2]=clamp(round(255*a),0,255);H[t]=height
 }
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const t=j*w+i,k=t*3
  const dx=(H[j*w+(i+w-1)%w]-H[j*w+(i+1)%w])*normalPower
  const dy=(H[((j+1)%h)*w+i]-H[((j+h-1)%h)*w+i])*normalPower
  const f=127/sqrt(1+dx*dx+dy*dy)
  N[k]=round(128+dx*f);N[k+1]=round(128+dy*f);N[k+2]=round(128+f)
 }
 png(name+'_BaseColor',w,h,C);png(name+'_Roughness',w,h,R);png(name+'_Normal',w,h,N)
 if(emission)png(name+'_Emissive',w,h,E)
}
// One period is 24 mullion bays by 12 storeys (116.4m × 111m).
// The two-layer vision band includes different partitions, ceiling lights,
// chair and table silhouettes, sunshades, hardware, and opaque spandrels.
function curtain(terminal){
 const w=2048,h=2048
 paint(terminal?'terminal':'office',w,h,.45,.34,true,(u,v,i,j)=>{
   let x=u*24,y=v*12,ix=floor(x),iy=floor(y),s=frac(x),t=frac(y)
   const block=floor((ix+(iy%3))/3),a=rand(ix,iy,5),seed=rand(block,iy,11),per=rand(ix,iy,2)
   const X=min(s,1-s),Y=min(t,1-t),weather=rand(ix,iy,16)
   let glint=(cos(u*PI*10+sin(v*PI*6))*.55+sin(v*PI*4+u*PI*20)*.32+.17)*3
   let d=glint+weather*9+rand(i,j)*1.2
   let live=terminal?.38+.55*a:(seed>.665&&a>.19?.51+a*.44:seed>.34&&per>.84?.36:0)
   let strip=terminal?.047:.104
   let hgt=.006*sin(s*PI)*sin(t*PI)*weather
   if(X<.027||t<.019||t>.987||abs(t-.521)<.008&&a<.59){
     let shine=X<.009&&s<.5?13:0
     return [19+shine,23+shine,30+shine,.29,0,0,0,.69]
   }
   if(t<strip||t>.926){
     let k=(t<.04?0:t<.06?5:2)+weather*3
     let halo=terminal&&t>.947&&t<.967?190:4
     return [23+k,30+k,41+k,.21,halo,halo*.68,halo*.34,.04]
   }
   let lit=live*(.18+.13*sin(PI*t)+.68*pow(t,2.3))
   if(t>.70){
     let c=(t-.7)*4.42
     lit=live*(.52+.25*c)
     let off=frac((.75+c)*3+.315*seed)
     let lamp=off>.72&&abs(s-.48)<.43-c*.1
     if(lamp)lit+=live*1.17
     if(c>.94||X<.065)lit*=.43
   }
   if(!terminal&&per>.72&&t>max(.26,.97-(per-.70)*2.89)){
     lit*=.58+.19*cos(t*180);d+=6
   }
   if(a<.58&&(s<.07+.16*a||s>.986-.064*a))lit*=.14
   const q=floor(s*4),cut=rand(ix+q*51,iy,9)
   if(t<.265+cut*.11&&cut<.62&&frac(s*4)<.9)lit*=.24
   if(t>.25&&t<.282&&a>.51&&abs(s-.445)<.42)lit*=.24
   if(t>.284&&t<.39&&cut>.74&&abs(frac(s*4)-.55)<.34)lit*=.05
   if(cut>.625&&cut<.87&&t<.557&&abs(frac(s*4)-.46)<.02+.13*(.557-t))lit*=.1
   if(terminal&&s>.82&&a<.32&&t<.747)lit*=.14
   if(terminal&&t>.185&&t<.205)lit+=.36
   // Glass fins rhythmically interrupt the window ribbons. The lower sub-bays
   // contain partition walls and furniture behind the primary skin.
   const sx=frac(s*3),sy=frac(t*2),uprow=floor(t*2),bay=ix*3+floor(s*3)
   const on=rand(bay,iy*2+uprow,106),cutoff=rand(bay,iy+uprow,226)
   if(!terminal){
     if(!uprow&&cutoff>.37&&on>.32) lit+=on*.25
     if(per>.7&&cutoff<.38)lit*=.33
     if(sy>.72&&sy<.78&&abs(sx-.46)<.31&&lit>.05)lit+=.58
     if(sy<.13)lit*=.2
     if(abs(t-.5)<.017)lit*=.18
   }else{
     if(t<.41&&on>.45&&sy<.64)lit*=.71
     if(sy>.56&&sy<.60&&on>.28)lit+=.46
   }
   if(sx<.035||sx>.976){lit*=.13;d-=6.5;hgt+=.19}
   if(on<.38&&sx<.35&&sy>.18&&sy<.45)lit*=.27
   if(sy>.21&&sy<.27&&on>.67&&abs(sx-.44)<.21)lit+=.084
   if(sy<.19&&t>.52)lit*=.4
   if(sx>.95&&on>.2)lit*=.27
   lit*=clamp((X-.024)*13)*clamp((t-strip)*17+.22)
   let warm=seed>.93&&!terminal?.32:1
   let temp=1-per*.12
   let base=terminal?27:19
   let amb=clamp(lit*3,0,1)
   let cool=live>0?0:weather>0.83?.08:.015
   let rad=clamp(sqrt(lit)*193+cool*100,0,255)
   let k2=sqrt(lit)
   return [base+d+45*amb,base+(terminal?3:12)+d+24*amb,base+(terminal?5:28)+d+12*amb,
     .168+per*.058,rad,rad*(1-.235*warm)*temp,rad*(1.02-.58*warm)*temp,hgt+.006*(s*2-1)]
 })
}
curtain(false);curtain(true)
function metal(name,base,micro,rough,modules){
 paint(name,512,512,.35,.68,false,(u,v,i,j)=>{
  const x=u*modules,y=v*modules
  const X=frac(x),Y=frac(y),a=rand(floor(x),floor(y),79)
  const d=min(X,Y,1-X,1-Y),bound=modules>1&&d<.0042,lip=modules>1&&d<.009
  const sheet=(a-.48)*7.5
  const grain=micro*(.38*rand(i,j)+.57*rand(floor(i/19),j)-.5)
  let f=sheet+grain+1.7*sin(PI*2*v)*cos(PI*4*u)
  if(bound)f-=52
  else if(lip)f+=12
  let r=rough+grain*.003+(bound?.066:0)
  return [base[0]+f,base[1]+f,base[2]+f,r,0,0,0,(bound?-.18:0)+grain*.0028+sheet*.004]
 })
}
metal('pearl',[225,229,233],3,.245,4)
metal('aluminium',[167,174,186],5,.292,3)
metal('graphite',[39,44,53],5,.36,3)
metal('titanium',[154,163,173],6,.28,2)
metal('steel',[82,95,111],7,.288,1)
metal('bronze',[156,100,63],5,.33,1)
metal('red',[184,21,35],4,.26,1)
metal('slate',[63,66,69],11,.52,4)
console.log('Two curtain walls and eight surface treatments generated')
