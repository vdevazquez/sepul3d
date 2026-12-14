/**
 * Gesto de Elvira y caída del ramal. Los anclajes proceden de las dos poses
 * ya calculadas a 60 Hz. La cuerda no altera la locomoción ni World.data.
 * Llamar una vez en Stage.draw después de situar las figuras y antes de porte.
 */
const {min,max,sin,PI,exp,ceil}=Math
const suave=x=>{x=min(1,max(0,x));return x*x*(3-2*x)}
const mezclar=(a,b,x)=>a+(b-a)*x

import {wall,closest}from './geo.js'
// Orienta el plano hacia el trazado de la recua. En una esquina la normal
// desde una sola raíz no distingue por qué lado se rodeó el vértice.
function plano(d,p,hit){
 if(!hit||hit.d<.00001)return null
 const c=hit.c,otro=p===d.p?d.m:d.p
 let x=p[0]-c[0],y=p[1]-c[1]
 if(x*(otro[0]-c[0])+y*(otro[1]-c[1])<0){
  const q=closest(c,d.p,d.m)
  x=q[0]-c[0];y=q[1]-c[1]
 }
 const l=Math.hypot(x,y)
 return l>.00001?{x:c[0],z:-c[1],nx:x/l,nz:-y/l}:null
}
function recogerBrazo(r,s,w,dt,activa){
 const d=w.data,p=d.p
 const {brazo,bajo,mano}=r
 const limite=wall(p,1.3,d.lab,s.nodes.elvira.position.y+.84)
 const hit=limite&&limite.d<.91?limite:null
 let acercar=0,adelante=0
 r.pared=plano(d,d.p,hit)
 r.muro=plano(d,d.m,wall(d.m,1.14,d.lab,s.nodes.mula.position.y+1.04))
 if(hit&&hit.d>.001){
  const x=hit.c[0],z=-hit.c[1],nx=(p[0]-x)/hit.d,nz=(-p[1]-z)/hit.d
  if(activa){
   const a=mano.getWorldPosition(r.a)
   const holgura=(a.x-x)*nx+(a.z-z)*nz
   acercar=suave((.31-holgura)/.245)
   const m=s.nodes.elvira.matrixWorld.elements
   adelante=suave((nx*m[8]+nz*m[10]+.58)/.64)
  }
 }
 // En marcha, mantener el ramal fuera del vaivén de la saya. Dejar
 // espacio para cerrar el brazo al giro o al acercarse al paramento.
 let pedido=0
 if(activa&&w.speed>.85&&w.ms>.74){
  const q=s.nodes.elvira.worldToLocal(r.anilla.getWorldPosition(r.a))
  pedido=suave((w.speed-.85)/.62)*suave((w.ms-.74)/.65)*
    suave((q.z-.46)/.33)*suave((.68-Math.abs(q.x))/.35)*suave(((limite?.d??1.3)-.83)/.43)
 }
 const previo=r.apertura??0
 r.apertura=previo+max(-dt*3.4,min(dt*1.72,pedido-previo))
 const abrir=r.abierta=suave((r.apertura-.25)/.75)
 if(abrir>.00001){
  brazo.rotation.x-=.028*abrir
  brazo.rotation.z-=.305*abrir
  bajo.rotation.x-=.042*abrir
 }
 // Al girar de espaldas, volver gradualmente a la postura de marcha.
 const factor=max(acercar,(r.recogida||0)-dt*4.1)
 r.recogida=factor
 if(factor){
  brazo.rotation.x=mezclar(brazo.rotation.x,-.475-.169*adelante,factor)
  brazo.rotation.z=mezclar(brazo.rotation.z,.055-.056*adelante,factor)
  bajo.rotation.x=mezclar(bajo.rotation.x,.214+.059*adelante,factor)
  bajo.rotation.z=(.005+.08*adelante)*factor
 }
}
function arrimar({x,z,nx,nz},p){
 const a=p.x-x,b=p.z-z
 const d=a*nx+b*nz
 if(d<.052){
  const k=min(.082,.052-d)*suave((1.18-a*a-b*b)*1.65)
  p.x+=k*nx;p.z+=k*nz
 }
}

