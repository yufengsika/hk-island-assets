// +x along the retail frontage, +y up, +z out to Man Cheung Street.
// Only the static threshold is exchanged. The original cabin, sensors,
// sliding leaves, jamb clearance, navmesh and internal lobby remain live.
export function thresholdGeometry() {
  const opaque={xyz:[],nor:[],kind:[],index:[]};
  const clear={xyz:[],nor:[],kind:[],index:[]};
  const stone=1, nickel=2, joint=3, brass=4, soffit=5, lamp=6, glazing=7, sign=8, rib=9, lintel=10, base=11;
  const pitch=2.165;
  function quad(k,a,b,c,d){
    const g=k===glazing?clear:opaque;
    const e=b.map((u,i)=>u-a[i]),f=c.map((u,i)=>u-a[i]);
    const n=e.map((_,i)=>e[(i+1)%3]*f[(i+2)%3]-e[(i+2)%3]*f[(i+1)%3]);
    const q=Math.hypot(...n);
    if(!(q>1e-10))throw Error('Degenerate entrance face');
    const u=n.map(v=>v/q),j=g.kind.length;
    for(const v of [a,b,c,d]){g.xyz.push(...v);g.nor.push(...u);g.kind.push(k);}
    g.index.push(j,j+1,j+2);
    if(d.some((v,i)=>v!==c[i]))g.index.push(j,j+2,j+3);
  }
  function front(k,x,y,z,w,h){
    quad(k,[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]);
  }
  function rail(k,x,y,z,w,h,t,closed=true){
    const a=x-w/2,b=x+w/2,c=y-h/2,d=y+h/2,l=z-t/2,r=z+t/2;
    front(k,x,y,r,w,h);
    quad(k,[a,c,l],[a,c,r],[a,d,r],[a,d,l]);
    quad(k,[b,c,r],[b,c,l],[b,d,l],[b,d,r]);
    quad(k,[a,d,r],[b,d,r],[b,d,l],[a,d,l]);
    quad(k,[a,c,l],[b,c,l],[b,c,r],[a,c,r]);
    if(closed)quad(k,[b,c,l],[a,c,l],[a,d,l],[b,d,l]);
  }
  function post(x,y0,y1,w,z,d,bevel){
    const a=x-w*.5,b=x+w*.5,c=z+d,r=bevel;
    const p=[[a,z],[a,c-r],[a+r*.293,c-r*.293],[a+r,c],[b-r,c],
      [b-r*.293,c-r*.293],[b,c-r],[b,z]];
    for(let i=0;i<p.length;i++){
      const [u,v]=p[i],[s,t]=p[(i+1)%p.length];
      quad(nickel,[u,y0,v],[s,y0,t],[s,y1,t],[u,y1,v]);
    }
  }
  function trim(x,lo,hi,z,w){
    const mid=(lo+hi)*.5;
    rail(joint,x,mid,z-.039,w,hi-lo,.131,false);
    rail(rib,x,mid,z+.039,w,hi-lo-.022,.079,false);
    front(nickel,x,hi-.012,z+.081,w,.012);
    front(brass,x,lo+.012,z+.081,w,.009);
  }
  function spot(x,z,rad){
    const sides=12,low=4.19;
    // A shallow cone with a dark bezel and a separate recessed emitter.
    for(let i=0;i<sides;i++){
      const at=(r,h,seg)=>[x+r*rad*Math.cos(seg*Math.PI*2/sides),low+h,z+r*rad*Math.sin(seg*Math.PI*2/sides)];
      quad(joint,at(1.5,.038,i),at(1.5,.038,i+1),at(1.15,.002,i+1),at(1.15,.002,i));
      quad(brass,at(1.15,.002,i),at(1.15,.002,i+1),at(.92,.004,i+1),at(.92,.004,i));
      quad(lamp,at(.92,.004,i),at(.92,.004,i+1),at(0,.004,i+1),at(0,.004,i));
    }
  }
  // Shared bay widths from Central/city/src/interior.py::foyer.
  for(const s of [-1,1]){
    for(let i=0;i<5;i++){
      const m=s*(1.399+(i+.5)*pitch),w=pitch-.004;
      const panel=i===0||i===3;
      rail(base,m,.065,.032,w,.13,.127);
      front(stone,m,.471,.03,w,.704);
      if(panel)front(stone,m,1.74,.031,w,1.88);
      else {
        front(glazing,m,1.748,.007,w-.015,1.802);
        for(const dx of [-1,1])front(joint,m+dx*(w/2-.132),1.747,.086,.036,1.84);
      }
      front(stone,m,3.444,.03,w,1.61);
      for(const y of [.854,2.648])trim(m,y-.066,y+.066,.106,w);
      if(panel)front(joint,m,1.719,.034,w,.009);
      for(let j=0;j<2;j++){
        const lo=4.43+2.553*j;
        front(glazing,m,lo+1.264,.016,w,2.546);
        trim(m,lo-.053,lo+.053,.038,w);
        if(j===1)front(lintel,m,9.327,.073,w,.475);
      }
      if(i===1||i===3){
        for(const y of [5.001,6.519,7.813,8.906])front(nickel,m,y,.035,w,.025);
      }
      for(const z of [.61,3.816])spot(m,z,.076);
    }
    for(let j=0;j<=5;j++){
      const x=(j===0?1.536:1.399+j*pitch)*s;
      const narrow=j===2;
      post(x,.003,4.224,narrow?.074:.265,-.042,narrow?.202:.374,narrow?.008:.031);
      post(x,4.426,9.59,narrow?.079:.174,-.043,narrow?.186:.299,.014);
      if(!narrow) {
        rail(joint,x,.069,.159,.271,.132,.384);
        front(brass,x,.142,.354,.273,.013);
        for(const h of [2.031,3.996])front(joint,x,h,.335,.226,.006);
        front(brass,x+s*.091,2.166,.335,.003,3.984);
      }
    }
  }
  // No static glass across the working sliding leaves (1.399 m half opening).
  front(glazing,0,3.776,.006,2.806,1.016);
  for(const x of [-.697,.697]){
    front(glazing,x,6.994,.012,1.394,5.155);
    rail(nickel,x-.697,6.994,.076,.061,5.146,.179);
  }
  for(const h of [4.479,6.957,9.478])rail(nickel,0,h,.084,2.831,.091,.198);
  rail(joint,0,3.52,.393,5.398,.682,.339);
  for(const h of [3.193,3.845]){
    rail(brass,0,h,.564,5.421,.032,.035,false);
    front(nickel,0,h+.009,.585,5.419,.006);
  }
  front(sign,0,3.518,.568,5.383,.611);
  for(const z of [1.517,3.817])for(const x of [-.644,.644])spot(x,z,.074);
  // Split spandrel and waterproof lip. The canopy follows the existing 5.47 m projection.
  rail(soffit,0,4.332,2.744,22.746,.204,5.486);
  for(let i=-7;i<=7;i++){
    const p=i*1.622;
    rail(rib,p,4.196,2.78,.081,.113,5.352,false);
    if(i%2===0) {
      const a=4.461,b=6.395,c=5.166,d=.111;
      const t=.021;
      quad(nickel,[p-t,a,c],[p+t,a,c],[p+t,b,d],[p-t,b,d]);
      quad(nickel,[p,a-t,c],[p,a+t,c],[p,b+t,d],[p,b-t,d]);
    }
  }
  for(const u of [-1,1]){
    rail(nickel,u*11.361,4.307,2.72,.095,.244,5.53);
    rail(soffit,u*11.799,4.336,.684,.781,.215,1.367);
  }
  for(const [h,t,z,k] of [[4.286,.202,5.472,rib],[4.185,.031,5.518,nickel],[4.392,.038,5.532,nickel],[4.224,.011,5.548,brass]])
    rail(k,0,h,z,22.831,t,.061);
  // Two quiet, non-emissive upper returns leave office glazing exposed.
  for(const h of [6.967,9.502]){
    rail(soffit,0,h,1.13,24.458,.111,2.261);
    rail(rib,0,h,2.27,24.478,.148,.056);
    rail(nickel,0,h+.076,2.315,24.495,.022,.053);
    for(let i=-5;i<=5;i++)rail(nickel,i*pitch,h-.097,1.13,.061,.09,2.259);
  }
  for(const g of [opaque,clear]){
    if(g.xyz.length!==g.nor.length||g.xyz.length!==3*g.kind.length||!g.xyz.every(Number.isFinite))throw Error('Entry vertex data');
  }
  return {opaque,clear};
}
