import {wall,move,dist,lerp,nearObstacle,height} from './geo.js'
// Distancia de rueda con respuesta críticamente amortiguada. El dato de
// partida conserva el objetivo. Leer la vista con dt=0 no añade impulso.
export function acercar(w,dt,suave){
 const meta=w.data.zoom
 if(w.separacion==null){w.separacion=meta;w.ritmoRueda=0}
 if(dt<=0)return w.separacion
 const x=w.separacion-meta,v=w.ritmoRueda
 if(Math.abs(x)<1e-5&&Math.abs(v)<1e-4){
   w.separacion=meta;w.ritmoRueda=0
   return meta
 }
 const k=suave?14:22,max=suave?3.2:5.4,f=Math.exp(-k*dt),b=(v+k*x)*dt
 const nuevo=(x+b)*f
 const cambio=Math.max(-max*dt,Math.min(max*dt,nuevo-x))
 w.ritmoRueda=Math.max(-max,Math.min(max,(v-k*b)*f))
 w.separacion=Math.min(5.9,Math.max(1.15,w.separacion+cambio))
 return w.separacion
}
// Con las teclas, la cámara cede unos centímetros al cambiar de apoyo.
// La amortiguación se aplica antes del barrido de muros.
export function acompañar(w,dt,escala){
 const alisar=1-Math.exp(-dt*12)
 const c=w.arrastre??=[0,0]
 const m=w.mando
 c[0]-=(c[0]+m.vx*.061*escala)*alisar
 c[1]-=(c[1]+m.vy*.061*escala)*alisar
 if(Math.hypot(...c)<1e-5){c[0]=0;c[1]=0}
 return c
}
// Margen antes de una tangencia. A 20 cm de la cara de una esquina el rayo
// puede pasar a un lado u otro en un único paso. Reducir el brazo a medida
// que se agota el espacio lateral, sin retrasar en ningún caso la colisión.
export function despejar(w,eye,objetivo,altura,tope,p=w.data.p,paso=.094){
 const {lab}=w.data
 const d=dist(p,objetivo)
 if(d<.32||tope*d<=.26)return tope
 let limite=d*tope
 for(let s=.093;s<limite;s+=paso){
   const t=s/d,c=lerp(p,objetivo,t),z=eye+(altura-eye)*t
   const r=Math.min(1.21,.19+.494*Math.sqrt(s))
   const contacto=wall(c,r,lab,z)
   let libre=contacto?contacto.d-.19:Infinity
   for(const o of w.fixed){
      const oclusion=nearObstacle(c,o,r-.06)
      if(!oclusion||z>=height(o[0])+o[2]+.12)continue
      libre=Math.min(libre,r-.19+oclusion.d-oclusion.reach)
   }
   if(altura<eye-.14){
     const u=Math.min(1,Math.max(0,(z-height(c)-.2)/(.32+.82*t)))
     limite=Math.min(limite,s+(d-s)*u)
   }
   if(!Number.isFinite(libre))continue
   const u=Math.min(1,Math.max(0,libre/(r-.19)))
   limite=Math.min(limite,s+(d-s)*u)
 }
 return Math.min(tope,limite/d)
}
// Dos umbrales impiden que una oscilación pequeña repita el fundido. La
// velocidad de aproximación anticipa la transición a la altura de los ojos
// al retroceder deprisa. La trama siempre acaba en reposo a cero o uno.
export function resolverHombro(w,metros,dt){
 const h=w.trama??={d:metros,v:0,oculta:metros<.84,p:metros<.84?0:1}
 if(dt>0){
   const u=1-Math.exp(-dt*27)
   const cierre=(h.d-metros)/dt
   h.v+=(Math.max(-5,Math.min(5,cierre))-h.v)*u
   h.d=metros
   const oculta=metros<.817+Math.min(.314,Math.max(0,h.v)*.094)
   if(oculta)h.oculta=true
   else if(metros>.951)h.oculta=false
   const intervalo=h.oculta?.153:.21
   h.p=Math.max(0,Math.min(1,h.p+(h.oculta?-1:1)*dt/intervalo))
   // Si un quiebro obliga a acortar el brazo en un solo fotograma, el
   // recorte seguro tiene prioridad. No se dibuja el interior de la cofia.
   h.p=Math.min(h.p,Math.max(0,(metros-.38)/.305))
 }
 return h.p*h.p*(3-2*h.p)
}
// El barrido de colisión corta el brazo de inmediato. El margen aún libre
// puede consumirse en varios apoyos sin trasladar la lente de golpe.
export function reservar(w,dt,duro,blando,longitud,suave,eye,objetivo,altura,galeria=0){
 const conRamal=w.data.s.ramal
 const anterior=w.longitudOrdinaria??longitud
 if(dt>0)w.longitudOrdinaria=longitud
 if(w.reserva==null){
   w.reserva=blando;return blando
 }
 if(dt===0)return Math.min(duro,w.arm)
 // Anticipar unas décimas el cruce al combinar carrera y giro pegado a la
 // fachada. El barrido usa una predicción local, nunca dirige al personaje.
 const {p,lab,yaw}=w.data,{vx,vy}=w.mando
 const omega=(yaw-(w.giroLente??yaw))/dt
 w.giroLente=yaw
 const actual=Math.max(-3.1,Math.min(3.1,omega))
 // Una diferencia de un píxel entre eventos sucesivos no equivale a
 // detener y volver a acelerar el giro de la cabeza en cada imagen.
 const previo=w.ritmoLente??0
 const giro=w.ritmoLente=previo*actual<=0||Math.abs(actual-previo)>1.05?actual:
    previo+(actual-previo)*(1-Math.exp(-dt*15.3))
 const rapido=Math.hypot(vx,vy)+Math.abs(giro)*1.8
 if(rapido>.13&&(blando<.99999||wall(p,2.1,lab,eye)||Math.abs(giro)>.1)){
   const x=objetivo[0]-p[0],y=objetivo[1]-p[1]
   let origen=p,anterior=0
   for(const segundos of [.087,.177,.282,.390]){
     const m=(conRamal?2.16:suave?3.45:4.29)*segundos/longitud
     if(m>blando)break
     const velocidad=Math.hypot(vx,vy)
     const atras=-(x*vx+y*vy)/(Math.hypot(x,y)*velocidad||1)
     // La cámara mira hacia la fachada por delante de Elvira. Su eje
     // hasta el hombro queda libre aunque ésta llegue a rozar la piedra.
     const pasoRapido=Math.min(1,velocidad/2.1)*Math.min(1,Math.max(0,(atras-.07)/.43))*Math.min(1,Math.max(0,(blando-.46)/.51))
     const g=(segundos-Math.max(0,segundos-.142)*pasoRapido)*giro,cs=Math.cos(g),sn=Math.sin(g)
     // Mantener la previsión en la parte transitable de la fachada. Si
     // se desliza por el muro, la previsión también se queda en ese lado.
     const paso=segundos-anterior
     anterior=segundos
     if(velocidad>.005){
       origen=move(origen,[origen[0]+paso*vx,origen[1]+paso*vy],.275,lab,w.fixed)
     }
     const meta=[origen[0]+cs*x+sn*y,origen[1]-sn*x+cs*y]
     const pred=despejar(w,eye,meta,altura,1,origen,.164)
     blando=Math.min(blando,pred+galeria*(1-pred)+m)
   }
 }
 // Al volver la mirada de golpe, quien está de pie no añade velocidad
 // de desplazamiento a la cámara. Queda margen para recoger antes la lente.
 const parado=Math.max(0,1-Math.hypot(vx,vy)/1.65)
 const barrido=Math.max(parado,conRamal?.96:0)*Math.min(1,Math.abs(giro)*.9)
 const freno=((suave?(conRamal?7.15:6.65):7.39)+(conRamal?5.17:3.27)*barrido)*dt/longitud
 const retorno=(suave?3.2:4.15)*dt/longitud
 // La distancia física ya recorrida por la lente no cambia al ampliar
 // la rueda ni al levantar el encuadre tras tomar la cuerda.
 const previa=conRamal?Math.min(w.arm,w.arm*anterior/longitud):w.arm
 const diferencia=blando-previa
 const delta=Math.max(-freno,Math.min(retorno,diferencia))
 const previoBrazo=Math.min(conRamal&&diferencia<-.17?0:4.15,w.ritmoBrazo??0)*dt/longitud
 const cambio=(conRamal?294:169)*dt*dt/longitud
 const proximo=Math.max(previoBrazo-cambio,Math.min(previoBrazo+cambio,delta))
 const paso=!conRamal?proximo:proximo*delta<=0?0:Math.sign(delta)*Math.min(Math.abs(proximo),Math.abs(delta))
 const v=Math.max(.02,Math.min(duro,previa+paso))
 w.ritmoBrazo=Math.max(conRamal?-12.8:-10.5,Math.min(4.15,(v-previa)*longitud/dt))
 w.reserva=v
 return v
}
export function cabeceo(w,dt,meta,suave){
 if(w.inclinacionSuave==null)w.inclinacionSuave=meta
 if(dt>0){
    const t=1-Math.exp(-dt*(suave?10:17))
    const diferencia=(meta-w.inclinacionSuave)*t
    const tope=(suave?.815:1.16)*dt
    w.inclinacionSuave+=Math.max(-tope,Math.min(tope,diferencia))
 }
 return w.inclinacionSuave
}
