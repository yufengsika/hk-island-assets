"""Garden Road / 中銀大廈 • millimetre atlas → surveyed cut faces.

Only LandsD 11-SW-14A, B346831557701063C0, is eligible. No new mass,
foundation, spire or antenna. Caller keeps the ENTIRE registered GLTF0 mesh.
Inputs: project metres east/north from (834450,816250), Z = mPD.
base_tags(v, f) gives one material key per original triangle. After the shell
has been added, call furnish_boc(details, b, v, f, meta) once for this ID.

Survey: © Government of the Hong Kong Special Administrative Region and the
relevant organisations. Lands Department. Original rights retained in all copies.
https://download.map.gov.hk/api/3d-zip/GLTF0/11-SW-14A.zip
https://portal.csdi.gov.hk/csdi-webpage/doc/TNC
Design / optical references, no embedded photography:
https://www.bochk.com/en/aboutus/corpprofile/boctower.html
https://www.mplus.org.hk/en/magazine/a-conversation-with-sandi-pei-about-designing-i-m-peis-bank-of-china-tower/
https://commons.wikimedia.org/wiki/File:HK_Bank_of_China_Tower_2008_(2).jpg
https://commons.wikimedia.org/wiki/File:HK_Bank_of_China_Tower_View.jpg

Measured data drive all 12 upper boundaries (including the machinery notches),
two different entry elevations and the two separate mast cross-sections.
Inferred: the panel pitch, floor rhythm, intermediate fifth-band spring,
cladding profiles, fittings and finish colours. For environment art only.
"""
from math import radians, cos, sin, ceil
import numpy as np
import shapely as S
from meshkit import table, triang, parts

IDS = frozenset({'3468315577'})
CENTER = (240.750, -650.125, 0.)
YAW = radians(-15.8)
GROUP = '28 花園道 / China Tower'
Z = np.array((0., 0., 1.))
ALU = 'GR_Silver'
table([
    ('GR_Lapis','36546a',.175,.47,0,1,'mirror',.59),
    ('GR_Tide','3e6076',.158,.44,0,1,'mirror',.65),
    ('GR_Air','496b81',.17,.42,0,1,'mirror',.57),
    ('GR_Cove','2f495c',.19,.42,0,1,'mirror',.59),
    ('GR_Sky','688695',.196,.46,0,1,'mirror',.62),
    ('GR_Frit','284254',.214,.4,0,1,'mirror',.52),
    ('GR_Reveal','182e3b',.316,.33),
    ('GR_Gasket','18242b',.52,.03),
    ('GR_Fin','597080',.28,.63),
    ('GR_Heel','697d88',.304,.56),
    ('GR_Silver','dbe3e6',.286,.42),
    ('GR_Glint','eff2ec',.22,.49),
    ('GR_Satin','acbdc6',.31,.47),
    ('GR_Honed','716e68',.466,.075,0,1,'stone'),
    ('GR_Ash','858078',.423,.08,0,1,'stone'),
    ('GR_Buff','8d887f',.441,.08,0,1,'stone'),
    ('GR_Datum','4e5151',.31,.17,0,1,'stone',.18),
    ('GR_Copper','947451',.271,.68),
    ('GR_Lobby','314d52',.149,.33,0,1,'mirror',.57),
    ('GR_Shade','213940',.188,.38,0,1,'mirror',.48),
    ('GR_Light','fff2cf',.34,.05,.68),
])


def base_tags(v, f):
    """Vector of Unicode material keys; use np.unique(..., return_inverse=True)."""
    w = np.asarray(v, np.float64)[np.asarray(f, dtype=np.intp).reshape(-1, 3)]
    d = np.cross(w[:,1]-w[:,0], w[:,2]-w[:,0])
    length = np.linalg.norm(d, axis=1)
    nz = d[:,2] / np.maximum(length, 1.e-15)
    z = w[:,:,2].mean(axis=1)
    labels = np.full(len(w), 'GR_Frit', dtype='U16')
    labels[(z > 27.53) & (z < 36.65)] = 'GR_Reveal'
    labels[(z >= 36.65) & (nz > .53)] = 'GR_Air'
    labels[z <= 27.53] = 'GR_Honed'
    labels[(z <= 27.53) & (nz < -.48)] = 'GR_Datum'
    labels[(z < 27.53) & (nz > .6)] = 'GR_Ash'
    labels[(z < 27.53) & (length < .045)] = 'GR_Datum'
    labels[(z > 303.9) & (length < 3.4)] = 'GR_Heel'
    labels[z > 320.90] = 'GR_Satin'
    labels[(z > 328.1) & (nz > -.25)] = ALU
    return labels