function preparar(s,w) {
 const {mula,elvira}=s.nodes
 const mano=elvira.userData.agarre,anilla=mula.userData.agarre
 const bajo=mano.parent,brazo=bajo.parent,tronco=brazo.parent,cabeza=anilla.parent
 const v=()=>s.cam.position.clone().set(0,0,0)
 const puntos=()=>Array.from({length:s.cord.length},v)
 return {w,mano,anilla,bajo,brazo,tronco,cabeza,
  hasta:v(),boca:v(),a:v(),b:v(),delta:v(),arriba:v().set(0,1,0),p:v(),q:v(),
  actual:puntos(),antes:puntos(),longitudes:new Float64Array(s.cord.length-1),anclado:false,
  previa:null,desde:null,retenido:w.data.s.ramal,t:w.data.t,cambio:-1e5,
  longitud:.84,suelto:false,xy:[0,0]}
}

// El cambio de mando es inmediato. La mano y la cabezada conservan su
// orientación inicial y la entregan gradualmente a la nueva animación.
function gesto(r,t,activa,cambia,dt){
 const {bajo,brazo,tronco,cabeza}=r
 const real=()=>[brazo.rotation.x,brazo.rotation.z,bajo.rotation.x,tronco.rotation.y,cabeza.rotation.y,cabeza.rotation.x,cabeza.position.y]
 if(cambia){r.desde=r.previa;r.cambio=t;r.retenido=activa}
 if(dt>0||cambia||!r.destino)r.destino=real()
 const u=suave((t-r.cambio)/(activa?.237:.216))
 if(r.desde&&u<1){
  const a=r.desde,b=r.destino
  brazo.rotation.x=mezclar(a[0],b[0],u)
  brazo.rotation.z=mezclar(a[1],b[1],u)
  bajo.rotation.x=mezclar(a[2],b[2],u)
  tronco.rotation.y=mezclar(a[3],b[3],u)
  cabeza.rotation.y=mezclar(a[4],b[4],u)
  const peso=suave((t-r.cambio)/.167)
  cabeza.rotation.x=mezclar(a[5],b[5],peso)
  cabeza.position.y=mezclar(a[6],b[6],peso)
  // Al detenerse deja de oscilar el lomo. Mantener el alto de la anilla
  // durante el primer instante evita que desaparezca de golpe ese impulso.
  if(cambia)r.descenso=r.anclado?min(.042,max(-.042,r.boca.y-r.anilla.getWorldPosition(r.a).y)):0
  cabeza.position.y+=r.descenso*(1-peso)
 }
 r.previa=real()
 return u
}

function arco(p,a,b,f,h) {
 p.lerpVectors(a,b,f)
 p.y-=sin(PI*f)*h
 return p
}

