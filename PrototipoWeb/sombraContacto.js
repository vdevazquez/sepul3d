import * as T from 'three'
import {bordeCells,bordeFaces,bordeVertices,usarTabicas} from './borde.js'
import {height} from './geo.js'
import {contactosTabicas} from '../Arte/Subida/Tabicas/sombra.js'
const sombraEnPiedra=contactosTabicas(T,bordeCells,bordeFaces,bordeVertices,height,usarTabicas)

// Oclusión de contacto sobre la misma rasante visual que usan los tobillos.
// El mapa solar sigue resolviendo el resto de la sombra. No alumbra de noche.
export function huellaSombra(actor,ancho,fondo){
 const animal=actor.userData.apoyos?.length===4,humano=actor.userData.apoyos?.length===2
 const factor=animal&&!humano&&ancho<1.6?.66:1
 const material=new T.ShaderMaterial({
  uniforms:{
   ancho:{value:new T.Vector2(ancho,fondo)},
   radio:{value:new T.Vector2(factor*.085,factor*(humano?.182:.113))},
   pies:{value:Array.from({length:4},()=>new T.Vector4())},
   masa:{value:humano?.39:animal?.33:.44}
  },
  vertexShader:`
   varying vec2 planta;
   void main(){
    planta=position.xz;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
   }`,
  fragmentShader:`
   uniform vec2 ancho,radio;
   uniform vec4 pies[4];
   uniform float masa;
   varying vec2 planta;
   void main(){
    vec2 l=planta/ancho;
    float base=masa*max(0.,(exp(-16.*dot(l,l))-.019));
    float contacto=0.;
    for(int i=0;i<4;i++){
     vec2 q=planta-pies[i].xy;
     float a=pies[i].w;
     vec2 e=vec2(q.x*cos(a)-q.y*sin(a),q.y*cos(a)+q.x*sin(a))/radio;
     contacto=max(contacto,pies[i].z*exp(-dot(e,e)*.74));
    }
    float fin=1.-smoothstep(.415,.5,max(abs(l.x),abs(l.y)));
    gl_FragColor=vec4(0.,0.,0.,(1.-(1.-base)*(1.-.87*contacto))*fin);
   }`,
  transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2
 })
 const cols=humano?7:animal?8:9,rows=humano?8:animal?12:9
 return new T.Mesh(new T.PlaneGeometry(ancho,fondo,cols,rows).rotateX(-Math.PI/2),material)
}
export function apoyar(sh,actor,suelo){
 sh.visible=true;sh.position.copy(actor.position);sh.position.y+=.009;sh.rotation.y=actor.rotation.y
 if(!sombraEnPiedra(sh,actor)){
  const a=sh.geometry.attributes.position
  for(let i=0;i<a.count;i++)a.setY(i,suelo(a.getX(i),a.getZ(i)))
  a.needsUpdate=true
 }
 const pies=actor.userData.apoyos
 if(!pies||!sh.material?.uniforms?.pies)return
 const marcas=sh.material.uniforms.pies.value
 for(let i=0;i<pies.length;i++){
  const pie=pies[i],a=pie.rotation.y,p=pie.position
  const brazo=pies.length===2?.046:.021
  const h=Math.max(0,p.y-suelo(p.x,p.z))
  marcas[i].set(p.x-Math.sin(a)*brazo,p.z-Math.cos(a)*brazo,Math.exp(-h*17),a)
 }
}
