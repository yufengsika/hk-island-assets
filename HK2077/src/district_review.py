"""Commissioning views for the pedestrian routes and the revised night circuit."""
import sys,subprocess
from lightstudy import rig
from views import render,load,base,scratch
from charts import build as chart
def proof(sc,cameras,edition):
    root=base/'Studies'/edition
    root.mkdir(parents=True,exist_ok=True)
    charts=[
        ('Plazas','day',['06.Garden.EastBridge','06.Garden.NorthEntry','06.Garden.Overlook',
                        '04.Exchange.Gallery','04.Exchange.UpperGate','04.E2.112m.Link',
                        '01.WK09_StayView','01.WK09_HarbourStreet','01.WK09_Terrace',
                        '01.WK09_BingSutt','01.WK09_TeaWindow','01.WK09_Plaza']),
        ('Curbs','day',['02.Austin_Crown','02.Austin_DoubleDecker','07.Admiralty.TransferCourt',
                        '02.AustinLanding','02.AustinPavement','02.AustinCrossing',
                        '02.Austin_Crown_Front','02.AustinSoda','02.Austin_Lane']),
        ('Evening','blue',['01.Harbour_West','01.WK09_South','04.Exchange.EX32',
                           '05.Shelley.06','01.WK09_HarbourStreet','08e.P7_Ticket_Hall'])]
    for title,scenario,keys in charts:
        rig(sc,scenario)
        frames=[]
        for key in keys:
            path=scratch/'Review'/scenario/(key+'.jpg')
            render(sc,cameras,key,path,624,6)
            frames.extend(['-label',key,str(path)])
        dst=root/('HK2077_'+title+'_v2.0.jpg')
        subprocess.run(['montage','-font','DejaVu-Sans','-pointsize','18','-fill','#b5c5c9','-background','#0b1419',
                        *frames,'-geometry','+4+9','-tile','3x','-quality','94',str(dst)],check=True)
        print('PROOF',dst.name,dst.stat().st_size,flush=True)
if __name__=='__main__':
    edition=sys.argv[1]
    chart(base/'Studies'/edition)
    sc,cams=load()
    proof(sc,cams,edition)
