attribute float kind;
varying float part;
varying vec3 localP, localN, eye;

void main(){
  part=kind;localP=position;
  localN=normal;
  vec3 v=cameraPosition-modelMatrix[3].xyz;
  eye=vec3(dot(v,modelMatrix[0].xyz),dot(v,modelMatrix[1].xyz),dot(v,modelMatrix[2].xyz));
  gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}