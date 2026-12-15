"""Three original, unbranded drinks. Product roots are at individual base centres."""
from vendor_core import *

from vendor_points import ITEMS

def lime(m,x,z,rad,r,key):
    inner='Citrus' if key=='Tea' else 'Peel'
    print_dot(m,x,z,rad,rad,r,'Vanilla',.00028,36)
    for i in range(8):
        a,b=i*pi/4+.052,(i+1)*pi/4-.052
        pts=[(x+rad*.87*cos(a+(b-a)*i/6),z+rad*.87*sin(a+(b-a)*i/6)) for i in range(7)]
        pts+=[(x+.0016*cos(b),z+.0016*sin(b)),(x+.0016*cos(a),z+.0016*sin(a))]
        print_patch(m,pts,r,inner if i%2==0 else 'Pulp',.00046)
    print_patch(m,[(x-.002,z+rad-.0007),(x-.008,z+rad+.0044),(x-.017,z+rad+.0047),
                   (x-.014,z+rad),(x-.009,z+rad-.002)],r,'Grove',.00059)

def pull_tab(m,r,h):
    # Compression seam, scored interior, returned-aluminium lever and pivot.
    m.ring((0,0,h-.0011),(0,0,1),r-.006,.00107,'Silver',52,8)
    m.ring((0,0,h-.00325),(0,0,1),r-.009,.00052,'Aluminium',48,6)
    lever=[(.007*cos(tau*j/24),.003+.0118*sin(tau*j/24),h-.00214) for j in range(24)]
    m.path(lever,.00142,'Inox',7,True)
    m.ell((0,-.0008,h-.00234),(.0063,.0049,.00079),'Silver',16,6)
    m.cyl(0,0,h-.00142,.00224,.001,'CastSteel',18)
    m.path([(.009*cos(tau*j/23),-.010+.0069*sin(tau*j/23),h-.00379) for j in range(23)],.00024,'Graphite',5,True)
    m.ring((0,0,.00085),(0,0,1),r-.0065,.00078,'Aluminium',44,7)

def can(m,key):
    s=ITEMS[key];r=s['r'];h=s['h']
    stripe='Grove' if key=='Tea' else 'RedEnamel'
    turn(m,[(r-.0067,.0001),(r-.0053,.001),(r-.0026,.0033),(r-.0007,.0059),(r,.0088),
          (r,h-.0167),(r-.00033,h-.0147),(r-.00182,h-.0113),(r-.0049,h-.0077),(r-.0063,h-.0058),
          (r-.0062,h-.003),(r-.0080,h-.0031),(r-.009,h-.00394)],
        ['Aluminium','Silver','Silver',stripe,s['accent'],s['accent'],stripe,stripe,stripe,'Silver','Inox','Silver'],56)
    pull_tab(m,r,h)
    for zz,hh,col in [(.0099,.0014,'Vanilla'),(.0135,.002,stripe),(h-.0182,.0013,'Vanilla')]:
        wrap_band(m,r,zz,zz+hh,col,d=.000105,n=56)
    if key=='Tea':
        wrap_band(m,r,.079,.111,'Grove',d=.00012,n=56)
        for zz in [.076,.112]:wrap_band(m,r,zz,zz+.0015,'Vanilla',d=.00013,n=56)
        lime(m,.000,.045,.0214,r,key)
        caption(m,'檸檬茶',0,0,.099,.062,.0165,'Vanilla',.00018,r,.00069)
        caption(m,'LEMON TEA',0,0,.0847,.048,.0059,'Pulp',.00016,r,.00066)
        caption(m,'350 mL',.026,0,.0202,.019,.0035,'Grove',.00017,r,.00051)
        for i in range(5):
            x=-.056-i*.004
            print_patch(m,[(x,.025),(x+.012,.025),(x+.027,.068),(x+.023,.068)],r,'Citrus',.00022+i*.00004)
    else:
        wrap_band(m,r,.028,.055,'RedEnamel',d=.00012,n=56)
        lime(m,0,.074,.0162,r,key)
        caption(m,'橙汽水',0,0,.042,.060,.0153,'Vanilla',.000175,r,.0008)
        caption(m,'ORANGE SODA',0,0,.021,.048,.0052,'Vanilla',.00017,r,.00052)
        for ix in [-1,1]:
            for j in range(9):
                x=ix*(.023+.003*(j%3)+.009*abs(sin(j)))
                z=.059+j*.0045
                print_dot(m,x,z,.0015+.00052*(j%3),.0015+.00052*(j%3),r,'Pulp' if j%2==1 else 'Vanilla',.00029,10)
        caption(m,'330 mL',-.047,0,.022,.017,.0035,'Vanilla',.00017,r,.00051)
    # Side handling stripe and fine batch strokes in relief, not an actual barcode.
    for j in range(18):
        a=2.14+j*.035
        wrap_band(m,r,.024,.058 if j%4 else .060,'Bakelite',a,a+(.012 if j%3 else .023),1,.00026)
    for j in range(6):
        wrap_band(m,r,.070+j*.003,.071+j*.003,'Vanilla',2.65,3.15+.05*(j%2),6,.00028)

