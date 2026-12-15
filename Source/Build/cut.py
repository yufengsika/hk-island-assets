"""Physical rain cues, overlays, timecode checks and direct encoding. Works on shot renders only."""
import math,subprocess as sp, json,os,time,sys
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(2)
D=Path('Dist')
conf=json.loads(Path('Source/Stage/take.json').read_text())
W=conf['width'];H=round(W*9/16)
def execute(args):sp.run(list(map(str,args)),check=True)
def report(path,total):
    cmd=['ffprobe','-v','error','-of','json','-count_frames','-show_streams','-show_format',str(path)]
    d=json.loads(sp.check_output(cmd))
    v,a=d['streams'][:2]
    print('AV summary',path.name,v['width'],v['nb_read_frames'],v['avg_frame_rate'],v['bit_rate'],a['sample_rate'],v['duration'],a['duration'],flush=True)
    assert abs(float(a['duration'])-float(v['duration']))<.012 and v['nb_read_frames']==str(total)
    assert v['avg_frame_rate']=='24/1' and a['sample_rate']=='48000'
    assert v['width']==W and v['height']==H
    path.with_suffix('.json').write_text(json.dumps(d,indent=2,ensure_ascii=False))
def project(m,P):
    u=P@m[:,:3].T+m[:,3]
    w=u[:,3]
    return np.stack([W*.5*(1+u[:,0]/np.maximum(.05,w)),H*.5*(1-u[:,1]/np.maximum(.05,w)),w],axis=1)
def shower(k,rows):
    # Rain particles occupy world positions. Fall speeds in m/s. Draw exposure streaks onto a
    # separate, dark film layer; large, defocussed nearby drops are sparse.
    rng=np.random.default_rng(89133+k)
    rand=rng.uniform
    p=rand((-11,-4,.05),(11,23,7.5),size=(3300,3))
    speed=rand(3.,6.5,len(p))
    amp=rand(.24,.86,len(p))
    p0=rand((-7,-1,0),(7,9,.003),size=(800,3));birth=rand(-.65,3.,len(p0))
    hits=[]
    if k==1:
        for f,b in ((1,'Foot.L'),(18,'Foot.R'),(34,'Foot.L'),(51,'Foot.R'),(67,'Foot.L')):
            pos=np.array(rows[f-1]['feet'][b])
            pos[2]=.009
            count=24
            start=rand(-.04,.025,count)
            theta=rand(0,6.283,count)
            thrown=rand(.24,1.2,count)
            spd=np.stack((np.cos(theta)*thrown,np.sin(theta)*thrown+.14,rand(.38,1.47,count)),axis=1)
            hits.append((pos,f,spd,start))
    for i,row in enumerate(rows):
        m=np.asarray(row['mat']);t=i/24.
        wet=np.zeros((H,W),dtype=np.uint8)
        pos=p.copy()
        pos[:,2]=(pos[:,2]-speed*t)%7.5
        pos[:,0]+=.59*t+.052*np.sin(p[:,1]+t*2.7)
        q=project(m,pos)
        pos[:,0]-=.59*.009;pos[:,2]+=speed*.009
        r=project(m,pos)
        keep=(q[:,0]>=0)&(q[:,0]<W)&(q[:,1]>=0)&(q[:,1]<H)&(q[:,2]>.95)&(q[:,2]<18.)
        for h in np.nonzero(keep)[0]:
            x,y,z=q[h];u,v,_=r[h]
            bright=amp[h]*min(74.,53.*(4./z)**.34)*(1+.16*math.sin(h+8*t))
            if k==4:bright*=.79
            cv.line(wet,(int(x),int(y)),(int(u),int(v)),round(bright),max(1,round(W/1670)),cv.LINE_AA)
        if k==1:
            elapsed=t-birth
            use=(elapsed>.0)&(elapsed<.495)
            for (x,y,z),age in zip(project(m,p0[use]),elapsed[use]):
                if z>1 and .69*H<y<H and 0<x<W:
                    radius=max(1,int(.33*age*W/z))
                    cv.ellipse(wet,(int(x),int(y)),(radius,max(1,int(radius*1.03/z))),0.,0.,360.,int(56*(1.-age/.50)),max(1,W//2270),cv.LINE_AA)
            for foot,f,v0,delay in hits:
                a=(i+1-f)/24.
                if -.02<a<.65:
                    dt=(a-delay)[:,None]
                    splash=foot+dt*v0
                    splash[:,2]-=4.905*dt[:,0]**2
                    pick=(splash[:,2]>.009)&(dt[:,0]>0)
                    for x,y,z in project(m,splash[pick]):
                        cv.circle(wet,(int(x),int(y)),max(1,round(W/1560)),int(116*(1-a*1.83)),cv.FILLED,cv.LINE_AA)
                    if a>0:
                        x,y,z=project(m,foot[None])[0]
                        radius=max(2,round((.11+.56*a)*W/z))
                        cv.ellipse(wet,(int(x),int(y)),(radius,max(2,int(radius*.20))),0,0,360,int(70*(1.-a/.67)),max(1,W//1320),cv.LINE_AA)
        yield cv.GaussianBlur(wet,(3,3),W/3150+.16).tobytes()
def encode(k):
    frames=Path('/tmp/cut')/str(k)
    dest=D/f'Take{k:02d}.mp4'
    args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','2','-framerate','24','-start_number','1','-i',str(frames/'c_%04d.png')]
    rain=k in (1,2,4)
    vf='scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p'
    if rain:
        args+=['-f','rawvideo','-s',str(W)+'x'+str(H),'-pixel_format','gray','-framerate','24','-i','pipe:0']
    args+=['-ss',str(3*(k-1)),'-t','3','-i','Source/Stage/Action_A.wav']
    if rain:
        args+=['-filter_complex_threads','2','-filter_complex','[0:v]format=gbrp[b];[1:v]format=gbrp[r];[b][r]blend=all_mode=screen:shortest=1,'+vf+'[v]','-map','[v]','-map','2:a']
    else:args+=['-vf',vf,'-map','0:v','-map','1:a']
    args+=['-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-preset','fast','-crf','15','-t','3','-g','48','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-y',str(dest)]
    if rain:
        obj=sp.Popen(args,stdin=sp.PIPE)
        for b in shower(k,json.loads((D/f'path_{k:02}.json').read_text())):obj.stdin.write(b)
        obj.stdin.close()
        if obj.wait()!=0:raise RuntimeError('Rain render failed')
    else:execute(args)
    report(dest,72)
    execute(['ffmpeg','-loglevel','error','-i',dest,'-vf',"select='eq(n,1)+eq(n,16)+eq(n,32)+eq(n,47)+eq(n,59)+eq(n,69)',scale=608:342,tile=2x3",'-frames:v','1','-q:v','2','-y',D/f'Check{k:02}.jpg'])
    execute(['ffmpeg','-loglevel','error','-ss','2.33','-i',dest,'-frames:v','1','-q:v','1','-y',D/f'Cover{k:02}.jpg'])
for k in conf['shots']:encode(k)
if len(conf['shots'])==8:
    ff=Path('/tmp/footage.txt')
    ff.write_text(''.join('file '+str((D/f'Take{k:02d}.mp4').resolve())+'\n' for k in conf['shots']))
    dest=D/'HKI_Action.mp4'
    execute(['ffmpeg','-hide_banner','-loglevel','error','-f','concat','-safe','0','-i',ff,'-i','Source/Stage/Action_A.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart','-metadata','title=逆潮 · 过海  |  A Crossing','-t','24','-y',dest])
    report(dest,576)