// Resuelve la línea a la altura de los brazos, la albarda y la pechera.
// Las guías heredan la posición de las articulaciones, sin animarlas.
function repeler(c,p,q,fijoA,fijoB){
 const dx=q.x-p.x,dz=q.z-p.z
 const t=max(fijoA ? .33 : 0,min(fijoB ? .67 : 1,((c.x-p.x)*dx+(c.z-p.z)*dz)/(dx*dx+dz*dz||1)))
 const x=p.x+t*dx-c.x,z=p.z+t*dz-c.z,h=x*x+z*z
 if(h>=c.radio*c.radio)return
 const u=p.y+(q.y-p.y)*t-c.y
 if(u<c.inf||u>c.sup)return
 const d=Math.sqrt(h)||.000001
 const a=fijoA?0:1-t,b=fijoB?0:t
 const k=min(.088,(c.radio-d)/(a*a+b*b||1))/d
 p.x+=a*k*x;p.z+=a*k*z;q.x+=b*k*x;q.z+=b*k*z
}
function guias(r,w) {
 r.bajo.updateWorldMatrix(true,false)
 const cuerpo=r.cabeza.parent
 const otro=r.otro??=r.tronco.children.find(x=>x.name==='Manga'&&x!==r.brazo)?.children[0]
 if(otro)otro.updateWorldMatrix(true,false)
 const g=r.guias??=Array.from({length:16},()=>r.a.clone())
 let i=0
 const guia=(o,x,y,z,radio,inf,sup)=>{
  const c=g[i++].set(x,y,z).applyMatrix4(o.matrixWorld)
  c.radio=radio;c.inf=inf;c.sup=sup
 }
 guia(r.tronco,0,0,0,.284,-.88,.7)
 guia(r.tronco,.206,.122,0,.143,-.33,.34)
 guia(r.bajo,0,-.095,0,.106,-.139,.306)
 guia(r.bajo,0,-.221,0,.095,-.096,.194)
 if(otro){
  guia(otro,0,-.062,0,.113,-.133,.256)
  guia(otro,0,-.2,0,.087,-.137,.101)
  guia(otro,0,-.291,0,.071,-.08,.122)
 }
 guia(cuerpo,0,1.03,-.465,.345,-.98,.395)
 guia(cuerpo,0,1.03,.459,.363,-1.01,.39)
 guia(cuerpo,0,1.03,0,.412,-.855,.52)
 guia(cuerpo,0,1.14,-.696,.21,-.342,.475)
 for(const k of [-1,1])if(w.data.s.sacos[k<0?'S1':'S2']==='mula')guia(cuerpo,k*.355,1.06,.024,.306,-.39,.415)
 const delanteras=r.delanteras??=cuerpo.parent.children.filter(o=>o.name==='Brazuelo')
 for(const o of delanteras){
  o.updateWorldMatrix(false,false)
  guia(o,0,-.187,0,.169,-.268,.26)
 }
 r.cantidad=i
}
function apoyar(r,pts,piso,atada,comprobar=true){
 for(let i=0;i+1<pts.length;i++){
  for(let j=0;j<r.cantidad;j++)repeler(r.guias[j],pts[i],pts[i+1],atada&&i===0,i+2===pts.length)
 }
 for(let i=atada?1:0;i+1<pts.length;i++){
  const p=pts[i]
  if(r.pared)arrimar(r.pared,p)
  if(r.muro)arrimar(r.muro,p)
  if(comprobar&&piso){
   r.xy[0]=p.x;r.xy[1]=-p.z
   p.y=max(p.y,piso(r.xy)+.025)
  }
 }
}
function forma(r,piso,dt,flecha){
 const pts=r.nudos??=Array.from({length:r.actual.length+1},()=>r.a.clone())
 const n=pts.length-1
 if(!r.anclado||dt>0){
  const libre=!r.anclado,origen=r.a,fin=r.b
  const base=r.base??=pts.map(x=>x.clone())
  pts[0].copy(origen);pts[n].copy(fin)
  for(let j=1;j<n;j++){
   const t=j/n,p=pts[j]
   if(libre)arco(p,origen,fin,t,flecha)
   else {
    p.addScaledVector(r.delta.subVectors(origen,r.hasta),1-t)
    p.addScaledVector(r.delta.subVectors(fin,r.boca),t)
    base[j].copy(p)
    p.lerp(arco(r.q,origen,fin,t,flecha),1-exp(-1.75*dt))
   }
  }
  const palma=r.p.set(-.112,-.336,-.042).applyMatrix4(r.bajo.matrixWorld)
  for(let h=0;h<7;h++){
   for(let i=1;i<n;i++){
    const p=pts[i],t=i/n
    r.q.lerpVectors(pts[i-1],pts[i+1],.5)
    r.q.y-=sin(t*PI)*flecha*(1-Math.cos(PI/n))
    p.lerp(r.q,.68)
    if(i===1)p.lerp(palma,.77)
   }
   apoyar(r,pts,piso,true,h===3||h===6)
   if(!libre)for(let i=1;i<n;i++){
    const alcance=dt*2.56,d=base[i].distanceTo(pts[i])
    if(d>alcance)pts[i].lerp(base[i],1-alcance/d)
   }
  }
  // Aproxima el arco en los diez cilindros existentes. La guía conserva
  // la holgura de contacto y no desplaza los extremos de mano y anilla.
  const curva=r.forma??=pts.map(p=>p.clone())
  curva[0].copy(origen);curva[n].copy(fin)
  const distancia=origen.distanceTo(fin)
  const tensa=suave((distancia-1.31)/.66)
  for(let i=2;i<n;i++){
   const p=pts[i],q=r.q.lerpVectors(pts[i-1],pts[i+1],.5)
   curva[i].copy(p).lerp(q,min(i<=3 ? .09*tensa : .64,.033/(p.distanceTo(q)||1)))
  }
  // Salida baja del cabo. Se reparte la caída entre los cuatro primeros
  // tramos, para que el cambio de dirección no dibuje un nudo en el aire.
  curva[1].lerpVectors(origen,curva[2],.48).lerp(pts[1],.073*(1-tensa))
  curva[1].y=min(curva[1].y-.023,origen.y-.042+.013*tensa)
  for(let i=2;i<5;i++)curva[i].y-=(.005+.013*tensa)*(5-i)
  // Con el animal lejos, la pendiente de cada tramo depende de la longitud
  // recogida desde la mano. Así el cabo no se dobla al tensarse.
  const larga=suave((distancia-2.07)/.82)
  if(larga>0){
   const tabla=r.tabla??=new Float64Array(n+1)
   for(let i=1;i<=n;i++)tabla[i]=tabla[i-1]+curva[i].distanceTo(curva[i-1])
   for(let i=1;i<n;i++){
    const f=tabla[i]/tabla[n]
    curva[i].y=mezclar(curva[i].y,mezclar(origen.y,fin.y,f)-.262*sin(f*PI),larga)
   }
  }
  // La apertura de la manga deja el puño algo más alto. Repartir el
  // peso del cabo en los seis nudos siguientes evita el giro agudo
  // entre los dos primeros tramos. Mantener el anclaje de la mano.
  if(r.abierta>0){
   const b=curva[1],c=curva[2]
   const margen=suave((origen.y-r.tronco.parent.parent.position.y-.36)/.2)
   const bajar=margen*r.abierta*min(.093,max(.031,(c.y-b.y+.005)*.92))
   b.y-=.21*bajar;c.y-=bajar
   curva[3].y-=.70*bajar;curva[4].y-=.43*bajar
   curva[5].y-=.23*bajar;curva[6].y-=.08*bajar
  }
 }
 return r.forma
}

