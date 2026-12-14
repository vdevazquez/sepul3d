import*as T from 'three'
import {personaFila,persona,detalleFiguras}from'./figuras.js'
const W=1640,H=620,rel=W/H
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
document.body.append(r.domElement)
const s=new T.Scene(),c=new T.OrthographicCamera(-3.56,3.56,3.56/rel,-3.56/rel,.01,35)
s.background=new T.Color(0xaca18b)
const key=new T.DirectionalLight(0xffe6c5,2.15);key.position.set(-2.1,5.1,-3.9)
key.castShadow=true;key.shadow.mapSize.set(2048,1024);key.shadow.normalBias=.003;key.shadow.bias=-.00003
Object.assign(key.shadow.camera,{left:-4.4,right:4.4,top:2.8,bottom:-2.8,near:.08,far:19});key.shadow.camera.updateProjectionMatrix()
s.add(key,new T.HemisphereLight(0xedf4ff,0xc9ac87,1.95))
const fondo=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:0xb0a899}))
fondo.rotation.x=-Math.PI*.5;fondo.receiveShadow=true;s.add(fondo)
const grupos=[[],[]]
for(let i=0;i<7;i++){
 for(const [j,o]of [persona(i%2?'vecina':'vecino'),personaFila(i)].entries()){
  s.add(o);grupos[j].push(o);detalleFiguras(o,true)
 }
}
window.mesa=({renovar=1,t=205.1,orientar=0,d=0,z=1})=>{
 const angulos=[.19,.78,-.39,.42,-.51,1.014,-.17]
 grupos.forEach((grupo,j)=>grupo.forEach((o,i)=>{
  o.visible=j===renovar
  if(!o.visible)return
  o.position.x=3-i;o.rotation.y=-orientar*(j?angulos[i]:.05)-d
  o.userData.animate(t,0,0,false)
 }))
 c.position.set(0,2.6,-8);c.lookAt(0,.858,0);c.zoom=z;c.updateProjectionMatrix()
 r.render(s,c)
 return {foto:r.domElement.toDataURL('image/jpeg',.96).split(',')[1],caras:r.info.render.triangles,dibujos:r.info.render.calls}
}