def unit(v):
    return v / max(float(np.linalg.norm(v)), 1.e-10)


class Survey:
    """No fitting to a 2D outline. All masks use the 3D survey triangles."""
    def __init__(self, v, f):
        c, s = cos(YAW), sin(YAW)
        p = np.array(v, dtype=float, copy=True) - CENTER
        p[:,:2] = p[:,:2] @ np.array(((c,-s),(s,c)))
        self.p = p
        self.tri = p[np.asarray(f).reshape(-1,3)]
        t = self.tri
        self.d = np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0])
        self.s = np.linalg.norm(self.d, axis=1)
        self.nz = self.d / np.maximum(1.e-14, self.s[:,None])
        self.high = self.p[self.p[:,2] >= 36.635]

    def anchor(self, xyz):
        err = self.high - xyz
        d = np.einsum('ij,ij->i',err,err)
        j = d.argmin()
        if d[j] > .19**2:
            raise ValueError('GLTF0 fold has changed')
        return self.high[j]


class Face:
    """Project an oriented, connected wall back to its actual cut silhouette.

    Local drawing axes are the horizontal glazing direction and true up-slope.
    Outer cladding is mounted just beyond the highest source residual. Clipping
    is done in this 2D chart, never on the union of the tower's XY footprint.
    """
    def __init__(self, src, a, b, top, slope=False, tol=.146):
        mid = (a+b)*.5
        self.t = unit((b-a)*np.array((1.,1.,0.)))
        self.r = Z.copy()
        if slope:
            rise = top-mid
            self.r = unit(rise-self.t*(rise@self.t))
        self.n = np.cross(self.t, self.r)
        self.o = a.copy()
        if not slope:
            self.o[2] = min(a[2], b[2])
        self.width = float((b-a)@self.t)
        self.height = float((top-self.o)@self.r)
        self.ready = False
        if self.width < 1 or self.height < .5:
            return
        ix = (src.s > 1.e-4) & (src.nz@self.n > .986)
        t = src.tri[ix] - self.o
        off = t @ self.n
        keep = np.max(np.abs(off), axis=1) < tol
        xy = t[keep] @ np.stack((self.t,self.r),axis=-1)
        if not len(xy):
            return
        gate = S.box(-.04, -.015, self.width+.04, self.height+.015)
        lo = xy.min(axis=1)
        hi = xy.max(axis=1)
        valid = (lo[:,0] < self.width) & (lo[:,1] < self.height) & (hi[:,0] > 0) & (hi[:,1] > 0)
        if not valid.any():
            return
        polys = S.polygons(xy[valid])
        surf = S.union_all(polys[S.is_valid(polys)],grid_size=.002)
        # Coincident plinth edges can add lines and points to the clipped polygons.
        # Only 2D areas carry glass or tile. Keep the unaltered body mesh alongside.
        self.surf = S.intersection(surf.buffer(0),gate,grid_size=.002).buffer(0)
        if self.surf.area < .20*self.width*self.height:
            return
        self.o = self.o + self.n*(float(off[keep][valid].max())+.019)
        self.ready = True

    def pt(self, x, h, depth=0.):
        return self.o + x*self.t + h*self.r + depth*self.n

    def uv(self, p):
        d = p-self.o
        return np.array((d@self.t, d@self.r))

    def tiles(self, m, rects, keys, depth):
        """Clip individual vision lights and enamel frit to the detected wall."""
        if not rects:
            return
        boxes = S.box(*np.asarray(rects).T)
        cut = S.intersection(boxes,self.surf,grid_size=.002)
        for i, poly in enumerate(cut):
            if poly.is_empty:
                continue
            k = keys if isinstance(keys,str) else keys[i]
            for g in parts(poly):
                if g.area < .001:
                    continue
                xy, f = triang(g)
                if xy is None or not len(f):
                    continue
                p = self.pt(0,0,depth) + xy[:,:1]*self.t + xy[:,1:]*self.r
                m.add(p,f,k)

    def strip(self, m, a, b, width, depth, kind='bar'):
        """Constant projected width. A folded metal section, not a flat decal."""
        seg = S.LineString([a,b])
        # Narrow tolerance for a line exactly coincident with a sloping arris.
        for piece in S.get_parts(S.intersection(self.clearance,seg)):
            if piece.geom_type != 'LineString' or piece.length < .12:
                continue
            u, v = piece.coords[0],piece.coords[-1]
            p, q = self.pt(*u,depth),self.pt(*v,depth)
            axis = unit(q-p)
            across = np.cross(self.n,axis)
            if kind == 'fin':
                profile = ((-.5,-.061),(-.5,0),(.5,0),(.5,-.061))
                mats = ('GR_Gasket','GR_Fin','GR_Reveal')
            elif kind == 'lip':
                profile = ((-.5,-.033),(-.5,0),(.5,0),(.5,-.033))
                mats = ('GR_Reveal','GR_Heel','GR_Gasket')
            else:
                profile = ((-.5,-depth-.022),(-.5,-.042),(-.456,-.014),
                           (-.39,0),(.36,0),(.455,-.012),(.5,-.05),(.5,-depth-.022))
                mats = ('GR_Heel','GR_Satin','GR_Glint',ALU,'GR_Satin','GR_Heel','GR_Reveal')
            section = np.array([across*(width*x)+self.n*h for x,h in profile])
            e1, e2 = p+section,q+section
            for j,k in enumerate(mats):
                m.quad(e1[j],e2[j],e2[j+1],e1[j+1],k)
            if kind == 'bar':
                for j in range(1,len(profile)-1):
                    m.tri(e1[0],e1[j],e1[j+1],'GR_Satin')
                    m.tri(e2[0],e2[j+1],e2[j],'GR_Satin')

    @property
    def clearance(self):
        if not hasattr(self,'_margin'):
            self._margin = S.buffer(self.surf,.019,quad_segs=2)
        return self._margin


