"""Central elevated arcades, registered to the public bridge network.

Source of geometry: Lands Department CSDI 3D map GLTF0, 11-SW-8D/9C/14A,
© Government of the Hong Kong SAR and relevant organisations. Archive
49595085066, each CSUID processed individually. Wall hits checked against
the scene's triangle report 49615571463. Planar walkways are in the
OSM / Geofabrik extract, © OpenStreetMap contributors, ODbL 1.0.

https://portal.csdi.gov.hk/csdi-webpage/dataset/landsd_rcd_1742809441342_98380
https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=1407
https://www.hkex.com.hk/-/media/hkex-market/services/circulars-and-notices/participant-and-members-circulars/sehk/2017/ct07817c
https://www.mtr.com.hk/ch/customer/images/promotion/green-walk-map-and-route.pdf
https://commons.wikimedia.org/wiki/Category:Footbridges_in_Chater_Road
https://commons.wikimedia.org/wiki/Category:Alexandra_House
https://commons.wikimedia.org/wiki/Category:Chater_House
https://fpf.ccidahk.gov.hk/tc/location/detail.php?id=754

XY junctions are from the extract. Finish levels, cavity depths, ceiling
profiles, displays and light fixtures are inferred. A station-side
connection here is not a claim to model the paid railway concourse.
Grade controls are in mPD, coordinates in the unrotated project frame.
"""
from math import cos,sin,ceil,atan2,hypot,pi
from functools import lru_cache
import numpy as np
from meshkit import table,read,ml

# The walkable decks and stair treads are supplied once by footbridges.
# The three covered landings of Chater's return stair do not have a level
# tag. They are bounded by successive mapped flights, not ground canopies.
LANDINGS=frozenset((1183878099,1183878102,1183878103))
CH='3436515923'
AL='3438015847'
PR='3442015820'
YO='3430315807'
WW='3430115966'
BE='3436415795'
CW='3423115818'
CM='3419815805'
GP='3446816065'
GT='3435115710'
MO='3445915874'
C1=10.69
A1=10.856
A2=14.796
P1=10.955
P2=15.012
Y2=14.91
# Grouped by occupied podium and individual horizontal section. Each group
# shares a ceiling, rather than a row of exposed overpass roofs and rails.
ARCADES=(
    (CH,'Chater · Pedder gallery',C1,(728778436,728778435,1442100538,1183878106,1183878103,1183878104)),
    (AL,'Alexandra · north arcade',A1,(1255706469,1255706456)),
    (AL,'Alexandra · east arcade',A1,(1255706454,1442100540)),
    (AL,'Alexandra · upper landing',A2,(995099143,1442100541)),
    (PR,'Princes · upper arcade',P2,(1191450593,728778442,1442100542,1442100545)),
    (YO,'Landmark · York east',Y2,(1270638651,1270638678,1270638679,1270638680,1270638681)),
)
GLAZED=(42293818,42293819,42293796,42293798)
INDOOR=frozenset([i for _,_,_,ids in ARCADES for i in ids]+list(GLAZED))
# Each mapped lobby is assigned a finish level independently of adjoining
# streets. A common 2D node with a ground retail way does not make the last
# six metres of the upper gallery an eight-metre drop.
def anchors_for_public(rows):
    pins={}
    def setway(i,z):
        if i not in rows:return
        line=rows[i]['p']
        if isinstance(z,(int,float)):
            for p in line:pins[tuple(p)]=z
        else:
            assert len(line)==len(z),(i,'OSM node change',len(line))
            for p,h in zip(line,z):pins[tuple(p)]=h
    for _,_,z,ids in ARCADES:
        for i in ids:setway(i,z)
    setway(1183878099,6.703)
    setway(1183878102,8.696)
    setway(107302748,(9.88,10.256))
    setway(42293818,(C1,A1))
    setway(42293821,(C1,C1,10.631,10.631))
    setway(295407411,10.084)
    setway(42293819,(A1+.099,P1))
    setway(728778440,(A2,A2,A1+.189))
    setway(728778441,A1+.189)
    setway(1442100539,A2)
    setway(42293796,(Y2,A2))
    setway(42293798,(Y2,A2))
    setway(1270638673,10.955)
    setway(1270638677,(15.341,15.126,Y2,Y2,Y2))
    setway(1270638685,(14.983,15.126))
    setway(1270638648,(Y2,14.57))
    setway(1270638645,14.57)
    setway(1270638684,(Y2,12.361,12.633,14.983))
    return pins

# Control stage only. Retain the existing bridge shells until trims and
# portal-side fit-out are activated together.
INDOOR=frozenset()
def trim_generic(pack,name,attrs,v,f,idx):
    return v,f,idx
def fit_generic(w,out=None):
    return 0
