// One repeat between the jambs. All dimensions are metres, not screen UVs.
// Pack linear irradiance and visibility with square-root companding in R/G.
export function bakeSill(w=96,h=192) {
  const dst=new Uint8Array(w*h*4);
  const pitch=2.165, height=4.23, samples=32;
  let at=0;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const x=((i+.5)/w-.5)*pitch,y=(j+.5)/h*height;
    let direct=0,bounce=0,open=0;
    for(let a=-1;a<=1;a++){
      const u=Math.abs(x-a*pitch),v=height-y,d=.56;
      const r2=u*u+v*v+d*d;
      const cone=v/Math.sqrt(r2);
      const side=a===0?1:.041;
      const spill=Math.exp(-u*u/(.19+v*v*.12));
      direct+=side*cone**3.8*d*spill/(r2*Math.sqrt(r2));
      // Diffuse secondary light from the canopy reveal and stone sill.
      bounce+=side*(.038/(.28+u*u+.39*v*v)+.014/(.56+u*u+y*y));
    }
    // Cosine-weighted hemisphere visibility against the two projected fins,
    // ledges, upstand, paving and canopy. The sky term is separate from LED light.
    for(let k=0;k<samples;k++){
      const a=2*Math.PI*k*.61803398875;
      const r=Math.sqrt((k+.5)/samples),z=Math.sqrt(1-r*r);
      const dx=Math.cos(a)*r/z,dy=Math.sin(a)*r/z;
      const side=(pitch*.5-.09-Math.sign(dx)*x)/Math.max(.0001,Math.abs(dx));
      let openTo=side<.28?0:1;
      if(dy>0 && y+dy*5.45>height)openTo*=.24;
      if(dy<0 && y+dy*2.65<0)openTo*=.42;
      for(const edge of [.105,.857,2.65,4.206]){
        const u=(edge-y)/dy;
        if(u>0&&u<.121)openTo*=.25;
      }
      open+=openTo;
    }
    const enc=x=>Math.min(255, Math.max(0,Math.round(x*255)));
    dst[at++]=enc(Math.sqrt(direct*1.6));
    dst[at++]=enc(Math.sqrt(bounce*5));
    dst[at++]=enc(open/samples);
    dst[at++]=enc(Math.min(1,Math.max(0,(pitch*.5-Math.abs(x)-.08)/.42)));
  }
  return dst;
}
