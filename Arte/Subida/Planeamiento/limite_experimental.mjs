// Hipótesis de marcha, usada solo en el proceso de prueba. No sustituir onStairs.
import m from '../medicion_desembarco.json' with {type:'json'}
const U=m.direccion_ascendente,V=m.normal_positiva
const pulso=x=>{const u=Math.max(0,Math.min(1,x));return u*u*(3-2*u)}
export function limitarCarrera(p,dir,objetivo,C){
  if(objetivo<=C.andar||p[0]<-57||p[0]>-46||p[1]<31||p[1]>39)return objetivo
  const x=p[0]-m.extremo[0],y=p[1]-m.extremo[1]
  const e=x*V[0]+y*V[1]
  if(e<1.12||e>=2.20)return objetivo
  const s=m.longitud_eje_m+x*U[0]+y*U[1]
  if(s<77.50||s>=87.85)return objetivo
  // La maniobra transversal queda libre. La franja termina antes del desembarco.
  const rumbo=Math.abs(Math.sin(dir)*U[0]+Math.cos(dir)*U[1])
  const w=pulso(Math.min((s-77.50)/.35,(87.85-s)/.45,(2.20-e)/.35,(rumbo-.60)/.30))
  return Math.min(objetivo,C.correr-(C.correr-C.andar)*w)
}
