"""Practical sources. All are physical objects in the shared master, never able to follow a camera."""
import bpy,math
from mathutils import Vector
def practicals(sc,col,s):
    def lamp(key,loc,target,size,energy,c):
        d=bpy.data.lights.new(key,'AREA')
        d.energy=energy;d.color=c;d.shape='RECTANGLE';d.size,d.size_y=size
        light=bpy.data.objects.new(key,d);light.location=loc
        light.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        col.objects.link(light)
        return light
    for key,origin,target,size,power,rgb in list(getattr(s,'seabed_lights',[]))+list(getattr(s,'pierhall_lights',[]))+list(getattr(s,'austin_lights',[])):
        lamp(key,origin,target,size,power,rgb)
    for name,(x,y,z),size,power,rgb in list(getattr(s,'line09_lights',[]))+list(getattr(s,'deck_lights',[])):
        lamp(name,(x,y,z),(x,y,z-2),size,power,rgb)
    for key,(x,y,z),size,power,rgb,rotation in list(getattr(s,'rooms',[]))+list(getattr(s,'admiralty_lights',[]))+list(getattr(s,'square_lights',[])):
        light=lamp(key,(x,y,z),(x,y,z-2),size,power,rgb)
        light.rotation_euler[2]=rotation
    for name,(x,y,z),size,power,rgb in getattr(s,'station_lights',[]):
        lamp(name,(x,y,z),(x,y,z-4),size,power,rgb)
    for name,(x,y,z),size,power,rgb in getattr(s,'deep_lights',[]):
        lamp(name,(x,y,z),(x,y,z-2),size,power,rgb)
    for i in range(9):
        y=-487.7+i*14.32
        for k,x in enumerate([23.46,48.72]):
            lamp('06 · Platform %d · %02d'%(k,i),(x,y,-21.68),(x+(-3 if k else 3),y,-28.3),(5.74,1.41),1065.,(1.,.823,.589))
    for i in range(4):
        y=-469.52+i*26.
        lamp('06 · Lift gallery %02d'%i,(2.2,y,-1.13),(-4.55,y,-11.9),(3.07,7.28),1490,(.625,.854,1.))
    for i in (-1,0,1):
        x,y=274.57+i*2.78,1506.11+i*7.
        lamp('10 · Port reading light %d'%i,(x,y,-19.26),(x+.96,y-.39,-23.7),(1.83,.233),93,(.984,.703,.394))
        lamp('10 · Seawater turbine %d'%i,(x+7.07,y,-9.45),(x+10,y,-26),(7.9,7.9),6170,(.155,.839,.79))
    for i in range(5):
        lamp('10 · Tunnel safety %d'%i,(290+6.6*(i-2),1500+16.76*(i-2),-18.17),(290+6.6*(i-2),1500+16.76*(i-2),-23.0),(3.2,.31),366,(.627,.882,1.))
    for k,(x,y,z) in enumerate([(-102,-113,63.3),(-102,-113,98.),(-102,-113,112.),(-13,-2,63.3),(-13,-2,112.),(-13,-2,140.)]):
        u=10 if k>2 else -23.5
        v=0 if k>2 else -9.53
        a,b=x+(.62556*u-.78018*v),y+(.78018*u+.62556*v)
        lamp('04 · Transfer chandeliers %02d'%k,(a,b,z+(3.109 if k==0 else 3.644)),(a,b,z), (5.18,5.37),426,(1.,.813,.567))