def lights(m, face, variant, folded=False, roof=False):
    """Steady full-height sticks, faint transoms, darker floor edges.
    No fake office-window atlas and no randomized lit/dark checkerboard.
    """
    w,h = face.width,face.height
    nx = 22 if folded else 32
    step = w/nx
    if roof:
        lines = np.linspace(0,h,17)
    else:
        # Infer a four-metre curtain rhythm between surveyed truss nodes.
        z0 = float(face.o[2])
        levels = (36.647,87.218,139.041,191.061,243.030,294.998,321.121)
        lines = [0.]
        for a,b in zip(levels,levels[1:]):
            for z in np.linspace(a,b,14 if a < 294.9 else 8)[1:]:
                if .14 < z-z0 < h-.14:
                    lines.append(float(z-z0))
        lines.append(h)
    colors = (('GR_Tide','GR_Lapis','GR_Air'),('GR_Lapis','GR_Cove','GR_Tide'),
              ('GR_Tide','GR_Air','GR_Lapis'),('GR_Lapis','GR_Tide','GR_Cove'))
    palette = colors[variant%len(colors)]
    panels, tints, spandrel = [],[],[]
    for j,(lo,hi) in enumerate(zip(lines,lines[1:])):
        reveal = .068 if roof else min((hi-lo)*.215,.76)
        spandrel.append((0,lo+.008,w,lo+reveal))
        for i in range(nx):
            x,y = step*i,step*(i+1)
            panels.append((x+.026,lo+reveal+.019,y-.026,hi-.027))
            if roof:
                tint = 'GR_Sky' if (i//3+variant)%7 else 'GR_Air'
            else:
                # Four-to-eight bay reflection runs, with occasional blind runs.
                tint = palette[1 if (i+3*variant)//5%5==1 else 0]
                if j%13 in (4,5) and (i+variant)%19 in (6,7,8,9):
                    tint = palette[2]
            tints.append(tint)
    face.tiles(m,panels,tints,.016)
    face.tiles(m,spandrel,'GR_Fin' if roof else 'GR_Cove',.005)
    for j in range(1,nx):
        x = step*j
        face.strip(m,(x,0),(x,h),.073 if j%4 else .095,.078,'fin')
    for y in lines[1:-1]:
        face.strip(m,(0,y),(w,y),.067,.058,'lip')


def wall(m, src, left, right, top_left, top_right, marks, variant, folded):
    face = Face(src,left,right,max((top_right,top_left),key=lambda p:p[2]))
    if not face.ready:
        return 0
    lights(m,face,variant,folded)
    L,R = face.uv(left),face.uv(right)
    TL,TR = face.uv(top_left),face.uv(top_right)
    if folded:
        # The interior arris is half a module higher. A zigzag between these
        # truss nodes is the continuation of each exterior giant X, not a new X.
        outer,inner = (L,R) if L[1] < R[1] else (R,L)
        for j, (a,b) in enumerate(zip(marks,marks[1:])):
            p = np.array((outer[0],a-face.o[2]))
            q = np.array((inner[0],(a+b)*.5-face.o[2]))
            if j==0:
                q = inner
            r = np.array((outer[0],b-face.o[2]))
            face.strip(m,p,q,1.32,.257)
            face.strip(m,q,r,1.32,.273)
        face.strip(m,r, TR if L[1] < R[1] else TL,1.32,.257)
    else:
        for a,b in zip(marks,marks[1:]):
            y,z = a-face.o[2], b-face.o[2]
            # One continuous member and two coped ends at the crossing.
            x = face.width
            face.strip(m,(0.,y),(x,z),1.39,.273)
            mid = np.array((.5*x,.5*(y+z)))
            v = unit(np.array((-x,z-y)))
            face.strip(m,(x,y),mid-.683*v,1.39,.258)
            face.strip(m,mid+.683*v,(0.,z),1.39,.258)
        face.strip(m,TL,TR,.64,.289)
        face.strip(m,L,R,.68,.284)
    # Rounded-off survey coordinates on a return must not create visible gaps.
    # Pair of narrow vertical covers belong to the adjacent faces separately.
    inset = np.array((.252,0.))
    face.strip(m,L+inset,TL+inset,1.22,.295)
    face.strip(m,R-inset,TR-inset,1.22,.308)
    return 1


def roof(m, src, left, right, peak, j):
    face = Face(src,left,right,peak,slope=True)
    if not face.ready:
        return 0
    lights(m,face,j,roof=True)
    l,r,p = face.uv(left),face.uv(right),face.uv(peak)
    face.strip(m,l,r,.62,.205)
    face.strip(m,l,p,.88,.217)
    face.strip(m,r,p,.88,.23)
    # A recessed, black service louvre on the sloping upper lights, clipped
    # to the real surface. Keep the mast sockets clear on the highest face.
    x = face.width*(.41 if j%2==0 else .59)
    y = face.height*(.46 if j==3 else .54)
    face.tiles(m,[(x-1.08,y-.72,x+1.08,y+.72)],'GR_Gasket',.093)
    for yy in np.linspace(y-.60,y+.6,7):
        face.strip(m,(x-1.,yy),(x+1.,yy),.082,.14,'lip')
    return 1


def node_set(src):
    a = src.anchor
    sw = a((-26.02,-26.13,36.647))
    se = a((25.97,-26.15,36.647))
    nw = a((-26.04,25.99,36.647))
    ne = a((25.98,25.97,36.647))
    nw1 = a((-26.04,25.99,87.218))
    ne1 = a((26.02,25.94,87.218))
    nw2 = a((-26.04,25.99,139.041))
    sw2 = a((-25.98,-26.06,139.041))
    ne3 = a((26.02,25.94,191.061))
    se3 = a((25.91,-26.07,191.061))
    sw5 = a((-25.98,-26.07,294.997))
    se5 = a((25.91,-26.07,294.999))
    a1 = a((.03,-.09,112.925))
    a2 = a((.03,-.09,165.183))
    a3 = a((-.04,-.15,217.077))
    a5 = a((-.04,-.16,321.121))
    # Outward-facing orientation as viewed from the street, left to right.
    straight = [(ne,nw,ne1,nw1),(nw,sw,nw2,sw2),(se,ne,se3,ne3),(sw,se,sw5,se5)]
    folds = [(a1,nw1,a2,nw2),(ne1,a1,ne3,a3),(se3,a3,se5,a5),(a2,sw2,a5,sw5)]
    roofs = [(ne1,nw1,a1),(nw2,sw2,a2),(se3,ne3,a3),(sw5,se5,a5)]
    band = [sw[2],nw1[2],nw2[2],ne3[2],(ne3[2]+se5[2])*.5,(sw5[2]+se5[2])*.5]
    return straight,folds,roofs,band


def low_panel(src, a, b, top, tolerance=.14):
    p,q = np.array(a,dtype=float),np.array(b,dtype=float)
    r = p.copy()
    r[2] = top
    return Face(src,p,q,r,tol=tolerance)


def plinth(m, face, glass=False, entrance=False, plant=False):
    if not face.ready:
        return
    h,w = face.height,face.width
    nx = max(2,round(w/(1.35 if glass else 1.84)))
    if entrance:
        nx = 2*max(1,round(nx*.5))
    dx = w/nx
    if glass:
        levels = [.036, min(h-.06,2.86)]
        if h > 3.1:
            levels.extend(np.linspace(2.86,h-.035,max(2,1+round((h-2.86)/2.91)))[1:])
    elif plant:
        levels = np.linspace(.018,h-.018,9)
    else:
        levels = np.linspace(.019,h-.019,max(2,1+round(h/.92)))
    rects, textures = [],[]
    for j,(z,hi) in enumerate(zip(levels,levels[1:])):
        for i in range(nx):
            x = i*dx
            q = .045 if glass else .012
            rects.append((x+q,z+.01,x+dx-q,hi-.01))
            if glass:
                mat = 'GR_Lobby' if j==0 or (i//3)%2 else 'GR_Shade'
            elif plant:
                mat = 'GR_Shade' if i%6 else 'GR_Cove'
            else:
                mat = ('GR_Ash','GR_Buff','GR_Ash','GR_Ash','GR_Honed')[(i*7+j*3+i*j)%5]
            textures.append(mat)
    face.tiles(m,rects,textures,.015)
    for y in levels[1:-1]:
        if glass or plant:
            face.strip(m,(0,y),(w,y),.082 if glass else .052,.071,'lip')
    if not glass and not plant:
        face.tiles(m,[(0,.03,w,min(h,.39))],'GR_Datum',.031)
        return
    for i in range(nx+1):
        x = i*dx
        face.strip(m,(x,.01),(x,h-.01),.104 if glass else .075,.102 if glass else .084,'fin')
    if not entrance:
        return
    # Do not bridge a void in the source. Door pulls are fastened only on
    # surveyed portal leaves, never on the openings/returns to either side.
    for i in (nx//2-2,nx//2,nx//2+2):
        x = i*dx
        if not .32 < x < w-.32:
            continue
        for side in (-1,1):
            a = x+side*.175
            if not S.covers(face.surf,S.box(a-.05,.67,a+.05,1.74)):
                continue
            for z in (.78,1.63):
                m.pipe(face.pt(a,z,.016),face.pt(a,z,.146),.021,'GR_Copper',10)
                m.pipe(face.pt(a,z,.014),face.pt(a,z,.044),.037,'GR_Heel',12)
            m.pipe(face.pt(a,.705,.143),face.pt(a,1.7,.143),.023,'GR_Satin',12)
    face.tiles(m,[(0,.042,w,.157),(0,2.935,w,3.016)],'GR_Copper',.08)
    face.tiles(m,[(0,1.405,w,1.431)],'GR_Satin',.021)


def entrances(m, src):
    # Two separate grade levels. The existing canopy and recessed returns are
    # from LandsD. Sheet joints, light wells and door hardware are inferred.
    for a,b,hi in [
        ((21.1,26.69,7.37),(7.39,26.69,7.37),17.53),
        ((-7.4,26.66,7.33),(-21.2,26.66,7.33),17.55),
        ((-26.74,18.4,7.46),(-26.74,-18.4,7.46),17.47),
        ((26.69,-18.3,7.46),(26.69,18.3,7.46),17.47),
    ]:
        plinth(m,low_panel(src,a,b,hi))
    for a,b,hi in [
        ((18.3,24.5,25.87),(-18.3,24.5,25.87),27.55),
        ((-21.13,-22.09,14.),(-8.48,-22.09,14.),27.59),
        ((8.09,-22.09,14.),(18.48,-22.09,14.),27.59),
        ((-8.43,-22.09,22.3),(8.,-22.09,22.3),27.59),
        ((7.68,25.81,21.04),(-7.68,25.81,21.04),24.63)
    ]:
        plinth(m,low_panel(src,a,b,hi),glass=True)
    plinth(m,low_panel(src,(7.,22.065,7.48),(-7.,22.065,7.48),12.8,.2),glass=True,entrance=True)
    plinth(m,low_panel(src,(-7.96,-25.31,13.98),(7.63,-25.31,13.98),17.84,.15),glass=True,entrance=True)
    for a,b in [
        ((25.85,25.97,27.66),(-25.93,25.97,27.66)),
        ((-26.03,25.88,27.66),(-26.03,-26.,27.66)),
        ((-25.91,-26.12,27.66),(25.86,-26.12,27.66)),
        ((25.98,-26.02,27.66),(25.98,25.85,27.66))
    ]:
        plinth(m,low_panel(src,a,b,36.62),plant=True)
    t = src.tri
    # Verify the soffit, not just its plan location, before hanging anything.
    test = (np.abs(t[:,:,2]-17.91).max(axis=1)<.09) & (src.nz[:,2]<-.96)
    test &= (t[:,:,1].min(axis=1)<-30.66) & (t[:,:,1].max(axis=1)<-25.85)
    if src.s[test].sum() < 65.:
        return
    for i in range(12):
        x = -8.402+(i+.5)*1.365
        for j in range(4):
            y = -30.71+(j+.5)*1.142
            m.box((x,y,17.879),(1.348,1.128,.047),'GR_Satin')
            if i%2 and j in (0,2):
                m.pipe((x,y,17.847),(x,y,17.863),.115,'GR_Reveal',16)
                m.pipe((x,y,17.842),(x,y,17.85),.074,'GR_Light',16)
    for z,size,k in ((18.38,.072,'GR_Satin'),(18.17,.303,'GR_Heel'),(17.98,.047,'GR_Copper')):
        m.box((-.21,-30.851,z),(16.44,.058,size),k)
    for x in np.linspace(-8.37,7.95,13):
        m.box((x,-30.883,18.172),(.017,.013,.31),'GR_Reveal')


def collars(m, src):
    # Measure each mast separately. Its centre drifts and the shaft tapers.
    # The lattice tie between the shafts is already present, as are the tips.
    t = src.tri[src.tri[:,:,2].max(axis=1)>331.]
    a,b = t.reshape(-1,3),t[:,[1,2,0]].reshape(-1,3)
    count = 0
    for z in (332.,340.,346.,353.,361.,369.,372.):
        hit = (a[:,2] < z) & (b[:,2] >= z)
        p,q = a[hit],b[hit]
        cut = p+(q-p)*((z-p[:,2:])/(q[:,2:]-p[:,2:]))
        for sign in (-1,1):
            pts = cut[cut[:,0]*sign > 0]
            if len(pts) < 6:
                continue
            lo,hi = pts.min(axis=0),pts.max(axis=0)
            r = .5*(hi-lo)
            if not (.2 < r[0] < .49 and abs(r[1]-r[0]) < .023):
                continue
            center = .5*(lo+hi)
            m.pipe(center-Z*.066,center+Z*.031,r[0]+.035,'GR_Heel',24)
            m.pipe(center+Z*.031,center+Z*.069,r[0]+.047,'GR_Glint',24)
            count += 1
    return count


def furnish_boc(details,b,v,f,meta):
    """Attach only to registered GLTF0 surfaces. Returns added triangle count."""
    if str(b.get('id',''))[:10] not in IDS or len(v)<20 or len(f)<20:
        return 0
    src = Survey(v,f)
    if len(src.high)<10:
        return 0
    try:
        sides,cuts,lids,levels = node_set(src)
    except ValueError:
        # A future survey revision should remain intact if its nodes changed.
        return 0
    attrs = dict(meta or {})
    for k in ('name','group','origin','angle','pivot','layer'):
        attrs.pop(k,None)
    attrs.setdefault('csuid',b['id'])
    attrs.update(bottom=float(src.p[:,2].min()),top=float(src.p[:,2].max()))
    def piece(label):
        return details.mesh('BOC · '+label,GROUP,CENTER,YAW,**attrs)
    before = details.nf
    n = 0
    for i,(nodes,count,name) in enumerate(zip(sides,(1,2,3,5),('North','West','East','South'))):
        m = piece(name+' / diagonals')
        n += wall(m,src,*nodes,levels[:count+1],i,False)
        m.done()
    for i,(nodes,start,stop,name) in enumerate(zip(cuts,(1,1,3,2),(2,3,5,5),('NW','NE','SE','SW'))):
        m = piece(name+' / recessed fold')
        n += wall(m,src,*nodes,levels[start:stop+1],i+1,True)
        m.done()
    m = piece('Roof / sloped glazing and vents')
    for i,nodes in enumerate(lids):
        n += roof(m,src,*nodes,i)
    m.done()
    m = piece('Crown / measured shaft collars')
    rings = collars(m,src)
    m.done()
    m = piece('Garden Road / granite and two-level portals')
    entrances(m,src)
    m.done()
    added = details.nf-before
    print('BOC 3468315577',n,'of 12 registered faces,',rings,'collars,',added,'detail triangles',flush=True)
    return added
