export function bake(size=88) {
  // Four seamless material tiles in metres. The last six profiles are
  // invariant along the blade, so store only the vertical scan line.
  const data = new Uint8Array(4*(4*size*size+6*size));
  const clamp = x=>Math.max(0,Math.min(1,x));
  const fract = x=>x-Math.floor(x);
  const smooth = x=>(x=clamp(x), x*x*(3-2*x));
  const byte = x=>Math.round(255*clamp(x));
  const hash = (x,y)=> {
    let z=Math.imul(x+53,0x632be59b)^Math.imul(y+71,0x85157af5);
    z=Math.imul(z^(z>>>16),0x7feb352d);
    z=Math.imul(z^(z>>>15),0x846ca68b);
    return ((z^(z>>>16))>>>0)/4294967296;
  };
  function noise(u,v,w,h) {
    const x=fract(u)*w, y=fract(v)*h, a=Math.floor(x), b=Math.floor(y);
    const X=(a+1)%w,Y=(b+1)%h,f=smooth(x-a),g=smooth(y-b);
    return (1-g)*((1-f)*hash(a,b)+f*hash(X,b))+g*((1-f)*hash(a,Y)+f*hash(X,Y))-.5;
  }
  // Tile width and height. Profiles reference harbour_returns, frontage,
  // quayside_piers, public_piers, buildings and central_elevations.
  const dims=[[1.28,.64],[.43,.21],[1.16,1.16],[1.37,1.83],
              [1,.197],[1,.286],[1,.338],[1,.060],[1,.6545],[1,3.3672]];
  function point(k,u,v) {
    const [w,h]=dims[k], r=hash(Math.floor(u*size),Math.floor(v*size))-.5;
    if (k===0 || k===2) {
      const stone=k===0, uu=stone?u:fract(2*u), vv=stone?v:fract(2*v);
      const edge=Math.min(Math.min(uu,1-uu)*(stone?w:w/2),Math.min(vv,1-vv)*(stone?h:h/2));
      const n=noise(u,v,4,4)*.64+noise(u,v,17,14)*.36;
      const pore=smooth((r-.36)*8)*smooth((n+.12)*4);
      const bevel=smooth((edge-.002+r*.003)/.013);
      const vein=smooth((.057-Math.abs(n+.035*Math.sin(18.849556*u)))/.05);
      return [(.007*bevel+.00065*n+.00072*r-.00081*pore+.00021*vein)*(stone?1:1.3),
        .45+.29*(1-bevel)+.29*n+.19*r+.17*pore,
        (.91+.14*n+.13*r-.11*pore+.035*vein)*(.63+.37*bevel)];
    }
    if (k===1) {
      const brush=noise(u,v,3,size)+.44*noise(u,v,11,47), satin=noise(u,v,6,6);
      return [.00032*brush+.000096*r,.39+brush*.39+.11*satin,.92+.13*brush+.06*satin];
    }
    if (k===3) {
      const streak=noise(u,v,56,3), ripple=noise(u,v,4,3);
      const salt=smooth((streak-.195)*7)*(.52+noise(u,v,9,10));
      return [.0017*ripple+.00026*streak,.38+.15*streak+.45*salt,.955+.041*ripple-.12*salt];
    }
    // Project the front of a rotated rectangular section onto its backing.
    if (k===4 || k===5) {
      const a=k===4?-.51:.351, c=Math.cos(a), s=Math.sin(a);
      const r0=k===4?.081:.109, r1=k===4?.0545:.078, z=(v-.5)*h;
      const low=Math.max((-r0-z*s)/c,Math.min((z*c-r1)/s,(z*c+r1)/s));
      const high=Math.min((r0-z*s)/c,Math.max((z*c-r1)/s,(z*c+r1)/s));
      return high<low ? [-.12,0,.52] : [high,1,.97];
    }
    if (k===6) {
      const z=(.5-v)*h+.05;
      return z<0||z>.101 ? [-.021,0,.63] :
        [Math.min(.131,z*.131/.079)+Math.max(0,z-.079)*.01/.022,1,.98];
    }
    // Mask of the raised bar also blends its measured base colour/roughness.
    if (k===7) return Math.abs(v-.5)*h<.0115 ? [.011,1,.98]:[0,0,.65];
    if (k===8) return (1-v)*h<.087 ? [.057,1,.97]:[0,0,.94];
    const pos=v*h-.150, n=Math.floor(pos/((h-.31)/4));
    return n>=0&&n<4&&pos-n*(h-.31)/4<.104 ? [.019,1,.98]:[0,0,.95];
  }
  let cursor=0;
  for(let k=0;k<10;k++) {
    const W=k<4?size:1,H=size,[width,height]=dims[k], dx=width/W,dy=height/H;
    const heights=[],mask=[],tone=[];
    for(let y=0;y<H;y++) for(let x=0;x<W;x++){
      let a=0,b=0,c=0;
      for(let j=0;j<4;j++){
        const [z,m,t]=point(k,(x+(.125+((j*3)%4)*.25))/W,(y+.125+j*.25)/H);
        a+=z*.25; b+=m*.25; c+=t*.25;
      }
      heights.push(a);mask.push(b);tone.push(c);
    }
    const at=(x,y)=>heights[((y+H)%H)*W+(x+W)%W];
    for(let y=0;y<H;y++) for(let x=0;x<W;x++){
      const i=y*W+x, z=heights[i];
      const nx=(at(x-1,y)-at(x+1,y))/(2*dx), ny=(at(x,y-1)-at(x,y+1))/(2*dy);
      const L=Math.hypot(nx,ny,1);
      let occ=0;
      // Bake short-range horizon occlusion only. No sun, sky, lamps or puddles.
      for(const [a,b] of [[0,1],[0,-1],[1,0],[-1,0],[1,1],[1,-1],[-1,1],[-1,-1]]){
        let slope=0;
        for(const r of [1,2,4,8,16,32])
          slope=Math.max(slope,(at(x+a*r,y+b*r)-z)/(r*Math.hypot(a*dx,b*dy)));
        occ+=slope/(8*Math.hypot(slope,1));
      }
      data[cursor++]=byte(.5+.5*nx/L);data[cursor++]=byte(.5+.5*ny/L);
      data[cursor++]=byte(mask[i]);data[cursor++]=byte(tone[i]*(1-.65*occ));
    }
  }
  return data;
}
