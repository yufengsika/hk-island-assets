"""Repeatable alternative exposures of the same master. Positions never depend on the shot."""
from pathlib import Path
import bpy
from mathutils import Vector
from math import radians
import sys,time,subprocess
from views import render,load,base,scratch

def rig(sc,key):
    if key=='day':return
    assert key in ('blue','sunset','cloud')
    evening=(key=='blue')
    muted=(key=='cloud')
    sun=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN')
    world=sc.world.node_tree
    bg=world.nodes.get('Background')
    sun.data.energy=.169 if evening else (.47 if muted else 4.92)
    sun.data.color=(.828,.874,1.) if evening else ((.921,.967,1.) if muted else (1.,.604,.287))
    sun.data.angle=radians(4.73 if evening else 14.7 if muted else 1.41)
    sun.rotation_euler=Vector((.91,.246,-(.241 if evening else .59 if muted else .275))).to_track_quat('-Z','Y').to_euler()
    bg.inputs['Strength'].default_value=.263 if evening else .792 if muted else .505
    # Separate daylight from the twilight envelope. These are designed skies, not dated ephemerides.
    colours=((1.238,.671,.527),(.318,.493,.901),(.092,.194,.487)) if evening else \
            ((.976,1.034,1.119),(.659,.788,.894),(.35,.46,.605)) if muted else \
            ((1.67,.852,.452),(.687,.686,.811),(.194,.326,.675))
    for node in world.nodes:
        if node.type!='VALTORGB':continue
        if node.label=='Summer cumulus':
            c=((.236,.29,.535),(.596,.464,.566)) if evening else ((.613,.681,.777),(1.267,1.384,1.458)) if muted else ((.592,.517,.586),(1.791,1.165,.832))
        elif not node.label:c=colours
        else:continue
        e=node.color_ramp.elements
        for a,b in zip(e,c):a.color=(*b,1.)
        if len(e)==3:
            e[1].position=.169 if evening else .247
            if evening:e.new(.059).color=(.738,.474,.514,1.)
    sc.view_settings.exposure=.57 if evening else .384
    for mat in bpy.data.materials:
        tree=mat.node_tree
        if not tree:continue
        p=tree.nodes.get('Principled BSDF')
        k=mat.name.lower()
        for n in tree.nodes:
            if n.label=='Summer air':
                n.inputs[0].default_value=(.418,.529,.819,1.) if evening else (.556,.601,.662,1.) if muted else (.792,.579,.473,1.)
                n.inputs[1].default_value=.155 if evening else .644 if muted else .437
            if n.label=='Optical path':n.inputs[1].default_value=-.000079 if evening else -.000115 if muted else -.000084
        circuit=tree.nodes.get('2077 · Interiors')
        if circuit:circuit.inputs[1].default_value=.216 if evening else .017 if muted else .094
        elif p and not p.inputs['Emission Strength'].is_linked and not muted:
            e=p.inputs['Emission Strength'];t=p.inputs['Emission Color']
            gain={'wk_warm':.426,'wk_warm2':1.894,'wk_warm3':.791,'wk_baylit':1.027,'wk_hotel':.916,
                  'wk_blindd':.533,'wk_blinda':.071,'wk_blindc':.197,'icc_hotel':1.272,'icc_apricot':1.631,'icc_opale':.862,'icc_lobby':.81,
                  'wk_low':.927,'wk_blindb':.109,'hk0_warmoffice':.776,'hk0_lobbyglass':.403,
                  'wk_cream':3.83,'wk_koi':4.35,'wk_neon':5.33}.get(k)
            if gain is not None:
                if gain<2.2:
                    t.default_value=(.878,.947,1.,1.) if k in ('wk_blindb','icc_opale','wk_warm3') else (1.,.685,.343,1.)
                e.default_value=gain if evening else gain*.438+e.default_value*.562
def proofs(sc,cameras,edition):
    root=base/'Studies'/edition;root.mkdir(exist_ok=True,parents=True)
    picks=['04.Exchange.street','04.Exchange.Stair','04.E2.Direct_stop','04.F2.Direct_stop',
           '04.E2.112m.Link','04.Exchange.Gallery','04.Exchange.UpperGate','04.E2.63m30.Link',
           '01.Harbour_West','01.Harbour_Promenade','01.WK09_Terrace','01.WK09_Diagonal']
    dusk=['01.Harbour_West','01.Harbour_Promenade','01.WK09_Terrace','01.WK09_Diagonal',
          '01.WK09_South','04.Exchange.EX32','05.Shelley.06','08b.Ferry']
    for ident,targets in [('day',picks),('blue',dusk)]:
        rig(sc,ident)
        frames=[]
        for key in targets:
            path=scratch/'Focus'/(key+'.jpg')
            render(sc,cameras,key,path,592,5)
            frames.extend(['-label',key,str(path)])
        dst=root/('HK2077_'+ident.title()+'_v2.0.jpg')
        subprocess.run(['montage','-font','DejaVu-Sans','-pointsize','18','-fill','#b5c5c9','-background','#0b1419',
                        *frames,'-geometry','+4+9','-tile','4x','-quality','94',str(dst)],check=True)
        print('PROOF',dst.name,dst.stat().st_size,flush=True)
if __name__=='__main__':
    sc,cams=load();proofs(sc,cams,sys.argv[1])
