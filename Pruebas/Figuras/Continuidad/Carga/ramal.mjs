/**
 * Gesto de Elvira y caída del ramal. Los anclajes proceden de las dos poses
 * ya calculadas a 60 Hz. La cuerda no altera la locomoción ni World.data.
 * Llamar una vez en Stage.draw después de situar las figuras y antes de porte.
 */
const {min,max,sin,PI,exp,ceil}=Math
const suave=x=>{x=min(1,max(0,x));return x*x*(3-2*x)}
const mezclar=(a,b,x)=>a+(b-a)*x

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
 let longitud=0
 for(let i=0;i<=N;i++){
  const f=i/N
  if(r.anclado)arco(x[i],r.hasta,r.boca,f,r.flecha)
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
 const u=gesto(r,t,activa,cambia,dt)
 r.t=t
 // En primera persona y en el hombro se simula la caída sin dibujarla.
 const d=w.data
 if(!activa&&entry>=0||!mula.visible&&Math.hypot(d.p[0]-d.m[0],d.p[1]-d.m[1])>8){for(const c of cuerdas)c.visible=false;r.suelto=false;r.anclado=false;return}
 r.anilla.getWorldPosition(r.b)
 if(activa){
  r.mano.getWorldPosition(r.a)
  const distancia=r.a.distanceTo(r.b)
  const flecha=.032+.193*(1-suave((distancia-.81)/.62))+.092*(1-u)
  r.p.copy(r.a)
  for(let i=0;i<cuerdas.length;i++){
   arco(r.q,r.a,r.b,(i+1)/cuerdas.length,flecha)
   situar(cuerdas[i],r.p,r.q,r)
   r.p.copy(r.q)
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
 if(!mula.visible||s.view.shoulder)for(const c of cuerdas)c.visible=false
}
