/** Escenario neutro para leer la silueta y juzgar la cinemática de cerca. */
import {T,V} from '../../Arte/Montura/taller.mjs'
import {crearCaballo} from '../../Arte/Montura/caballo.mjs'

import {crearArriera,montar,DURACION} from '../../Arte/Montura/arriera.mjs'
import {Marcha} from '../../Arte/Montura/marcha.mjs'
import {marco,llano,avanzar} from '../../Arte/Montura/apoyo.mjs'
const escena=new T.Scene()
const cam=new T.PerspectiveCamera(29,innerWidth/innerHeight,.04,32)
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
document.body.appendChild(renderer.domElement)
renderer.setSize(innerWidth,innerHeight)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
escena.background=new T.Color(0xceb997)
escena.fog=new T.Fog(0xceb997,7,18)
const cielo=new T.HemisphereLight(0xfff9f0,0xacc7dd,1.52)
const sol=new T.DirectionalLight(0xfff2d6,2.4)
sol.castShadow=true;sol.position.set(-4,6,-3)
Object.assign(sol.shadow.camera,{left:-2.3,right:2.3,top:2.9,bottom:-2,near:.2,far:16})
sol.shadow.mapSize.set(1536,1536)
sol.shadow.bias=-.00015;sol.shadow.normalBias=.0018;sol.shadow.radius=1.5
const rebote=new T.DirectionalLight(0xffddbc,1.18);rebote.position.set(1,2,2)
const suelo=new T.Mesh(new T.PlaneGeometry(80,80),new T.MeshStandardMaterial({color:0xbba880,roughness:.99}))
suelo.receiveShadow=true;suelo.rotation.x=-Math.PI*.5
escena.add(cielo,sol,rebote,suelo)
const c=crearCaballo()
const a=crearArriera()
escena.add(c.objeto,a.objeto)
function dibujar(p=[-4.1,1.36,-2.5],o=[0,1,-.12],modo='inicio',frame=0){
 let r=marco(0,0,0,llano),m=new Marcha(c,r,llano)
 a.objeto.visible=modo!=='inicio'
 for(let k=1;k<=frame;k++){
  const v=Math.min(k/30,modo==='trote'?3.15:modo==='paso'?1.48:0)
  const w=modo==='giro'?.89:0
  r=avanzar(r,v,w,1/60,llano)
  m.actualizar(r,1/60,v,w)
 }
 if(a.objeto.visible)montar(a,c,m,r,llano,modo==='subir'?frame/60:modo==='bajar'?DURACION-frame/60:DURACION)
 cam.position.set(...p);cam.lookAt(...o)
 renderer.render(escena,cam)
 return {tri:renderer.info.render.triangles,llamadas:renderer.info.render.calls}
}
window.muestra={dibujar,c}
dibujar()
