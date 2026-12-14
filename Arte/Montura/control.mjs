/**
 * Ensayo independiente. El estado no se lee ni se escribe en Los dos sacos.
 * Tiempo fijo de 1/60 s. La misma función sirve al teclado y a las pruebas.
 */
import {path} from '../../PrototipoWeb/geo.js'
import {T,V,Q,tau,rumbo,tope,diferencia,suave,mezclar} from './taller.mjs'
import {crearCaballo} from './caballo.mjs'
import {crearArriera,andar,montar,costado,DURACION} from './arriera.mjs'
import {marco,avanzar,suelo,absoluto,relativo} from './apoyo.mjs'
import {Marcha} from './marcha.mjs'
import {Calles,PERFIL,pasoLab,situar,mapa,distancia,orientar,area,galiboPuerta} from './calles.mjs'
const {sin,cos,min,max,abs,atan2,hypot,sqrt,PI}=Math
export const DT=1/60
export const ESCENAS=[
 {titulo:'Plaza del Trigo',m:19.674,signo:1},
 {titulo:'Plaza de España',m:39.28,signo:1},
 {titulo:'Barbacana',m:54.21,signo:1},
 {titulo:'Azogue · subida',m:155.81,signo:1},
 {titulo:'Azogue · regreso',m:182.13,signo:-1}
]
export const ESTADOS={pie:'A pie',llegada:'Al costado',subir:'Subiendo',silla:'En la silla',bajar:'Bajando',retorno:'Recuperación'}
export const explicacion=h=>({
 altura:'Dintel bajo. Desmonta y cruza a pie.',
 anchura:'Paso estrecho. Falta anchura para girar.',
 arquitectura:'La silueta tocaría la fachada o su mobiliario.',
 escalera:'Castaña rehúsa los escalones.',
 vehiculo:'Un vehículo ocupa el paso.',
 arbol:'El tronco queda dentro del giro.',
 pendiente:'El firme exige un cambio de apoyo excesivo.',
 limite:'Fin de la zona ensayada.',
 caballo:'Deja libre el costado de Castaña.',
 sitio:'Hace falta espacio a la izquierda para desmontar.',
 lejos:'Acércate o llama a Castaña con R.',
 bloqueado:'No hay una aproximación libre. Cambia de posición.'
}[h?.tipo]||'')
const variar=(desde,hasta,cambio)=>desde+tope(hasta-desde,-cambio,cambio)
const perfilar=(x,m)=>tope(x,-m,m)
const desv=(a,b)=>diferencia(b-a)
const punto=(base,x,z,a=0)=>{
 const p=absoluto(base,V(x,0,z))
 return marco(p.x,p.z,base.a+a)
}
// Suavizado solo para el control voluntario de dirección. La calle, sus
// coordenadas y sus límites no se mueven. La trayectoria física se integra.
const guiar=(()=>{
 const perfil=[]
 for(let i=0;i<=Math.ceil(pasoLab.length/.215);i++){
  const m=min(pasoLab.length,i*.215)
  let x=0,y=0
  for(let j=-10;j<=10;j++){
   const [u,v]=pasoLab.at(m+j*.2)
   x+=u;y+=v
  }
  // Un desplazamiento de hasta 29 cm en la maniobra deja sitio junto a
  // la fachada en el estrechamiento de Barbacana. El eje OSM no se edita.
  const recorte=-.29*suave(m,56.15,61.19)*(1-suave(m,64.9,69.86))
  const a=situar(m).a
  perfil.push([x/21+recorte*cos(a),y/21-recorte*sin(a)])
 }
 const linea=path(perfil)
 // Búsqueda en celdas cuadradas alrededor de la línea para que el control
 // no tenga que explorar todos los tramos del recorrido en cada tic.
 const celdas=new Map(),clave=(x,y)=>Math.floor(x/6)*1000+Math.floor(y/6)
 for(let i=0;i<perfil.length-1;i++){
  const [x,y]=perfil[i]
  for(let u=-2;u<=2;u++)for(let v=-2;v<=2;v++){
   const k=clave(x,y)+1000*u+v
   if(!celdas.has(k))celdas.set(k,[])
   celdas.get(k).push(i)
  }
 }
 function enlace(base){
  const [x,y]=mapa(base),lista=celdas.get(clave(x,y))
  if(!lista)return linea.near([x,y])
  let d=Infinity,m=0,q
  for(const i of lista){
   const a=perfil[i],b=perfil[i+1],dx=b[0]-a[0],dy=b[1]-a[1]
   const f=tope(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy||1))
   const u=a[0]+dx*f,v=a[1]+dy*f,l=(x-u)**2+(y-v)**2
   if(l<d){d=l;m=mezclar(linea.s[i],linea.s[i+1],f);q=[u,v]}
  }
  return {d:sqrt(d),m,q}
 }
 function rumboEn(m,signo){
  const a=linea.at(m-signo*.36),b=linea.at(m+signo*.36)
  return atan2(b[0]-a[0],b[1]-a[1])
 }
 function direccion(base,v,signo,deseado){
  const {m,q,d}=enlace(base)
  const a=rumboEn(m,signo),delta=desv(base.a,a)
  const lateral=(base.p.x-q[0])*cos(a)+(base.p.z+q[1])*sin(a)
  const curva=h=>desv(rumboEn(m+signo*(h-.52),signo),rumboEn(m+signo*(h+.52),signo))/1.04
  const futuro=curva(.64+abs(v)*.48),cerca=curva(.16+abs(v)*.084)
  const fuerte=max(abs(futuro),abs(cerca),abs(curva(.84)))
  const topeGiro=min(deseado,.819/max(.057,fuerte),sqrt(1.61/max(.057,fuerte)))
  const objetivo=desv(base.a,a-tope(atan2(lateral,.956+abs(v)*.253),-1.11,1.11))
  const w=v*cerca+3.32*objetivo
  const vel=topeGiro*(1-suave(abs(objetivo),.254,.96))
  return {a,delta,lateral,m,w,v:vel}
 }
 return {enlace,direccion,rumboEn}
})()
export const guia=guiar
const llegada=(base,meta,v,limite)=>{
 const d=distancia(base,meta),g=desv(base.a,orientar(base,meta))
 return {w:g*4.85,v:min(limite,4.61*d,sqrt(max(0,5.2*d)))*(1-suave(abs(g),.18,.85))}
}
const huellaAnimal=(r,peon,extra=0)=>{
 const p=relativo(r,peon.p)
 const ancho=p.z<-.68?.33:p.z>.54?.38:.527
 const dx=max(0,abs(p.x)-ancho),dz=p.z<0?max(0,-p.z-1.46):max(0,p.z-1.107)
 return hypot(dx,dz)<.274+extra
}
// Elvira rodea la grupa o el frente para llegar a la izquierda. Se prueban
// los segmentos contra la calle y contra el espacio que ocupa el animal.
function aproximar(calles,base,pie){
 const final=costado(base)
 const origen=relativo(base,pie.p)
 const candidatas=[[final]]
 for(const z of [-2.156,1.817]){
  const libre=punto(base,-1.22,z)
  candidatas.push([libre,final])
  if(origen.x>.59)candidatas.push([punto(base,1.164,z),libre,final])
 }
 candidatas.push([punto(base,-1.21,.084),final])
 let mejor=null,dist=Infinity
 for(const via of candidatas){
  let actual=pie,suma=0
  for(const siguiente of via){
   const longitud=distancia(actual,siguiente),n=max(1,Math.ceil(longitud/.092))
   const a=longitud>.04?orientar(actual,siguiente):actual.a
   for(let i=1;i<=n;i++){
    const p=marco(mezclar(actual.p.x,siguiente.p.x,i/n),mezclar(actual.p.z,siguiente.p.z,i/n),a)
    if(huellaAnimal(base,p)||calles.consulta(p,PERFIL.caminante,.026)){
     suma=Infinity;break
    }
   }
   if(suma===Infinity)break
   suma+=longitud;actual=siguiente
  }
  if(suma<dist){dist=suma;mejor=via}
 }
 return mejor
}
export class Ensayo{
 constructor(calles=new Calles(),escena=0){
  this.calles=calles
  this.c=crearCaballo();this.a=crearArriera()
  this.objeto=new T.Group();this.objeto.name='Montura de estudio'
  this.objeto.add(this.c.objeto,this.a.objeto)
  this.colocar(escena)
 }
 colocar(escena){
  const {m,signo}=ESCENAS[escena]
  this.escena=escena;this.sentido=signo
  this.base=situar(m,0,signo);this.peon=punto(this.base,-1.468,.518,1.035)
  const h=this.calles.consulta(this.base,PERFIL.caballo)
  if(h)throw Error('Inicio de Castaña sin espacio en '+ESCENAS[escena].titulo+' '+JSON.stringify(h))
  if(this.calles.consulta(this.peon,PERFIL.caminante))this.peon=costado(this.base)
  if(this.calles.consulta(this.peon,PERFIL.caminante))throw Error('No hay inicio a pie en '+ESCENAS[escena].titulo)
  this.v=0;this.w=0;this.vp=0;this.wp=0;this.t=0;this.clave=0
  this.modo='pie';this.guiada=false;this.pendiente='';this.cola=[]
  this.aviso='';this.vence=0;this.ultima=null;this.contador=0;this.accionPendiente=0
  this.marcha=new Marcha(this.c,this.base);this.asentar=0
  this.actualizarPose()
 }
 get aPie(){return this.modo==='pie'||this.modo==='llegada'||this.modo==='retorno'}
 get protagonista(){return this.aPie?this.peon:this.base}
 get marchaActual(){
  if(!this.aPie&&this.v<-.031)return 'Atrás'
  return abs(this.v)<.023?(abs(this.w)>.071?'Giro':this.marcha.quieta?'En alto':'Recogiendo'):this.marcha.trote>.55?'Trote':'Paso'
 }
 decir(texto,duracion=2.68){
  this.aviso=texto;this.vence=this.t+duracion
 }
 fallo(h,etiqueta=null){
  this.ultima={...h,t:this.t,m:pasoLab.near(mapa(this.protagonista)).m}
  this.decir(etiqueta||explicacion(h))
 }
 accion(tecla){
  if(tecla==='g'&&(this.modo==='pie'||this.modo==='silla')){
   this.guiada=!this.guiada
   const r=this.protagonista,{m}=guiar.enlace(r)
   const frontal=cos(r.a-guiar.rumboEn(m,1))
   if(abs(frontal)>.382)this.sentido=frontal>=0?1:-1
   this.decir(this.guiada?'Guía activa. Mantén W para seguir la calle.':'Dirección manual.',1.9)
   return
  }
  if(tecla==='r'&&this.modo==='retorno'){
   this.modo='pie';this.pendiente='';this.decir('Llamada interrumpida.');return
  }
  if(tecla==='e'&&this.modo==='llegada'){
   this.modo='pie';this.cola=[];this.decir('Aproximación interrumpida.');return
  }
  if(tecla==='e'&&this.modo==='silla'){
   this.pendiente='bajar';this.guiada=false;this.decir('Castaña recoge el paso.',1.25)
  }else if(this.modo==='pie'&&(tecla==='r'||tecla==='e')){
   this.pendiente=tecla==='r'?'retorno':'subir';this.guiada=false
  }
 }
 iniciar(){
  if(!this.pendiente||!this.marcha.quieta||abs(this.w)+abs(this.v)+abs(this.wp)+abs(this.vp)>.002)return
  const peticion=this.pendiente;this.pendiente=''
  if(peticion==='retorno'){
   if(distancia(this.base,this.peon)<2.33){this.decir('Castaña ya está cerca. Pulsa E para montar.');return}
   const d=guiar.enlace(this.peon),q=guiar.enlace(this.base)
   this.modo='retorno';this.sentido=d.m>q.m?1:-1;this.contador=0
   this.regresoGuiado=d.d<3.3&&q.d<3.3&&abs(d.m-q.m)>4.4
   this.decir('Castaña vuelve al paso. R para detenerla.');return
  }
  if(peticion==='subir'&&distancia(this.base,this.peon)>4.64){this.fallo({tipo:'lejos'});return}
  let h=this.calles.consulta(this.base,PERFIL.maniobra,.027)
  const sitio=costado(this.base)
  if(!h)h=this.calles.consulta(sitio,PERFIL.caminante,.026)
  if(!h){
   const g=(suelo(sitio.p.x+.171,sitio.p.z)-suelo(sitio.p.x-.171,sitio.p.z))/.342
   const u=(suelo(sitio.p.x,sitio.p.z+.171)-suelo(sitio.p.x,sitio.p.z-.171))/.342
   if(hypot(g,u)>.238||abs(sitio.p.y-this.base.p.y)>.154)h={tipo:'pendiente'}
  }
  if(h){
   const detalle=h.tipo==='altura'||h.tipo==='pendiente'?null:'Busca espacio libre a la izquierda de Castaña.'
   this.fallo(h,detalle);return
  }
  if(peticion==='bajar'){
   this.modo='bajar';this.clave=DURACION;this.aviso='';return
  }
  const ruta=aproximar(this.calles,this.base,this.peon)
  if(!ruta){this.fallo({tipo:'bloqueado'});return}
  this.cola=ruta;this.modo='llegada';this.asentar=0;this.contador=0;this.aviso=''
 }
 conducir(i,dt){
  const aPie=this.aPie
  const montada=this.modo==='silla'
  const {base,peon}=this
  const giro=(i.d?1:0)-(i.a?1:0)
  if(giro||i.s)this.guiada=false
  let v=0,w=0,vp=0,wp=0
  if(this.modo==='llegada'){
   const objetivo=this.cola[0]
   const d=distancia(peon,objetivo)
   if(d<.0034){
    if(this.cola.length>1){this.cola.shift();this.contador=0}
    else{
     const delta=desv(peon.a,objetivo.a)
     wp=delta*5.96
     if(abs(delta)<.008&&abs(this.vp)+abs(this.wp)<.068){
      vp=0;wp=0;this.peon=objetivo
      this.asentar+=dt
      if(this.asentar>.341){this.modo='subir';this.clave=0;this.aviso=''}
     }
    }
   }else{
    const deseado=llegada(peon,objetivo,this.vp,1.37)
    vp=deseado.v;wp=deseado.w
   }
  }else if(this.modo==='retorno'){
   const distanciaMeta=distancia(base,peon)-2.042
   const objetivo=orientar(base,peon),g=desv(base.a,objetivo)
   const d=max(0,distanciaMeta)
   const limite=min(1.476,2.4*d,sqrt(3.82*d))
   if(this.regresoGuiado&&d>1.18){
    const desea=guiar.direccion(base,this.v,this.sentido,limite)
    w=desea.w;v=desea.v
   }else{
    this.regresoGuiado=false
    w=g*3.59;v=limite*(1-suave(abs(g),.39,1.035))
   }
   if(d<.015){
    w=v=0
    if(this.marcha.quieta){
     this.modo='pie';this.decir('Castaña se ha detenido. Pulsa E para volver a montar.')
    }
   }
  }else if(!this.pendiente&&!i.freno&&(montada||this.modo==='pie')){
   const velocidad=montada?(i.trote?3.12:1.482):(i.trote?1.87:1.378)
   if(this.guiada&&i.w){
    const orden=guiar.direccion(this.protagonista,montada?this.v:this.vp,this.sentido,velocidad)
    if(montada){v=orden.v;w=orden.w}else{
     const p=relativo(base,this.peon.p),direc=cos(base.a-orden.a)>=0?1:-1
     if(abs(p.x)<1.64&&abs(p.x)>.568&&p.z*direc> -1.499&&p.z*direc<1.42){
      const o=llegada(this.peon,punto(base,Math.sign(p.x)*.937,-2.085*direc),this.vp,velocidad)
      vp=o.v*(1-suave(abs(o.w),.12,.398));wp=o.w
     }else{vp=orden.v;wp=orden.w}
    }
   }else if(montada){
    v=i.s?-.621:i.w?velocidad:0
    w=giro*1.034
   }else{
    vp=i.w?velocidad:0;wp=giro*2.237
   }
  }
  if(this.modo==='subir'||this.modo==='bajar')return
  const giroMax=1.073-.373*suave(abs(this.v),1.49,3.12)
  let vu=variar(this.v,v,(v>this.v?2.16:3.34)*dt),wu=variar(this.w,perfilar(w,giroMax),dt*4.93)
  if(abs(vu)+abs(wu)>1e-6){
   const perfil=montada?PERFIL.montada:PERFIL.caballo
   const anticipo=max(.093,abs(vu)/(2*3.34))
   const delante=avanzar(base,vu,wu,anticipo)
   const barrera=this.calles.consulta(delante,perfil,.034)
   if(barrera){
    if(abs(vu)>.0001&&Math.sign(vu)===Math.sign(v)){
     vu=variar(this.v,0,3.6*dt)
     if(!vu&&abs(wu)<.05){this.fallo(barrera);wu=0}
    }
   }
   const siguiente=avanzar(base,vu,wu,dt)
   let h=this.calles.barrer(base,siguiente,perfil)
   if(!h&&!montada&&huellaAnimal(siguiente,this.peon,.058))h={tipo:'caballo'}
   if(h){vu=wu=0;this.fallo(h);this.contador+=dt}
   else{
    this.base=siguiente
    if(abs(vu)+abs(wu)>.022)this.contador=0
    else if(barrera)this.contador+=dt
   }
   if(this.modo==='retorno'&&this.contador>.28){this.modo='pie';this.fallo(h||barrera||{tipo:'bloqueado'})}
  }
  this.v=vu;this.w=wu
  if(aPie&&this.modo!=='subir'){
   let u=variar(this.vp,vp,(vp>=this.vp?3.58:4.39)*dt),g=variar(this.wp,perfilar(wp,2.374),dt*11.91)
   if(abs(u)+abs(g)>1e-6){
    const destino=avanzar(this.peon,u,g,dt)
    let h=this.calles.barrer(this.peon,destino,PERFIL.caminante)
    if(!h&&huellaAnimal(this.base,destino))h={tipo:'caballo'}
    if(h){
     const parada=avanzar(this.peon,0,g,dt)
     if(abs(g)>.01&&!this.calles.barrer(this.peon,parada,PERFIL.caminante)){
      u=0;this.peon=parada
     }else{
      u=g=0;this.fallo(h)
      if(this.modo==='llegada'){this.modo='pie';this.cola=[]}
     }
    }else this.peon=destino
   }
   this.vp=u;this.wp=g
  }else{this.vp=this.wp=0}
 }
 actualizarPose(){
  const {c,a,marcha:m,base}=this
  if(this.aPie){
   andar(a,base,this.peon,suelo,this.t,max(abs(this.vp),min(.335,abs(this.wp)*.168)))
   this.contactos=null
  }else this.contactos=montar(a,c,m,base,suelo,this.clave)
  this.objeto.position.copy(base.p);this.objeto.quaternion.copy(base.q)
 }
 paso(input={}){
  const dt=DT
  this.t+=dt
  if(this.t>this.vence)this.aviso=''
  this.iniciar()
  this.conducir(input,dt)
  if(this.modo==='subir'){
   this.clave=min(DURACION,this.clave+dt)
   if(this.clave>=DURACION){this.modo='silla';this.decir('W al paso. Mayús para trotar. G para guiar el rumbo.')}
  }else if(this.modo==='bajar'){
   this.clave=max(0,this.clave-dt)
   if(this.clave===0){
    this.peon=costado(this.base);this.modo='pie';this.decir('Ya en tierra. R para llamar a Castaña.')
   }
  }
  this.marcha.actualizar(this.base,dt,this.v,this.w)
  this.actualizarPose()
  return this
 }
}
