import {wall,closest}from './geo.js'
// Orienta el plano hacia el trazado de la recua. En una esquina la normal
// desde una sola raíz no distingue por qué lado se rodeó el vértice.
function plano(d,p,hit){
 if(!hit||hit.d<.00001)return null
 const c=hit.c,otro=p===d.p?d.m:d.p
 let x=p[0]-c[0],y=p[1]-c[1]
 if(x*(otro[0]-c[0])+y*(otro[1]-c[1])<0){
  const q=closest(c,d.p,d.m)
  x=q[0]-c[0];y=q[1]-c[1]
 }
 const l=Math.hypot(x,y)
 return l>.00001?{x:c[0],z:-c[1],nx:x/l,nz:-y/l}:null
}
function recogerBrazo(r,s,w,dt,activa){
 const d=w.data,p=d.p
 const {brazo,bajo,mano}=r
 const hit=wall(p,.91,d.lab,s.nodes.elvira.position.y+.84)
 let acercar=0,adelante=0
 r.pared=plano(d,d.p,hit)
 r.muro=plano(d,d.m,wall(d.m,1.14,d.lab,s.nodes.mula.position.y+1.04))
 if(hit&&hit.d>.001){
  const x=hit.c[0],z=-hit.c[1],nx=(p[0]-x)/hit.d,nz=(-p[1]-z)/hit.d
  if(activa){
   const a=mano.getWorldPosition(r.a)
   const holgura=(a.x-x)*nx+(a.z-z)*nz
   acercar=suave((.31-holgura)/.245)
   const m=s.nodes.elvira.matrixWorld.elements
   adelante=suave((nx*m[8]+nz*m[10]+.58)/.64)
  }
 }
 // Al girar de espaldas, volver gradualmente a la postura de marcha.
 const factor=max(acercar,(r.recogida||0)-dt*4.1)
 r.recogida=factor
 if(factor){
  brazo.rotation.x=mezclar(brazo.rotation.x,-.475-.169*adelante,factor)
  brazo.rotation.z=mezclar(brazo.rotation.z,.055-.056*adelante,factor)
  bajo.rotation.x=mezclar(bajo.rotation.x,.214+.059*adelante,factor)
  bajo.rotation.z=(.005+.08*adelante)*factor
 }
}
function arrimar({x,z,nx,nz},p){
 const a=p.x-x,b=p.z-z
 const d=a*nx+b*nz
 if(d<.052){
  const k=min(.082,.052-d)*suave((1.18-a*a-b*b)*1.65)
  p.x+=k*nx;p.z+=k*nz
 }
}
