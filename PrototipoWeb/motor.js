import {carreraAlta} from '../Arte/Subida/Recta/pendiente.js'
import {limitarTechoSur,enGaleria,anticiparPilares} from '../Arte/Referencias/Sur18/techo.js'
import {acercar,acompañar,despejar,resolverHombro,reservar,cabeceo} from './distancia.js'
import {mando,avanzarTeclas,completarPaso} from './viraje.js'
import {resguardo} from '../Arte/Subida/Ladera/camara.js'
import {reservarLente} from '../Arte/Subida/Recta/lente.js'
import {Vecinos} from './transeuntes.js'
import {cuello,despeje as hueco,admitir,orientar,contacto as margenTestera} from './contactoMula.js'
import {entrar,validarHilo,actualizarPista,pasoEntrada,registrarPaso,dejarGrano} from './llegada.js'
import {PLANO,adaptarPlano} from './continuidad.js'
import {nueva,actuar,avanzar,mundo,validar,contacto} from './mision.js'
import {deFila,oyente} from './cola.js'
import {main,pasoLab,centros,techoPaso,hill,access,places,height,clamp,dist,lerp,wall,clear,move,onStairs,cameraRay,nearObstacle,fixedObstacles} from './geo.js'
import C from './control.json' with {type:'json'}
import {usarNube} from './borde.js'
import ejeFinal from '../Arte/Subida/medicion_desembarco.json' with {type:'json'}
export {C}
export const bearing=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1])
export const offset=(p,a,m)=>[p[0]+Math.sin(a)*m,p[1]+Math.cos(a)*m]
export const angle=a=>Math.atan2(Math.sin(a),Math.cos(a))
const pKe=pasoLab.near(centros[0]).m,pKs=pasoLab.near(centros[1]).m
const alisar=x=>{x=clamp(x,0,1);return x*x*(3-2*x)}
// En el control asistido, el rumbo depende solo de la geometría del paso.
// El ritmo de dibujo no debe alterar el camino ni la orientación al salir.
function presenciaMula(d){
  const dx=d.m[0]-d.p[0],dy=d.m[1]-d.p[1],sn=Math.sin(d.yaw),cs=Math.cos(d.yaw)
  const lateral=Math.abs(dx*cs-dy*sn),fondo=-dx*sn-dy*cs
  return alisar((fondo-.83)/.98)*alisar((5.48-fondo)/1.22)*alisar((2.26-lateral)/.99)*
    alisar((Math.hypot(d.p[0],d.p[1]-75)-17)/6)
}
// Carrera longitudinal junto al último tramo de la Subida. Cinco cambios
// de pendiente en la franja lateral. Mantener el cruce transversal y las
// reglas de escalera y caballerías independientes de esta ayuda de cámara.
function pasoLateral([x,y],dir,v){
 if(!usarNube||v<=C.andar||x< -57||x> -46||y<31||y>39)return v
 const {direccion_ascendente:u,normal_positiva:n,extremo:[a,b],longitud_eje_m:l}=ejeFinal
 const e=(x-a)*n[0]+(y-b)*n[1],s=l+(x-a)*u[0]+(y-b)*u[1]
 if(e<1.12||e>=2.20||s<77.50||s>=87.85)return v
 const rumbo=Math.abs(Math.sin(dir)*u[0]+Math.cos(dir)*u[1])
 const peso=alisar(Math.min((s-77.50)/.35,(87.85-s)/.45,(2.20-e)/.35,(rumbo-.60)/.30))
 return Math.min(v,C.correr-(C.correr-C.andar)*peso)
}
const influencia=m=>alisar((m-pKe+7.5)/5.5)*alisar((pKs+7.5-m)/5.5)
const turn=(a,b,max)=>a+clamp(angle(b-a),-max,max)
export const props=[[places.puesto,.96,2.25],[places.corral,.94,1.66],[places.cuenta,.46,1.46],[[56.8,-20.4],.94,1.66]]
export const people=['ines','martin','sol','yusuf','lope','domingo','sancha']
const poi=Object.keys(places).filter(k=>!['elvira','puesto'].includes(k))
const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<747)
// Se rodea la posición actual de la mula, incluso al volver con carga.
// El desvío solo actúa en marcha guiada. A mano manda la colisión del cuerpo.
const distanciaAnimal=C.radioElvira+C.radioMula
function encaminar(w,f,dir){
 const d=w.data,r=dist(d.p,d.m),mira=bearing(d.p,d.m),dif=angle(dir-mira)
 if(r>2.65){delete f.rodeo;return dir}
 const limite=Math.asin(Math.min(1,(distanciaAnimal+.065)/Math.max(r,.01)))+.023
 // Tangentes al cuello, la grupa y el disco del tronco.
 // En la vista desde Elvira forman un único intervalo de paso ocupado.
 const perfil=cuello(d.m,d.ma)
 let izq=-limite,der=limite
 for(const q of [perfil[0],perfil[3].extremo,perfil[3].grupa[3].extremo]){
  const g=angle(bearing(d.p,q)-mira)
  const h=Math.asin(Math.min(1,(margenTestera+.05)/Math.max(dist(d.p,q),.01)))+.023
  izq=Math.min(izq,g-h);der=Math.max(der,g+h)
 }
 if(dif<=izq||dif>=der){
  if(Math.abs(dif)>2.05)delete f.rodeo
  return dir
 }
 if(!f.rodeo){
  let mejor=-Infinity
  for(const lado of [-1,1]){
   let score=-Math.abs((lado===1?der:izq)-dif)
   for(const a of [-.8,-.4,0,.4,.8]){
    const q=offset(d.m,mira+lado*(Math.PI*.5+a),distanciaAnimal+.11)
    if(wall(q,C.radioElvira+.04,d.lab)||w.solid.some(o=>nearObstacle(q,o,C.radioElvira+.04))||d.s.ramal&&onStairs(q))score-=2
   }
   if(score>mejor){mejor=score;f.rodeo=lado}
  }
 }
 return mira+(f.rodeo===1?der:izq)
}
// Si una jornada comienza con Elvira o con la mula en el lugar de trabajo de
// un vecino, buscar una posición contigua en el mismo lado de los muros.
function puestoLibre(w,id,nominal){
 const {p,m,lab}=w.data
 // El puesto de Inés tiene 0,52 m de fondo desde el centro. Su radio de
 // bloqueo para una mula aproxima también las esquinas de los dos postes.
 const libre=q=>dist(q,p)>=.532&&dist(q,m)>=(deFila(id)?.982:.827)&&!w.solid.some(o=>
  id==='ines'&&o[0]===places.puesto?dist(q,o[0])<.78:nearObstacle(q,o,.257))
 const reserva=w.reservas[id]
 if(reserva&&dist(nominal,p)<43.5&&libre(reserva))return reserva
 delete w.reservas[id]
 if(libre(nominal))return nominal
 // Al abrir el horno con la mula encima de un turno, dejar a Elvira
 // espacio para situarse junto a la albarda. Si la calle está ocupada se
 // mantiene la búsqueda corta. Los turnos libres no cambian de sitio.
 const holguras=deFila(id)&&dist(m,nominal)<1.36?[1.69,1.3,.827]:[.827]
 const start=bearing(dist(nominal,p)<dist(nominal,m)?p:m,nominal)
 for(const libreMula of holguras)for(const radio of [.63,.91,1.22,1.51,1.81])for(let i=0;i<20;i++){
  const q=offset(nominal,start+(i%2?-1:1)*Math.ceil(i*.5)*Math.PI/10,radio)
  if(dist(q,m)<libreMula)continue
  // Las dos cabeceras quedan libres para apoyar las manos y soltar el saco.
  if(deFila(id)&&Math.abs(Math.abs(q[0]-places.puesto[0])-1.17)<.76&&Math.abs(q[1]-places.puesto[1]-.16)<.86)continue
  if(!libre(q)||wall(q,.28,lab)||w.solid.some(o=>nearObstacle(q,o,.28))||!clear(nominal,q,.12,lab))continue
  if(Math.abs(height(q)-height(nominal))>.31)continue
  return w.reservas[id]=q
 }
 return nominal
}
export function spawn(){
 return {version:2,plano:PLANO,s:nueva(),p:places.elvira.slice(),a:1.04,yaw:1.04,pitch:.225,zoom:C.distanciaCamara,
  m:places.mula.slice(),ma:1.57,entry:0,lab:false,t:0,trail:[],sceneTime:0}
}
export function comienzo(){
 return entrar(spawn())
}
export function restore(save){
 if(save?.version!==2||!validar(save.s)||![save.p,save.m].every(validPoint)||!['a','yaw','pitch','zoom','ma','entry','t'].every(k=>Number.isFinite(save[k]))||!Array.isArray(save.trail)||!save.trail.every(validPoint))throw Error('Datos de partida incompatibles')
 if(!validarHilo(save,validPoint))throw Error('Rastro de trigo incompatible.')
 if(save.impulso!==undefined&&(!validPoint(save.impulso)||Math.hypot(...save.impulso)>C.correr+.00001))throw Error('Velocidad de partida incompatible.')
 if(save.rondaLope!=null){
  const {p,t,a,v}=save.rondaLope
  if(!validPoint(p)||![t,a,v].every(Number.isFinite)||t>save.t||v<0||v>9||pasoLab.near(p).m<156||pasoLab.near(p).d>4.5)
   throw Error('Posición incompatible en la ronda de Lope.')
 }
 if(save.paseo!=null){
  if(!Array.isArray(save.paseo)||save.paseo.length!==2||save.paseo.some(n=>n!==null&&
     (!validPoint(n?.p)||!Number.isFinite(n.a)||!Number.isFinite(n.v)||n.v<0||n.v>9||main.near(n.p).d>4.5)))
   throw Error('Posición incompatible en el paseo de los vecinos.')
 }
 return save
}
export class World{
 constructor(data=spawn()){
  this.data=restore(data);this.ajustePlano=adaptarPlano(data);this.speed=0;this.ms=0;this.vel=[0,0];this.pan=0;this.panTarget=0;this.arm=1;this.camLead=0;this.guiaPaso=0;this.side=0;this.retomaLateral=0;this.apoyoMano=0;this.slope=0;this.follow=null;this.info='';this.contactTime=0;this.sleep=0
  if(data.impulso&&!this.ajustePlano)this.vel=data.impulso.slice()
  this.mando=mando(this.vel)
  this.reservas={};this.vecinos=new Vecinos()
  if(data.rondaLope&&!wall(data.rondaLope.p,.2565,data.lab))this.vecinos.lope=data.rondaLope
  if(data.paseo&&data.paseo.every(n=>!n||!wall(n.p,.2565,data.lab))){
   this.vecinos.gente=data.paseo;this.vecinos.t=data.t
   this.vecinos.minuto=data.s.minuto;this.vecinos.dia=data.s.dia
  }
  this.configure(false,true)
  this.updateNPCs()
 }
 configure(cars,trees){
  const d=this.data,key=Number(!!d.lab)*4+Number(!!cars)*2+Number(!!trees)
  if(key===this.layers)return true
  const items=d.lab?fixedObstacles(cars,trees):[]
  if(items.some(item=>nearObstacle(d.p,item,C.radioElvira-.0005)||nearObstacle(d.m,item,C.radioMula-.0005))){
    if(this.layers===undefined){this.layers=-1;this.fixed=props}
    return false
  }
  const cambio=this.layers!==undefined&&this.layers>=0&&(this.layers&4)!==(key&4)
  this.fixed=props.concat(items);this.layers=key
  if(cambio&&this.pos){
   // El autoguardado del menú se hace antes del siguiente paso de simulación.
   // No llevar una posición del interior del arco al Catastro que lo cierra.
   this.reservas={}
   this.vecinos.lope=null
   delete this.data.rondaLope
   this.updateNPCs()
  }
  return true
 }
 updateNPCs(antesDeMover=false){
  const {s,m,t}=this.data
  const anterior=this.pos?.lope
  this.state=mundo(s)
  this.pos={...places,mula:m}
  // Ronda breve. Lope se acerca a conversar con Domingo solo en la escena de ensayo.
  const shift=(s.minuto%60)
  this.ronda=null
  this.solid=this.fixed.slice()
  if(this.data.lab&&shift>=24&&shift<36&&this.state.activos.includes("lope")){
    const u=clamp(Math.min((shift-24)/5,(36-shift)/5),0,1)
    const trayectoria=x=>x<.1?lerp(places.lope,pasoLab.at(161),x*10):pasoLab.at(161+(x-.1)/.9*(23.9+pasoLab.length-main.length))
    if(!this.vecinos.lope){
     // Al abrir el paso durante la visita, el reloj da un destino, nunca
     // un contacto gratis. Sin un trayecto guardado aún debe cruzar a pie.
     const salida=anterior??puestoLibre(this,'lope',places.lope)
     const previo=this.posAnterior!=null&&t>this.posAnterior&&t-this.posAnterior<.09?this.posAnterior:t
     this.vecinos.lope={p:salida,t:previo,v:0,a:bearing(salida,pasoLab.at(161))}
    }
    const dir=shift<30?1:-1
    this.ronda={dest:trayectoria(u),dir:bearing(trayectoria(clamp(u-dir*.01,0,1)),trayectoria(clamp(u+dir*.01,0,1))),visita:u===1}
    this.pos.lope=this.vecinos.lope?.p??this.ronda.dest
  }else if(this.data.lab&&this.vecinos.lope&&this.state.activos.includes('lope')&&t-this.vecinos.lope.t<.26){
   // Termina la ronda a pie incluso si alguien ocupa el lugar de trabajo.
   const dest=puestoLibre(this,'lope',places.lope)
   if(dist(dest,this.vecinos.lope.p)>.001){
    this.ronda={dest,dir:bearing(this.vecinos.lope.p,dest),visita:false,fin:true}
    this.pos.lope=this.vecinos.lope.p
   }else this.vecinos.lope=null
  }else this.vecinos.lope=null
  for(const id of this.state.activos){
   // Lope se aparta de los caminantes durante la ronda por el eje. Sin desplazar la arquitectura.
   if(id==='lope'&&this.ronda)continue
   this.pos[id]=puestoLibre(this,id,this.pos[id])
   this.solid.push([this.pos[id],.257,1.67])
  }
  for(const i of [1,2,3]){
    const id='oveja'+i
    if(!s.ovejas.includes(id))this.solid.push([places[id],.315,.80])
  }
  for(let i=0;i<this.state.cola;i++){
    const k='fila'+i
    this.pos[k]=puestoLibre(this,k,[25.65-.82*i,-37.4-.39*i])
    this.solid.push([this.pos[k],.257,1.67])
  }
  if(!antesDeMover)this.cruces()
  this.posAnterior=t
  this.active=poi.filter(k=>(!people.includes(k)||this.state.activos.includes(k)||k==='ines')&&!s.ovejas.includes(k))
  if(!antesDeMover)actualizarPista(this)
 }
 cruces(){
  if(this.ronda){
   this.pos.lope=this.vecinos.ronda(this,this.ronda.dest,this.ronda.dir,this.ronda.fin)
   // El rumor depende de que ambos hayan llegado a verse realmente.
   if(this.ronda.visita&&dist(this.pos.lope,this.pos.domingo)<2.9&&clear(this.pos.lope,this.pos.domingo,.08,true))
    contacto(this.data.s,'lope','domingo')
  }
  if(this.vecinos.lope)this.data.rondaLope=this.vecinos.lope
  else delete this.data.rondaLope
  this.vecinos.colocar(this)
  if(this.vecinos.gente.some(Boolean))this.data.paseo=this.vecinos.gente
  else delete this.data.paseo
 }
 nearby(){
  const {p,lab}=this.data
  return this.active.filter(k=>dist(p,this.pos[k])<C.alcance+(k==='mula'?.55:0)&&clear(p,this.pos[k],.08,lab))
    .sort((a,b)=>dist(p,this.pos[a])-dist(p,this.pos[b]))
 }
 enLaFila(){
  const {p,lab,s}=this.data
  if(!this.state.abierto||s.escena!=='calle'||dist(p,places.ines)>12)return []
  const cerca=[]
  for(let i=0;i<this.state.cola;i++){
   const id='fila'+i,q=this.pos[id],metros=dist(p,q)
   if(metros>=C.alcance||!clear(p,q,.08,lab))continue
   const v=oyente(s,id,true)
   if(v)cerca.push({...v,metros})
  }
  return cerca.sort((a,b)=>a.metros-b.metros)
 }
 context(k){
  const {p,s,m,lab}=this.data,q=this.pos[k]||p
  return {distanciaMula:dist(m,q),pasoMula:clear(m,q,.24,lab),mulaCerca:dist(m,q)<4.4&&clear(m,q,.09,lab),testigos:this.state.activos.filter(id=>dist(this.pos[id],q)<6.5&&clear(q,this.pos[id],.1,lab)),revision:s.revision}
 }
 contextoDiario(){
  // «En el Trigo» es proximidad con vista al puesto, no un límite catastral.
  // Poder entregar exige además que el juego esté ofreciendo la interacción.
  const {p,lab}=this.data
  const enPuesto=this.nearby().includes('ines')
  const enTrigo=enPuesto||dist(p,places.ines)<=10.5&&clear(p,places.ines,.08,lab)
  return {enTrigo,enPuesto,...this.context('ines')}
 }
 reunida(){
  const d=this.data
  return d.s.ramal&&dist(d.p,d.m)<=3.15&&clear(d.p,d.m,.09,d.lab)
 }
 act(id,choice,rev=this.data.s.revision){
  const d=this.data,s=d.s
  const cliente=deFila(id)&&this.enLaFila().some(c=>c.id===id)
  if(!cliente&&!['descanso','escena'].includes(id)&&!this.nearby().includes(id)&&!(id==='mula'&&s.ramal&&choice==='soltar'))return {ok:false,texto:'Acércate un poco más.'}
  if(choice==='tomar'&&(onStairs(d.p)||onStairs(d.m)))return {ok:false,escalera:true,texto:'Sal de los peldaños. Solo puedes tomar el ramal desde la calle.'}
  let to=null
  const sinTraslado=choice==='pedirAyuda'&&this.reunida()
  if(choice==='recuperar'||choice==='pedirAyuda'&&!sinTraslado){
   const loaded=this.state.carga>0,from=loaded?d.m:d.p
   for(let i=0;i<64&&!to;i++){
     const a=d.yaw+Math.PI+i*2.4,p=offset(from,a,[2.05,1.54,2.22,1.88][i>>4])
     if((loaded?hueco(p,cuello(d.m,d.ma)):hueco(d.p,cuello(p,bearing(p,d.p))))<.005)continue
     if(!wall(p,loaded?.3:.65,d.lab)&&clear(from,p,.255,d.lab)&&!onStairs(p)&&!this.solid.some(item=>nearObstacle(p,item,.67)))to=p
   }
   if(!to||(!loaded&&onStairs(d.p)))return {ok:false,texto:'Busca espacio llano fuera de los escalones para reunir a la recua.'}
  }
  const r=actuar(s,id,choice,{...this.context(id),revision:rev})
  if(r.ok){
   if(sinTraslado){delete r.recuperar;delete r.volverMula}
   if(r.recuperar){d.m=to;d.ma=bearing(d.m,d.p)}
   if(r.volverMula){d.p=to;d.yaw=bearing(d.p,d.m);d.a=d.yaw}
   if(id==='mula'||r.recuperar||r.volverMula){d.entry=-1;if(!d.hilo)d.trail=[]}
   if(r.amanecer||choice==='noche'){d.entry=-1;if(!d.hilo)d.trail=[];this.vecinos.lope=null;delete d.rondaLope}
   // Al coger el ramal, animal() gira la mula a su velocidad normal.
   this.updateNPCs()
  }
  return r
 }
 startWalk(line,direction=1,speed=1.65,end){
  if(line===main&&this.data.lab){
   if(end!=null)end=pasoLab.near(main.at(end)).m
   line=pasoLab
  }
  this.follow={line,direction,speed,end:end??(direction>0?line.length:0),stall:0}
 }
 stop(){this.follow=null;this.mando=mando();this.vel=[0,0];this.speed=0;delete this.data.impulso}
 step(dt,input={}){
  const d=this.data,{s}=d
  this.info='';d.t+=dt
  if(s.escena!=='calle')return
  avanzar(s,dt*.47)
  this.updateNPCs(true)
  let x=input.x||0,y=input.y||0
  if(x||y||input.look||input.turn)this.panTarget=0
  if(x||y)this.follow=null
  if(input.turn)d.yaw+=input.turn*dt
  const stairs=onStairs(d.p)
  let targetSpeed=(input.run?C.correr:C.andar)*Math.min(1,Math.hypot(x,y))
  let dir=d.yaw+Math.atan2(x,y)
  const f=this.follow
  if(f){
   const {line,end,direction}=f,{m}=line.near(d.p)
   const next=line.at(m+direction*Math.min(.44,Math.abs(m-end)))
   // Bordear el saliente del Teatro con el cuerpo, sin alterar el eje OSM.
   if(line===hill&&m<6){
    const lateral=.20*clamp((6-m)/3,0,1)
    next[0]-=.4004*lateral;next[1]-=.9163*lateral
   }
   dir=encaminar(this,f,bearing(d.p,next));targetSpeed=Math.min(f.speed,Math.sqrt(Math.abs(m-end)*10))
   if(!input.look){
    const focus=line.at(m+direction*Math.min(3,Math.abs(m-end)))
    let target=bearing(d.p,focus)
    if(line===pasoLab&&m>pKe-8&&m<pKs+8){
     // El giro sigue la cuerda trazada entre Elvira y el tramo ya recorrido.
     // Así el objetivo no hace entrar la cámara en la jamba antes de salir.
     const retaguardia=line.at(m-direction*Math.min(4.5,d.zoom+(s.ramal?1.:0.)))
     target+=angle(bearing(retaguardia,d.p)-target)*influencia(m)
    }
    // El tramo final del Conde conserva el rumbo de la calle al bordear el Teatro.
    if(line===access&&direction===1&&end===line.length&&m>line.length-2){
     const u=clamp((m-line.length+2)/1.2,0,1)
     target+=angle(bearing(line.at(line.length-4.1),line.at(line.length))-target)*u
    }
    // El último tramo se orienta hacia el eje real del Conde al llegar al cruce.
    // Una misma mirada a lo largo de toda la recta terminaría enfocando la esquina 0535.
    this.panTarget=0
    if(line===hill&&direction===-1&&end===0&&m<5){
     const u=clamp((5-m)/4.3,0,1)
     target=bearing(hill.at(6),hill.at(0))
     this.panTarget=clamp(angle(bearing(d.p,access.at(access.length-4.1))-target),0,.41)*u*u*(3-2*u)
    }
    // Antes de coger el ramal, el brazo ya se alarga por la proximidad de la mula.
    // Ceder el giro automático evita barrer el lomo con la cámara al reanudar la ruta.
    const cerca=s.ramal?0:alisar((presenciaMula(d)-.08)/.59)
    const giro=Math.min(.75,Math.abs(angle(target-d.yaw))*6)
    d.yaw=turn(d.yaw,target,dt*(2.3+(giro-2.3)*cerca))
   }
   if((end-m)*direction<.11||f.stall>1.3){
    this.info=f.stall>1.3?'Paso bloqueado. Recuperas el control.':'Fin del recorrido.'
    this.stop();targetSpeed=0
   }
  }
  if(stairs)targetSpeed=Math.min(targetSpeed,height(offset(d.p,dir,.4))>height(d.p)?C.subir:C.bajar)
  if(s.ramal)targetSpeed=Math.min(targetSpeed,this.state.carga?C.cargada:C.ramal)
  if(!stairs&&!f&&!s.ramal&&input.run)targetSpeed=pasoLateral(d.p,dir,targetSpeed)
  if(usarNube&&d.lab&&!stairs&&!f&&!s.ramal)targetSpeed=carreraAlta(ejeFinal,height,d.p,dir,targetSpeed,C.andar,C.correr)
  if(f){
   const desired=offset([0,0],dir,targetSpeed)
   this.vel=lerp(this.vel,desired,Math.min(1,dt*(targetSpeed?C.aceleracion:C.frenada)/(dist(this.vel,desired)||1e-6)))
  }else this.vel=avanzarTeclas(this.vel,d.a,this.mando.giro,dir,targetSpeed,dt,this.mando.rozamiento)
  const proposed=[d.p[0]+dt*this.vel[0],d.p[1]+dt*this.vel[1]]
  const margen=dist(d.p,d.m)
  const bloquear=margen>distanciaAnimal-.0005&&margen<1.45
  const cuelloActual=margen<2.64?cuello(d.m,d.ma):null
  const espacio=cuelloActual?hueco(d.p,cuelloActual):Infinity
  const estaticos=bloquear?[...this.solid,[d.m,C.radioMula,1.66]]:this.solid
  let dest=move(d.p,proposed,C.radioElvira,d.lab,cuelloActual&&espacio>-.0005?[...estaticos,cuelloActual,cuelloActual[3].grupa,cuelloActual[3].flanco]:estaticos)
  // Una partida antigua puede arrancar con las dos posiciones solapadas.
  // El paso de salida debe reducir el solape y nunca agravarlo.
  if(margen<=distanciaAnimal-.0005&&dist(dest,d.m)<margen)dest=d.p
  if(espacio<=-.0005&&hueco(dest,cuelloActual)<espacio)dest=d.p
  if(s.ramal&&(onStairs(dest)||dist(dest,d.m)>3.15||!clear(d.m,dest,.06,d.lab))){
   if(dist(dest,d.m)>=dist(d.p,d.m)||onStairs(dest)){
    dest=d.p;this.info='La mula se detiene. Suelta el ramal con R para seguir a pie.'
   }
  }
  this.speed=dist(dest,d.p)/dt
  if(f)f.stall=this.speed<.015?f.stall+dt:0
  completarPaso(this,d.p,dest,dt,targetSpeed>0?dir:null,!!f)
  if(d.hilo){
   if(this.vel[0]||this.vel[1])d.impulso=this.vel.slice()
   else delete d.impulso
  }
  d.p=dest
  this.animal(dt,cuelloActual)
  actualizarPista(this)
  this.cruces()
 }
 animal(dt,apoyo){
  const d=this.data,giro=d.ma
  const entrando=!d.s.ramal&&d.entry>=0&&d.entry<20.5
  let next=d.m
  if(d.s.ramal){
   const range=dist(d.p,d.m)
   let goal=bearing(d.m,d.p)
   if(d.lab&&Math.abs(d.m[0])<13&&Math.abs(d.m[1]-75)<12){
     const ahora=pasoLab.near(d.m),delante=pasoLab.near(d.p)
     const delta=delante.m-ahora.m
     // Prever el quiebro del Azogue. No dirigir el animal hacia la esquina
     // recortando la curva que Elvira acaba de trazar en el interior del vano.
     const paso=pasoLab.at(ahora.m+Math.sign(delta)*Math.min(Math.abs(delta),.68))
     const correccion=angle(bearing(d.m,paso)-goal)
     const peso=influencia(ahora.m)*alisar((Math.abs(delta)-.7)/.96)*alisar((1.05-delante.d)/.65)
     goal+=correccion*peso
   }
   // Con el ramal flojo la mula no persigue con la cabeza cada paso
   // lateral de la arriera. Puede cederle paso delante del hocico.
   const acompasar=Math.max(1-alisar(this.speed/.48),alisar((range-1.86)/.31))
   if(range>=1.81)d.ma=orientar(d,goal,dt*2.9*acompasar)
   const speed=clamp((range-1.86)*4,0,this.state.carga?1.77:2.22)
   if(speed>.005&&Math.abs(angle(d.ma-goal))<1.1)next=move(d.m,offset(d.m,goal,speed*dt),C.radioMula,d.lab,this.solid,true)
   // Si la cuerda roza una esquina, rodearla antes de tensar.
   if(speed>0&&dist(next,d.m)<speed*dt*.3){
     for(const side of [-.7,.7,-1.25,1.25]){
      const test=move(d.m,offset(d.m,goal+side,speed*dt),C.radioMula,d.lab,this.solid,true)
      if(dist(test,d.p)<dist(next,d.p)&&clear(test,d.p,.06,d.lab))next=test
     }
   }
  }else if(d.entry>=0&&d.entry<20.5){
   // Proyecta la próxima zancada, rodeando a quien permanezca en el eje sin saltos.
   const {trazo,pk:before}=pasoEntrada(d)
   const progress=Math.min(20.5,before+dt*1.32),near=trazo.near(d.p)
   const gap=near.m-before,axis=bearing(trazo.at(before),trazo.at(before+.4))
   if(Math.abs(gap)<3.15&&near.d<1.38&&d.p[0]<28.6&&!d.sideStep){
     const cross=(d.p[0]-near.q[0])*Math.cos(axis)-(d.p[1]-near.q[1])*Math.sin(axis)
     d.sideStep=cross>0?-1:1
   }
   if(Math.abs(gap)>3.8||near.d>2.25)delete d.sideStep
   const aim=trazo.at(Math.min(progress+.44,20.5)),amount=d.sideStep?clamp((3.45-Math.abs(gap))/2.1,0,1)*clamp((20.5-before)/2,0,1)*1.12*d.sideStep:0
   const target=offset(aim,axis+Math.PI/2,amount)
   let goal=bearing(d.m,target)
   d.ma=turn(d.ma,goal,dt*2.9)
   next=move(d.m,offset(d.m,goal,Math.min(dt*1.32,dist(d.m,target))),C.radioMula,d.lab,[...this.solid,[d.p,.32,1.67]],true)
   if(dist(d.m,next)>1.32*dt+.001)next=d.m
   if(apoyo)next=admitir(d,giro,next,apoyo)
   registrarPaso(d,dist(next,trazo.at(20.5))<.015?20.5:Math.min(20.49,Math.max(before,trazo.near(next).m)))
  }else if(d.entry>=20.5){
   d.entry+=dt
   if(d.entry>=41){
    const patio=[31,-36.8],goal=bearing(d.m,patio)
    d.ma=turn(d.ma,goal,dt*2.9)
    next=move(d.m,offset(d.m,goal,Math.min(dt*1.27,dist(d.m,patio))),C.radioMula,d.lab,[...this.solid,[d.p,.32,1.67]],true)
    if(dist(d.m,next)>1.27*dt+.001)next=d.m
    if(dist(next,patio)<.001){d.entry=-1;next=patio}
   }
  }
  if(!entrando&&(apoyo||d.s.ramal))next=admitir(d,giro,next,apoyo||cuello(d.m,giro),dt,this.solid)
  dejarGrano(d,d.m,next,dt,entrando)
  this.ms=Math.min(2.5,dist(d.m,next)/dt);d.m=next;this.pos.mula=next
 }
 camera(dt,first=false,lowMotion=false){
  const d=this.data
  const blend=1-Math.exp(-dt*(lowMotion?2.45:5))
  this.pan+=(this.panTarget-this.pan)*blend
  // Si la mula alcanza el espacio entre la lente y la arriera, encuadrar
  // a las dos mientras se recoge o se suelta la cuerda. Dejar que atraviese
  // el borde inferior antes de devolver la cámara a la altura de paseo.
  const proxima=first?0:presenciaMula(d)
  // En el primer encuadre no hay una posición previa desde la que interpolar.
  // Al reanudar, comenzar con la lente fuera del aparejo si se guardó junto a él.
  if(!d.s.ramal&&proxima>0&&(!this.vistaIniciada||d.t===0)){
   this.camLead=proxima
   this.side=.98*proxima
  }
  const sinVista=!this.vistaIniciada
  this.vistaIniciada=true
  this.camLead+=((d.s.ramal?1:proxima)-this.camLead)*(1-Math.exp(-dt*2.15))
  const incline=(height(offset(d.p,d.yaw,1.3))-height(d.p))/1.3
  this.slope+=(clamp(incline,-.36,.34)-this.slope)*blend
  let eye=height(d.p)+(first?C.ojo:1.38)
  let pitch=clamp(d.pitch+.17*this.camLead-this.slope*(lowMotion?.24:.48),-.42,1.08)
  let length=acercar(this,dt,lowMotion)+1.02*this.camLead
  const portal=d.lab&&Math.abs(d.p[0])<15&&Math.abs(d.p[1]-75)<14?pasoLab.near(d.p):null
  const zona=portal?influencia(portal.m)*alisar((4.25-portal.d)/2.5):0
  // Cuando Elvira gira hacia el Museo, la mula y la cámara siguen todavía bajo el arco.
  // Recuperar altura según la salida del último ojo, sin modificar ni el suelo ni el vano.
  // Al tomar el mando manual, devolver la vista sin un salto de altura.
  const rumbo=this.follow?.line===pasoLab?this.follow.direction:0
  this.guiaPaso+=clamp(rumbo-this.guiaPaso,-dt*1.35,dt*1.35)
  const guiado=portal&&!first&&this.camLead>.001?this.camLead*this.guiaPaso:0
  const salida=zona>0?Math.max(0,guiado):0
  const vuelta=zona>0?Math.max(0,-guiado):0
  const fase=salida?portal.m-pKs:0
  const quiebro=guiado>0?guiado*alisar((portal.m-171.45)/1.25)*alisar((178.4-portal.m)/1.6):0
  length-=.65*quiebro
  if(zona>0&&!first){
   eye+=zona*(.38*vuelta+.12*salida)
   const limite=Math.asin(clamp((techoPaso-.24-eye)/length,-.42,.85))
   const peso=Math.max(zona,salida*alisar((fase+3)/3)*alisar((7.5-fase)/2.8))
   let normal=pitch+Math.min(0,limite-pitch)*peso
   // En la vuelta, limitar el ángulo según la longitud bajo el vano.
   if(vuelta){
    const tramo=clamp((pKs-portal.m+.68)/.89,0,length)
    let alto=pitch+zona*(.391-pitch)
    if(tramo>=.01) alto+=alisar(zona*2)*Math.min(0,Math.asin(clamp((techoPaso-.24-eye)/tramo,-.42,.85))-alto)
    normal+=vuelta*(alto-normal)
   }
   pitch=normal
  }
  // Tras el último codo de El Salvador, ajustar la lente al murete y las copas.
  const ladera=first||!usarNube||!d.lab||d.s.ramal||this.camLead>.05?0:resguardo.proximidad(d.p)
  const ramaje=ladera&&(this.layers&1)
  if(ramaje)pitch=resguardo.inclinar(d.p,eye,d.yaw,pitch)
  const center=offset(d.p,d.yaw,-length*Math.cos(pitch))
  let endY=eye+length*Math.sin(pitch)
  // Pasar al otro hombro al doblar la jamba y volver por la curva exterior.
  const codo=salida*alisar((fase+.55)/2.5)*alisar((5.5-fase)/2.3)
  let bias=(.26+1.18*this.camLead)*(1-zona*.72)-.95*codo
  if(guiado){
   // Mantener a Elvira a la vista alternando el hombro al pasar cada jamba.
   const x=portal.m
   const ceder=(a,b,c,e,lado)=>bias+=Math.abs(guiado)*alisar((x-a)/(b-a))*alisar((e-x)/(e-c))*(lado-bias)
   if(guiado<0){
    bias+=.18*vuelta*alisar((pKe-x+4.35)/1.8)*alisar((.5-pKe+x)/1.35)
    ceder(169.7,171.3,176.8,179.6,-1.24)
    ceder(157.5,160.3,166.4,168,-.28)
    ceder(163,164.5,166.55,168.25,-.8)
   }else bias+=quiebro*(-1.1-bias)
  }
  let ideal=0
  const sideCandidates=(!d.s.ramal&&Math.cos(d.yaw+1.15)>.88&&hill.near(d.p).d<1.25&&wall(d.p,.58,d.lab))?[-.32,-.18,0]:[bias,bias*.6,bias*.3]
  let tope=0
  for(const amount of sideCandidates){
    if(cameraRay(d.p,eye,offset(center,d.yaw+Math.PI/2,amount),endY,d.lab,this.fixed)>.98){ideal=amount;break}
    tope=amount
  }
  const preciso=!zona&&!guiado&&this.camLead>.05
  // Con la mula en cuadro, repartir el cambio de hombro al rozar la jamba.
  if(((vuelta||salida)&&tope<0)||(preciso&&tope>0&&ideal>0)){
   for(let j=0;j<4;j++){
    const a=(tope+ideal)*.5
    if(cameraRay(d.p,eye,offset(center,d.yaw+Math.PI/2,a),endY,d.lab,this.fixed)>.98)ideal=a
    else tope=a
   }
  }
  // Reducir el brazo lateral antes de tocar una esquina. Reservar margen al girar.
  const libre=a=>{
   const endpoint=offset(center,d.yaw+Math.PI/2,a)
   for(let t=.28;t<1.01;t+=.08)if(wall(lerp(d.p,endpoint,t),.54,d.lab))return false
   return true
  }
  let inseguro=null
  for(let i=0;i<8&&ideal>0;i++){
    if(libre(ideal))break
    inseguro=ideal
    ideal=Math.max(0,ideal-.18)
  }
  if(preciso&&inseguro!==null&&(ideal>1e-6||libre(0)))for(let i=0;i<5;i++){
    const c=.5*(ideal+inseguro)
    if(libre(c))ideal=c
    else inseguro=c
  }
  const galeria=usarNube&&d.lab&&!first?enGaleria(d.p):0
  const rango=guiado?1.65*dt:galeria?(1.38+9*(1-galeria))*dt:!this.follow&&!zona&&!ladera?2.16*dt:10
  let cambio=clamp((ideal-this.side)*(ideal<this.side?1-Math.exp(-dt*12):guiado?1-Math.exp(-dt*5):blend),-rango,rango)
  // Una esquina libera de golpe el lateral. Recuperar el encuadre con aceleración
  // limitada y ceder sin demora al acercarse a un muro. El vano conserva su guía.
  if(dt>0){
   if(!guiado&&!zona&&this.side>=0&&cambio>0){
    cambio=Math.min(cambio,dt*Math.min(2.2,this.retomaLateral+10*dt))
    this.retomaLateral=cambio/dt
   }else this.retomaLateral=0
  }
  this.side+=cambio
  let target=offset(center,d.yaw+Math.PI/2,this.side)
  // Los 1,82 m de transición deben afectar al arrastre, a la reserva lateral y a la mirada.
  const manual=!first&&!lowMotion&&!this.follow&&!d.s.ramal&&!zona&&galeria<1&&!ladera
  const retraso=acompañar(this,dt,manual?1:0)
  const pesoVista=manual?(1-galeria)*alisar((length-1.42)/.92):0
  if(pesoVista&&Math.hypot(...retraso)>1e-5){
    target=[target[0]+retraso[0]*pesoVista,target[1]+retraso[1]*pesoVista]
  }
  let fraction=cameraRay(d.p,eye,target,endY,d.lab,this.fixed,preciso||!this.follow)
  if(fraction<.87&&!galeria&&(this.follow||zona||ladera)){
   let direct=cameraRay(d.p,eye,center,endY,d.lab,this.fixed)
   if(direct>fraction+.14){
    for(let i=1;i<=16;i++){
      const trial=this.side*(1-i/16),dest=offset(center,d.yaw+Math.PI/2,trial),ratio=cameraRay(d.p,eye,dest,endY,d.lab,this.fixed)
      if(ratio>=direct-.03){fraction=ratio;target=dest;this.side=trial;this.retomaLateral=0;break}
    }
   }
  }
  if(zona>0&&!first){
   // La cámara se recoge progresivamente al aproximarse a un lateral.
   const margen=.73-.13*salida
   for(let i=1;i<=29;i++){
     const t=i/29,q=lerp(d.p,target,t)
     const h=wall(q,margen,true)
     if(h?.id===591)fraction=Math.min(fraction,1-zona*(1-t)*(1-alisar((h.d-.19)/(margen-.19))))
   }
  }
  if(d.lab){
   // La cámara empieza a ceder antes de llegar al antepecho y al árbol de la curva.
   const h=wall(target,1.35,d.lab,endY)
   if(h?.id==='Codo')fraction=Math.min(fraction,1-.15*(1-h.d/1.35))
  }
  // Acortar la cámara al aproximarse a los dos quiebros. Siempre prevalece la colisión.
  if(this.follow?.line===access&&this.follow.direction===1){
   const m=access.near(d.p).m
   const anticipar=(centro,minimo,radio)=>{
    const u=clamp((Math.abs(m-centro)-radio)/2.3,0,1)
    return minimo+(1-minimo)*u*u*(3-2*u)
   }
   fraction=Math.min(fraction,anticipar(access.s[7]-1.13,.56,.73),anticipar(access.s[10]-.86,.45,1.42))
  }
  if(vuelta&&!first){
   const peso=alisar((portal.m-158.75)/1.9)*alisar((171.2-portal.m)/3.2)
   fraction=Math.min(fraction,1-.16*vuelta*peso)
  }
  if(ladera)fraction=resguardo.retirar(d.p,eye,target,endY,fraction,ramaje,pitch)
  if(ladera)fraction=reservarLente(d.p,eye,target,endY,fraction,ramaje,height,dt,this.arm,length,sinVista)
  if(usarNube&&d.lab&&!first){
    const bajo=limitarTechoSur(d.p,eye,target,endY,1)
    if(bajo){
      endY=bajo.altura;pitch+=bajo.giro
      fraction=Math.min(fraction,bajo.tope??1,cameraRay(d.p,eye,target,endY,true,this.fixed,true))
    }
    if(galeria)fraction=Math.min(fraction,1-galeria*(1-anticiparPilares(d.p,target)))
  }
  // Al terminar la guía de bajada se recupera el margen lateral del paseo.
  // Preparar el brazo antes de ceder el control junto al saliente del Teatro.
  if(!first&&this.follow?.line===hill&&this.follow.direction===-1&&this.follow.end===0){
    const pesoTeatro=alisar((2.72-hill.near(d.p).m)/2.37)
    if(pesoTeatro){
      const margen=despejar(this,eye,target,endY,fraction)
      fraction=Math.min(fraction,Math.max(this.arm-6.5*dt/length,fraction+pesoTeatro*(margen-fraction)))
    }
  }
  const ordinaria=!this.follow&&!first&&!zona&&!ladera
  if(ordinaria&&galeria<1){
   const margen=despejar(this,eye,target,endY,fraction)
   const transicion=margen+galeria*(fraction-margen)
   fraction=reservar(this,dt,fraction,transicion,length,lowMotion,eye,target,endY,galeria)
  }else if(dt>0){
   this.reserva=null;this.giroLente=null;this.ritmoLente=0;this.ritmoBrazo=0
   // La mirada sigue amortiguada dentro del soportal, aunque el brazo lo limite la viga.
   if(!ordinaria)this.inclinacionSuave=null
  }
  this.arm=Math.min(fraction,this.arm+(1-this.arm)*Math.min(1,dt*(lowMotion?3.6:6-2.15*galeria))+(dt>0?.0001:0))
  // La geometría reduce el brazo real. La rueda por sí sola ya no cambia a
  // primera persona. Deslizar el centro de la lente y la mirada en todo el
  // tramo corto evita saltar un metro al cruzar el antiguo umbral de 1,17 m.
  const metros=first?0:this.arm*length
  const factor=alisar((metros-.05)/1.44)
  const presencia=first?0:resolverHombro(this,metros,dt)
  const shoulder=first||presencia<=0
  let position=first?d.p:lerp(d.p,target,this.arm)
  let z=first?eye:eye+(endY-eye)*this.arm+.27*(1-factor)
  // Ajuste leve cuando el lomo se solapa con la mano del ramal.
  // Al girar al costado o al entrar en un vano se recupera el encuadre libre.
  const exponer=d.s.ramal&&!first&&!guiado&&!zona?
    alisar((this.speed-.55)/.88)*alisar((this.ms-.45)/.8)*
    alisar((Math.cos(d.yaw-bearing(d.m,d.p))-.84)/.14)*
    alisar((Math.cos(d.yaw-d.a)-.85)/.135)*
    alisar((1.39-this.side)/.43)*alisar((this.arm-.83)/.16):0
  this.apoyoMano+=(exponer-this.apoyoMano)*(1-Math.exp(-dt*(lowMotion?3:5)))
  if(!shoulder&&!zona&&!guiado&&this.apoyoMano>.0001){
    const ajuste=.15*this.apoyoMano
    const tope=offset(position,d.yaw+Math.PI/2,-ajuste)
    if(cameraRay(d.p,eye,tope,z+ajuste,d.lab,this.fixed)===1){
      position=tope
      z+=ajuste
    }
  }
  const camYaw=d.yaw+factor*(this.pan-Math.atan2(this.side*.68,Math.max(1,length*Math.cos(pitch))))
  // Margen inferior durante el porte. No cambia la altura de la cámara ni el brazo.
  const margen=zona*this.camLead*.05+.057*alisar((this.slope-.22)/.12)
  const framing=clamp((3.45-length*this.arm)*.115,0,.19)+margen
  const libremente=(d.pitch-.225)*(1-factor)+(pitch-.028+framing)*factor
  const inclinacion=ordinaria?d.pitch+cabeceo(this,dt,libremente-d.pitch,lowMotion):libremente
  return {position,z,arm:first?0:Math.hypot(dist(position,d.p),z-eye),shoulder,presencia,pitch:inclinacion,yaw:camYaw}
 }
}
