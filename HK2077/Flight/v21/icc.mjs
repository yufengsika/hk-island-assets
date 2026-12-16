// Reinstate re-entrant baffles on the actual icc.py ring, keep the existing tower and its 490 mPD crown.
export function icc(api){
 const A=[[141,2030],[109,2059],[103,2060],[101,2056],[98,2060],[90,2058],[63,2028],[62,2021],[66,2018],[62,2015],[64,2009],[95,1981],[102,1980],[104,1984],[107,1980],[115,1982],[141,2011],[143,2019],[138,2022],[143,2025]];
 const Z=[29.4,56,120,245,408,490],S=[1,.994,.973,.952,.947,.944];
 function scale(z){let k=1;while(k<5&&Z[k]<z)k++;return S[k-1]+(S[k]-S[k-1])*(z-Z[k-1])/(Z[k]-Z[k-1])}
 const M='icc2_satin',G='icc2_graphite',L='icc2_light',F='icc2_laminate',C='icc2_cut';
 api.material(M,0xaabcd0,.66,.29);api.material(G,0x2b4050,.36,.41);api.material(L,0xffdeb1,.08,.32,1,.68);api.material(F,0x8caeba,.11,.16,.46);api.material(C,0x6c8895,.51,.31);
 for(let i=0;i<20;i++){
  const [x,y]=A[i],[u,v]=A[(i+1)%20],dx=u-x,dy=v-y,d=Math.hypot(dx,dy),h=i%5;
  const p=(t,z,e)=>[102.3+(x-102.3+dx*t)*scale(z)+dy/d*e,2019.9+(y-2019.9+dy*t)*scale(z)-dx/d*e,z];
  let id='WK.01.ICC.Detail.'+i+'.';
  const q=(k,m,...pts)=>api.quad(id+k,m,...pts);
  function band(k,m,l,r,a,b,e,f=e){q(k,m,p(l,a,e),p(r,a,e),p(r,b,f),p(l,b,f))}
  if(h){
   const outer=h===1||h===4,n=Math.round(d/1.5),eps=.026/d;
   for(let j=1;j<n;j++)for(let t=1;t<6;t++){
    let a=Math.max(43,Z[t-1]),b=Math.min(479,Z[t]),s=j/n;
    band('Corner',M,s-eps,s+eps,a,b,.091);
    q('Corner',G,p(s-eps,a,.037),p(s-eps,a,.091),p(s-eps,b,.091),p(s-eps,b,.037));
   }
   for(let f=0;f<104;f++){
    let z=f<84?43+f*353/84:396+(f-84)*83/20;
    if(outer){
     band('Sill',G,0,1,z+.663,z+.82,.086);
     band('Sill',M,0,1,z+.811,z+.864,.132,.079);
     band('Sill',C,0,1,z+.017,z+.084,.134,.166);
    }else{
     band('Reveal',C,.035,.965,z+.57,z+.684,.109,.069);
     band('Reveal',G,.035,.965,z+.684,z+.684,.069,.035);
    }
   }
  }else{
   for(let [a,b] of [[43+17*353/84,43+19*353/84],[43+38*353/84,43+40*353/84],[43+60*353/84,43+62*353/84],[43+82*353/84,400.15],[470.7,479]]){
    band('Plant',C,0,1,a+.04,a+.24,.399,.361);
    band('Plant',M,0,1,b-.155,b-.059,.338,.387);
   }
   for(let j=0;j<3;j++)for(let k=0;k<5;k++){
    const z=479+j*3.48;band('Crown',k===4?M:C,0,1,z+.38+k*.166,z+.471+k*.166,.28,.184);
   }
  }
  if(i!==5&&i!==15)continue;
  const roof=(j,k,dz=0)=>{let s=(j-8)/8,t=k/12;return p(.5+s*(.326-.048*t),41.05+11.25*(1-t)**2.13+.46*(1-s*s)*t+dz,.35+(i===5?12:14)*(1-Math.cos(t*Math.PI/2))-.73*s*s*t*t)};
  const line=(m,a,b,r)=>api.tube(id+'Canopy',m,a,b,r,6);
  for(let j=0;j<=16;j++){
   for(let k=0;k<12;k++){
    if(j<16){
     q('Sail',F,roof(j,k+1),roof(j+1,k+1),roof(j+1,k),roof(j,k));
     if(k%2===0)line(C,roof(j,k+1,-.082),roof(j+1,k+1,-.082),.055);
    }
    let r=j%4===0?.184:.051;
    line(M,roof(j,k,-r),roof(j,k+1,-r),r);
    if((!j||j===16)&&k>=6)line(L,roof(j,k,-.37),roof(j,k+1,-.37),.022);
   }
   if(j<16){
    q('Edge',M,roof(j,12,-.47),roof(j+1,12,-.47),roof(j+1,12),roof(j,12));
    line(G,roof(j,12,-.38),roof(j+1,12,-.38),.093);
   }
  }
  for(const j of [0,4,8,12,16])line(C,p(.5+(j-8)*.038,39.2,0),roof(j,9,-.21),.139);
 }
}
