/**
 * Cotas inferiores de la distancia entre cada par de cascos y sus cañas.
 * Si las envolventes se tocan, buscar una arista que cruce un triángulo.
 */
import {T} from '../../Apoyo/Ramal/banco.mjs'
const V=(...x)=>new T.Vector3(...x)
const direccion=V(),u=V(),v=V(),w=V(),delta=V()
const rayo=new T.Ray(),fin=V(),vertices=new WeakMap()
const limitar=x=>Math.min(1,Math.max(0,x))
function preparar(o,desde,hasta){
 const p=o.geometry.attributes.position,t=o.geometry.index
 const local=Array.from({length:p.count},(_,i)=>V().fromBufferAttribute(p,i))
 const i=t?t.array:local.map((p,i)=>i)
 const a=V(...desde),b=V(...hasta),radio=Math.max(...local.map(p=>p.distanceTo(V(a.x,Math.max(a.y,Math.min(b.y,p.y)),a.z))))
 return {o,local,i,desde:a,hasta:b,radio,a:V(),b:V(),proy:local.map(()=>V()),actual:false}
}
function transformar(p){
 p.a.copy(p.desde).applyMatrix4(p.o.matrixWorld)
 p.b.copy(p.hasta).applyMatrix4(p.o.matrixWorld)
 p.actual=false
}
function cerca(p,q){
 // Menor vector entre dos segmentos, incluidos los degenerados en un punto.
 u.subVectors(p.b,p.a);v.subVectors(q.b,q.a);w.subVectors(p.a,q.a)
 const a=u.lengthSq(),b=u.dot(v),c=v.lengthSq(),d=u.dot(w),e=v.dot(w)
 const det=a*c-b*b
 let s=det>1e-12?limitar((b*e-c*d)/det):0
 let t=c>0?(b*s+e)/c:0
 if(t<0||c===0){t=0;s=a>0?limitar(-d/a):0}
 else if(t>1){t=1;s=a>0?limitar((b-d)/a):0}
 return direccion.copy(w).addScaledVector(u,s).addScaledVector(v,-t)
}
function malla(p){
 if(p.actual)return
 for(let i=0;i<p.local.length;i++)p.proy[i].copy(p.local[i]).applyMatrix4(p.o.matrixWorld)
 p.actual=true
}
const ejes=[V(1,0,0),V(0,1,0),V(0,0,1)]
function holgura(p,q){
 const dir=cerca(p,q),cota=dir.length()-p.radio-q.radio
 if(cota>.045)return cota
 malla(p);malla(q)
 let mejor=cota
 for(const t of [dir.normalize(),...ejes]){
  let sup=-Infinity,inf=Infinity,rSup=sup,rInf=inf
  for(const x of p.proy){const f=x.dot(t);sup=Math.max(f,sup);inf=Math.min(f,inf)}
  for(const x of q.proy){const f=x.dot(t);rSup=Math.max(f,rSup);rInf=Math.min(f,rInf)}
  mejor=Math.max(mejor,inf-rSup,rInf-sup)
 }
 return mejor
}
function cruzar(p,q){
 malla(p);malla(q)
 for(let i=0;i<p.i.length;i++){
  const a=p.proy[p.i[i]],b=p.proy[p.i[i%3===2?i-2:i+1]]
  const l=delta.subVectors(b,a).length()
  if(l<1e-8)continue
  rayo.set(a,delta.multiplyScalar(1/l))
  for(let j=0;j<q.i.length;j+=3){
   if(!rayo.intersectTriangle(q.proy[q.i[j]],q.proy[q.i[j+1]],q.proy[q.i[j+2]],false,fin))continue
   const d=fin.distanceTo(a)
   if(d>1e-7&&d<l-1e-7)return [i,j/3,...fin.toArray()]
  }
 }
}
export function volumen(o){
 const cascos=o.userData.apoyos.map(p=>preparar(p,[0,.042,-.018],[0,.042,-.018]))
 const canas=o.userData.apoyos.map(p=>preparar(o.children[o.children.indexOf(p)-1],[0,-.434,0],[0,.044,0]))
 return function controlar(r,i,pico){
  for(const z of [...cascos,...canas])transformar(z)
  function probar(clase,p,q,j,k){
   const h=holgura(p,q)
   pico(clase,h,true,[j,k])
   r.contrastes=(r.contrastes||0)+1
   if(h>0)return
   r.dudosos=(r.dudosos||0)+1
   const a=cruzar(p,q),b=a?null:cruzar(q,p)
   if(!a&&!b)return
   r.cruces=(r.cruces||0)+1
   if(!r.primero)r.primero={i,clase,origen:a?j:k,destino:a?k:j,aristaTrianguloPunto:a||b}
  }
  for(let j=0;j<4;j++)for(let k=j+1;k<4;k++){
   probar('cascos',cascos[j],cascos[k],j,k)
   probar('canas',canas[j],canas[k],j,k)
   probar('distintos',cascos[j],canas[k],j,k)
   probar('distintos',cascos[k],canas[j],k,j)
  }
 }
}