def water(m):
    # Five lobed PET foot, deep gripping ribs, short neck and tamper band.
    r=.033
    for j in range(5):
        a=j*tau/5
        m.ell((.017*cos(a),.017*sin(a),.008),(.0137,.0137,.008),'Bottle',12,6)
    profile=[(.018,.003),(.027,.004),(.0317,.009),(.033,.014)]
    for h in [.019,.030,.041,.052,.063,.074]:
        profile.extend([(.033,h),(.0309,h+.0013),(.0308,h+.0027),(.033,h+.0042)])
    profile.extend([(.0324,.080),(.0318,.081),(.0318,.133),(.033,.134)])
    for h in [.137,.145,.153]:
        profile.extend([(.033,h),(.0315,h+.0013),(.0316,h+.0028),(.0329,h+.0042)])
    profile.extend([(.0325,.160),(.0312,.165),(.0293,.169),(.0259,.173),(.019,.178),(.015,.182),(.0138,.185),(.0138,.194)])
    turn(m,profile,'Bottle',40)
    turn(m,[(.019,.0064),(.029,.011),(.0299,.015),(.02993,.157),(.02955,.162),(.0263,.169),(.0235,.171)],'Liquid',40)
    turn(m,[(.016,.184),(.0165,.185),(.0165,.187),(.014,.1878),(.014,.188),
        (.0153,.189),(.0153,.1914),(.014,.1916),(.01545,.1923),(.01545,.2048),(.0145,.206)],
        ['Glacier','Glacier','Glacier','Bottle','Marine','SeaBlue','SeaBlue','Marine','SeaBlue','SeaBlue'],40)
    for j in range(42):
        a=tau*j/42
        m.box((.01551*sin(a),-.01551*cos(a),.1987),(.00061,.00046,.0104),'Marine',(0,0,a))
    m.ring((0,0,.20587),(0,0,1),.012,.000125,'Marine',36,6)
    turn(m,[(.03205,.0815),(.03209,.1325)],'Vanilla',52)
    r=.03209
    wrap_band(m,r,.08155,.095,'SeaBlue',d=.0001,n=52)
    wrap_band(m,r,.129,.13235,'Marine',d=.00012,n=52)
    for i,sz in enumerate((.033,.022,.014)):
        x0=-.018+.013*i
        print_patch(m,[(x0-sz,.1165),(x0,.128),(x0+sz,.1165)],r,['Glacier','Marine','SeaBlue'][i],.00024+i*.00014)
    caption(m,'礦泉水',0,0,.106,.056,.015,'SeaBlue',.00017,r,.00074)
    caption(m,'SPRING WATER',0,0,.090,.052,.0055,'Enamel',.00017,r,.00064)
    caption(m,'500 mL',.045,0,.089,.021,.0038,'Enamel',.00017,r,.0006)

def make_item(key):
    m=Mesh('Vend_Out_'+key)
    water(m) if key=='Water' else can(m,key)
    ob=m.finish(uv=False)
    for k in ('ml','zh','en','price'):ob[k]=ITEMS[key][k]
    ob['sku']=key
    ob['use']='dispense'
    return ob
