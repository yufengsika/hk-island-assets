"""Explicitly separate playable floors from the city-wide shell and keep their global elevations."""
from meshkit import *
from exchange_rooms import furnish_exchange_rooms
from two_sites import sites_navigation

def add(rooms,k,builder):
    w=Pack(k)
    data={name:[] for name in ('floors','doors','actions','seats','lifts','slopes','entries','paths')}
    builder(w,data)
    assert w.nf and data['floors'],k
    w.write()
    data['pack']=k
    rooms[k]=data

def main():
    file=OUT/'interior.json'
    home=json.loads(file.read_text())
    rooms=home['rooms']={'ccb':sites_navigation()}
    add(rooms,'exchange_inside',furnish_exchange_rooms)
    from jardine_rooms import furnish_jardine
    add(rooms,'jardine_inside',furnish_jardine)
    from two_office import suite
    add(rooms,'two_office',suite)
    from one_ifc import furnish_one
    add(rooms,'one_inside',furnish_one)
    from station import furnish_station
    add(rooms,'hongkong_station',furnish_station)
    from ifc_mall import furnish_mall
    from pier_links import furnish_links
    add(rooms,'ifc_mall',furnish_mall)
    add(rooms,'pier_links',furnish_links)
    from ifc_mall import mall_to_pier
    home['mallToPier']=mall_to_pier(rooms)
    from footbridges import furnish_bridges
    add(rooms,'footbridges',furnish_bridges)
    lane=OUT/'avenue.json';avenue=json.loads(lane.read_text())
    for k,v in rooms.items():
        posts=avenue.setdefault('obstacles',[])
        posts.extend(v.get('supports',[]))
        for record in v.get('linkColumns',[]):
            e,n=record[:2];r=record[-1]
            posts.append([e,n,r,r,0,'circle'])
        print('ROOMS',k,{n:len(v.get(n,[])) for n in ('floors','slopes','doors','lifts','seats','workstations','actions','paths')},flush=True)
    lane.write_text(json.dumps(avenue,separators=(',',':'),ensure_ascii=False))
    file.write_text(json.dumps(home,separators=(',',':'),ensure_ascii=False,allow_nan=False,default=lambda v:v.tolist()))
if __name__=='__main__':main()
