// Las etiquetas del visor se dibujan en HTML. La línea entre Elvira y el
// interlocutor define el alcance, pero la lente está más atrás y a un lado.
// Comprobar la visibilidad desde esa lente con los triángulos ya colocados.
import * as T from 'three'
export function lineasDeVision(){
 const rayo=new T.Ray(),paso=new T.Box3()
 const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),corte=new T.Vector3()
 const toca=caja=>paso.intersectsBox(caja)&&rayo.intersectsBox(caja)
 function leer(v,p,idx,i,matriz){
   return v.fromBufferAttribute(p,idx?idx.getX(i):i).applyMatrix4(matriz)
 }
 return function visible(origen,destino,objetos,cerca=.052){
   const limite=origen.distanceTo(destino)-.018
   if(limite<=cerca)return false
   paso.makeEmpty().expandByPoint(origen).expandByPoint(destino)
   rayo.origin.copy(origen)
   rayo.direction.subVectors(destino,origen).normalize()
   for(const g of objetos){
     if(!toca(g.box))continue
     const m=g.malla,mat=m.material
     if(!mat.visible||!mat.depthWrite||mat.transparent||mat.alphaTest)continue
     const geo=m.geometry,p=geo.attributes.position,idx=geo.index
     const dos=mat.side===T.DoubleSide,reverso=(mat.side===T.BackSide)!==g.flip
     for(const h of g.hojas){
       if(!toca(h.box))continue
       for(let i=h.first;i<h.end;i+=3){
         leer(a,p,idx,i,m.matrixWorld)
         leer(b,p,idx,i+1,m.matrixWorld)
         leer(c,p,idx,i+2,m.matrixWorld)
         if(!rayo.intersectTriangle(reverso?c:a,b,reverso?a:c,!dos,corte))continue
         const d=corte.distanceToSquared(origen)
         if(d>cerca*cerca&&d<limite*limite)return false
       }
     }
   }
   return true
 }
}
