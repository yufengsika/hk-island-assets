#version 330
uniform vec3 eye;
uniform vec3 angles;
uniform float focal;
uniform float seconds;
uniform int shot;
in vec3 world;
in vec2 tex;
out vec2 uv;
out float proximity;
out vec3 point;
out float ripple;
void main(){
    uv=tex;
    vec3 p=world;
    float t=seconds;
    ripple=0.;
    // Sine components in world space make the last shot a displaced 3D surface.
    if(shot==7 && uv.y>.726){
        float y=world.y;
        float x=world.x;
        float z=.030*sin(3.1*y+1.8*x+t*3.8)+.019*sin(5.9*y-1.1*x+t*4.5)
              +.012*sin(10.9*y+2.1*x+t*5.5)+.009*cos(13.5*y-3.3*x-t*6.3);
        ripple=z*smoothstep(.733,.853,uv.y);
        p.z+=ripple;
    }
    point=p;
    p-=eye;
    vec3 c=cos(angles),s=sin(angles);
    p.xy=mat2(c.x,-s.x,s.x,c.x)*p.xy;
    p.yz=mat2(c.y,-s.y,s.y,c.y)*p.yz;
    p.xz=mat2(c.z,s.z,-s.z,c.z)*p.xz;
    proximity=1./p.y;
    gl_Position=vec4(p.x*(focal/18.),-p.z*(focal/10.125),p.y-.25,p.y);
}
