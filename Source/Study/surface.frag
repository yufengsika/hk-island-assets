#version 330
uniform sampler2D plate;
uniform int shot;
uniform float seconds;
in vec2 uv;
in float proximity;
in vec3 point;
in float ripple;
out vec4 outCol;
float dotspot(vec2 q,vec2 center,vec2 radius){
    vec2 d=(q-center)/radius;
    return exp(-dot(d,d));
}
float scan(vec2 p,float x0,float y0,float w,float h){
    vec2 q=abs(p-vec2(x0,y0))-vec2(w,h);
    return 1.-smoothstep(-.004,.004,max(q.x,q.y));
}
void main(){
    float t=seconds;
    vec3 c=texture(plate,uv).rgb;
    float g=0.;
    if(shot==0 || shot==3){
        // Dappled sun only on foliage and near the wet road.
        float leaf=smoothstep(.03,.11,c.g-c.b)*smoothstep(-.009,.085,c.g-c.r+.042);
        float u=uv.x,v=uv.y;
        float dapple=.56*sin(u*87.+v*28.+1.5*t)+.29*sin(51.*u-v*115.+t*2.12)+.15*sin(v*117.-2.9*t);
        c*=1.+(.067*leaf*float(v<.53)+.014*float(v>.72))*dapple;
        if(shot==3){
            g=dotspot(uv,vec2(.039,.087),vec2(.081,.151))*(.25+.086*sin(t*3.1));
            c+=g*vec3(1.,.75,.39);
        }
    }
    if(shot==1){
        float turn=dotspot(uv,vec2(.679,.471),vec2(.021,.020))+dotspot(uv,vec2(.921,.484),vec2(.009,.018));
        float brake=dotspot(uv,vec2(.680,.565),vec2(.040,.032))+dotspot(uv,vec2(.924,.566),vec2(.014,.027));
        float gate=smoothstep(.59,.655,t)*(1.-smoothstep(2.5,2.63,t));
        float blink=smoothstep(.21,.265,t)*(1.-smoothstep(2.23,2.33,t))*smoothstep(-.26,.25,cos((t-.34)*8.8));
        c+=vec3(1.08,.52,.013)*turn*blink+vec3(.49,.038,.018)*brake*gate;
        float spill=dotspot(uv,vec2(.615,.949),vec2(.064,.115));
        c+=vec3(.11,.003,0.)*spill*gate*min(.96,c.r*4.);
        vec2 dx=uv-vec2(.744,.412);
        g=dotspot(uv,vec2(.744,.412),vec2(.018,.031))+.48*exp(-abs(dx.x)*13.-abs(dx.y)*480.);
        c+=vec3(.30,.24,.14)*g*pow(max(0.,sin(t*1.04)),4.);
    }
    if(shot==2){
        float flare=dotspot(uv,vec2(.329,.656),vec2(.027,.035))+dotspot(uv,vec2(.213,.630),vec2(.015,.026));
        c+=vec3(.265,.191,.119)*flare*smoothstep(.57,.81,t);
    }
    if(shot==5){
        float arrow=dotspot(uv,vec2(.336,.758),vec2(.080,.116));
        float tap=smoothstep(.16,.219,t)*(1.-smoothstep(1.72,2.06,t));
        float a=scan(uv+vec2(0.,(uv.x-.230)*.039),.231,.363,.039,.006);
        c=mix(c,vec3(.25,1.,.70),a*tap*.84);
        c+=vec3(.03,.196,.09)*arrow*tap;
    }
    if(shot==6 || shot==7){
        float u=uv.x,v=uv.y;
        float sea;
        if(shot==6){
            // Railing posts, seats and flotation equipment are nearer than the water.
            float nearEdge=.584+.196*u+.166*u*u;
            float deck=smoothstep(.532,.549,v)*smoothstep(.057,.066,u)*(1.-smoothstep(nearEdge-.016,nearEdge-.003,v));
            sea=deck*(1.-smoothstep(.215,.335,proximity));
        }else{sea=smoothstep(.732,.769,v);}
        if(sea>.001){
            float r=(shot==7)?(v-.727):(v-.532);
            float k=1./(.29+3.7*r);
            float w1=sin(27.*u+138.*v+2.6*t+1.8*sin(17.*u-30.*v+t*1.6));
            float w2=cos(75.*u-294.*v+4.45*t+1.5*sin(32.*u+29.*v));
            float w3=cos(158.*u+187.*k+5.75*t);
            c+=sea*vec3(.025,.033,.034)*(.7*w1+w2*.64+w3*.31);
            float glint=pow(max(0.,.48*w1+.29*w2+.23*w3),8.);
            c+=sea*(shot==7?vec3(.41,.32,.218):vec3(.40,.43,.44))*glint;
            c+=ripple*vec3(.29,.28,.24);
        }
    }
    outCol=vec4(c,1.);
}
