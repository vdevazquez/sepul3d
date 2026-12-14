/**
 * Órbita continua. Se prueba el brazo contra la arquitectura sin modificar la
 * posición de los actores. El ángulo lateral permite inspeccionar la subida.
 */
import {T,V,Q,tau,rumbo,tope,diferencia,suave,mezclar} from './taller.mjs'
import {suelo,absoluto} from './apoyo.mjs'
import {mapa,distancia,orientar,pasoLab} from './calles.mjs'
const {abs,min,max,sin,cos,hypot,PI}=Math
const limitar=(d,v)=>tope(d,-v,v)
const girar=(a,b,k)=>a+limitar(diferencia(b-a),k)
const mirar=(q,o,p,d)=>q.clone().add(V(-sin(o)*cos(p),sin(p),cos(o)*cos(p)).multiplyScalar(d))
function cercaSegmento(o,p,c){
 const d=p.clone().sub(o),t=tope(c.clone().sub(o).dot(d)/(d.lengthSq()||1))
 return c.distanceTo(d.multiplyScalar(t).add(o))
}
export class Mirada{
 constructor(e){
  this.reiniciar(e)
 }
 reiniciar(e){
  this.orbita=e.base.a+(e.escena===0?1.13:1.961);this.alto=.157;this.zoom=4.88
  this.deseo=this.orbita;this.manual=0;this.brazo=this.zoom
  this.punto=null;this.inclinacion=this.alto;this.ojo=null;this.escena=e.escena
  this.ultimo=e.modo;this.compensacion=0
  this.retrato=true;this.seguir=e.base.a
 }
 orientar(e,accion){
  this.manual=0;this.retrato=accion==='lado'
  this.deseo=this.retrato?e.base.a+1.814:e.protagonista.a
  this.alto=this.retrato?.196:.252;this.zoom=this.retrato?4.774:4.83
 }
 arrastrar(dx,dy){
  this.deseo-=dx*.0058;this.alto=tope(this.alto+dy*.0042,-.08,.928)
  this.manual=5.1;this.retrato=false
 }
 acercar(delta){
  this.zoom=tope(this.zoom+delta*.004,2.38,7.48)
  this.manual=4
 }
 actualizar(e,dt,instantanea=false){
  if(e.escena!==this.escena)this.reiniciar(e)
  instantanea=instantanea||!this.punto
  const {base,peon,modo}=e
  const r=e.protagonista
  const caminar=e.aPie,estar=modo==='pie',retorno=modo==='retorno'
  const separacion=distancia(base,peon)
  const cerca=caminar?1-suave(separacion,1.36,3.54):0
  if(modo!==this.ultimo){
   if(modo==='llegada'||modo==='bajar'){
    this.retrato=true;this.deseo=base.a+(e.escena===0?1.219:1.956);this.alto=.169;this.manual=0
   }
   if(retorno){this.retrato=false;this.manual=0}
   this.ultimo=modo
  }
  this.manual=max(0,this.manual-dt)
  const avanza=abs(e.v)+abs(e.w)+abs(e.vp)+abs(e.wp)>.123
  if((modo==='silla'||estar)&&avanza)this.retrato=false
  if(this.manual<=0&&!this.retrato){
   if(retorno)this.deseo=orientar(peon,base)+.37+.608*(1-suave(separacion,1.98,7.44))
   else if(avanza||modo==='silla')this.deseo=r.a
  }
  const alto=e.aPie?1.059:1.215
  const objetivo=r.p.clone().add(V(0,alto,0))
  const cabeza=absoluto(base,e.a.cabeza.p)
  if(caminar&&retorno){
   objetivo.lerp(base.p.clone().add(V(0,1.127,0)),min(.42,1.79/max(.12,separacion)))
  }else if(caminar){
   objetivo.lerp(base.p.clone().add(V(0,1.019,0)),cerca*.581)
  }else{
   objetivo.x+=sin(base.a)*.127
   objetivo.z-=cos(base.a)*.127
   if(modo!=='silla')objetivo.lerp(absoluto(base,V(-.274,1.151,0)),1-suave(e.clave,2.061,4.181))
  }
  if(instantanea)this.punto=objetivo.clone()
  else{
   const diferencia=objetivo.clone().sub(this.punto)
   diferencia.multiplyScalar(1-Math.exp(-dt*(retorno?4.46:12.8))).clampLength(0,(retorno?1.762:3.38)*dt)
   this.punto.add(diferencia)
  }
  const punto=this.punto
  const perfil=pasoLab.near(mapa(r)),portal=suave(perfil.m,159,165)*(1-suave(perfil.m,171,177))
  const pitch=this.manual>0?this.alto:mezclar(this.alto,.103,portal)
  // Al avanzar a pie bajo el arco, recoger con antelación el brazo que
  // gira sobre la jamba. El costado de maniobra conserva el plano entero.
  const largo=this.zoom*(1-(caminar&&!retorno?.225:0)*portal*suave(separacion,1.87,3.37))
  const radios=caminar&&separacion<6.57?[
   [absoluto(base,e.c.cuerpo.local(0,.039,-.202)),.388],
   [absoluto(base,e.c.cuerpo.local(0,.05,.472)),.355],
   [absoluto(base,e.c.cabeza.local(0,-.073,-.121)),.236],
   [absoluto(base,e.c.cuello.local(0,.222,-.225)),.23]
  ]:[]
  const evaluar=(a,h)=>{
   let final=mirar(punto,a,h,largo)
   const inferior=suelo(final.x,final.z)+1.11
   if(final.y<inferior&&this.manual<=0){
    h=min(.84,Math.asin(tope((inferior-punto.y)/largo,-.33,.79)))
    final=mirar(punto,a,h,largo)
   }
   const k=e.calles.camara(punto,final)
   let libre=max(.074,largo*k-.038)
   if(radios.length&&separacion>2.42&&!retorno){
    const eje=final.clone().sub(punto).normalize()
    for(const [c,r] of radios){
     const u=c.clone().sub(punto),t=u.dot(eje)
     if(t<=.377||t>largo+1.23)continue
     const d=u.addScaledVector(eje,-t).length()
     const limite=t-r-.37
     if(d<r+.49)libre=min(libre,mezclar(largo,max(1.58,limite),suave(r+.49-d,0,.243)))
    }
   }
   let pos=mirar(punto,a,h,libre)
   // El centro de encuadre queda bajo el rostro de Elvira. En el arranque
   // del regreso, un saliente puede librar el primero y tapar el segundo.
   // Se comprueban las dos líneas por separado, con reserva de 18,2 cm.
   for(let j=0;j<3;j++){
    const apertura=e.calles.frentes.visible(cabeza,pos)
    if(apertura>=1)break
    libre=max(.074,libre*apertura)
    pos=mirar(punto,a,h,libre)
   }
   let cruza=0
   for(const [c,r] of radios){
    const g=cercaSegmento(pos,cabeza,c)
    cruza=max(cruza,suave(r+.113-g,0,.146))
   }
   return {a,h,libre,cruza}
  }
  const directo=evaluar(this.deseo,pitch)
  const minimo=caminar?3.29:3.88
  let mejor=directo
  if(directo.libre<min(largo*.857,minimo)||directo.cruza>.03){
   let coste=Infinity
   const altura=portal>.21?[0,.182,.394]:[.246,.44,.67]
   const opciones=[directo,evaluar(this.orbita,this.inclinacion)]
   for(const h of altura)opciones.push(evaluar(this.deseo,h))
   if(!opciones.some(v=>v.libre>minimo&&v.cruza<.04)){
    const iz=diferencia(this.orbita-this.deseo)<0?-1:1
    for(const delta of [.33,-.33,.75,-.75,1.14,-1.14,1.69,-1.69,2.25,-2.25,2.89]){
     const a=this.deseo+iz*delta
     opciones.push(evaluar(a,pitch))
     if(abs(delta)<1.25)opciones.push(evaluar(a,altura[1]))
    }
   }
   for(const o of opciones){
    const recorte=max(0,minimo-o.libre)
    const valor=4.73*recorte+o.cruza*3.93+.26*(largo-o.libre)+
      .85*abs(diferencia(o.a-this.deseo))+.58*abs(diferencia(o.a-this.orbita))+
      .92*abs(o.h-pitch)+.58*abs(o.h-this.inclinacion)
    if(valor<coste){coste=valor;mejor=o}
   }
  }
  const anterior=this.orbita,antes=this.inclinacion
  if(instantanea){this.orbita=mejor.a;this.inclinacion=mejor.h}
  else{
   const objetivo=girar(this.orbita,mejor.a,dt*(this.manual>0?4.32:retorno?1.087:1.329))
   this.orbita=girar(this.orbita,objetivo,abs(diferencia(mejor.a-this.orbita))*(1-Math.exp(-dt*11.41)))
   this.inclinacion+=limitar((mejor.h-this.inclinacion)*(1-Math.exp(-dt*9.014)),dt*1.558)
  }
  let valida=evaluar(this.orbita,this.inclinacion)
  // En las aristas de los edificios el rayo que apunta al ojo puede
  // perder de golpe una parte del brazo. Se prueban órbitas contiguas
  // alcanzables en ese cuadro, sin relajar la prueba contra los muros.
  if(!instantanea&&valida.libre<this.brazo-dt*3.67&&this.manual<=0){
   const mover=(u,h)=>evaluar(anterior+u*dt,antes+h*dt)
   const costo=r=>{
    const radial=max(0,this.brazo-r.libre),lateral=(r.a-anterior)*this.brazo
    const vertical=(r.h-antes)*this.brazo
    return hypot(radial,lateral,vertical)+.47*r.cruza+
     .116*abs(diferencia(r.a-mejor.a))+.1*abs(r.h-mejor.h)
   }
   let valor=costo(valida)
   for(const [u,h] of [[0,0],[.319,0],[-.319,0],[0,.354],[0,-.354],[.732,0],[-.732,0],[0,.788],[0,-.788]]){
    const otra=mover(u,h),v=costo(otra)
    if(v<valor){valida=otra;valor=v}
    if(valor<dt*2.35)break
   }
   this.orbita=valida.a
  }
  this.inclinacion=valida.h
  this.brazo=instantanea?valida.libre:min(valida.libre,this.brazo+dt*4.716)
  this.ojo=mirar(punto,this.orbita,this.inclinacion,this.brazo)
  this.cruce=valida.cruza
  this.fov=42.53+17.5*(1-suave(this.brazo,1.238,3.669))
  this.alturaOjo=this.ojo.y-suelo(this.ojo.x,this.ojo.z)
  return this
 }
 aplicar(camara){
  camara.position.copy(this.ojo)
  camara.lookAt(this.punto)
  if(camara.fov!==this.fov){camara.fov=this.fov;camara.updateProjectionMatrix()}
  camara.updateMatrixWorld(true)
 }
}
