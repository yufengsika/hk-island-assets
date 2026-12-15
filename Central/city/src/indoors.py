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
    from two_office import suite
    add(rooms,'two_office',suite)
    from one_ifc import furnish_one
    add(rooms,'one_inside',furnish_one)
    for k,v in rooms.items():
        print('ROOMS',k,{n:len(v.get(n,[])) for n in ('floors','slopes','doors','lifts','seats','workstations','actions','paths')},flush=True)
    file.write_text(json.dumps(home,separators=(',',':'),ensure_ascii=False,allow_nan=False,default=lambda v:v.tolist()))
if __name__=='__main__':main()
