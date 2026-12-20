// High-craft procedural architectural interiors for HK2077 Flight v2.3.
// Modeled in metric Three.js Y-up space using the same beveled-post, recessed-cove,
// and pinhole-downlight discipline as HK2077/Flight/Facade_v1.1/src/entry.mjs.
function buildInteriors23(T, ctx, baseMaterials) {
 const pbr = ctx.stage?.props || {};
 const tex = k => { const t = pbr[k]?.value; if (t) { t.wrapS = 1000; t.wrapT = 1000; } return t || null; };
 const std = o => new T.Std({ side: 0, ...o });
 const basic = o => new T.Basic({ side: 2, toneMapped: false, ...o });

 // Dedicated architectural interior materials (matched to the 3 approved lookdev concept boards)
 const mat = {
  gunmetal: std({
   color: 0x58626c, map: tex('hkSteel') || undefined, roughnessMap: tex('hkSteel') || undefined,
   metalness: .82, roughness: .30, envMapIntensity: 1.35
  }),
  stainless: std({
   color: 0xd4dce4, map: tex('hkSteel') || undefined, roughnessMap: tex('hkSteel') || undefined,
   metalness: .90, roughness: .20, envMapIntensity: 1.5
  }),
  bronze: std({
   color: 0xa89070, map: tex('hkSteel') || undefined, roughnessMap: tex('hkSteel') || undefined,
   metalness: .82, roughness: .28, envMapIntensity: 1.35
  }),
  slateFloor: std({
   color: 0x4c5259, map: tex('hkGranite') || undefined, normalMap: tex('hkStoneNormal') || undefined,
   roughnessMap: tex('hkStoneRough') || undefined, metalness: .04, roughness: .38, envMapIntensity: .9
  }),
  travertine: std({
   color: 0xb8afa2, map: tex('hkGranite') || undefined, normalMap: tex('hkMineralNormal') || undefined,
   roughnessMap: tex('hkMineralRough') || undefined, metalness: .02, roughness: .62, envMapIntensity: .55
  }),
  darkSoffit: std({
   color: 0x2c3138, roughnessMap: tex('hkMineralRough') || undefined,
   metalness: .3, roughness: .68, envMapIntensity: .45
  }),
  shadowGap: std({ color: 0x121519, metalness: .1, roughness: .9, envMapIntensity: .18 }),
  blackGlass: std({ color: 0x0e141b, metalness: .25, roughness: .06, envMapIntensity: 1.55 }),
  clearGlass: std({
   side: 2, color: 0x1b303e, transparent: true, opacity: .09, depthWrite: false,
   metalness: .2, roughness: .04, envMapIntensity: .9, forceSinglePass: true
  }),
  warmLED: basic({ color: 0xffd99e }),
  cyanLED: basic({ color: 0x72ece4 })
 };

 // Indexed geometry builder (merges parts by material key -> minimal draw calls)
 function makeBuilder() {
  const buckets = new Map();
  function bucket(k) {
   let b = buckets.get(k);
   if (!b) { b = { p: [], n: [], uv: [], idx: [] }; buckets.set(k, b); }
   return b;
  }
  function quad(k, a, b, c, d, uvScale = .45) {
   const e1 = [b[0]-a[0], b[1]-a[1], b[2]-a[2]];
   const e2 = [c[0]-a[0], c[1]-a[1], c[2]-a[2]];
   const nx = e1[1]*e2[2]-e1[2]*e2[1], ny = e1[2]*e2[0]-e1[0]*e2[2], nz = e1[0]*e2[1]-e1[1]*e2[0];
   const q = Math.hypot(nx, ny, nz);
   if (!(q > 1e-8)) return;
   const u = [nx/q, ny/q, nz/q], ax = Math.abs(u[0]), ay = Math.abs(u[1]), az = Math.abs(u[2]);
   const dst = bucket(k), base = dst.p.length / 3;
   for (const v of [a, b, c, d]) {
    dst.p.push(v[0], v[1], v[2]);
    dst.n.push(u[0], u[1], u[2]);
    if (ay >= ax && ay >= az) dst.uv.push(v[0]*uvScale, v[2]*uvScale);
    else if (ax >= az) dst.uv.push(v[2]*uvScale, v[1]*uvScale);
    else dst.uv.push(v[0]*uvScale, v[1]*uvScale);
   }
   dst.idx.push(base, base+1, base+2, base, base+2, base+3);
  }
  function box(k, cx, cy, cz, sx, sy, sz) {
   const x0=cx-sx/2, x1=cx+sx/2, y0=cy-sy/2, y1=cy+sy/2, z0=cz-sz/2, z1=cz+sz/2;
   quad(k, [x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]);
   quad(k, [x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0]);
   quad(k, [x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1]);
   quad(k, [x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0]);
   quad(k, [x0,y1,z1],[x1,y1,z1],[x1,y1,z0],[x0,y1,z0]);
   quad(k, [x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]);
  }
  // True 8-sided chamfered vertical post (Facade_v1.1/src/entry.mjs style)
  function bevelPost(k, cx, y0, y1, sx, sz, r) {
   const hx = sx/2, hz = sz/2, b = Math.min(r, hx*.45, hz*.45);
   const pts = [
    [cx-hx+b, cz0(0)-hz], [cx+hx-b, -hz], [cx+hx, -hz+b], [cx+hx, hz-b],
    [cx+hx-b, hz], [cx-hx+b, hz], [cx-hx, hz-b], [cx-hx, -hz+b]
   ];
   function cz0(v){ return v; }
   return (cz) => {
    for (let i = 0; i < 8; i++) {
     const a = pts[i], n = pts[(i+1)%8];
     quad(k, [a[0], y0, cz+a[1]], [n[0], y0, cz+n[1]], [n[0], y1, cz+n[1]], [a[0], y1, cz+a[1]]);
    }
   };
  }
  // Cylindrical rod between two 3D points (handrails, diagonal tension tie-rods, standoffs)
  function rod(k, p0, p1, rad, segs = 10) {
   const dx=p1[0]-p0[0], dy=p1[1]-p0[1], dz=p1[2]-p0[2], L=Math.hypot(dx,dy,dz);
   if (L < 1e-5) return;
   const ax=dx/L, ay=dy/L, az=dz/L;
   const ref = Math.abs(ay) < .9 ? [0,1,0] : [1,0,0];
   let ux = ref[1]*az - ref[2]*ay, uy = ref[2]*ax - ref[0]*az, uz = ref[0]*ay - ref[1]*ax;
   const ul = Math.hypot(ux, uy, uz); ux/=ul; uy/=ul; uz/=ul;
   const vx = ay*uz - az*uy, vy = az*ux - ax*uz, vz = ax*uy - ay*ux;
   const ring = (p, t) => {
    const cs = Math.cos(t)*rad, sn = Math.sin(t)*rad;
    return [p[0]+ux*cs+vx*sn, p[1]+uy*cs+vy*sn, p[2]+uz*cs+vz*sn];
   };
   for (let i = 0; i < segs; i++) {
    const t0 = i*Math.PI*2/segs, t1 = (i+1)*Math.PI*2/segs;
    quad(k, ring(p0,t0), ring(p0,t1), ring(p1,t1), ring(p1,t0), 1.5);
   }
  }
  // Recessed 12-sided architectural pinhole downlight cone
  function downlight(x, y, z, rad = .068) {
   const segs = 12;
   const at = (r, h, i) => [x + r*rad*Math.cos(i*Math.PI*2/segs), y + h, z + r*rad*Math.sin(i*Math.PI*2/segs)];
   for (let i = 0; i < segs; i++) {
    quad('shadowGap', at(1.4, .0, i), at(1.4, .0, i+1), at(1.05, .028, i+1), at(1.05, .028, i));
    quad('bronze', at(1.05, .028, i), at(1.05, .028, i+1), at(.82, .032, i+1), at(.82, .032, i));
    quad('warmLED', at(.82, .032, i), at(.82, .032, i+1), [x, y+.032, z], [x, y+.032, z]);
   }
  }
  function buildGroup(name) {
   const g = new T.Group(); g.name = name;
   for (const [k, b] of buckets) {
    const geo = new T.Geo();
    geo.setAttribute('position', new T.Attr(new Float32Array(b.p), 3));
    geo.setAttribute('normal', new T.Attr(new Float32Array(b.n), 3));
    geo.setAttribute('uv', new T.Attr(new Float32Array(b.uv), 2));
    geo.setIndex(b.idx);
    geo.computeBoundingSphere();
    const m = new T.Mesh(geo, mat[k]);
    m.name = name + '.' + k;
    m.receiveShadow = k !== 'clearGlass' && k !== 'warmLED' && k !== 'cyanLED';
    m.castShadow = k === 'gunmetal' || k === 'darkSoffit' || k === 'travertine';
    m.matrixAutoUpdate = false;
    g.add(m);
   }
   return g;
  }
  return { quad, box, bevelPost, rod, downlight, buildGroup };
 }

 // 1) Shuttle04 Cantilevered Sky-Shuttle Cabin (Concept Render #3)
 // Local bounds: X in [-1.95, +1.95], Y in [-0.38, 2.78], Z in [-1.30, +1.35]
 // Camera sits at (0.01, 1.62, 0.00) looking +X out over Central & Victoria Harbour.
 function buildShuttle04() {
  const B = makeBuilder();
  const X = 1.90, Z = 1.28, H = 2.62;
  // Structural under-chassis & dark honed slate floor
  B.box('gunmetal', 0, -.20, .02, 3.88, .34, 2.62);
  B.box('slateFloor', 0, -.01, .02, 3.74, .04, 2.48);
  // Dark perimeter shadow-gap channel + warm 3000K recessed floor plinth LED strip
  B.box('shadowGap', 0, .018, .02+Z-.03, 3.74, .036, .06);
  B.box('shadowGap', 0, .018, .02-Z+.03, 3.74, .036, .06);
  B.box('shadowGap', X-.03, .018, .02, .06, .036, 2.48);
  B.box('shadowGap', -X+.03, .018, .02, .06, .036, 2.48);
  B.box('warmLED', 0, .014, .02+Z-.065, 3.60, .014, .016);
  B.box('warmLED', 0, .014, .02-Z+.065, 3.60, .014, .016);
  B.box('warmLED', X-.065, .014, .02, .016, .014, 2.34);
  B.box('warmLED', -X+.065, .014, .02, .016, .014, 2.34);

  // Dark matte acoustic-slat ceiling + warm indirect perimeter cove lighting
  B.box('darkSoffit', 0, H+.10, .02, 3.88, .10, 2.62);
  B.box('gunmetal', 0, H+.01, .02+Z-.03, 3.88, .09, .08);
  B.box('gunmetal', 0, H+.01, .02-Z+.03, 3.88, .09, .08);
  B.box('gunmetal', X-.03, H+.01, .02, .08, .09, 2.54);
  B.box('gunmetal', -X+.03, H+.01, .02, .08, .09, 2.54);
  // 18 parallel beveled acoustic louver slats across ceiling
  for (let i = -8; i <= 8; i++) {
   B.box('darkSoffit', i*.20, H-.01, .02, .048, .072, 2.32);
   B.box('gunmetal', i*.20, H-.048, .02, .050, .008, 2.32);
  }
  // Recessed warm 3000K indirect ceiling perimeter cove strips
  B.box('warmLED', 0, H+.032, .02+Z-.085, 3.56, .016, .018);
  B.box('warmLED', 0, H+.032, .02-Z+.085, 3.56, .016, .018);
  B.box('warmLED', X-.085, H+.032, .02, .018, .016, 2.26);
  B.box('warmLED', -X+.085, H+.032, .02, .018, .016, 2.26);

  // 4 beveled brushed-titanium corner mullions (keep center view completely unobstructed!)
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
   B.bevelPost('gunmetal', sx*(X-.04), 0, H, .11, .11, .024)(.02 + sz*(Z-.04));
   B.box('stainless', sx*(X-.095), H/2, .02 + sz*(Z-.095), .012, H-.12, .012);
  }
  // Diagonal structural stainless tension tie-rods near corners only (leaving wide panoramic vista)
  for (const sz of [-1, 1]) {
   const zp = .02 + sz*(Z-.065);
   B.rod('stainless', [-X+.09, .14, zp], [-X+.68, H-.14, zp], .011, 8);
   B.rod('stainless', [X-.68, H-.14, zp], [X-.09, .14, zp], .011, 8);
  }

  // Continuous brushed stainless handrail (Y = 0.96m) with underside warm LED glow & standoffs
  const ry = .96;
  B.rod('stainless', [X-.14, ry, .02-Z+.16], [X-.14, ry, .02+Z-.16], .021, 12);
  B.rod('stainless', [-X+.16, ry, .02-Z+.14], [X-.16, ry, .02-Z+.14], .021, 12);
  B.rod('stainless', [-X+.16, ry, .02+Z-.14], [X-.16, ry, .02+Z-.14], .021, 12);
  B.box('warmLED', X-.14, ry-.022, .02, .010, .008, 2.16);
  B.box('warmLED', 0, ry-.022, .02-Z+.14, 3.40, .008, .010);
  B.box('warmLED', 0, ry-.022, .02+Z-.14, 3.40, .008, .010);
  // Handrail standoffs
  for (const z of [-.9, 0, .9]) B.rod('gunmetal', [X-.14, ry, .02+z], [X-.03, ry, .02+z], .011, 8);
  for (const x of [-1.4, 0, 1.4]) for (const sz of [-1, 1]) {
   B.rod('gunmetal', [x, ry, .02+sz*(Z-.14)], [x, ry, .02+sz*(Z-.03)], .011, 8);
  }

  // Flush black-glass touch control panel on front-right mullion (+X, +Z)
  B.box('gunmetal', X-.105, 1.24, .02+Z-.11, .025, .44, .13);
  B.box('blackGlass', X-.118, 1.24, .02+Z-.11, .008, .40, .105);
  B.box('cyanLED', X-.123, 1.38, .02+Z-.11, .004, .035, .06);
  for (let b = 0; b < 4; b++) B.box('warmLED', X-.123, 1.28 - b*.055, .02+Z-.11, .004, .016, .016);

  // Crystal-clear structural low-E glass walls (front +X, left -Z, right +Z)
  B.quad('clearGlass', [X-.02, .04, .02-Z+.06], [X-.02, .04, .02+Z-.06], [X-.02, H-.04, .02+Z-.06], [X-.02, H-.04, .02-Z+.06]);
  for (const sz of [-1, 1]) {
   const zp = .02 + sz*(Z-.02);
   B.quad('clearGlass', [-X+.06, .04, zp], [X-.06, .04, zp], [X-.06, H-.04, zp], [-X+.06, H-.04, zp]);
  }
  const grp = B.buildGroup('Shuttle04.Interior23');
  if (T.PL) {
   const warm = new T.PL(0xffd7a0, 2.4, 7.5, 1.7);
   warm.position.set(0, 2.25, .02);
   grp.add(warm);
  }
  return grp;
 }

 // 2) IFC Two / HKMA Elevator Cabin & Threshold Upgrade (Concept Render #1)
 // Local bounds: X in [10.241, 13.665], Y in [3.991, 6.907], Z in [-31.452, -28.285]
 function buildF2Lift() {
  const B = makeBuilder();
  const cx = 11.953, y0 = 3.995, y1 = 6.88, cz = -29.868, hx = 1.66, hz = 1.54;
  // Honed dark charcoal-granite floor + warm perimeter plinth glow
  B.box('slateFloor', cx, y0, cz, hx*2, .04, hz*2);
  B.box('bronze', cx, y0+.055, cz-hz+.03, hx*2-.08, .07, .04);
  B.box('bronze', cx-hx+.03, y0+.055, cz, .04, .07, hz*2-.08);
  B.box('bronze', cx+hx-.03, y0+.055, cz, .04, .07, hz*2-.08);
  B.box('warmLED', cx, y0+.03, cz-hz+.06, hx*2-.20, .014, .014);
  B.box('warmLED', cx-hx+.06, y0+.03, cz, .014, .014, hz*2-.20);
  B.box('warmLED', cx+hx-.06, y0+.03, cz, .014, .014, hz*2-.20);

  // Warm bookmatched travertine walls (rear -Z, left -X, right +X) with dark shadow-gap reveals & champagne bronze trim
  const h = y1 - y0 - .14;
  const ym = y0 + .07 + h/2;
  B.box('travertine', cx, ym, cz-hz+.02, hx*2, h, .04);
  B.box('travertine', cx-hx+.02, ym, cz, .04, h, hz*2);
  B.box('travertine', cx+hx-.02, ym, cz, .04, h, hz*2);
  // Horizontal dark shadow-gap reveals + slim vertical champagne bronze ribs
  for (const ry of [y0+.95, y0+1.92]) {
   B.box('shadowGap', cx, ry, cz-hz+.042, hx*2-.06, .018, .014);
   B.box('shadowGap', cx-hx+.042, ry, cz, .014, .018, hz*2-.06);
   B.box('shadowGap', cx+hx-.042, ry, cz, .014, .018, hz*2-.06);
  }
  for (const rx of [-.82, 0, .82]) B.box('bronze', cx+rx, ym, cz-hz+.044, .028, h-.04, .014);
  for (const rz of [-.72, .72]) for (const sx of [-1, 1]) {
   B.box('bronze', cx+sx*(hx-.044), ym, cz+rz, .014, h-.04, .028);
  }
  // Brushed bronze handrails
  const hy = y0 + .96;
  B.rod('bronze', [cx-hx+.14, hy, cz-hz+.12], [cx+hx-.14, hy, cz-hz+.12], .02, 10);
  B.rod('bronze', [cx-hx+.12, hy, cz-hz+.14], [cx-hx+.12, hy, cz+hz-.20], .02, 10);
  B.rod('bronze', [cx+hx-.12, hy, cz-hz+.14], [cx+hx-.12, hy, cz+hz-.20], .02, 10);

  // Coffered dark architectural metal ceiling + 3000K warm perimeter cove + 4 pinhole downlights
  B.box('darkSoffit', cx, y1-.04, cz, hx*2, .08, hz*2);
  B.box('gunmetal', cx, y1-.12, cz-hz+.12, hx*2, .09, .24);
  B.box('gunmetal', cx, y1-.12, cz+hz-.12, hx*2, .09, .24);
  B.box('gunmetal', cx-hx+.12, y1-.12, cz, .24, .09, hz*2);
  B.box('gunmetal', cx+hx-.12, y1-.12, cz, .24, .09, hz*2);
  B.box('warmLED', cx, y1-.095, cz-hz+.25, hx*2-.52, .016, .018);
  B.box('warmLED', cx, y1-.095, cz+hz-.25, hx*2-.52, .016, .018);
  B.box('warmLED', cx-hx+.25, y1-.095, cz, .018, .016, hz*2-.52);
  B.box('warmLED', cx+hx-.25, y1-.095, cz, .018, .016, hz*2-.52);
  for (const dx of [-.72, .72]) for (const dz of [-.66, .66]) B.downlight(cx+dx, y1-.085, cz+dz, .062);

  // Front portal bronze jambs (open entrance on +Z side)
  for (const sx of [-1, 1]) B.bevelPost('bronze', cx+sx*(hx-.06), y0, y1, .14, .14, .024)(cz+hz-.06);
  const grp = B.buildGroup('F2Lift.Interior23');
  if (T.PL) {
   const warm = new T.PL(0xffd8a4, 3.0, 9.0, 1.6);
   warm.position.set(cx, y1-.35, cz);
   grp.add(warm);
  }
  return grp;
 }

 return { buildShuttle04, buildF2Lift };
}
