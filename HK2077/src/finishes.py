"""Meter-calibrated materials. All authored node trees stay inside the blend file."""
import math
def make(tree,t,label,x,y):
    node=tree.nodes.new(t);node.location=(x,y);node.label=label;node.width=194
    return node
def color_ramp(tree,label,field,colours,x,y):
    r=make(tree,'ShaderNodeValToRGB',label,x,y);r.width=242
    e=r.color_ramp.elements
    for i,(pos,rgb) in enumerate(colours):
        a=e[i] if i<2 else e.new(pos)
        a.position=pos;a.color=(*rgb,1.)
    tree.links.new(field,r.inputs['Fac'])
    return r.outputs[0]
def noise(tree,point,scale,detail,rough,x,y,caption):
    n=make(tree,'ShaderNodeTexNoise',caption,x,y)
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=rough
    tree.links.new(point,n.inputs['Vector'])
    return n.outputs['Fac']
def bump(t,p,field,strength,dist,x,y,title):
    b=make(t,'ShaderNodeBump',title,x,y)
    b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist
    t.links.new(field,b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
    return b
def scale_point(t,pt,amount,x,y):
    m=make(t,'ShaderNodeVectorMath','Direction · real metres',x,y);m.operation='MULTIPLY'
    m.inputs[1].default_value=amount
    t.links.new(pt,m.inputs[0]);return m.outputs[0]
def mix(t,a,b,f,x,y,title):
    m=make(t,'ShaderNodeMix',title,x,y);m.data_type='RGBA'
    t.links.new(a,m.inputs[6]);t.links.new(b,m.inputs[7])
    if isinstance(f,float):m.inputs[0].default_value=f
    else:t.links.new(f,m.inputs[0])
    return m.outputs[2]
def surface(t,p,name,color,metal,rough,alpha,emit):
    k=name.lower()
    geo=make(t,'ShaderNodeNewGeometry','Grid coordinates · metres',-1320,270)
    pos=geo.outputs['Position']
    sea=k=='city_sea'
    rock=k in ('outer_moss','city_slope','city_land','city_plaza')
    road=k in ('city_tarmac','kw_road','kw_road2','wk_asphalt','kw_bay','ad_asphalt','ad_bay','ad_macadam')
    glass=alpha<.998 or (metal>.18 and rough<.295 and any(x in k for x in ('glass','hk0_','window','tint','blue','glacier','fabric','green','fab_','mirr','glaze','ice')))
    import skin
    if k in ('cab_red','cab_silver','cab_bus','cab_fairing','wk_rubine','ea_a','ea_b','ea_c','ea_silver','ea_foil'):
        f=noise(t,pos,522.,1.1,.395,-749,299,'Scatter · aluminium flakes')
        r=color_ramp(t,'Two-stage lacquer',f,[(.196,(.179,.179,.179)),(.798,(.306,.306,.306))],-434,275)
        t.links.new(r,p.inputs['Roughness'])
        p.inputs['Coat Weight'].default_value=.667
        p.inputs['Coat Roughness'].default_value=.089
        p.inputs['Coat IOR'].default_value=1.48
    elif k.startswith('sky_') and k.split('_')[1] in ('pale','ash','sand','warm','straw','greige','mist','smoke') or k in ('lob_pearl','lob_sand','lob_floor','lob_grit'):
        grain=noise(t,pos,126.,1.18,.414,-966,627,'Polished aggregate')
        smooth=noise(t,pos,.946,3.,.455,-966,244,'Stone beds')
        chips=color_ramp(t,'Light and dark fines',grain,[(.275,tuple(q*.553 for q in color[:3])),(.475,tuple(q*.922 for q in color[:3])),(.735,tuple(q*1.14 for q in color[:3]))],-618,626)
        gloss=color_ramp(t,'Polished walking paths',smooth,[(.35,(.216,)*3),(.646,(.362,)*3)],-618,298)
        t.links.new(chips,p.inputs['Base Color']);t.links.new(gloss,p.inputs['Roughness'])
        bump(t,p,grain,.26,.00045,-415,-52,'Mineral cut')
    elif k.startswith('canopy_'):
        n=noise(t,pos,1.13,2.03,.56,-909,554,'Leaf cluster')
        albedo=color_ramp(t,'Mature and spring leaves',n,[(.19,tuple(v*.67 for v in color[:3])),(.807,tuple(v*1.29 for v in color[:3]))],-617,620)
        t.links.new(albedo,p.inputs['Base Color'])
        # Optically thin leaves let a fraction of sky light through.
        p.inputs['Coat Weight'].default_value=.093
        p.inputs['Coat Roughness'].default_value=.296
        back=make(t,'ShaderNodeBsdfTranslucent','Printed leaf backs',121,-644)
        t.links.new(albedo,back.inputs[0])
        m=make(t,'ShaderNodeMixShader','Thin broadleaf',571,-12)
        m.inputs[0].default_value=.231
        t.links.new(p.outputs[0],m.inputs[1]);t.links.new(back.outputs[0],m.inputs[2])
        out=t.nodes.get('Material Output');out.location=(809,41)
        t.links.new(m.outputs[0],out.inputs['Surface'])
    elif k in skin.MOD and alpha>=.999 and emit<=0:
        skin.field(t,p,k,geo,color)
    elif sea:
        p.inputs['Metallic'].default_value=.164
        p.inputs['Roughness'].default_value=.147
        p.inputs['IOR'].default_value=1.333
        point=scale_point(t,pos,(.39,1.07,.9),-1090,600)
        swell=noise(t,point,.136,3.4,.54,-822,616,'Bands · 7–20 m')
        chop=noise(t,point,1.48,3.3,.5,-822,226,'Short chop')
        rad=noise(t,pos,.0028,3.7,.58,-822,-162,'Tide · 350 m')
        water=color_ramp(t,'Water colour · channels',rad,[(.25,(.009,.052,.064)),(.76,(.039,.157,.151))],-450,-156)
        t.links.new(water,p.inputs['Base Color'])
        first=bump(t,p,swell,.54,.74,-520,636,'Wind · rolling surface')
        second=bump(t,p,chop,.41,.073,-284,374,'Secondary ripples')
        t.links.new(first.outputs[0],second.inputs['Normal'])
    elif rock:
        data=noise(t,pos,.009,4,.55,-913,546,'Terrain | broad patches')
        if k=='outer_moss':
            z=make(t,'ShaderNodeSeparateXYZ','mPD',-998,-83)
            t.links.new(pos,z.inputs[0])
            unit=make(t,'ShaderNodeMapRange','Shore to mountain',-753,-109)
            unit.inputs['From Min'].default_value=12;unit.inputs['From Max'].default_value=58
            t.links.new(z.outputs[2],unit.inputs[0])
            urban=color_ramp(t,'Built shore',data,[(.14,(.059,.073,.075)),(.86,(.208,.238,.226))],-528,615)
            green=color_ramp(t,'Hill canopy',data,[(.19,(.018,.054,.043)),(.81,(.108,.188,.095))],-535,331)
            c=mix(t,urban,green,unit.outputs[0],-224,494,'Shore transition')
        else:
            coeff=(.54,1.07) if k=='city_slope' else (.44,1.16)
            c=color_ramp(t,'Terrain breaks',data,[(.23,tuple(v*coeff[0] for v in color[:3])),(.76,tuple(v*coeff[1] for v in color[:3]))],-515,470)
        t.links.new(c,p.inputs['Base Color'])
        f=noise(t,pos,.206 if k in ('outer_moss','city_slope') else .8,4,.62,-666,1,'Small relief')
        bump(t,p,f,.44,.86 if k in ('outer_moss','city_slope') else .019,-226,86,'Green cover')
    elif emit>0:
        t.nodes.remove(geo)
    elif glass:
        f=noise(t,pos,.46,1.87,.45,-880,350,'Tempering')
        bump(t,p,f,.13,.016,-371,370,'Rolled glazing')
        p.inputs['Coat Weight'].default_value=.28
        p.inputs['Coat Roughness'].default_value=.123
        if alpha<.995:
            fr=make(t,'ShaderNodeFresnel','Grazing highlights',-873,-58)
            fr.inputs['IOR'].default_value=1.49
            q=make(t,'ShaderNodeMath','Glancing reflection',-580,-54);q.operation='MULTIPLY_ADD'
            t.links.new(fr.outputs[0],q.inputs[0]);q.inputs[1].default_value=(1-alpha)*.81;q.inputs[2].default_value=alpha
            t.links.new(q.outputs[0],p.inputs['Alpha'])
    elif metal>.645:
        q=scale_point(t,pos,(1.1,1.1,37),-1066,384)
        f=noise(t,q,3,1.21,.5,-823,391,'Brushed finish')
        bump(t,p,f,.19,.00055,-313,364,'Hairline grooves')
    elif rough>=.41:
        freq=.212 if road else .71 if k.startswith(('city_','fab_')) else 1.76
        f=noise(t,pos,freq,3.7,.57,-861,500,'Uneven weathering')
        low=.43 if road else .74
        c=color_ramp(t,'Tone variation',f,[(.25,tuple(v*low for v in color[:3])),(.78,tuple(min(v*1.14,1.) for v in color[:3]))],-480,580)
        t.links.new(c,p.inputs['Base Color'])
        grain=noise(t,pos,16.2 if road else 42.,2.3,.57,-846,74,'Aggregate')
        bump(t,p,grain,.32 if road else .22,.008 if road else .0014,-365,124,'Mineral grains')
        if road:
            r=color_ramp(t,'Dry aggregate and wet wheel paths',f,[(.362,(.168,)*3),(.61,(.735,)*3)],-462,-179)
            t.links.new(r,p.inputs['Roughness'])
    else:t.nodes.remove(geo)
    if k.startswith(('city_','outer_','fab_')) and not emit:
        # Single-scatter approximation on long rays only, at ~13 km meteorological visibility.
        n=make(t,'ShaderNodeCameraData','Aerial distance',-78,-739)
        d=make(t,'ShaderNodeMath','Optical path',160,-786);d.operation='MULTIPLY'
        t.links.new(n.outputs['View Distance'],d.inputs[0]);d.inputs[1].default_value=-.000072
        e=make(t,'ShaderNodeMath','Transmittance',409,-812);e.operation='EXPONENT'
        t.links.new(d.outputs[0],e.inputs[0])
        a=make(t,'ShaderNodeEmission','Summer air',369,-559)
        a.inputs[0].default_value=(.484,.591,.694,1.);a.inputs[1].default_value=.684
        z=make(t,'ShaderNodeMixShader','Atmospheric perspective',693,14)
        t.links.new(e.outputs[0],z.inputs[0]);t.links.new(a.outputs[0],z.inputs[1]);t.links.new(p.outputs[0],z.inputs[2])
        out=t.nodes.get('Material Output');out.location=(951,14)
        t.links.new(z.outputs[0],out.inputs['Surface'])
def cloud_layer(t,point,zenith,bg):
    v=scale_point(t,point,(1.,1.,2.1),-1103,-402)
    n=noise(t,v,4.75,5.27,.591,-859,-360,'Maritime cloud banks')
    fleck=color_ramp(t,'Silver cloud edges',n,[(.479,(0.,0.,0.)),(.662,(.536,.536,.536))],-543,-249)
    clouds=color_ramp(t,'Summer cumulus',n,[(.31,(.697,.82,1.03)),(.69,(1.62,1.65,1.649))],-566,-640)
    field=mix(t,zenith,clouds,fleck,-201,-292,'Clear intervals')
    t.links.new(field,bg.inputs['Color'])
