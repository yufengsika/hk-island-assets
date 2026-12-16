// The east gallery and its void are designed circulation, not a measured floor plan.
export function elementCut(name,m,p,a,b,c){
 const vert=[a,b,c];
 if(name==='WK.01.ICC.Elements.Retail'&&m==='icc_wool'&&vert.every(i=>Math.abs(Math.abs(p[i]-138.51)-13.425)<.008&&Math.abs(Math.abs(p[i+2]+2027.24)-18.225)<.008))return 'core';
 if(name==='WK.01.ICC.Elements.Floorplates'&&m==='icc_stone'&&vert.every(i=>Math.abs(Math.abs(p[i]-118.145)-54.955)<.008&&Math.abs(Math.abs(p[i+2]+2027.39)-10.91)<.008&&p[i+1]<24))return 'slab';
 // Replace one selected curtain bay, preserving upper storeys and the mullions.
 const y=1970.65+19*133.7/44;
 if(name==='WK.01.ICC.Elements.Wrap'&&['icc_pond','icc_gulf','icc_apricot'].includes(m)&&vert.every(i=>Math.abs(p[i]-173.1)<.055&&-p[i+2]>y-.01&&-p[i+2]<y+133.7/44+.01)&&Math.min(...vert.map(i=>p[i+1]))<7)return 'eastBay';
 return '';
}
export function elements(api,east=true,well=true){
 let id='WestEntry';
 const B=(m,...a)=>api.box('Elements.'+id,'mx_'+m,...a),Q=(m,...a)=>api.quad('Elements.'+id,'mx_'+m,...a),T=(m,...a)=>api.tube('Elements.'+id,'mx_'+m,...a);
 for(const a of [['p',0xe2d7c0,.08,.31],['s',0xc7cccb,.74,.26],['b',0xb99157,.74,.26],['k',0x273537,.34,.41],['w',0x975339,.08,.42],['r',0x8b342a,.4,.31],['v',0x366663,.24,.29],['g',0x9ec6cf,.07,.1,.29],['l',0xffe6bb,.13,.27,1,1.35],['o',0xd8eff8,.11,.24,1,.72]])api.material('mx_'+a[0],...a.slice(1));
 const font={A:'003960 1454',E:'69090060 0555',L:'090060',M:'0009336960',N:'00096069',T:'0969 3930',S:'691906041363615000',I:'3930',C:'691908011060',G:'6919080110606535',F:'000969 0555',1:'173930 1050',2:'09196965010060',3:'09696000 0565'};
 function word(txt,x,y,z,h,side=-1){
  const u=h/9;
  for(let i=0;i<txt.length;i++)for(const stroke of font[txt[i]].split(' ')){
   const pt=j=>[x,y+side*(9*(i-(txt.length-1)/2)+Number(stroke[j])-3)*u,z+(Number(stroke[j+1])-4.5)*u];
   for(let j=2;j<stroke.length;j+=2)T('l',pt(j-2),pt(j),h*.051,6);
  }
 }
 const F=[5.13,11.19,17.26,23.33,29.4],S=[-1,1];
 const ramp=(m,a,b,y,d,lift=0)=>{
  const p=(x,v)=>[x,v,5.005+(x-37.3)*.125/8.6+lift];
  Q(m,p(a,y-d/2),p(b,y-d/2),p(b,y+d/2),p(a,y+d/2));
 };
 ramp('p',37.3,45.9,2027.5,20.8);
 for(let i=-8;i<=8;i++)ramp('s',37.31,45.89,2027.5+i*1.2,.018,.003);
 for(const s of S){
  const y=2027.5+s*10.4;
  Q('s',[37.3,y,5.005],[45.9,y,5.13],[45.9,y,4.97],[37.3,y,4.97]);
  ramp('b',37.3,45.895,2027.5+s*1.55,.055,.006);
  for(let i=0;i<6;i++)ramp('b',37.4,45.85,2027.37+s*(.21+.043*i),.027,.009);
 }
 for(let i=0;i<3;i++)ramp('k',40.01+i*.069,40.047+i*.069,2027.5,20.45,.007);
 word('ELEMENTS',45.633,2028.93,9.52,.79);word('ICC',45.633,2022.85,9.52,.79);
 B('b',45.647,2024.28,9.52,.064,.042,1.14);
 if(east){
  id='EastGate';const z=9.12,y=1970.65+19.5*133.7/44;
  B('k',173.074,y,(z+29.4)/2,.06,133.7/44,29.4-z);
  B('s',173.1,y,z,.31,3.04,.22);B('l',173.06,y,z-.125,.3,2.64,.034);
  for(const s of S)B('b',173.11,y+s*1.37,7.125,.33,.12,3.99);
 }
 for(let f=0;f<4;f++){
  const z=F[f],d=f%2?-1:1,ex=d>0?52.47:63.07,ey=2019.05+f*5.56,run=d*(F[f+1]-z)*1.747;
  id='Lift.'+f;
  for(let k=-1;k<=1;k++)for(const s of S){
   const y=ey+1.946*k+s*.088;
   T('l',[ex,y,z+.94],[ex+run,y,F[f+1]+.94],.021,6);
   for(let i=1;i<=7;i++){
    const t=i/8,x=ex+run*t,h=z+(F[f+1]-z)*t;
    T('s',[x,y,h+.19],[x,y,h+.913],.016,6);
   }
  }
  for(const k of S){
   const y=2028.33+k*15.61;
   B('k',66.398,y,z+2.63,.091,1.08,1.52);
   word(['GF','L1','L2','L3'][f],66.318,y,z+2.68,.49);
   B('l',66.335,y,z+2.075,.025,.91,.028);
   for(let i=0;i<11;i++){
    const x=51.53+7.16*i,Y=2027.21+18.86*k,mat=['b','v','r','w','s'][(i*2+f+(k+1))%5];
    if(f>0){
     B(mat,x,Y-.551*k,z+4.79,6.91,.043,1.043);
     B('l',x,Y-.592*k,z+4.35,6.7,.047,.047);
     for(const s of S){
      B('b',x+3.34*s,Y-.19*k,z+2.123,.062,.129,4.2);
      B(mat,x+2.2*s,Y+2.87*k,z+2.1,2.33,.156,3.75);
      for(let q=0;q<3;q++)B('p',x+2.2*s,Y+2.60*k,z+1.05+.84*q,2.45,.55,.073);
     }
    }
   }
  }
  if(!east)continue;
  id='Metal.'+f;
  for(let j=0;j<3;j++){
   const y=2019.5+j*7.21;
   B('p',126.71,y,z+2.765,3.25,4.66,5.53);
   B('k',124.292,y,z+1.6,.049,.045,3.2);
   B('b',124.262,y,z+3.103,.039,3.9,.061);
   B('l',124.248,y,z+3.356,.037,.79,.075);
   for(const s of S)B('b',126.72,y+s*2.334,z+1.215,3.15,.033,.052);
  }
  B('k',124.94,2026.71,z+4.437,.31,19.08,1.63);
  word('METAL',124.72,2026.71,z+4.471,.61);
  for(const y of [2023.105,2030.315]){
   B('l',126.62,y,z+3.744,3.53,.087,.046);
   for(const s of S){T('s',[126.62+s*1.25,y,z+3.746],[126.62+s*1.25,y,z+5.58],.017,5);B('b',130.14,y+s*.923,z+.016,17.1,.039,.012)}
  }
  for(const k of S)for(let i=0;i<7;i++){
   const x=130.72+i*6,y=2027.39+k*18.92,mat=['p','w','r','v','b'][(i+2*f+k+1)%5];
   B('p',x,y+5.24*k,z+2.75,6,.248,5.50);
   B('k',x-2.958,y+2.56*k,z+2.76,.078,5.13,5.52);
   if(i===6)B('k',x+2.958,y+2.56*k,z+2.76,.078,5.13,5.52);
   B(mat,x,y,z+4.785,5.98,.41,1.53);
   B('l',x,y-.223*k,z+4.12,5.83,.055,.041);
   for(const s of S){
    const p=x+s*1.965;
    B('g',p,y,z+2.01,1.83,.044,4);
    B('b',x+s*1.02,y,z+2.01,.071,.118,4.02);
    B('p',p,y+.991*k,z+.45,1.58,.82,.90);
    B('b',p,y+.991*k,z+.931,1.61,.85,.063);
    B('g',p,y+.991*k,z+1.22,1.55,.796,.5);
    for(let t=-1;t<=1;t++)B(mat,p+t*.366,y+.994*k,z+1.098,.226,.224,.21+t*.043,.17*s);
    B(mat,p,y+4.86*k,z+2.38,1.92,.175,4.21);
   }
  }
 }
 if(!well)return;
 const n=48,X=149,Y=2027.39,p=(i,z,f=1)=>[X+9*f*Math.cos(i*Math.PI/24-.75*Math.PI),Y+7.6*f*Math.sin(i*Math.PI/24-.75*Math.PI),z];
 const corners=[[137,2016.48],[161,2016.48],[161,2038.30],[137,2038.30]];
 function outer(i,z){
   const j=Math.floor(i/12)%4,a=corners[j],b=corners[(j+1)%4],u=i%12/12;
   return [a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),z];
 }
 for(let f=1;f<=3;f++){
  id='Oculus.'+f;
  const z=F[f],h=z-.49;
  for(const [a,b] of [[63.19,137],[161,173.1]])B('p',(a+b)/2,Y,z-.245,b-a,21.82,.49);
  for(let i=0;i<n;i++){
   const j=i+1;
   Q('p',p(i,z),outer(i,z),outer(j,z),p(j,z));
   Q('p',p(j,h),outer(j,h),outer(i,h),p(i,h));
   Q('b',p(i,h),p(i,z),p(j,z),p(j,h));
   Q('g',p(i,z),p(i,z+1.125),p(j,z+1.125),p(j,z));
   T('s',p(i,z+1.132),p(j,z+1.132),.041,8);
   T('l',p(i,h+.07,.995),p(j,h+.07,.995),.027,6);
   T('s',p(i,z),p(i,z+1.12),.016,5);
  }
 }
 id='Lantern';
 for(let i=0;i<n;i++){
  const j=i+1;
  for(const [a,b] of [[1,.68],[.68,.31]]){
   const h=28.81-a*.8,H=28.81-b*.8;
   Q('o',p(i,h,a),p(j,h,a),p(j,H,b),p(i,H,b));
   T('b',p(i,h,a),p(j,h,a),.062,6);
   if(i%2===0)T('s',p(i,h,a),p(i,H,b),.038,5);
  }
  T('l',p(i,28.56,.31),p(j,28.56,.31),.056,6);
  T('b',p(i,5.133),p(j,5.133),.017,6);
  if(i%4===0)T('s',p(i,28.01),p(i,28.91),.044,6);
 }
 T('o',[X,Y,28.615],[X,Y,28.76],3.13,36);
}
