// Escena local de coste y lectura a pie. El recorte excluye personajes, tráfico y paisaje lejano.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {contactMap,paño,pavimento} from 'piezas-t02'
import {superficie as malla} from '../../../PrototipoWeb/tramado.js'
import {superficie as configurar} from '../../../PrototipoWeb/materiales.js'
import {guardarCotas} from '../../../PrototipoWeb/paramentos.js'
import {height,wall} from '../../../PrototipoWeb/geo.js'
import {matiz,mojado} from '../../../PrototipoWeb/humedad.js'
import H from '../../Nube/suelo2025.json' with {type:'json'}
import tramos from '../../Geometria/firmes.json' with {type:'json'}
import mod from './Modulo.json' with {type:'json'}
import {superficieCarcel,uvCarcel} from './carcel.js'
const m=tramos.find(o=>o.id==='T02')
const [w,h]=[960,540]
const renderer=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power'})
renderer.setSize(w,h)
document.body.style.cssText='margin:0;overflow:hidden'
document.body.appendChild(renderer.domElement)
const gl=renderer.getContext(),scene=new T.Scene(),camera=new T.PerspectiveCamera(51,w/h,.085,60)
scene.background=new T.Color(0xe5e4d7)
const sol=new T.DirectionalLight(0xffdfae,2.4),cielo=new T.HemisphereLight(0xc0dcff,0xdac6a7,1.9)
scene.add(sol,sol.target,cielo)
sol.castShadow=true
sol.target.position.set(24,78,35)
sol.position.copy(sol.target.position).add(new T.Vector3(35,52,43))
matiz(new T.Color(0xeddfc9),.94)
Object.assign(sol.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:170})
sol.shadow.camera.updateProjectionMatrix();sol.shadow.mapSize.set(1024,1024)
sol.shadow.bias=-.00022;sol.shadow.normalBias=.027
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
guardarCotas({count:611*611,getY:i=>H[Math.floor(i/611)][i%611]})
const {tx:ao,cambio}=contactMap()
cambio(true)
function anterior(){
 const map=paño('losa_clara')
 const material=new T.MeshStandardMaterial({map,aoMap:ao,roughness:.66,metalness:.015,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2})
 material.bumpMap=map;material.bumpScale=.004
 return mojado(material)
}
const geo=malla(m),pos=geo.attributes.position,unidades={}
for(const tipo of ['A','B','L']){
 const start=performance.now()
 const material=tipo==='A'?anterior():pavimento(ao,superficieCarcel(tipo==='B'?2048:1024))
 const tiempo=performance.now()-start
 const g=geo.clone(),uv=g.attributes.uv
 const rad=m.azimut*Math.PI/180,f=Math.sin(rad)/3.25,k=Math.cos(rad)/3.25
 for(let i=0;i<pos.count;i++){
  const x=pos.getX(i),y=-pos.getZ(i)
  const [u,v]=tipo==='A'?[x*f+y*k,x*k-y*f]:uvCarcel(x,y)
  uv.setXY(i,u,v)
 }
 const e=new T.Mesh(g,material)
 e.visible=false;e.receiveShadow=true;e.name='Firme_T02';e.userData.fija='firme';scene.add(e)
 unidades[tipo]={e,tiempo}
}
const relleno=malla({id:'Estudio',tipo:'losa_clara',azimut:48,puntos:[[9,-45],[38,-45],[38,-26],[9,-26]]})
const apoyo=new T.Mesh(relleno,new T.MeshStandardMaterial({color:0x89857e,aoMap:ao,roughness:.74}))
apoyo.receiveShadow=true;scene.add(apoyo)
const loader=new GLTFLoader()
function punto([u,v,alto]){
 const {A,T:eje,N}=mod
 const x=A[0]+u*eje[0]+v*N[0],y=A[1]+u*eje[1]+v*N[1]
 return new T.Vector3(x,height([x,y])+alto,-y)
}
const vistas={
 Plaza:[[7.8,6.6,1.65],[13.2,1.7,-.15]],
 Piedra:[[10.9,6.95,1.65],[13.65,4.35,-1.69]],
 Puerta:[[13.7,6.45,1.65],[16.8,3.8,.61]]
}
function encuadrar(vista){
 const [a,b]=vistas[vista].map(punto)
 if(wall([a.x,-a.z],.22,true,a.y))throw Error('Cámara ocupada en '+vista)
 camera.position.copy(a);camera.lookAt(b);camera.updateMatrixWorld()
 return {ojo:[a.x,-a.z,a.y],objetivo:[b.x,-b.z,b.y]}
}
const ciclos=[]
function dibujar(tipo,vista,repeticiones){
 for(const [k,v]of Object.entries(unidades))v.e.visible=k===tipo
 const pose=encuadrar(vista)
 const tiempos=[]
 const pix=new Uint8Array(4)
 for(let i=0;i<repeticiones;i++){
  const p=performance.now()
  renderer.render(scene,camera)
  gl.readPixels(240,185,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pix)
  tiempos.push(+(performance.now()-p).toFixed(2))
 }
 const {calls,triangles}=renderer.info.render
 const q={tipo,vista,pose,tiempos,calls,triangles}
 ciclos.push(q)
 return q
}
async function preparar(){
 for(const n of ['Carcel','Moviles','Encuentro']){
  const bin=await (await fetch('/'+n+'.glb')).arrayBuffer()
  const obj=(await loader.parseAsync(bin,'')).scene
  obj.traverse(e=>{if(e.isMesh){e.castShadow=e.receiveShadow=true;e.userData.fija='pared';configurar(e)}})
  scene.add(obj)
 }
 for(const v in vistas)encuadrar(v)
 const debug=gl.getExtension('WEBGL_debug_renderer_info')
 const info={motor:T.REVISION,render:debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):'desconocido',w,h,
  malla:{area:geo.userData.area,vertices:pos.count,triangulos:geo.index.count/3},
  preparar_ms:Object.fromEntries(Object.entries(unidades).map(([k,v])=>[k,+v.tiempo.toFixed(2)]))}
 window.T02={dibujar,info,ciclos}
}
preparar().catch(e=>{window.fallo=e.stack||String(e)})
