import * as T from 'three'
import {gravedad} from './llegada.js'
// Un mismo reloj para la animación y para el indicio que quedará en la calle.
// El vuelo se resuelve en coordenadas del mundo desde la costura de la cubierta.
export function enElAire(scene){
 const n=48
 const semillas=new T.InstancedMesh(new T.SphereGeometry(1,6,4),
    new T.MeshStandardMaterial({color:0xffdf93,roughness:.67,metalness:0}),n)
 semillas.name='Trigo que cae del remiendo'
 semillas.visible=false;semillas.frustumCulled=false;semillas.receiveShadow=true
 semillas.instanceMatrix.setUsage(T.DynamicDrawUsage)
 scene.add(semillas)
 const q=new T.Object3D(),lado=new T.Vector3(),w=new T.Vector3()
 const puntos=Array.from({length:n},(_,i)=>{
  const a=2.39996323*i,r=Math.sqrt((i+.5)/n)
  semillas.setColorAt(i,new T.Color(i%3===0?0xedbb6c:0xffedb4))
  return [Math.cos(a)*r*.107,Math.sin(a)*r*.124,.015*Math.sin(a*19),.81+Math.cos(a*7)*.18,a]
 })
 return (d,mula)=>{
   const h=d.hilo?.vuelo
   semillas.visible=!!(h&&mula.visible)
   if(!semillas.visible)return
   const t=d.t-h.t,u=Math.min(1,Math.max(0,t/h.duracion)),b=1-u
   lado.set(.353,1.130,.255)
   const cuerpo=mula.getObjectByName('Lomo, cinchas, aparejo y esquila')
   if(cuerpo)cuerpo.localToWorld(lado)
   // Durante las dos primeras muestras acompaña el balanceo del lomo.
   const f=cuerpo?Math.max(0,1-t/.061):0
   w.set(h.origen[0]*b+h.fin[0]*u,h.z-.5*gravedad*t*t,-h.origen[1]*b-h.fin[1]*u)
   w.lerp(lado,f)
   for(const [i,[x,y,z,e,a]] of puntos.entries()){
    q.position.set(w.x+x*u,w.y+z*4*u*b,w.z+y*u)
    q.rotation.set(a*1.33+t*5,a*.72+t*17,a/3-t*13)
    q.scale.set(.0026*e,.0022*e,.0047*e)
    q.updateMatrix();semillas.setMatrixAt(i,q.matrix)
   }
   semillas.instanceMatrix.needsUpdate=true
 }
}
