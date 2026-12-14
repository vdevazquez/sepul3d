/**
 * Dominio y gálibos del estudio. Los puntos son los de la partida. Se leen
 * las mallas reales de ensayo y se intersectan sus caras en 3D, además de
 * conservar las plantas de Catastro y los obstáculos del motor a pie.
 */
import {pasoLab,portico,techoPaso,wall,cameraRay,onStairs,fixedObstacles,nearObstacle,
 closest,dist,area} from '../../PrototipoWeb/geo.js'
import {T,V,Q,tau,rumbo,tope,diferencia} from './taller.mjs'
import {marco,suelo,absoluto,relativo,ajuste} from './apoyo.mjs'
export {pasoLab,portico,techoPaso,area}
const {sin,cos,min,max,abs,atan2,hypot,sqrt}=Math
export const mapa=r=>[r.p.x,-r.p.z]
export const distancia=(a,b)=>hypot(a.p.x-b.p.x,a.p.z-b.p.z)
export const orientar=(a,b)=>atan2(b.p.x-a.p.x,a.p.z-b.p.z)
export function situar(m,lateral=0,sentido=1,piso=suelo){
 const [x,y]=pasoLab.at(m),u=pasoLab.at(m-.48),v=pasoLab.at(m+.48)
 const a=atan2(v[0]-u[0],v[1]-u[1])
 return marco(x+lateral*cos(a),-y+lateral*sin(a),a+(sentido<0?Math.PI:0),piso)
}
const limite=(nombre,x0,x1,z0,z1,h,animal,alto)=>{
 const puntos=[],ancho=(x1-x0)*.5,xc=.5*(x0+x1)
 const n=Math.max(2,Math.ceil((z1-z0)/.485)),d=(z1-z0)/n
 const radio=Math.hypot(ancho,d*.5)
 for(let i=0;i<n;i++)puntos.push([xc,z0+(i+.5)*d,radio])
 return {nombre,x0,x1,z0,z1,h,animal,alto,puntos,radio,radioTotal:hypot(max(abs(x0),x1),max(abs(z0),z1))}
}
export const PERFIL={
 caballo:limite('Castaña a la mano',-.646,.646,-1.665,1.47,2.185,true,false),
 montada:limite('Elvira en la silla',-.646,.646,-1.665,1.47,2.565,true,true),
 maniobra:limite('Subida y descenso',-1.228,.763,-1.665,1.358,2.618,true,true),
 caminante:limite('Elvira a pie',-.479,.479,-.706,.707,1.839,false,false)
}
const puerta=portico.map(([x,y])=>V(x,0,-y))
// Gálibo mínimo del polígono entero. Subdividir cada lado largo permite
// aplicar el mismo cálculo de aristas y nudos que en las herraduras.
const bordePortal=[]
for(const [i,p] of puerta.entries()){
 const otro=puerta[(i+1)%puerta.length],n=Math.ceil(otro.distanceTo(p)/.173)
 for(let k=0;k<n;k++)bordePortal.push(p.clone().lerp(otro,k/n))
}
export const galiboPuerta=techoPaso-ajuste(bordePortal,V(),Q(),suelo)
const lado=1.25
const celda=q=>Math.floor(q/lado)
const candidatos=(cotas,xmin,xmax,zmin,zmax,malla,i)=>{
 for(let x=celda(xmin);x<=celda(xmax);x++)for(let z=celda(zmin);z<=celda(zmax);z++){
  const id=1000*x+z
  let lista=cotas.get(id)
  if(!lista){lista=[];cotas.set(id,lista)}
  const anterior=lista.at(-1)
  if(!anterior||anterior.datos!==malla)lista.push({datos:malla,caras:[i]})
  else anterior.caras.push(i)
 }
}
const leerVertice=(dest,p,i)=>dest.set(p[3*i],p[3*i+1],p[3*i+2])
export class Arquitectura{
 constructor(){
  this.celdas=new Map();this.modelos=new Set();this.originales=0;this.caras=0
  this.t=new T.Triangle();this.caja=new T.Box3()
  this.rayo=new T.Ray()
 }
 // Recibe matrices del escenario GLTFLoader o de la lectura de ensayo en
 // Node. La cota máxima supera el máximo recorrido de la cámara del estudio.
 agregar(id,pos,indices,matriz){
  this.modelos.add(id)
  const p=new Float32Array(pos.length),h=new Float32Array(pos.length/3)
  const tmp=V(),lote={id,p,indices}
  for(let i=0;i<pos.length;i+=3){
   tmp.fromArray(pos,i).applyMatrix4(matriz)
   p[i]=tmp.x;p[i+1]=tmp.y;p[i+2]=tmp.z
   h[i/3]=tmp.y-suelo(tmp.x,tmp.z)
  }
  this.originales+=indices.length/3
  for(let j=0;j<indices.length;j+=3){
   const ia=indices[j],ib=indices[j+1],ic=indices[j+2]
   const a=ia*3,b=ib*3,c=ic*3
   const x0=min(p[a],p[b],p[c]),x1=max(p[a],p[b],p[c])
   const z0=min(p[a+2],p[b+2],p[c+2]),z1=max(p[a+2],p[b+2],p[c+2])
   if(x1< -34||x0>74||z1>66||z0< -111)continue
   if(min(p[a+1],p[b+1],p[c+1])>90)continue
   // Solo se excluyen caras enterradas bajo el firme y juntas coplanares
   // de menos de 12 mm. Los bordillos elevados permanecen en la consulta.
   if(max(h[ia],h[ib],h[ic])<.012)continue
   this.caras++
   candidatos(this.celdas,x0,x1,z0,z1,lote,j)
  }
 }
 escena(escena){
  escena.updateMatrixWorld(true)
  for(const grupo of escena.children){
   if(!grupo.name.startsWith('Estudio_'))continue
   grupo.traverse(m=>{
    if(!m.isMesh)return
    const g=m.geometry
    if(!g.index||g.attributes.position.isInterleavedBufferAttribute)throw Error('Formato de arquitectura no contemplado')
    this.agregar(grupo.name,g.attributes.position.array,g.index.array,m.matrixWorld)
   })
  }
  return this
 }
 recorrer(x0,x1,z0,z1,y0,y1,visitar){
  const cara=this.t
  for(let x=celda(x0);x<=celda(x1);x++)for(let z=celda(z0);z<=celda(z1);z++){
   const lista=this.celdas.get(x*1000+z)
   if(!lista)continue
   for(const {datos:{id,p,indices},caras} of lista){
    for(const j of caras){
     const u=indices[j],v=indices[j+1],w=indices[j+2]
     const a=3*u,b=3*v,c=3*w
     if(p[a+1]>y1&&p[b+1]>y1&&p[c+1]>y1||p[a+1]<y0&&p[b+1]<y0&&p[c+1]<y0)continue
     if(p[a]>x1&&p[b]>x1&&p[c]>x1||p[a]<x0&&p[b]<x0&&p[c]<x0)continue
     if(p[a+2]>z1&&p[b+2]>z1&&p[c+2]>z1||p[a+2]<z0&&p[b+2]<z0&&p[c+2]<z0)continue
     leerVertice(cara.a,p,u);leerVertice(cara.b,p,v);leerVertice(cara.c,p,w)
     const r=visitar(cara,id,j)
     if(r)return r
    }
   }
  }
  return null
 }
 interferencia(base,perfil,margen=0){
  const {p,a}=base,{x0,x1,z0,z1,h}=perfil
  const si=sin(a),co=cos(a)
  const x=max(abs(x0),x1)+margen,z=max(abs(z0),z1)+margen
  const ancho=x*abs(co)+z*abs(si),largo=x*abs(si)+z*abs(co)
  const sobre=p.y+h+margen,bajo=p.y-(perfil.animal?.48:.245)
  const caja=this.caja
  caja.min.set(x0-margen,bajo,z0-margen);caja.max.set(x1+margen,sobre,z1+margen)
  const girar=v=>{
   const dx=v.x-p.x,dz=v.z-p.z
   v.x=co*dx+si*dz;v.z=-si*dx+co*dz
  }
  return this.recorrer(p.x-ancho,p.x+ancho,p.z-largo,p.z+largo,bajo,sobre,(t,id,j)=>{
   girar(t.a);girar(t.b);girar(t.c)
   if(caja.intersectsTriangle(t))return {tipo:'arquitectura',pieza:id,cara:j/3}
  })
 }
 visible(inicio,fin){
  const d=fin.distanceTo(inicio)
  if(d<1e-6)return 1
  let libre=d
  const rayo=this.rayo
  rayo.origin.copy(inicio);rayo.direction.subVectors(fin,inicio).divideScalar(d)
  const k=V()
  this.recorrer(min(inicio.x,fin.x),max(inicio.x,fin.x),min(inicio.z,fin.z),max(inicio.z,fin.z),min(inicio.y,fin.y),max(inicio.y,fin.y),t=>{
   if(rayo.intersectTriangle(t.a,t.b,t.c,false,k))libre=min(libre,k.distanceTo(inicio))
  })
  return libre===d?1:max(0,libre-.182)/d
 }
}
const puertaLocal=puerta.map(()=>V()),cajaPortal=new T.Box3(),triPortal=new T.Triangle()
function invadeUmbral(base,perfil,margen){
 if(abs(base.p.x)>6.5||abs(base.p.z+74.6)>5.2)return false
 const {x0,x1,z0,z1}=perfil,co=cos(base.a),si=sin(base.a)
 for(let i=0;i<4;i++){
  const dx=puerta[i].x-base.p.x,dz=puerta[i].z-base.p.z
  puertaLocal[i].set(co*dx+si*dz,0,-si*dx+co*dz)
 }
 cajaPortal.min.set(x0-margen,-1,z0-margen);cajaPortal.max.set(x1+margen,1,z1+margen)
 return cajaPortal.intersectsTriangle(triPortal.set(puertaLocal[0],puertaLocal[1],puertaLocal[2]))||
  cajaPortal.intersectsTriangle(triPortal.set(puertaLocal[0],puertaLocal[2],puertaLocal[3]))
}
export class Calles{
 constructor(frentes=new Arquitectura()){
  this.frentes=frentes
  this.fijos=fixedObstacles(true,true)
  this.vecinos=null;this.inicioV=V()
 }
 camara(origen,final){
  if(!this.vecinos||origen.distanceToSquared(this.inicioV)>4){
   this.inicioV.copy(origen)
   this.vecinos=this.fijos.filter(([p,r,h,b])=>hypot(origen.x-p[0],origen.z+p[1])<11.2+r+(b?.l||0))
  }
  const t=cameraRay([origen.x,-origen.z],origen.y,[final.x,-final.z],final.y,true,this.vecinos)
  if(t===1)return this.frentes.visible(origen,final)
  return t*this.frentes.visible(origen,origen.clone().lerp(final,t))
 }
 consulta(base,perfil=PERFIL.montada,margen=0){
  const centro=mapa(base),r=pasoLab.near(centro)
  if(r.d>10.9||r.m<.05||r.m>pasoLab.length-.05)return {tipo:'limite'}
  // Reserva de parada para poder bajar a la izquierda sin chocar con la jamba.
  const parada=perfil===PERFIL.montada?(r.m>167.91?1.95:.829):0
  if(perfil.alto&&invadeUmbral(base,perfil,margen+parada))return {tipo:'altura',disponible:galiboPuerta,necesario:perfil.h}
  const si=sin(base.a),co=cos(base.a),p=base.p
  for(const [x,z,r] of perfil.puntos){
   const u=p.x+x*co-z*si,v=p.z+x*si+z*co
   const q=[u,-v],radio=r+margen
   const h=wall(q,radio,true)
   if(h)return {tipo:'anchura',pieza:h.id,distancia:h.d}
   for(const item of this.fijos){
    if(nearObstacle(q,item,radio+.119))return {tipo:item[3]?'vehiculo':'arbol'}
   }
   if(perfil.animal){
    if(onStairs(q))return {tipo:'escalera'}
    const sx=(suelo(u+.164,v)-suelo(u-.164,v))/.328
    const sz=(suelo(u,v+.164)-suelo(u,v-.164))/.328
    if(sx*sx+sz*sz>.27*.27)return {tipo:'pendiente'}
   }
  }
  return this.frentes.interferencia(base,perfil,margen)
 }
 // El avance máximo de una esquina entre consultas es 28 mm. La caja se
 // expande en esa cantidad para cubrir también el arco recorrido al girar.
 barrer(a,b,perfil){
  const da=diferencia(b.a-a.a),d=distancia(a,b)+abs(da)*perfil.radioTotal
  const n=max(1,Math.ceil(d/.028)),margen=d/n
  for(let i=1;i<=n;i++){
   const p=i===n?b:marco(a.p.x+(b.p.x-a.p.x)*i/n,a.p.z+(b.p.z-a.p.z)*i/n,a.a+da*i/n)
   const hit=this.consulta(p,perfil,margen)
   if(hit)return hit
  }
  return null
 }
}
