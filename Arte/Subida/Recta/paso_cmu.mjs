// Perfil de prueba en subida continua, con la altura y dirección de cada huella.
import {compas}from'./compas.mjs'
const sat=u=>Math.max(0,Math.min(1,u))
const ease=u=>{const a=sat(u);return a*a*(3-2*a)}
const arco=u=>Math.sin(Math.PI*sat(u))**2
export function ensayo(m,r,dir,objetivos,t,opt={}){
 if(dir<0)return compas(m,r,dir,objetivos,t)
 // Avance de pelvis respecto al tobillo al recibir peso, fracción de doble apoyo,
 // amplitud de talón y tiempos normalizados de la fase aérea. Se ensayan los
 // intervalos de 143_17 conservando una suela completa sobre cada huella.
 const {reparto=.862,quiebro=.375,vuelo=.073,doble=.08,alza=.188,
        comenzar=.466,terminar=.921,paso1=.412,paso2=.749}=opt
 const d=m.huella,alzada=m.contrahuella
 const centro=m.s_inferior+.5*d+Math.min(m.n===9?-.012:-.002,d*.5-.146)
 const progreso=(t-centro)/d+reparto
 const alto=j=>m.z_inferior+alzada*Math.min(m.n,Math.max(0,j+1))
 const k=Math.floor(progreso),u=progreso-k
 const {apoyo=.544,transferir=.711,levantarse=.12,vuelco=.37}=opt
 // La altura deseada es relativa al apoyo de la pierna que recibe el peso.
 // Respetar después el límite de alcance de ambas piernas del rig actual.
 if(apoyo>0)r.userData.altoRecta=alto(k)+.087+apoyo-r.position.y+(alto(k+1)-alto(k))*ease((u-levantarse)/(transferir-levantarse))
 for(const q of objetivos){
   const pie=q.p.s>0?1:0
   const fijo=((k%2+2)%2)===pie
   const fase=fijo?0:u
   const a=fijo?k:k-1
   const b=a+2*ease((fase-comenzar)/(terminar-comenzar))
   const angulo=quiebro*arco((fase-doble)/.815)
   const z=alto(a)+(alto(a+1)-alto(a))*ease((fase-doble)/(paso1-doble))
                +(alto(a+2)-alto(a+1))*ease((fase-.218)/(paso2-.218))
                +alza*Math.sin(angulo)
   const referencia=centro+d*b-.046
   q.z=t-referencia+m.k*q.x
   q.yaw=0
   q.vuelo=.001*arco((fase-doble)/(1-doble))+vuelo*arco((fase-vuelco)/(1-vuelco))
   // El ajuste de vuelo en soporte() aporta 0,68 radianes por metro.
   const pendiente=Math.tan(angulo-.68*q.vuelo)
   q.recta=(x,y)=>z-r.position.y+(y-q.z)*pendiente
 }
}
