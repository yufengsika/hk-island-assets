"""2077 / City model v2.0. Entry point for a clean, independent Blender workshop."""
import sys, json, numpy as np
from pathlib import Path
import geom as geo
import skyaccess,green
import district,west,kowloon,island,harbour,icc,survey,lobbies,square_edge,square,fabric,restore,waterfront,surround,interfaces
import fixtures,seabed,elements,line09,skyterrace,passage,fleet,admiralty,pierhall,squaregarden,decklife,austin
from collections import Counter
def stage(scene,name,fn):
    before=set(scene.groups)
    fn(scene)
    groups=[g for g in scene.groups if g not in before]
    vcount=tcount=bad=0
    for name0 in groups:
        for mat,b in scene.groups[name0].items():
            assert mat in scene.mats,(name0,mat)
            v,f=b.arr()
            if not len(f):continue
            assert np.isfinite(v).all() and int(f.max()) < len(v), name0
            tcount+=len(f);vcount+=len(v)
            tri=v[f]
            norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            bad+=int((np.linalg.norm(norm,axis=1)<1e-7).sum())
    print('GEOMETRY',name,len(groups),'parts',vcount,'verts',tcount,'triangles',bad,'tiny',flush=True)
def create():
    obj=geo.Scene()
    g=district.read_map()
    district.setup(obj)
    green.palette(obj)
    stage(obj,'Central east and BOC',lambda s:restore.retrofit(s,g))
    stage(obj,'Foundation',lambda s:district.run_context(s,g))
    stage(obj,'Kowloon and island facades',lambda s:fabric.build(s,g))
    stage(obj,'Statue Square B5',square.build)
    stage(obj,'West Kowloon promenade',lambda s:waterfront.build(s,g))
    stage(obj,'Victoria Harbour horizon',lambda s:surround.build(s,g))
    stage(obj,'ICC',icc.build)
    stage(obj,'WK',west.build)
    stage(obj,'Kowloon streets',lambda s:kowloon.build(s,g))
    stage(obj,'Elements arcade',lambda s:elements.build(s,g))
    stage(obj,'South Keel express lifts',lambda s:skyaccess.build(s,g))
    stage(obj,'Line 09, West Kowloon',lambda s:line09.build(s,g))
    stage(obj,'HK',lambda s:island.build(s,g))
    stage(obj,'EX32 perimeter',lambda s:skyterrace.build(s,g))
    stage(obj,'VH',harbour.build)
    stage(obj,'Pier 7 ticket hall',lambda s:pierhall.build(s,g))
    stage(obj,'B9 benthic works',lambda s:seabed.build(s,g))
    stage(obj,'Six sky lobbies',lobbies.build)
    stage(obj,'Statue Square facades',square_edge.build)
    stage(obj,'Surveyed assets and cuts',survey.assets)
    stage(obj,'IFC and Exchange Square interiors',survey.interiors)
    stage(obj,'Vertical transfer fit',interfaces.build)
    stage(obj,'Room light fittings',fixtures.build)
    stage(obj,'Exchange passenger approaches',passage.build)
    stage(obj,'Admiralty kerbs and interchange',lambda s:admiralty.build(s,g))
    stage(obj,'Statue Square garden',lambda s:squaregarden.build(s,g))
    stage(obj,'West Kowloon street and tea room',lambda s:decklife.build(s,g))
    stage(obj,'Austin Road West hall and frontage',lambda s:austin.build(s,g))
    stage(obj,'Street planting',lambda s:green.build(s,g))
    stage(obj,'Street vehicles',lambda s:fleet.build(s,g))
    obj.summary()
    return obj
if __name__=='__main__':
    create()
