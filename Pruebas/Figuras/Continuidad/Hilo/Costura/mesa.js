/** Una sola figura. Fondo neutro y la misma luz diurna del control de paños. */
import * as T from 'three'
import {mula}from 'figura-de-control'
const r=new T.WebGLRenderer({antialias:true})
const V=(...v)=>new T.Vector3(...v)
r.setSize(innerWidth,innerHeight)
const c=new T.PerspectiveCamera(42,innerWidth/innerHeight,.052,86)
const s=new T.Scene(),sol=new T.DirectionalLight(0xffeed1,2.4),cielo=new T.HemisphereLight(0xcbe1ff,0xe0c6a9,2.14)
s.background=new T.Color(0x9b9792)
const suelo=new T.Mesh(new T.PlaneGeometry(24,24).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:0x928e87}))
suelo.receiveShadow=true
s.add(sol,sol.target,cielo,suelo)
Object.assign(sol.shadow.camera,{left:-2.7,right:2.7,bottom:-2.7,top:2.7,near:1,far:28})
sol.shadow.camera.updateProjectionMatrix();sol.shadow.mapSize.set(1024,1024);sol.shadow.bias=-.0002;sol.shadow.normalBias=.006
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap
const actor=mula(),rotura=actor.getObjectByName('Rotura y cabos del remiendo')
const plano=rotura.parent
s.add(actor)
for(let i=1;i<=38;i++)actor.userData.animate(i/60,1.32)
const casos={
 perfil:[[3.39,1.655,-.285],[0,1.037,-.282],41,9,0],
 detalle:[[1.086,1.254,.229],[.327,1.196,.135],34,9,0],
 sombra:[[1.572,1.593,-.808],[.303,1.145,.09],31,0,0],
 carga:[[1.706,1.351,.788],[.328,1.176,.091],38,9,2],
 lomo:[[1.354,2.014,.792],[.255,1.236,.132],33,12,0]
}
window.costura=(tipo,despues)=>{
 const [cam,mira,fov,hora,peso]=casos[tipo]
 actor.userData.animate(38/60,1.32,peso)
 rotura.visible=!!despues
 c.fov=fov;c.updateProjectionMatrix();c.position.fromArray(cam);c.lookAt(...mira);c.updateMatrixWorld(true)
 const phi=41.297*Math.PI/180,delta=-9.5*Math.PI/180,ang=(hora-12)*Math.PI/12
 const dir=V(-Math.cos(delta)*Math.sin(ang),Math.sin(phi)*Math.sin(delta)+Math.cos(phi)*Math.cos(delta)*Math.cos(ang),Math.sin(phi)*Math.cos(delta)*Math.cos(ang)-Math.cos(phi)*Math.sin(delta))
 sol.target.position.set(0,1,0);sol.position.copy(sol.target.position).addScaledVector(dir,12)
 sol.intensity=hora?1.7+dir.y*1.65:0;sol.castShadow=!!hora
 r.render(s,c)
 const o=V(.353,1.13,.255).applyMatrix4(plano.matrixWorld).project(c)
 const origen=[(o.x+1)*innerWidth*.5,(1-o.y)*innerHeight*.5]
 return {foto:r.domElement.toDataURL('image/jpeg',.97).split(',')[1],tri:r.info.render.triangles,dibujo:r.info.render.calls,origen,matriz:plano.matrixWorld.elements,cam,mira,fov,hora,peso}
}
