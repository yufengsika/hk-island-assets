"""Check actual Blender mesh intersections. No surfaces are hidden for inspection."""
import bpy, json, math, numpy as np
from mathutils import Vector
from collections import defaultdict
from traces import lines, equipment, optical
def rnd(p):
    return [round(float(x),3) for x in p]
class City:
    def __init__(self):
        bpy.context.view_layer.update()
        self.deps=bpy.context.evaluated_depsgraph_get()
        self.objects=[ob.evaluated_get(self.deps) for ob in bpy.context.scene.objects if ob.type=='MESH']
        assert all(ob['part_id'] for ob in self.objects)
        assert all(max(ob.scale)-min(ob.scale)<1e-6 and ob.scale[0]>.01 for ob in self.objects)
        self.origin=[ob.location.copy() for ob in self.objects]
        self.inv=[ob.matrix_world.to_3x3().inverted_safe() for ob in self.objects]
        a=np.asarray([[tuple(ob.matrix_world@Vector(p)) for p in ob.bound_box] for ob in self.objects])
        self.lo=a.min(axis=1)-.005
        self.hi=a.max(axis=1)+.005
        self.tests=0
    def segment(self,a,b,multiple=False):
        a,b=Vector(a),Vector(b)
        d=b-a
        m=d.length
        if m<.002:return []
        u=d.normalized();self.tests+=1
        start=np.array(a)
        inv=1/np.where(np.abs(u)<1.e-12,1.e-12,np.asarray(u))
        mn=(self.lo-start)*inv;mx=(self.hi-start)*inv
        t0=np.maximum(np.minimum(mn,mx).max(axis=1),0.)
        t1=np.minimum(np.maximum(mn,mx).min(axis=1),m)
        opts=np.flatnonzero(t0<=t1)
        if not len(opts):return []
        hits=[];limit=m
        for ix in opts[np.argsort(t0[opts])]:
            if t0[ix]>limit:break
            ob=self.objects[ix];offset=self.origin[ix]
            world_to_object=self.inv[ix]
            origin=world_to_object@(a-offset)
            direction=(world_to_object@u).normalized()
            scale=ob.scale[0]
            at=.001
            for repeat in range(30 if multiple else 1):
                if limit-at<.00001:break
                ok,p,n,i=ob.ray_cast(origin+(at/scale)*direction,direction,distance=(limit-at)/scale,depsgraph=self.deps)
                if not ok:break
                w=ob.matrix_world@p;dd=(w-a).length
                mat=ob.data.materials[ob.data.polygons[i].material_index].name
                hits.append((round(dd,5),ob['part_id'],mat,rnd(w)))
                if not multiple:
                    limit=dd
                    break
                at=dd+.010
        hits.sort()
        return hits if multiple else hits[:1]
