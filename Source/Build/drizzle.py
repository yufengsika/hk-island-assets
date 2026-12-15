"""A 24 fps photographic elements reel. Screen-composite over separate film footage.
Standalone generic Hong Kong rain, travelling light and pier reflection effects. 20:9, 48s."""
import subprocess,random,math,json
import numpy as np,cv2 as cv
from math import pi,cos,sin,exp
from pathlib import Path
cv.setNumThreads(2)
W,H=1280,576
rng=np.random.default_rng(196904)
D=Path('Dist');D.mkdir(exist_ok=True)
rand=rng.uniform
x0,y0,z=rand(-10,10,3700),rand(-6,6,3700),rand(1.,16.,3700)
vy=rand(3.1,7.3,len(z))
br=rand(11.,53.,len(z))
raindrops=[(rand(-.17,1.04),rand(-1.25,1.),rand(.11,.32),rand(.72,2.21),rand(0.,6.28)) for _ in range(136)]
def dots(t,intense=1.0,ground=False,cool=False):
    p=np.zeros((H,W),np.uint8)
    L=775
    x=((x0+.31*t+.07*np.sin(2.57*t+z)+10)%20-10)*L/z+.5*W
    y=((y0+vy*t+6)%12-6)*L/z+.5*H
    scale=vy*.011*L/z
    peak=intense*br*(1.+.26*np.sin(3.1*x0+t*9))
    for i in np.where((x>=0)&(x<W)&(y>-50)&(y<H))[0]:
        ln=scale[i]
        cv.line(p,(int(x[i]),int(y[i])),(int(x[i]+.079*ln),int(y[i]+ln)),int(peak[i]),1,cv.LINE_AA)
    if ground:
        for j in range(79):
            age=(t*1.61+j*.0419)%1.
            xo=int(W*(.5+.485*sin(125.81*j)));yo=int(H*(.814+.184*cos(j*8.4145)))
            r=int((yo/H-.567)*51*age)+1
            cv.ellipse(p,(xo,yo),(r,max(1,int(r*.235))),0,0,360,int(61*(1-age)),1,cv.LINE_AA)
    p=cv.GaussianBlur(p,(3,3),.63)
    return cv.merge([p,p,cv.convertScaleAbs(p,alpha=.9)]) if cool else cv.merge([cv.convertScaleAbs(p,alpha=.79),cv.convertScaleAbs(p,alpha=.935),p])
def glare(t,colour=.0):
    # Reflected lamps, elliptical bokeh and glazing streaks at different angular velocities.
    m=np.zeros((H//4,W//4,3),np.uint8)
    for j in range(29):
        f=.087+(.5+.5*cos(j*191.3))*.47
        q=((j*3.1701+f*t+1)%1.57)-.28
        xo=int(W*q*.25)
        yo=int((.31+.20*(j%3)-.093*q+.041*sin(14.21*j)+.029*sin(t*2.6))*H*.25)
        r=3+int(12*(.5+.5*sin(j*3.68)))
        gain=(.25+.75*sin(j*.813)**2)*(.64+.36*sin(t*2.4+j))*65
        c=(int(gain*.212),int(gain*.685),int(gain)) if j%5 else (int(gain*.81),int(gain*.79),int(gain*.58))
        cv.ellipse(m,(xo,yo),(int(1.8*r),int(r*.74)),0.,0.,360.,c,-1,cv.LINE_AA)
    if colour>0:
        xx=int(((t-12.19)*.829-.5)*320)
        for j in range(9):
            xxj=xx-j*29
            cv.rectangle(m,(xxj-13,17),(xxj+13,56),(5,13,16),-1)
            cv.line(m,(xxj-13,36),(xxj+13,36),(21,79,107),2)
            cv.rectangle(m,(xxj-13,84),(xxj+13,98),(7,17,29),-1)
            cv.line(m,(xxj-14,59),(xxj+14,59),(13,57,76),3)
    m=cv.GaussianBlur(m,(0,0),3.76)
    return cv.resize(m,(W,H),interpolation=cv.INTER_LINEAR)
def trails(t):
    p=np.zeros((H,W),np.uint8)
    for xx,yy,s,a,b in raindrops:
        y=((yy+t*s+.012*sin(4.8*t+b))%1.25-.1)*H
        u=int(xx*W+25*t+9*sin(.009*y+b))
        r=int(a+.4);v=int(y)
        cv.line(p,(u,v),(u-5,v-int(44*a)),int(13*a),1,cv.LINE_AA)
        cv.ellipse(p,(u,v),(r,2*r),10,15,128,int(56*a),1,cv.LINE_AA)
    p=cv.GaussianBlur(p,(3,3),.64)
    return cv.merge([p,p,p])
def sea(t):
    # Moving grazing highlights along reflected light shafts in the slits of a railing.
    p=np.zeros((H,W,3),np.uint8)
    for j in range(345):
        xpos=[.52,.570,.613,.676,.697,.757,.831,.924,.973][j%9]+.021*sin(48.18*j)+.007*sin(6.3*t+j)
        yy=.39+.24*((j*.348163+t*.055+.006*sin(2*t+j))%1.)
        y0=(367-81)/752.; hand=(407.+xpos*27-81)/752.;seat=(489-81)/752.
        if not(y0<yy<hand-.003 or hand+.034<yy<(seat if xpos<.785 else .574)):continue
        if xpos<.455 or (abs(xpos-.583)<.008 and yy>hand) or (abs(xpos-.922)<.008 and yy>hand):continue
        x=int(xpos*W);y=int(yy*H);g=(.5+.5*sin(j*4.12+t*4.4+sin(j+t*1.4)))**6*174
        w=int(1.5+4*sin(j*39.)**2)
        cv.line(p,(x-w,y),(x+w,y+int(sin(j+t)*1.93)),(int(.32*g),int(.68*g),int(g)),1,cv.LINE_AA)
    return cv.GaussianBlur(p,(5,5),1.0)
def reel(f):
    t=f/24.
    if t<4.083:return dots(t,1.47,t>1.38)
    if t<5.875:return dots(t,.54)
    if t<9.3:return dots(t,1.53)
    if t<10.47:return dots(t,1.07)
    if t<11.625:return dots(t,.21)
    if t<16.5:return cv.addWeighted(trails(t-11.625),1.,glare(t,1.),.93,0.)
    if t<19.5:return dots(t,1.47,True,True)
    if t<24:return np.zeros((H,W,3),np.uint8)
    if t<29.5:return dots(t,.476,False,True)
    if t<35.4:return dots(t,.19,False,True)
    if t<39.3:return cv.addWeighted(dots(t,.51,False,True),1.,glare(t*.284),.137,0.)
    if t<41.042:return dots(t,.183,False,True)
    if t<45.1:return cv.addWeighted(sea(t),1.,dots(t,.26,False,True),1.,0.)
    return np.zeros((H,W,3),np.uint8)
enc=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',str(W)+'x'+str(H),'-framerate','24','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','3','-crf','12','-preset','veryfast','-an','-movflags','+faststart','-y',str(D/'Gauze.mp4')]
p=subprocess.Popen(enc,stdin=subprocess.PIPE)
for i in range(48*24):p.stdin.write(reel(i).tobytes())
p.stdin.close()
assert p.wait()==0
x=json.loads(subprocess.check_output(['ffprobe','-of','json','-loglevel','error','-show_streams',str(D/'Gauze.mp4')]))['streams'][0]
assert x['nb_frames']=='1152' and x['avg_frame_rate']=='24/1'
print('FINISHED atmospheric elements',x['duration'],x['nb_frames'])