function situar(o,a,b,r){
 const dir=r.delta.subVectors(b,a),d=dir.length()
 o.visible=d>.0001
 if(!o.visible)return
 o.position.lerpVectors(a,b,.5)
 o.scale.y=d+.003
 o.quaternion.setFromUnitVectors(r.arriba,dir.multiplyScalar(1/d))
}

// Al liberar el extremo, conservar la forma y longitud de la línea anterior.
// Las nueve secciones restantes se numeran desde el cabo libre a la anilla.
function empezarCaida(r,suelo){
 const {actual:x,antes:y}=r,N=x.length-1
 // Al retirar la sección de la mano, conservar los dos extremos y suprimir
 // el nudo intermedio que menos altera la longitud de la curva ya dibujada.
 let eliminar=1,merma=Infinity
 if(r.anclado){
  const p=r.forma
  for(let i=1;i<p.length-1;i++){
   const perdida=p[i-1].distanceTo(p[i])+p[i].distanceTo(p[i+1])-p[i-1].distanceTo(p[i+1])
   if(perdida<merma){merma=perdida;eliminar=i}
  }
 }
 let longitud=0
 for(let i=0;i<=N;i++){
  const f=i/N
  if(r.anclado)x[i].copy(r.forma[i>=eliminar?i+1:i])
  else {
   x[i].copy(r.b)
   x[i].x-=.055*(1-f)
   x[i].y=max(suelo+.028,x[i].y-r.longitud*(1-f))
  }
  y[i].copy(x[i])
  if(i)longitud+=(r.longitudes[i-1]=x[i].distanceTo(x[i-1]))
 }
 r.longitud=longitud;r.suelto=true;r.anclado=false;r.paso=0
}

// Integración de Verlet con gravedad, inercia y proyección de distancia.
// Separar del suelo los tramos que tocan las losas con el mismo relieve
// empleado por las botas y los cascos.
function caer(r,dt,mula,piso) {
 const x=r.actual,y=r.antes,N=x.length-1,anterior=r.p.copy(x[N])
 const pasos=max(1,ceil(dt*120-1e-7)),h=dt/pasos
 const factor=r.paso>0?h/r.paso*exp(-2.92*h):0
 if(h>0)r.paso=h
 for(let k=0;k<pasos;k++){
  x[N].lerpVectors(anterior,r.b,(k+1)/pasos)
  for(let j=0;j<N;j++){
   const a=x[j],b=y[j]
   r.delta.subVectors(a,b).multiplyScalar(k===0?factor:exp(-2.92*h))
   b.copy(a);a.add(r.delta);a.y-=9.81*h*h
  }
  for(let iter=0;iter<7;iter++){
   for(let i=0;i<N;i++){
    const a=x[i],b=x[i+1],v=r.delta.subVectors(b,a),dist=v.length()
    if(dist<1e-7)continue
    const d=(dist-r.longitudes[i])/dist
    a.addScaledVector(v,i+1===N?d:d*.5)
    if(i+1<N)b.addScaledVector(v,-d*.5)
   }
  }
  apoyar(r,x,piso,false)
  for(let j=0;j<N;j++){
   const a=x[j],b=y[j]
   r.xy[0]=a.x;r.xy[1]=-a.z
   const z=(piso?piso(r.xy):mula.position.y)+.022
   if(a.y<z){
    a.y=z;b.y=z
    b.x=mezclar(b.x,a.x,.44);b.z=mezclar(b.z,a.z,.44)
   }
  }
 }
}