def inspect(sc,cams,verbose=True):
    import traces,district
    traces.dynamic(district.read_map())
    city=City()
    results={};views={}
    for title,verts in lines.items():
        kind='optical' if title in optical else 'clearance' if title in equipment else 'pedestrian'
        all_hits={};floor=[];bad=[]
        length=0
        for a,b in zip(verts,verts[1:]):
            a=Vector(a);b=Vector(b);d=b-a
            length+=d.length
            probes=[('axis',0.,0.)]
            if kind=='pedestrian':
                probes+= [('ankle',0.,-1.12),('head',0.,.32),('left',-.23,0.),('right',.23,0.)]
                if title=='08_gate_waist':
                    probes=[('axis',0.,0.),('ankle',0.,-.59),('head',0.,.95),('left',-.21,0.),('right',.21,0.)]
                if title in ('08_pay_to_landing','08_boarding_brow','08_salon'):
                    probes=[('axis',0.,0.),('ankle',0.,-.74),('head',0.,.91),('left',-.30,0.),('right',.30,0.)]
                if title.startswith(('08_counter','08_bench','08_staff')):
                    probes=[('axis',0.,0.),('ankle',0.,-.70),('head',0.,1.),('left',-.30,0.),('right',.30,0.)]
                if title.startswith('09.market.'):
                    probes=[('axis',0.,0.),('ankle',0.,-.67),('head',0.,.91),('left',-.30,0.),('right',.30,0.)]
                # At a doorway test for a missing bridge plate under either shoe.
                step=.135 if ('.door' in title or title in ('08_boarding_brow','07.B1','07.B2')) else .48
                count=max(1,math.ceil(d.length/step))
                lat=Vector((-d.y,d.x,0)).normalized()*.17
                for j in range(count):
                    pt=a.lerp(b,(j+.5)/count)
                    for q in (pt,pt-lat,pt+lat):
                        got=city.segment(q,q-Vector((0.,0.,3.8)))
                        if got:floor.append(got[0][0])
                        if not got or got[0][0]<(.37 if title=='08_gate_waist' else .63) or got[0][0]>2.15:
                            bad.append([rnd(q),got[0] if got else None])
            normal=Vector((-d.y,d.x,0)).normalized()
            for which,dx,dz in probes:
                shift=dx*normal+Vector((0,0,dz))
                out=city.segment(a+shift,b+shift,True)
                if out:all_hits.setdefault(which,[]).extend(out)
        if kind=='optical':
            q=all_hits.get('axis',[])
            pass0=len(q)==2 and all(z[2]=='vh_pressureglass' for z in q) and len(set(z[1] for z in q))==2
        else:pass0=not all_hits.get('axis')
        ok=pass0 and not bad and (kind!='pedestrian' or not all_hits)
        record=dict(kind=kind,segments=len(verts)-1,points_m=list(map(rnd,verts)),length_m=round(length,3),
            axis_clear=pass0,passed=ok,hits=all_hits,support_ok_count=len(floor)-sum(1 for p,hit in bad if hit),
            support_discontinuities=bad)
        if floor:record['support_range_m']=rnd([min(floor),max(floor)])
        if not ok and verbose:
            print('TRACE',title,'hits',[(name,len(hits)) for name,hits in all_hits.items()],'gaps',len(bad),flush=True)
            seen=set()
            for name,hits in all_hits.items():
                for h in hits:
                    if (h[1],h[2]) not in seen:
                        if len(seen)<9:print('HIT',title,name,h,flush=True)
                        seen.add((h[1],h[2]))
            if bad:print('SUPPORT',title,bad[0],bad[-1],flush=True)
        results[title]=record
    for name,o in cams.items():
        eye=o.location;aim=Vector(o['target_m'])
        u=(aim-eye).normalized()
        out=city.segment(eye,eye+u*min(8000,max((aim-eye).length*2,70)))
        first=out[0] if out else None
        if name.startswith(('01.ICC','04.Exchange.street','04.F2.Direct','04.E2.112m.Link','07.Queensway.Train','09c.')):
            print('LENS',name,first,flush=True)
        if first and first[0]<max(.8,min(26,(aim-eye).length*.20)) and verbose:
            print('VIEW_CHECK',name,first,flush=True)
        views[name]=dict(eye_m=rnd(eye),target_m=rnd(aim),lens_mm=round(o.data.lens,3),ray=first)
    keys=list(results)
    report=dict(paths=results,views=views,totals=dict(paths=len(keys),rays=city.tests,
        sections=sum(r['segments'] for r in results.values()),
        metres=round(sum(r['length_m'] for r in results.values()),2),
        support_points=sum(r['support_ok_count']+len(r['support_discontinuities']) for r in results.values()),
        center_pass=sum(r['axis_clear'] for r in results.values()),
        full_pass=sum(r['passed'] for r in results.values()),views=len(cams)))
    print('TRACE_TOTAL',report['totals'],flush=True)
    return report
if __name__=='__main__':
    import native
    s=native.assembly.create();sc,cams=native.native(s)
    inspect(sc,cams)
