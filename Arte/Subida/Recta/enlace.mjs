// Experimento aislado para Elvira. Las entradas, las paradas y los giros los resuelve quien llama.
import {ensayo}from'./paso_cmu.mjs'
const vuelta=q=>q-Math.floor(q)
export function planCentral(e,raiz,pies,opciones={}){
 const b=e.suelo?.recta
 if(!b||pies.length!==2||Math.abs(e.alto-1)>1.e-6||Math.abs(e.ancho-1)>1.e-6)return null
 const {t,tx,tz,ex,ez,m,emin,emax,tmin,tmax}=b
 const {margen=.22,lateral=.20,oblicuo=.12}=opciones
 if(t<tmin||t>tmax||t<m.s_inferior+margen||t>m.s_superior-margen||b.e<emin+lateral||b.e>emax-lateral)return null
 const det=tx*ez-tz*ex
 if(Math.abs(Math.abs(det)-1)>.00001||Math.abs(ez)>oblicuo)return null
 const sentido=-Math.sign(tz)
 const origen=m.s_inferior+.5*m.huella+Math.min(m.n===9&&sentido>0?-.012:-.002,m.huella*.5-.146)
 const progreso=sentido*(t-origen)/m.huella+(sentido===1?.862:.48)
 const fase=vuelta(.5*progreso)
 const r={position:raiz.position,userData:{}}
 const rectos=pies.map(q=>({x:q.s*.096,p:{s:q.s}}))
 ensayo(m,r,sentido,rectos,t)
 // Un pie tiene asignada una posición física T/E. La inversa convierte esa
 // posición a la orientación actual de Elvira, incluso con un pequeño guiño.
 const lateralX=sentido*ex/det,lateralZ=-sentido*ez/det
 const yaw=Math.atan2(lateralZ,lateralX)
 const destino=rectos.map((q,j)=>{
   const dt=sentido*(m.k*q.x-q.z),de=-sentido*q.x
   const x=(dt*ez-tz*de)/det,z=(tx*de-dt*ex)/det
   const base=q.recta(q.x,q.z)
   // En el visor el calzado gira una fracción de la elevación por sí solo.
   // En la otra implementación se entrega la pendiente completa del zapato.
   const lectura=q.recta(q.x,q.z+1)-base
   const pendiente=Math.tan(Math.atan(lectura)+.68*q.vuelo)
   const recta=(a,d)=>base+pendiente*((d-z)*lateralX+(a-x)*lateralZ)
   return {s:pies[j].s,x,z,yaw,vuelo:q.vuelo,recta}
 })
 return {alturaRecta:r.userData.altoRecta,sentido,fase,pies:destino}
}
export function central(e,raiz,pies,opciones){
 const sol=planCentral(e,raiz,pies,opciones)
 if(!sol)return null
 for(const [j,pie]of pies.entries()){
    const q=sol.pies[j]
    pie.x=q.x;pie.z=q.z;pie.yaw=q.yaw;pie.vuelo=q.vuelo;pie.recta=q.recta
    pie.talon=0;pie.anclado=false
 }
 e.alturaRecta=sol.alturaRecta
 return sol
}

