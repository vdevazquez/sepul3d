/**
 * Locomoción de Castaña. Las huellas se guardan en la calle. La raíz avanza
 * y gira por encima de ellas. No se asigna a un casco plantado una posición
 * nueva al cambiar de marcha, al frenar ni al girar.
 */
import {V,Q,X,Y,Z,tau,ang,rumbo,giro,suave,mezclar,tope,diferencia,bisagra} from './taller.mjs'
import {FILETE,RIENDA} from './caballo.mjs'
import {plantar,ajuste,absoluto,relativo,avanzar,suelo,llano} from './apoyo.mjs'
const {abs,sin,cos,min,max,sqrt,atan2,PI}=Math
const centrar=(pos,angulo,base)=>({p:relativo(base,pos),q:base.q.clone().invert().multiply(angulo)})
// Orden de despegue al paso de cuatro tiempos. Al trote, las diagonales
// convergen. Se reparte la variación de fase entre manos y pies.
const inicios=(i,f)=>[.25+.125*f,.75+.125*f,1-.125*f,.5-.125*f][i]
const frecuencia=(v,w,f)=>.94+.184*abs(v)+.10*f+.16*abs(w)
export const frecuenciaEstable=(v,w)=>frecuencia(v,w,suave(v,1.56,2.63))
const natural=(pata,base,piso)=>plantar(pata.contorno,absoluto(base,pata.puntos[4]),base.a,piso)
function apoyoNuevo(pata,base,piso){
 return {...natural(pata,base,piso),pata,vuelo:null,altura:0,elevar:0,paso:0}
}
function despegar(c,recoger=false){
 c.vuelo={inicio:c.p.clone(),q:c.q.clone(),t:0,objetivo:null,recoger}
 c.paso++
}
function balancear(c,base,dt,v,w,acel,f,apoyo,rapidez,trote,piso){
 const {vuelo:u,pata}=c
 const duracion=u.recoger?.23:(1-apoyo)/f
 u.t=min(1,u.t+dt/duracion)
 const t=u.t,queda=(1-t)*duracion
 const alcance=queda+.5*apoyo/f
 // El blanco se corrige al arrancar o decelerar. Se fija antes de aterrizar
 // para que la velocidad tangencial llegue realmente a cero al tocar tierra.
 if(!u.objetivo||t<=.765){
  const media=tope(v+.45*min(.42,alcance)*acel,-.74,3.21)
  const futuro=u.recoger?base:avanzar(base,media,w,alcance,llano)
  let meta=natural(pata,futuro,piso)
  if(u.objetivo){
   const t1=(1-Math.exp(-dt*29))*(1-suave(t,.52,.765))
   const p=u.objetivo.p.lerp(meta.p,t1)
   const q=u.objetivo.q.slerp(meta.q,t1)
   p.y+=ajuste(pata.contorno,p,q,piso)
   meta={p,q}
  }
  u.objetivo=meta
 }
 const meta=u.objetivo,alza=sin(PI*t)**2
 const dx=meta.p.x-u.inicio.x,dz=meta.p.z-u.inicio.z
 const factor=tope(Math.hypot(dx,dz)/.78)
 const arco=u.recoger?.061:.059+(.061+.078*trote)*(.42*factor+.58*rapidez)
 const giroCasco=u.recoger?0:(pata.mano?-.43:-.27)*sin(2*PI*t)*alza
 const avance=suave(t)
 c.p.lerpVectors(u.inicio,meta.p,avance)
 c.q.slerpQuaternions(u.q,meta.q,avance).multiply(ang(giroCasco,0,0))
 const lateral=V(pata.s*.017*alza,0,0).applyQuaternion(base.q)
 c.p.add(lateral)
 // El vuelo parte de la mayor de las cotas interpolada y real. En aristas
 // abruptas la corrección exacta impide que la pinza atraviese el terreno.
 const alto=piso(c.p.x,c.p.z)
 c.p.y=max(c.p.y,alto)+alza*arco
 const margen=c.p.y-alto
 if(margen<.061)c.p.y+=max(0,ajuste(pata.contorno,c.p,c.q,piso))
 c.altura=c.p.y-alto;c.elevar=alza
 if(t>=1){
  c.p.copy(meta.p);c.q.copy(meta.q);c.vuelo=null;c.altura=0;c.elevar=0
 }
}
function colocarTronco(c,base,piso,t,phi,mov,trote,w){
 const gh=(x,z)=>{
  const p=absoluto(base,V(x,0,z))
  return piso(p.x,p.z)-base.p.y
 }
 const iz=gh(-.19,-.52),de=gh(.19,-.52),ii=gh(-.19,.52),dd=gh(.19,.52)
 const l=tope(atan2(iz+de-ii-dd,2.08),-.25,.25)
 const m=tope(atan2(de+dd-iz-ii,.76),-.24,.24)
 const baseY=(iz+de+ii+dd)*.25
 const pulso=sin(phi*2-.48),vivo=sin(t*2.35)
 const saltar=mov*mezclar(.013*pulso,.033*sin(phi*2-.25),trote)
 const y=baseY+.003*vivo*(1-mov)+saltar-.014*mov
 const paso=mov*sin(phi-.45),vaiven=mov*cos(phi-.1)
 const balanceo=m*.59+.029*paso-.055*w*mov
 const cabeceo=l*.83+mov*(.023*cos(2*phi)-.007*trote)
 c.cuerpo.mover(c.cuerpo.o.clone().add(V(.014*paso,y,.011*vaiven)),ang(cabeceo,.015*vaiven,balanceo))
 return {l,m,baseY,vaiven,pulso,vivo,paso,cabeceo,balanceo}
}
function vestir(c,pose,t,phi,mov,trote,w){
 const {l,m,vaiven,vivo,paso,cabeceo,balanceo}=pose
 const alPaso=sin(2*phi+.34)
 const baja=mov*mezclar(.054,.028,trote)*alPaso
 const reposo=sin(t*1.217)
 c.cuello.heredar(ang(-cabeceo*.37+baja-.036*mov+.017*reposo,-.115*w-.031*vaiven,-.48*balanceo))
 c.cabeza.heredar(ang(-.5*baja+.036*trote+.016*sin(t*1.79),-.087*w-.014*vaiven+.033*reposo,-.017*paso))
 for(const [i,n] of c.orejas.entries()){
  const escucha=suave(sin(t*2.36+1.6*i),.82,.998)
  n.heredar(ang(.071*reposo-.38*escucha,(i?1:-1)*.52*escucha,.042*vivo))
 }
 for(const [j,n] of c.cola.entries()){
  const espanta=sin(t*7.65-.15*j)*suave(cos(t*.753),.64,.971)*(1-mov)*.158
  const abanico=.025*reposo+mov*.044*sin(phi-.42*j)+espanta
  const retraso=j===0?-.154*mov-.62*cabeceo:.041*sin(2*phi-.17*j)*mov
  n.heredar(ang(retraso,0,abanico-(j===0?.73*balanceo:0)))
 }
 for(const s of c.estribos){
  s.articulacion.heredar()
  s.estribo.heredar()
 }
}
function formarPata(pata,base,c){
 const {mano,puntos:[S,E,H,F,C],largos:[a,b,d,e]}=pata
 const casco=centrar(c.p,c.q,base)
 const f=F.clone().sub(C).applyQuaternion(casco.q).add(casco.p)
 const s=base.hueso.punto(...S.toArray())
 // La escápula de la mano desliza en la caja torácica. La grupa bascula
 // menos. Esta traslación se funde con la piel por pesos, sin alargar huesos.
 const despl=casco.p.z-C.z
 s.z+=tope((mano?.42:.134)*despl,mano?-.174:-.074,mano?.174:.074)
 s.y+=(mano?.024:.014)*c.elevar
 const u=H.clone().sub(F).applyQuaternion(base.hueso.q)
 u.z+=(mano?-.155:.093)*c.elevar+despl*(mano?-.27:-.18)
 u.x+=(s.x-f.x)*.264
 u.normalize()
 return {pata,casco,s,f,u,radio:a+b+d-.01,elevar:c.elevar}
}
function cerrarPata(fila){
 const {pata,s,f,u,casco}=fila
 const {mano,huesos,direcciones,largos:[a,b,d]}=pata
 const eje=s.clone().sub(f)
 const r=max(1e-6,eje.length())
 eje.multiplyScalar(1/r)
 // Si la rodilla quedase fuera de alcance, se proyecta la caña al cono
 // de direcciones admisibles. Los segmentos siempre conservan su longitud.
 const limite=tope((r*r+d*d-(a+b-.011)**2)/(2*r*d),-1,1)
 const coseno=u.dot(eje)
 if(coseno<limite){
  u.addScaledVector(eje,-coseno).normalize().multiplyScalar(sqrt(max(0,1-limite*limite))).addScaledVector(eje,limite)
 }
 const h=u.multiplyScalar(d).add(f)
 const {c,error}=bisagra(s,h,a,b,V(.045*pata.s,0,mano?1:-1))
 const p=[s,c,h,f,casco.p]
 for(let i=0;i<4;i++)huesos[i].orientar(p[i],p[i+1],direcciones[i])
 huesos[4].mover(casco.p,casco.q)
 return abs(error)
}
export function tender(c,palmas=[]){
 for(const [i,{s,anillas}] of c.riendas.entries()){
  const inicio=c.cabeza.punto(FILETE[0]*s,FILETE[1],FILETE[2])
  const final=palmas[i]??c.cuerpo.punto(RIENDA[0]*s,RIENDA[1],RIENDA[2])
  const tenso=tope((final.y-inicio.y-.179)*2.65)
  const panza=V(s*(.055+.064*tenso),-.065+.031*tenso,0).applyQuaternion(c.cuerpo.q)
  for(const [k,n] of anillas.entries()){
   const f=k/(anillas.length-1)
   const p=inicio.clone().lerp(final,f).addScaledVector(panza,sin(PI*f))
   const d=final.clone().sub(inicio).addScaledVector(panza,PI*cos(PI*f))
   const previo=anillas[max(k-1,0)],proximo=anillas[min(k+1,anillas.length-1)]
   n.mover(p,giro(proximo.o.clone().sub(previo.o),d))
  }
 }
 const [iz,de]=c.riendas.map(r=>r.anillas.at(-1).p)
 const sube=tope((iz.y+de.y-2*c.cuerpo.punto(...RIENDA).y)/.486)
 const curva=V(0,.078-.191*sube,.051+.059*sube).applyQuaternion(c.cuerpo.q)
 for(const [i,n] of c.puente.entries()){
  const t=i/(c.puente.length-1)
  const p=iz.clone().lerp(de,t).addScaledVector(curva,sin(PI*t))
  const d=de.clone().sub(iz).addScaledVector(curva,PI*cos(PI*t))
  const u=c.puente[max(0,i-1)],v=c.puente[min(c.puente.length-1,i+1)]
  n.mover(p,giro(v.o.clone().sub(u.o),d))
 }
 c.rig.actualizar()
}
export class Marcha{
 constructor(c,base,piso=suelo){
  this.c=c;this.piso=piso
  this.cascos=c.patas.map(pata=>apoyoNuevo(pata,base,piso))
  this.fase=.25-1e-6;this.antes=0;this.trote=0
  this.mov=0;this.acel=0;this.giro=0;this.quieta=true;this.horas=0
  this.actualizar(base,0,0,0)
 }
 actualizar(base,dt,v,w){
  const piso=this.piso,c=this.c,pat=this.cascos
  this.horas+=dt
  const antes=this.fase,antTro=this.trote
  const arranque=tope(abs(v)*.84+abs(w)*.66)
  const trotar=suave(v,1.56,2.63)
  const mezcla=k=>1-Math.exp(-dt*k)
  this.acel=mezclar(this.acel,dt?tope((v-this.antes)/dt,-3.9,2.6):0,mezcla(16))
  this.giro=mezclar(this.giro,w,mezcla(8))
  this.mov=mezclar(this.mov,arranque,mezcla(9))
  this.trote=mezclar(this.trote,trotar,mezcla(10))
  this.antes=v
  const trote=this.trote,f=frecuencia(v,w,trote),apoyo=mezclar(.565,.425,trote)
  const desplaza=abs(v)>.001||abs(w)>.001
  this.fase+=dt*f*(desplaza||!this.quieta?1:0)
  const alfa=this.fase*tau
  if(desplaza){
   for(const [i,c] of pat.entries()){
    if(c.vuelo)continue
    const u=Math.floor(this.fase-inicios(i,trote)),r=Math.floor(antes-inicios(i,antTro))
    const h=relativo(base,c.p).sub(c.pata.puntos[4])
    // Antes de invertir el giro, recoger el casco que empieza a cruzar
    // el eje del tronco o a separarse más de una cuarta por el exterior.
    // El ajuste afecta al momento de despegar, nunca al pie ya plantado.
    const extremo=h.x*c.pata.s
    if(u>r||extremo>.236||extremo<-.248||Math.hypot(h.x,h.z)>.492+.073*trote)despegar(c)
   }
  }else if(!pat.some(c=>c.vuelo)){
   let candidato=null,delta=.003
   for(const c of pat){
    const p=absoluto(base,c.pata.puntos[4])
    const dif=Math.hypot(p.x-c.p.x,p.z-c.p.z)
    if(dif>delta){delta=dif;candidato=c}
   }
   if(candidato)despegar(candidato,true)
  }
  for(const c of pat)if(c.vuelo)balancear(c,base,dt,v,w,this.acel,f,apoyo,this.mov,trote,piso)
  this.quieta=!desplaza&&!pat.some(c=>c.vuelo)&&pat.every(c=>{
   const p=absoluto(base,c.pata.puntos[4])
   return Math.hypot(p.x-c.p.x,p.z-c.p.z)<=.003
  })
  if(this.quieta&&this.mov<.0005){this.fase=.25-1e-6;this.mov=0}
  const pose=colocarTronco(c,base,piso,this.horas,alfa,this.mov,trote,this.giro)
  const filas=pat.map(h=>formarPata(h.pata,{...base,hueso:c.cuerpo},h))
  // Límite común de altura a partir de las cuatro cadenas. Una bajada
  // extrema se mide en las pruebas y permite acotar las pendientes.
  let baja=0
  for(const {s,f,radio} of filas){
   const horizontal=(s.x-f.x)**2+(s.z-f.z)**2
   const exceso=s.y-f.y-sqrt(max(.01,radio*radio-horizontal))
   // La cintura escapular cede antes de transmitir un golpe al asiento.
   const ceder=tope(exceso+.02,0,.043)*suave(exceso,-.021,.02)
   s.y-=ceder
   baja=max(baja,exceso-ceder)
  }
  c.cuerpo.p.y-=baja
  pose.baja=baja;pose.error=0
  for(const fila of filas){
   fila.s.y-=baja
   pose.error=max(pose.error,cerrarPata(fila))
  }
  vestir(c,pose,this.horas,alfa,this.mov,trote,this.giro)
  this.pose=pose
  tender(c)
  return this
 }
}
