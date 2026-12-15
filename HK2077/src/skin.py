"""Long-distance facades. A regular bay schedule tied to the planar tangent
keeps mullions vertical on every side of a measured parcel. This layer applies
only to context shells. Close curtain systems remain separately modelled.
"""
CONCRETE={'city_town':(3.16,2.88),'city_housing':(3.01,3.15),'city_sand':(3.24,3.29),
          'city_cement':(3.25,3.77),'hk0_oldblock':(3.12,2.86),'hk0_wheat':(3.17,3.15),
          'hk0_whitetower':(3.26,3.3),'hk0_sandclad':(3.09,3.1),'hk0_creamwall':(3.08,3.16)}
BAND={'city_pinstripe':(3.85,2.85),'city_flint':(4.01,2.14),'city_glacier':(3.92,1.76),
      'city_cool':(3.98,2.1),'city_smoke':(4.16,2.22),'city_plinth':(4.88,4.95),
      'hk0_officeband':(4.03,1.9),'hk0_blueband':(4.17,1.8),'hk0_bronzeband':(3.87,2.11),
      'hk0_pearlband':(3.96,2.17),'hk0_at_harbour':(4.23,1.93)}
MOD={**CONCRETE,**BAND}
def field(t,p,key,geo,col):
    from finishes import make,color_ramp,noise,bump,mix,scale_point
    L=t.links.new
    def calc(op,a,b,name,x,y):
        m=make(t,'ShaderNodeMath',name,x,y);m.operation=op
        for i,value in enumerate([a,b]):
            if isinstance(value,(float,int)):m.inputs[i].default_value=value
            elif value is not None:L(value,m.inputs[i])
        return m.outputs[0]
    def vec(op,a,b,name,x,y):
        m=make(t,'ShaderNodeVectorMath',name,x,y);m.operation=op
        L(a,m.inputs[0])
        if isinstance(b,tuple):m.inputs[1].default_value=b
        else:L(b,m.inputs[1])
        return m.outputs[1 if op=='DOT_PRODUCT' else 0]
    def rang(field,name,low,high,x,y):
        node=make(t,'ShaderNodeMapRange',name,x,y)
        node.inputs['From Min'].default_value=low;node.inputs['From Max'].default_value=high
        L(field,node.inputs[0]);node.clamp=True
        return node.outputs[0]
    def balance(curve,gain,pedestal,x,y,title):
        m=make(t,'ShaderNodeMath',title,x,y);m.operation='MULTIPLY_ADD'
        L(curve,m.inputs[0]);m.inputs[1].default_value=gain;m.inputs[2].default_value=pedestal
        return m.outputs[0]
    geo.location=(-3396,430)
    position=geo.outputs['Position']
    normal=geo.outputs['True Normal']
    h,w=MOD[key];stone=key in CONCRETE
    tangent=vec('CROSS_PRODUCT',normal,(0,0,1),'Planar tangent',-3145,700)
    ax=vec('DOT_PRODUCT',position,tangent,'Bay axis in metres',-2901,743)
    ht=vec('DOT_PRODUCT',position,(0,0,1),'Absolute datum',-2901,230)
    storey=calc('DIVIDE',ht,h,'Storeys',-2657,216)
    bay=calc('DIVIDE',ax,w,'Bays',-2657,716)
    def slot(v,width,y):
        a=calc('FRACT',v,None,'Local position',-2413,y)
        b=calc('SUBTRACT',a,.5,'Centre',-2184,y)
        c=calc('ABSOLUTE',b,None,'Centre distance',-1959,y)
        return rang(c,'External frame',width+.046,width,-1734,y)
    u=slot(bay,.318 if stone else .455,742)
    v=slot(storey,.258 if stone else .363,204)
    pane=calc('MULTIPLY',u,v,'Clear area',-1462,537)
    # Smoothly band-limit the pattern beyond the useful screen resolution.
    d=make(t,'ShaderNodeCameraData','Distance to facade',-1932,-284)
    range0=rang(d.outputs['View Distance'],'Silhouette distance',5200,1480,-1669,-246)
    f=balance(range0,.93,.04,-1417,-167,'Attenuate fine contrast')
    gain=calc('MULTIPLY',pane,f,'Aperture coverage',-1185,197)
    f2=balance(range0,-.31,.31,-1198,-146,'Subpixel glazing')
    coverage=calc('ADD',gain,f2,'Glazing share',-952,126)
    a=scale_point(t,position,(.036,.036,.228),-2738,-421)
    stories=noise(t,a,1.,1.25,.31,-2426,-432,'Groups of blinds')
    # Floor-dependent shifts share a tenancy instead of toggling independent pixels.
    limits=[(.29,(.014,.026,.033)),(.53,(.041,.079,.096)),(.74,(.153,.173,.158))]
    if stone:limits=[(.31,(.019,.03,.033)),(.56,(.047,.068,.074)),(.75,(.128,.118,.098))]
    glazing=color_ramp(t,'Room depth and shades',stories,limits,-1926,-731)
    base=tuple(max(.064 if not stone else .12,k*(.856 if stone else .92)) for k in col[:3])
    face=color_ramp(t,'Cladding and floor slab',stories,[(.275,tuple(q*.74 for q in base)),(.746,base)],-1634,1049)
    albedo=mix(t,face,glazing,coverage,-626,899,'Recessed window fields')
    L(albedo,p.inputs['Base Color'])
    rough=balance(coverage,-.382 if stone else -.28,.678 if stone else .502,-506,423,'Concrete to glazing')
    tint=balance(coverage,.271,.056 if stone else .186,-514,133,'Metallic frame share')
    L(rough,p.inputs['Roughness']);L(tint,p.inputs['Metallic'])
    b=bump(t,p,gain,.27,.063,-392,-150,'Shallow recessed return');b.invert=True
    # A controllable, grouped night circuit. It is off in the native daylight state.
    # Tenancies are discrete in height. Use the flat-surface tangent to
    # group adjacent rooms, splitting whole-storey ribbons at night.
    level=calc('FLOOR',storey,None,'Tenancy floor',-2674,-1281)
    bays=calc('FLOOR',calc('DIVIDE',bay,2 if stone else 4,'Suite',-2892,-937),None,'Lease',-2645,-934)
    combo=make(t,'ShaderNodeCombineXYZ','Per-floor identity',-2256,-1002)
    L(bays,combo.inputs[0]);L(level,combo.inputs[1])
    front=vec('DOT_PRODUCT',position,normal,'Frontage alignment',-2898,-1588)
    L(calc('FLOOR',front,None,'Frontage run',-2604,-1610),combo.inputs[2])
    rnd=make(t,'ShaderNodeTexWhiteNoise','Suite schedule',-2019,-1118);rnd.noise_dimensions='3D'
    L(combo.outputs[0],rnd.inputs['Vector'])
    a=balance(stories,.52,.0,-1804,-852,'Contiguous room share')
    b=balance(rnd.outputs[0],.48,0.,-1794,-1224,'Separate tenancies')
    tenancy=calc('ADD',a,b,'Active tenants',-1499,-991)
    gate=rang(tenancy,'Active rooms',.628 if stone else .526,.772 if stone else .674,-1139,-598)
    colours=[(.184,(1.,.492,.211)),(.484,(.82,.596,.365)),(.815,(.631,.744,.858))]
    colour=color_ramp(t,'Lamp type',stories,colours,-1066,-1091)
    L(colour,p.inputs['Emission Color'])
    occ=calc('MULTIPLY',gate,coverage,'Occupied fenestration',-873,-513)
    strength=calc('MULTIPLY',occ,0.,'Evening circuit',-628,-532)
    strength.node.name='2077 · Interiors'
    p.inputs['Emission Color'].default_value=(1.,.681,.383,1.) if stone else (.947,.871,.714,1.)
    L(strength,p.inputs['Emission Strength'])
