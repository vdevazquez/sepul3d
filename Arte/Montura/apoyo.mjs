/**
 * Apoyo de las cuatro herraduras en la malla visible.
 * X e Y del mapa se convierten en X y -Z. La altura ocupa Y en el motor.
 * La rejilla central y sus recortes son los del prototipo entregado.
 */
import {bordeCells,bordeFaces,bordeVertices} from '../../PrototipoWeb/borde.js'
import {sueloVisual} from '../../PrototipoWeb/figuras.js'
import {V,Q,Y,tope,rumbo} from './taller.mjs'
export const suelo=(x,z)=>sueloVisual([x,-z])
export const llano=()=>0
export const marco=(x,z,a=0,piso=suelo)=>({p:V(x,piso(x,z),z),q:rumbo(a),a})
export const absoluto=(raiz,p)=>p.clone().applyQuaternion(raiz.q).add(raiz.p)
export const relativo=(raiz,p)=>p.clone().sub(raiz.p).applyQuaternion(raiz.q.clone().invert())
export function avanzar(base,v,w,dt,piso=suelo){
 const a=base.a+w*dt,d=dt*v*(Math.abs(w*dt)<1e-6?1:Math.sin(w*dt*.5)/(w*dt*.5))
 const m=.5*(base.a+a)
 return marco(base.p.x+d*Math.sin(m),base.p.z-d*Math.cos(m),a,piso)
}
const celda=q=>Math.floor(305+2*q)
const cortes=new Map()
if(bordeCells.size){
 const conocidas=new Set()
 const registrar=(i,j)=>{
  if(i>j)[i,j]=[j,i]
  if(conocidas.has(i*bordeVertices.length+j))return
  conocidas.add(i*bordeVertices.length+j)
  const [x,y]=bordeVertices[i],[u,v]=bordeVertices[j]
  const e={x,z:-y,dx:u-x,dz:y-v}
  for(let f=celda(Math.min(-v,-y));f<=celda(Math.max(-v,-y));f++)
   for(let c=celda(Math.min(x,u));c<=celda(Math.max(x,u));c++){
    const k=1000*f+c
    if(!bordeCells.has(k))continue
    if(!cortes.has(k))cortes.set(k,[])
    cortes.get(k).push(e)
   }
 }
 for(const [a,b,c] of bordeFaces){registrar(a,b);registrar(b,c);registrar(c,a)}
}
// El extremo de la diferencia entre dos planos se encuentra en un vértice
// de la intersección. Se comprueban las esquinas de la suela, todos los
// cortes de contorno y los nudos de terreno bajo el interior de la pieza.
export function ajuste(contorno,p,q,piso=suelo){
 if(piso===llano&&Math.abs(q.x)+Math.abs(q.z)<1e-9)return -p.y
 const anillo=contorno.map(v=>v.clone().applyQuaternion(q).add(p))
 let xmin=Infinity,xmax=-Infinity,zmin=Infinity,zmax=-Infinity
 let h=-Infinity
 function probar(x,z,y){h=Math.max(h,piso(x,z)-y)}
 for(const a of anillo){
  probar(a.x,a.z,a.y)
  xmin=Math.min(xmin,a.x);xmax=Math.max(xmax,a.x)
  zmin=Math.min(zmin,a.z);zmax=Math.max(zmax,a.z)
 }
 const n=Y.clone().applyQuaternion(q)
 function interior(x,z){
  if(x<xmin||x>xmax||z<zmin||z>zmax)return
  let dentro=false
  for(let i=0,j=anillo.length-1;i<anillo.length;j=i++){
   const a=anillo[i],b=anillo[j]
   if((a.z>z)!==(b.z>z)&&x<a.x+(b.x-a.x)*(z-a.z)/(b.z-a.z))dentro=!dentro
  }
  if(dentro)probar(x,z,p.y-((x-p.x)*n.x+(z-p.z)*n.z)/n.y)
 }
 const aristas=[]
 for(let i=celda(xmin);i<=celda(xmax);i++){
  for(let j=celda(zmin);j<=celda(zmax);j++){
   interior((i-305)*.5,(j-305)*.5)
   const extra=cortes.get(j*1000+i)
   if(extra)aristas.push(...extra)
  }
 }
 for(const e of aristas){interior(e.x,e.z);interior(e.x+e.dx,e.z+e.dz)}
 for(let i=0,j=anillo.length-1;i<anillo.length;j=i++){
  const a=anillo[j],b=anillo[i],dx=b.x-a.x,dz=b.z-a.z
  const corte=t=>{if(t>1e-9&&t<1-1e-9)probar(a.x+t*dx,a.z+t*dz,a.y+(b.y-a.y)*t)}
  const rejilla=(o,d)=>{
   if(Math.abs(d)<1e-11)return
   const eje=.5*(d>0?Math.floor(2*o)+1:Math.ceil(2*o)-1)
   corte((eje-o)/d)
  }
  // Las suelas miden menos de media celda en cualquier proyección.
  rejilla(a.x,dx);rejilla(a.z,dz);rejilla(a.x+a.z,dx+dz)
  for(const e of aristas){
   const det=dx*e.dz-dz*e.dx
   if(Math.abs(det)<1e-12)continue
   const u=e.x-a.x,w=e.z-a.z
   const s=(u*dz-w*dx)/det
   if(s>=0&&s<=1)corte((u*e.dz-w*e.dx)/det)
  }
 }
 return h
}
export function plantar(contorno,p,a,piso=suelo){
 const x=p.x,z=p.z,r=.071
 const u=tope((piso(x+r,z)-piso(x-r,z))/(2*r),-.37,.37)
 const v=tope((piso(x,z+r)-piso(x,z-r))/(2*r),-.37,.37)
 const q=Q().setFromUnitVectors(Y,V(-u,1,-v).normalize()).multiply(rumbo(a))
 const o=V(x,piso(x,z),z)
 o.y+=ajuste(contorno,o,q,piso)
 return {p:o,q}
}
