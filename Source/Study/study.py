"""On-demand camera preview of the eight monoscopic relief meshes. No baked video."""
from orbit import *
import subprocess as sp, cv2,moderngl as gl, json,time,os
from PIL import Image, ImageFont, ImageDraw
ROOT=Path(__file__).parent
W,H=1920,1080
WIDTH=361
HEIGHT=203
OUT=Path('Dist')
ctx=gl.create_standalone_context(backend='egl')
print(ctx.info['GL_RENDERER'])
def caption_texture(which):
    layer=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(layer)
    def typeon(x,y,string,size,font_name,tracking,colour,align):
        face=ImageFont.truetype(font_name,size,index=3 if '.ttc' in font_name else 0)
        widths=[d.textlength(c,font=face) for c in string]
        if align=='center':x-=(sum(widths)+tracking*(len(string)-1))/2
        for c,w in zip(string,widths):
            d.text((x,y),c,fill=colour,font=face,anchor='ls')
            x+=tracking+w
    song='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
    hei='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'
    if not os.path.isfile(hei):hei='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    eng='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if which==0:
        typeon(111,898,'香港中環',50,song,9,'#fff8eb','left')
        typeon(115,943,'CENTRAL  /  HONG KONG',19,eng,4,'#ffda89','left')
    elif which==7:
        typeon(960,552,'逆潮',168,song,26,'#fff8e8','center')
        typeon(960,643,'COUNTERTIDE',31,eng,13,'#ffdf9b','center')
    return ctx.texture((W,H),4,layer.tobytes())
p=ctx.program(vertex_shader=(ROOT/'lens.vert').read_text(),fragment_shader=(ROOT/'surface.frag').read_text())
p['plate']=0
q=ctx.program(vertex_shader="""#version 330
out vec2 tex;
void main(){
    vec2 s=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    tex=s; gl_Position=vec4(s*2.-1.,0,1);
}
""",fragment_shader="""#version 330
uniform sampler2D frame;
uniform sampler2D subtitle;
uniform float t;
uniform int shot;
in vec2 tex;
out vec4 colour;
void main(){
    vec2 xy=tex;
    vec3 c=texture(frame,xy).rgb;
    float opacity=0., gain=1.;
    if(shot==0){
        float d=distance(xy,vec2(.061,.851));
        opacity=smoothstep(.16,.61,t)*(1.-smoothstep(2.23,2.79,t));
        c*=1.-opacity*.60*(1.-smoothstep(.042,.407,d));
        gain=smoothstep(-.12,.35,t);
    }else if(shot==7){
        opacity=smoothstep(.15,.72,t)*(1.-smoothstep(2.59,2.97,t));
        c*=mix(vec3(1.),vec3(.255,.306,.323),smoothstep(.02,.91,t));
        gain=(1.-smoothstep(2.30,2.962,t));
    }
    if(shot==0||shot==7){
        vec4 mask=texture(subtitle,xy);
        c=mix(c*gain,mask.rgb,opacity*mask.a);
    }
    colour=vec4(c,1.);
}
""")
q['frame']=1;q['subtitle']=2
scene=ctx.texture((W,H),4)
depth=ctx.depth_renderbuffer((W,H))
fbo=ctx.framebuffer([scene],depth)
out=ctx.simple_framebuffer((W,H),components=3,dtype='f1')
screen=ctx.vertex_array(q,[])
ix=np.ascontiguousarray(tris(WIDTH,HEIGHT))
ibo=ctx.buffer(ix.tobytes())
tags=[]
command=['ffmpeg','-hide_banner','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb24','-r','24','-i','-','-i',str(P/'Central_A.wav'),'-filter:v','scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p','-c:v','libx264','-threads','3','-crf','15','-tune','film','-preset','fast','-g','72','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-ar','48000','-metadata','title=逆潮 · 中环｜Countertide — Camera study','-metadata','comment=Environment concept film. Depth-projected concept art, perspective cameras, original music and sound. See accompanying attribution.','-movflags','+faststart','-y',str(OUT/'Central.mp4')]
enc=sp.Popen(command,stdin=sp.PIPE)
t0=time.time()
for k,name in enumerate(names):
    img=Image.open(P/(name+'.png')).convert('RGB')
    tex=ctx.texture(img.size,3,img.tobytes())
    tex.build_mipmaps()
    tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);tex.repeat_x=False;tex.repeat_y=False
    r=cv2.imread(str(D/(name+'.png')),cv2.IMREAD_UNCHANGED).astype(np.float32)/65535.
    r=cv2.resize(r,(WIDTH,HEIGHT),interpolation=cv2.INTER_AREA)
    r=cv2.GaussianBlur(r,(5,5),1.22)
    V=vertexdata(k,r)
    vbo=ctx.buffer(V.tobytes())
    vao=ctx.vertex_array(p,[(vbo,'3f 2f','world','tex')],index_buffer=ibo)
    sub=caption_texture(k) if k in (0,7) else ctx.texture((1,1),4,b'\0\0\0\0')
    p['shot']=k;q['shot']=k
    bad=0
    for i in range(length):
        cam=camera(k,i); t=i/fps
        p['seconds']=t;p['eye']=tuple(cam[:3]);p['angles']=tuple(cam[3:6]);p['focal']=cam[6]
        fbo.use();fbo.clear(.5,0.,.8,1.,depth=1.0);ctx.enable(gl.DEPTH_TEST);tex.use(0)
        vao.render()
        out.use();ctx.disable(gl.DEPTH_TEST);scene.use(1);sub.use(2);q['t']=t;screen.render(vertices=3)
        buf=out.read(components=3,alignment=1)
        enc.stdin.write(buf)
        fr=np.frombuffer(buf,'uint8').reshape((H,W,3))
        for side in (fr[:,0,:],fr[:,-1,:],fr[0,:,:],fr[-1,:,:]):
            bad+=int(((side[:,0]==128)&(side[:,1]==0)&(side[:,2]==204)).sum())
    vao.release();vbo.release();tex.release();sub.release()
    tags.append(dict(asset=name,start=k*72,end=(k+1)*72-1,border_failures=bad,polygon_count=ix.size//3))
    print(name,'elapsed',round(time.time()-t0,2),'border errors',bad,flush=True)
enc.stdin.close()
if enc.wait(): raise SystemExit('Encode failed')
def ffinfo(p):
    return json.loads(sp.check_output(['ffprobe','-loglevel','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))
d=ffinfo(OUT/'Central.mp4')
v,a=d['streams']
assert v['width']==W and v['height']==H and v['nb_read_frames']=='576'
assert abs(float(v['duration'])-float(a['duration']))<.01
d.update({'shots':tags,'render_seconds':time.time()-t0,'rasterizer':ctx.info['GL_RENDERER']})
(OUT/'validation.json').write_text(json.dumps(d,indent=2,ensure_ascii=False))
sp.run(['ffmpeg','-loglevel','error','-i',str(OUT/'Central.mp4'),'-vf',"select='eq(mod(n,72),32)',scale=576:324,tile=2x4",'-frames:v','1',str(OUT/'overview.jpg')],check=True)
sp.run(['ffmpeg','-loglevel','error','-i',str(OUT/'Central.mp4'),'-vf',"select='eq(mod(n,72),3)+eq(mod(n,72),68)',scale=384:216,tile=4x4",'-frames:v','1',str(OUT/'audit.jpg')],check=True)
sp.run(['ffmpeg','-loglevel','error','-ss','4.65','-i',str(OUT/'Central.mp4'),'-frames:v','1',str(OUT/'poster.jpg')],check=True)

