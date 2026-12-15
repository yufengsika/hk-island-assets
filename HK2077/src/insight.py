"""Vehicle and boarding inspections. All views from the reopened file."""
from views import render,load,base,scratch
import sys,subprocess
def proof(sc,cameras,edition):
    root=base/'Studies'/edition
    root.mkdir(parents=True,exist_ok=True)
    for title,prefix in [('Surface',('02.Austin','07.Admiralty')),('Terminal',('03.','08d.','08e.','08f.'))]:
        keys=sorted(k for k in cameras if k.startswith(prefix))
        assert len(keys)>=6,(title,keys)
        frames=[]
        for key in keys:
            path=scratch/'Detail'/(key+'.jpg')
            render(sc,cameras,key,path,624,5)
            frames.extend(['-label',key,str(path)])
        dst=root/('HK2077_'+title+'_v2.0.jpg')
        subprocess.run(['montage','-font','DejaVu-Sans','-pointsize','18','-fill','#b5c5c9','-background','#0b1419',
                        *frames,'-geometry','+4+9','-tile','3x','-quality','94',str(dst)],check=True)
        print('PROOF',dst.name,dst.stat().st_size,flush=True)
if __name__=='__main__':
    sc,cams=load()
    proof(sc,cams,sys.argv[1])
