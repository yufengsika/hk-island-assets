export function createReducer(mode,stats) {
  const reduce=mode==='full';
  const close=(a,b,t=.0012)=>Math.abs(a-b)<t;
  const cube=[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7];
  const layers=['none','stone','metal','paving','glazing','finance','manCheung','quayside','drains','transoms','registers'];
  function finish(t,d) {
    const [rough,metal,emit,cls]=t.props;
    if (emit||t.b==='sea'||cls>=19) return t;
    let k=0;
    if (cls===3&&t.id==='ThinGlass') k=12;
    else if (d.key==='F1'&&cls===1&&t.id==='BlueBand') k=11;
    else if (cls===6) k=3;
    else if (cls===8||cls===17||/^(?:MC_Ceramic|CP (?:sill|salt|pearl tile|granite))$/.test(t.id)) k=1;
    else if (cls===13||cls===15||cls===5) k=4;
    else if (cls===0&&(metal>=105||/^(?:MC_Shade|MC_Fold|CP joints|HN_Baffle|CQP_Rim)$/.test(t.id))) k=2;
    return k?{...t,props:[rough,metal,emit,cls+20*k]}:t;
  }
  return function cook(pack,d,v,ix,ti,src) {
    if (mode==='base'||d.rig||d.native||d.blenderOnly||!ti.length) return;
    const name=d.name||'', ids=src.map(t=>t.id);
    const strip=/^F[12] · Transom and spandrel bands$/.test(name);
    const vent=/^CE \| F[12] \| surveyed bay returns$/.test(name);
    const finance=name.startsWith('Finance St · ')&&ids.includes('HN_Baffle');
    const man=name.includes('return ventilation and fritted end walls')&&ids.includes('MC_Ink');
    const quay=ids.includes('CQP_Hague')&&ids.includes('CQP_Zinc');
    const drain=name.includes('tidal platform')&&ids.includes('CP joints');
    const canReduce=reduce&&(strip||vent||finance||man||quay||drain);
    const local=canReduce||['central','facades','avenue','ifc_mall','one_inside','two_office','interior','roads','pier_links','footbridges','exchange_inside','jardine_inside'].includes(pack)
      ||ids.some(id=>/^(?:HN_|MC_|CQP_|CP |IFC|FM_|P7White|ThinGlass)/.test(id));
    if (!local) return;
    const tags=src.map(t=>finish(t,d));
    const book=stats.packs[pack]??={source:0,output:0,objects:0};
    book.objects++;book.source+=ti.length;book.output+=ti.length;
    if (!canReduce) return {v,ix,ti,tags};
    const pick=i=>ids[ti[i]], node=(i,j=0)=>ix[i*3+j];
    const point=a=>[v[3*a],v[3*a+1],v[3*a+2]];
    const z=(i,j=0)=>v[3*node(i,j)+2];
    const distance=(a,b)=>Math.hypot(v[3*a]-v[3*b],v[3*a+1]-v[3*b+1],v[3*a+2]-v[3*b+2]);
    const quad=(i,id)=>i+1<ti.length&&pick(i)===id&&pick(i+1)===id&&
      node(i)===node(i,3)&&node(i,2)===node(i,4);
    function tower(i,kind) {
      const band=kind===9, length=band?4:10;
      if(i+length>ti.length||!quad(i,band?'Transom':'CE_Vent'))return false;
      const base=z(i),h=z(i,2)-base;
      if(!(band?h>.62&&h<.68:h>3.18&&h<3.4)||!close(z(i,1),base)||!close(z(i,5),base+h))return false;
      for(let q=0;q<(band?1:4);q++) {
        const j=i+2+q*2, bottom=base+(band?h-.087:.15+q*(h-.31)/4);
        if (!quad(j,band?'Clad':'CE_Metal')||!close(z(j),bottom)||!close(z(j,1),bottom)
          ||!close(z(j,2)-z(j),band?.10:.104)||!close(z(j,5),z(j,2)))return false;
        for(let k=0;k<2;k++) {
          const a=point(node(i,k)), b=point(node(i,k===0?5:2)), c=point(node(j,k));
          const f=(bottom-base)/h;
          if(Math.hypot(a[0]+(b[0]-a[0])*f-c[0],a[1]+(b[1]-a[1])*f-c[1])>(band?.125:.045))return false;
        }
      }
      return true;
    }
    // Unmodified meshkit boxes only. A cut, portal or deformed row must stay intact.
    function boxes(i,id,n,depth,height,roll,step,flat) {
      if(i+n*12>ti.length)return;
      let width,delta;
      const a=node(i), p=point(a);
      for(let r=0;r<n;r++) {
        const j=i+12*r,b=node(j);
        if(pick(j)!==id||!close(distance(b+1,b+2),depth)||!close(distance(b,b+4),height)
          ||!close(v[3*b+11]-v[3*b+2],Math.sin(roll)*depth))return;
        if(!r) {
          width=distance(b,b+1);
          if (flat?!close(width,.27):width<.44) return;
          delta=flat?[(v[3*b+9]-p[0])/.023*.06,(v[3*b+10]-p[1])/.023*.06,0]:[0,0,z(j+12)-z(j)];
          if(!flat&&(step?!close(delta[2],step):delta[2]<.27||delta[2]>.31))return;
        }
        for(let l=0;l<36;l++)if(node(j,l)!==b+cube[l]||pick(j+Math.floor(l/3))!==id)return;
        for(let l=0;l<24;l++)if(!close(v[3*b+l],v[3*a+l]+delta[l%3]*r,.0025))return;
      }
      return delta;
    }
    function folded(i) {
      if(i+36>ti.length)return;
      const pitch=z(i+4)-z(i);
      if(pitch<.14||pitch>.78)return;
      for(let j=0;j<9;j++){
        const q=i+j*4, id=j%2?'CQP_Zinc':'CQP_Shell';
        if(!quad(q,id)||!quad(q+2,id)||!close(z(q)-z(q,2),.079)||!close(z(q+2)-z(q+2,2),.022)
          ||!close(distance(node(q,5),node(q+2)),0)||!close(distance(node(q,2),node(q+2,1)),0))return;
        for(const l of [0,1,2,5,8,11])for(let k=0;k<3;k++)
          if(!close(v[node(q,l)*3+k],v[node(i,l)*3+k]+(k===2?j*pitch:0)))return;
      }
      return [0,0,pitch];
    }
    let out,mat,count=0,start=0;
    const add=[],index=new Map(),upper=new Set();
    function retain(end) {
      const n=end-start;
      if(n>0){out.set(ix.subarray(start*3,end*3),count*3);mat.set(ti.subarray(start,end),count);count+=n;}
      start=end;
    }
    function replace(i,n,keep,k,repeat,corners) {
      if(!out){out=new Uint32Array(ix.length);mat=new Uint16Array(ti.length);}
      retain(i+keep);
      const [a,b,c,d0]=corners;
      upper.add(3*c);upper.add(3*d0);
      const key=k+':'+repeat;
      if(!index.has(key)) {
        const t=src[ti[i]];
        index.set(key,tags.length);
        tags.push({...t,b:'wall',alpha:255,upper,props:[t.props[0],t.props[1],repeat,k*20]});
      }
      out.set([a,b,c,a,c,d0],3*count);mat[count]=mat[count+1]=index.get(key);
      count+=2;start=i+n-keep;retain(i+n);
      const item=stats.groups[layers[k]]??={runs:0,before:0,after:0};
      item.runs++;item.before+=n;item.after+=2*keep+2;
    }
    for(let i=0;i<ti.length;) {
      const id=pick(i);
      if((strip&&id==='Transom'&&tower(i,9))||(vent&&id==='CE_Vent'&&tower(i,10))) {
        const n=strip?4:10;
        replace(i,n,0,strip?9:10,1,[0,1,2,5].map(j=>node(i,j)));i+=n;continue;
      }
      let delta,k,n,keep,ends;
      if(finance&&id==='HN_Pelmet'&&(delta=boxes(i,id,21,.162,.109,-.51,.197,false))) {
        k=5;n=252;keep=12;ends=[node(i)+6,node(i)+7];
      } else if(man&&id==='MC_Fold'&&(delta=boxes(i,id,14,.218,.156,-.351,0,false))) {
        k=6;n=168;keep=12;ends=[node(i),node(i)+1];
      } else if(quay&&id==='CQP_Shell'&&(delta=folded(i))) {
        k=7;n=36;keep=4;ends=[node(i+2,5),node(i+2,2)];
      } else if(drain&&id==='CP anode'&&i>=12&&pick(i-1)==='CP joints'&&(delta=boxes(i,id,11,.023,.012,0,.06,true))) {
        k=8;n=132;keep=0;ends=[node(i)+4,node(i)+5];
      }
      if(k) {
        // Project the middle onto the front plane. Retain two physical end caps.
        const r=k===8?11:n/keep-2;
        const a=point(ends[0]),b=point(ends[1]);
        if(k===7){a[2]=b[2]=z(i)-.05;}
        else if(k!==8){a[2]=b[2]=(z(i)+v[3*(node(i)+6)+2])*.5;}
        else {
          for(let l=0;l<2;l++){a[l]+=delta[l]*.023/.12;b[l]+=delta[l]*.023/.12;}
        }
        const low=k===8?-.5:.5, prev=v.length/3+add.length/3;
        for(const [pt,t] of [[a,low],[b,low],[b,low+r],[a,low+r]])
          for(let l=0;l<3;l++)add.push(pt[l]+t*delta[l]);
        replace(i,n,keep,k,r,[prev,prev+1,prev+2,prev+3]);i+=n;
      } else i++;
    }
    if(!out)return {v,ix,ti,tags};
    retain(ti.length);
    if(add.length){const vv=new Float32Array(v.length+add.length);vv.set(v);vv.set(add,v.length);v=vv;}
    book.output-=ti.length-count;
    return {v,ix:out.subarray(0,count*3),ti:mat.subarray(0,count),tags};
  };
}
