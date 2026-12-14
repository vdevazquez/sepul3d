/**
 * Extremos de la malla final en cada fotograma. Agrupar vértices de pesos
 * idénticos permite descartar con una caja solo los grupos que no pueden
 * mejorar un extremo ya medido. El valor retenido procede de un vértice.
 */
import {T,V} from '../../Arte/Montura/taller.mjs'
import {relativo} from '../../Arte/Montura/apoyo.mjs'
const {min,max}=Math
export class Envolvente{
 constructor(actor){
  this.actor=actor
  const g=actor.objeto.geometry
  const {skinIndex:j,skinWeight:w,position:p}=g.attributes
  this.pos=p.array
  const mapa=new Map()
  for(let i=0;i<p.count;i++){
   const pesos=[]
   for(let k=0;k<4;k++){
    const f=w.getComponent(i,k)
    if(f>0)pesos.push([j.getComponent(i,k),f])
   }
   const key=JSON.stringify(pesos)
   let b=mapa.get(key)
   if(!b){b={pesos,min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity],vertices:[]};mapa.set(key,b)}
   b.vertices.push(3*i)
   for(let k=0;k<3;k++){
    const v=p.getComponent(i,k)
    b.min[k]=min(v,b.min[k]);b.max[k]=max(v,b.max[k])
   }
  }
  this.grupos=[...mapa.values()]
  this.matrices=actor.rig.nudos.map(()=>new T.Matrix4())
  this.comp=new T.Matrix4()
  this.tmp=V()
 }
 medir(otro=null){
  const rig=this.actor.rig
  for(const n of rig.nudos){
   const b=this.matrices[n.i].makeRotationFromQuaternion(n.q)
   b.setPosition(this.tmp.copy(n.o).applyQuaternion(n.q).negate().add(n.p))
   if(otro)b.premultiply(otro)
  }
  const bajo=[Infinity,Infinity,Infinity],alto=[-Infinity,-Infinity,-Infinity],p=this.pos
  const ids=new Array(6)
  for(const g of this.grupos){
   const m=this.comp.elements
   m.fill(0)
   for(const [id,f] of g.pesos){
    const t=this.matrices[id].elements
    for(let i=0;i<16;i++)m[i]+=t[i]*f
   }
   for(let i=0;i<3;i++){
    const x=m[i],y=m[i+4],z=m[i+8],o=m[i+12]
    if(x*(x<0?g.max[0]:g.min[0])+y*(y<0?g.max[1]:g.min[1])+z*(z<0?g.max[2]:g.min[2])+o>=bajo[i]&&
       x*(x>0?g.max[0]:g.min[0])+y*(y>0?g.max[1]:g.min[1])+z*(z>0?g.max[2]:g.min[2])+o<=alto[i])continue
    for(const k of g.vertices){
     const u=p[k]*x+p[k+1]*y+p[k+2]*z+o
     if(u<bajo[i]){bajo[i]=u;ids[i]=k/3}
     if(u>alto[i]){alto[i]=u;ids[i+3]=k/3}
    }
   }
  }
  return {bajo,alto,ids}
 }
 // Comprobación independiente sobre las matrices de Three y getVertexPosition.
 contrastar(otro=null){
  this.actor.objeto.updateMatrixWorld(true)
  const m=this.actor.objeto,p=m.geometry.attributes.position
  const caja=new T.Box3()
  for(let i=0;i<p.count;i++){
   const v=m.getVertexPosition(i,V())
   if(otro)v.applyMatrix4(otro)
   caja.expandByPoint(v)
  }
  const q=this.medir(otro)
  return max(caja.min.distanceTo(V(...q.bajo)),caja.max.distanceTo(V(...q.alto)))
 }
}
export function aPie(e){
 return new T.Matrix4().makeRotationFromQuaternion(e.peon.q.clone().invert().multiply(e.base.q)).setPosition(relativo(e.peon,e.base.p))
}
export function margen(caja,perfil){
 const a=caja.bajo,b=caja.alto
 return min(a[0]-perfil.x0,perfil.x1-b[0],a[2]-perfil.z0,perfil.z1-b[2],perfil.h-b[1],a[1]+(perfil.animal?.48:.245))
}