export function actualizarRamal(s,w,piso) {
 const {t,s:estado,entry}=w.data,activa=estado.ramal
 const {mula}=s.nodes,cuerdas=s.cord
 let r=s.gestoRamal
 if(!r||r.w!==w||t<r.t||t-r.t>.24)r=s.gestoRamal=preparar(s,w)
 const dt=t-r.t,cambia=r.retenido!==activa
 if(dt===0&&r.previa){
  r.brazo.rotation.x=r.previa[0];r.brazo.rotation.z=r.previa[1];r.bajo.rotation.x=r.previa[2]
 }
 r.bajo.rotation.z=0
 const u=gesto(r,t,activa,cambia,dt)
 r.t=t
 // La gravedad sigue activa aunque un extremo se salga del encuadre.
 const d=w.data
 if(!activa&&entry>=0||!mula.visible&&Math.hypot(d.p[0]-d.m[0],d.p[1]-d.m[1])>8){for(const c of cuerdas)c.visible=false;r.suelto=false;r.anclado=false;return}
 recogerBrazo(r,s,w,dt,activa)
 r.anilla.getWorldPosition(r.b)
 guias(r,w)
 // Abrir los dedos y dejar correr el cabo. Si la orden se revierte
 // durante el mismo gesto, se retoma la curva que ya pasaba por la mano.
 if(cambia){
  r.abrir=undefined
  // En marcha con la mula detrás, la línea aún tira de la mano.
  // Junto al muro o en una maniobra corta se deja caer desde la pose previa.
  if(!activa&&r.anclado&&w.speed>.2&&!r.pared&&!r.muro){
   const {a,p,m}=w.data
   if((p[0]-m[0])*sin(a)+(p[1]-m[1])*Math.cos(a)>1.1)r.abrir=t
  }
 }
 const liberar=r.abrir===undefined?1:(t-r.abrir)/.36
 if(activa||liberar<1){
  r.mano.getWorldPosition(r.a)
  if(!activa){
   const desliza=suave((liberar-.62)/.38)
   r.a.addScaledVector(r.delta.subVectors(r.b,r.a).normalize(),.093*desliza)
   r.a.y-=.092*desliza
  }
  const distancia=r.a.distanceTo(r.b)
  const flecha=.032+.193*(1-suave((distancia-.81)/.62))+(activa?.092*(1-u):0)
  const pts=forma(r,piso,dt,flecha)
  if(activa){
   for(let i=0;i<cuerdas.length;i++)situar(cuerdas[i],pts[i],pts[i+1],r)
  }else{
   cuerdas[0].visible=false
   for(let i=1;i<cuerdas.length;i++)situar(cuerdas[i],pts[i-1],pts[i+1===cuerdas.length?i+1:i],r)
  }
  r.hasta.copy(r.a);r.boca.copy(r.b);r.flecha=flecha
  r.anclado=true;r.suelto=false
 }else{
  // El tramo de mano se retira. Los restantes siguen visibles en la mula.
  cuerdas[0].visible=false
  if(!r.suelto)empezarCaida(r,mula.position.y)
  if(dt>0)caer(r,dt,mula,piso)
  for(let i=1;i<cuerdas.length;i++)situar(cuerdas[i],r.actual[i-1],r.actual[i],r)
 }
 // Una pared puede obligar a ocultar la cofia. Si la mano ya queda
 // fuera de cuadro, se sigue viendo la línea real desde la anilla de
 // la mula hasta el borde. No mover el anclaje ni dibujar un cabo
 // suspendido delante de la lente si aún se ve el lugar del puño.
 let ocultar=!mula.visible
 if(!ocultar&&s.view.shoulder){
  if(!s.cam?.isPerspectiveCamera)ocultar=true
  else{
   const a=r.delta.copy(r.a).project(s.cam)
   const limite=r.oculto?1.063:1.014
   r.oculto=(activa||liberar<1)&&a.z>=-1&&a.z<=1&&max(Math.abs(a.x),Math.abs(a.y))<limite
   ocultar=r.oculto
  }
 }else r.oculto=false
 if(ocultar)for(const c of cuerdas)c.visible=false
}
