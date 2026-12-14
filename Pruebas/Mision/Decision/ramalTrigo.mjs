// Repetir las teclas con las mallas del juego. Comprobar la visibilidad de
// cada tramo del ramal entre los dos intérpretes y la llamada de cada paso.
import {readFileSync as leer,writeFileSync as escribir} from 'node:fs'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const [proyecto,banco,salida]=process.argv.slice(2)
const hz=process.argv.includes('--60')?60:30
const ancho=Number(process.argv.find(q=>q.startsWith('--ancho='))?.slice(8)??1152)
const alto=Number(process.argv.find(q=>q.startsWith('--alto='))?.slice(7)??648)
assert(ancho>0&&alto>0)
if(!salida)throw Error('Indica la raíz del proyecto, el registro de un ramal y el informe de salida.')
const url=k=>pathToFileURL(resolve(proyecto,'PrototipoWeb',k))
const sha=f=>createHash('sha256').update(leer(f)).digest('hex')
const ref=JSON.parse(leer(banco))
const fuentes={...ref.fuentes}
for(const clave of ['motor.js','geo.js','viraje.js','distancia.js','control.json'])assert.equal(sha(url(clave)),fuentes[clave])
for(const clave of ['figuras','locomocion','pisadas','ramal','actuacion','vestuario','sonido'])fuentes[clave+'.js']=sha(url(clave+'.js'))
assert.equal(sha(new URL('ramales.js',import.meta.url)),fuentes.ramales)
assert.equal(ref.modo,'normal')
const T=createRequire(url('package.json'))('three')
const {World,comienzo,C,angle}=await import(url('motor.js'))
const {dist,height,clamp,usarNube}=await import(url('geo.js'))
const {persona,mula,detalleFiguras,sueloVisual}=await import(url('figuras.js'))
const {pisadas,situar}=await import(url('pisadas.js'))
const {actualizarRamal}=await import(url('ramal.js'))
const {prepararActores,liberarActores}=await import(url('actuacion.js'))
const {Sound}=await import(url('sonido.js'))
const d=comienzo()
d.lab=usarNube
const w=new World(d)
w.configure(false,true)
const cam=new T.PerspectiveCamera(C.fovVertical,ancho/alto,.052,740)
const elvira=persona('elvira'),animal=mula(),nodes={elvira,mula:animal}
const testera=animal.getObjectByName('Testera y cabezada')
const cord=Array.from({length:10},()=>new T.Object3D())
const stage={nodes,cam,cord,opt:{eye:false,gentle:false}}
const pasos=pisadas(nodes)
const actor=[elvira,animal]
const ras=T.MathUtils.radToDeg
const cerca=(a,b)=>Math.abs(a-b)<.000006
const dt=1/60
const red=x=>+x.toFixed(5)
const marcas=[],sonidos=[],fotos=[],vuelo=new Map()
const aux=new T.Vector3(),rayo=new T.Raycaster()
let n=0,viaje=0,marcha=0
// Medimos las llamadas al sintetizador. No hay un dispositivo de audio en Node.
const audio=new Sound(),nivel={setTargetAtTime(){}},ignorar=()=>{}
Object.assign(audio,{c:{state:'running',currentTime:0},air:{f:{frequency:nivel},g:{gain:nivel}},
 echoVol:{gain:nivel},leaves:{g:{gain:nivel}},chime:ignorar,tone:ignorar,
 foot:(_,k,i)=>escuchar('elvira',i),casco:i=>escuchar('mula',i)})
function escuchar(nombre,i){
 const huella=nombre+i
 const pie=nodes[nombre].userData.apoyos[i]
 const alto=pie.userData.despeje??pie.userData.vuelo
 assert.ok(alto<=1e-6&&vuelo.get(huella)>=.012&&!pie.userData.cambioForzado)
 sonidos.push({paso:n,nombre,i,alto: red(alto),cima:red(vuelo.get(huella))})
}
function sonidosDePaso(apoyos){
 audio.c.currentTime=(n-1)*dt
 const desde=sonidos.length
 audio.tick(dt,d.t,height(d.p),w.speed,w.ms,dist(d.p,d.m),0,false,false,100,apoyos)
 const emitidos=sonidos.slice(desde)
 for(const [nombre,o] of Object.entries(nodes)){
  const esperados=[]
  for(const [i,pie] of o.userData.apoyos.entries()){
   const k=nombre+i
   const v=pie.userData,alto=v.despeje??v.vuelo??0
   if(v.cambioForzado||alto<=1e-6){
    if(!v.cambioForzado&&vuelo.get(k)>=.012)esperados.push(i)
    vuelo.set(k,0)
   }else vuelo.set(k,Math.max(alto,vuelo.get(k)??0))
  }
  assert.deepEqual(emitidos.filter(q=>q.nombre===nombre).map(q=>q.i),esperados)
 }
}
function presentar(v){
 stage.view=v
 cam.position.set(v.position[0],v.z,-v.position[1])
 cam.rotation.set(-v.pitch,-v.yaw,0,'YXZ')
 cam.updateMatrixWorld()
 for(const [nombre,o] of Object.entries(nodes)){
  const esMula=o===animal,p=esMula?d.m:d.p,a=esMula?d.ma:d.a
  const vel=esMula?w.ms:w.speed,peso=esMula?w.state.carga:0
  const cerca=dist(v.position,p)
  detalleFiguras(o,cerca<6)
  let suelo=pasos.vigente(w,nombre,p,a,vel,peso)
  if(!suelo){
   suelo=situar(o,p,a)
   o.userData.animate(d.t,vel,peso,d.s.ramal,suelo,esMula?d.s.sacos:undefined)
  }
  if(!esMula)stage.sueloElvira=suelo
  o.visible=esMula?!(cerca<1.28&&(v.z-sueloVisual(p)<2.12||
    testera.getWorldPosition(aux).distanceToSquared(cam.position)<.74**2)):!v.shoulder
 }
 actualizarRamal(stage,w,sueloVisual)
 const restaurar=prepararActores(stage,w,{dialogo:null,reloj:d.t})
 try{
  if(!d.s.ramal)return
  const mallas=[]
  for(const o of actor){
   o.updateMatrixWorld(true)
   o.traverseVisible(h=>{if(h.isMesh&&h.material.visible!==false)mallas.push(h)})
  }
  let dentro=0,libres=0,longitud=0
  const puntos=stage.gestoRamal.forma
  assert.equal(puntos.length,cord.length+1)
  const proyectar=p=>p.clone().project(cam)
  for(const [i,tramo] of cord.entries()){
   if(!tramo.visible)continue
   const pro=proyectar(tramo.position)
   if(Math.max(Math.abs(pro.x),Math.abs(pro.y),Math.abs(pro.z))>1)continue
   dentro++
   const delta=aux.subVectors(tramo.position,cam.position)
   rayo.set(cam.position,delta.clone().normalize())
   rayo.far=delta.length()-.006
   if(rayo.intersectObjects(mallas,false).length)continue
   libres++
   const a=proyectar(puntos[i]),b=proyectar(puntos[i+1])
   longitud+=Math.hypot((a.x-b.x)*ancho*.5,(a.y-b.y)*alto*.5)
  }
  const pinza=proyectar(puntos[0]),cabodelante=pinza.z>=-1&&pinza.z<=1&&Math.max(Math.abs(pinza.x),Math.abs(pinza.y))<1
  const dibujado=cord.some(c=>c.visible)
  fotos.push({paso:n,dibujado,suelto:dibujado&&!elvira.visible&&cabodelante,dentro,libres,px:Math.round(longitud),elvira:elvira.visible,mula:animal.visible,
    aAnilla_mm:red(puntos.at(-1).distanceTo(animal.userData.agarre.getWorldPosition(aux))*1000),
    aMano_mm:red(puntos[0].distanceTo(elvira.userData.agarre.getWorldPosition(aux))*1000)})
 }finally{restaurar()}
}
presentar(w.camera(dt,false,false))
for(const [ticks,teclas='',mx=0,my=0,rueda=0] of ref.guion){
 if(teclas.includes('r')){
  const accion=d.s.ramal?'soltar':'tomar'
  assert.equal(w.act('mula',accion).ok,true)
  marcas.push({accion,paso:n})
 }
 if(rueda)d.zoom=clamp(d.zoom+rueda*.004,1.15,5.9)
 const u={x:+teclas.includes('d')-teclas.includes('a'),y:+teclas.includes('w')-teclas.includes('s'),
  run:teclas.includes('+'),look:!!(mx||my),turn:0}
 for(let j=1;j<=ticks;j++){
  const mov=a=>Math.round(a*j/ticks)-Math.round(a*(j-1)/ticks)
  d.yaw+=mov(mx)*.004;d.pitch=clamp(d.pitch+mov(my)*.003,-.42,1.05)
  const p=d.p,m=d.m
  w.step(dt,u)
  ++n
  if(d.s.ramal){viaje+=dist(m,d.m);marcha+=dist(p,d.p)}
  sonidosDePaso(pasos.avanzar(w))
  w.camera(dt,false,false)
  const v=w.camera(0,false,false)
  const q=ref.serie[n]
  assert.ok(cerca(q.a,d.a)&&cerca(q.ma,d.ma)&&q.ramal===d.s.ramal)
  assert.ok([...d.p,...d.m,...v.position,v.z].every((x,i)=>cerca(x,[...q.p,...q.m,...q.cam][i])))
  if(n%(60/hz)===0)presentar(v)
 }
}
liberarActores(stage)
assert.equal(marcas.length,2)
assert.equal(n+1,ref.serie.length)
const [inicio,fin]=marcas.map(q=>q.paso)
const ligados=ref.serie.slice(inicio+1,fin+1)
const largo=ligados.map(q=>dist(q.p,q.m))
const arco=ligados.map((q,i)=>ras(angle(q.ma-ref.serie[inicio+i].ma)))
const primero=ligados.findIndex(q=>q.ms>.25)
const absolutos=ligados.map(q=>q.ma)
const mejorGiro=absolutos.reduce((r,x,i)=>{
 if(i<primero)return r
 const grados=Math.abs(ras(angle(x-absolutos[primero])))
 return grados>r.grados?{desde:ligados[primero].i,hasta:ligados[i].i,grados:red(grados)}:r
},{grados:0})
const superficie=nombre=>sonidos.filter(q=>q.nombre===nombre)
const ordenar=f=>fotos.map(f).sort((a,b)=>a-b)
const estambre=ordenar(q=>q.px)
const salidaDatos={fuentes,registro:sha(banco),pasos:n,marcas,duracion_s:red(n*dt),ligados:ligados.length,
 elvira_m:red(marcha),mula_m:red(viaje),separacion_m:[red(Math.min(...largo)),red(Math.max(...largo))],
 giro_mula_grados:mejorGiro,cambio_mayor_grados:red(Math.max(...arco.map(Math.abs))),
 salto_camara:ref.s.picos.salto,contactos_camara:ref.s.cerca,
 llamadas_a_pisada:Object.fromEntries(['elvira','mula'].map(k=>[k,superficie(k).length])),
 toma_Hz:hz,pantalla:[ancho,alto],fotos:fotos.length,
 extremo_flotando:fotos.filter(q=>q.suelto).map(q=>q.paso),
 sin_linea:fotos.filter(q=>!q.dibujado).map(q=>q.paso),
 sin_interprete:fotos.filter(q=>!q.elvira||!q.mula).length,
 sin_ramal:fotos.filter(q=>!q.libres).map(q=>q.paso),visibles:ordenar(q=>q.libres).at(0),
 ['proyeccion_'+ancho+'x'+alto+'_px']:[estambre[0],estambre[Math.floor(estambre.length/2)],estambre.at(-1)],
 distancia_a_mano_mm:ordenar(q=>q.aMano_mm).at(-1),distancia_a_anilla_mm:ordenar(q=>q.aAnilla_mm).at(-1)}
escribir(salida,JSON.stringify(salidaDatos,null,1)+'\n')
console.log(salidaDatos)
assert.equal(salidaDatos.extremo_flotando.length,0)
assert.equal(salidaDatos.distancia_a_mano_mm,0)
assert.equal(salidaDatos.distancia_a_anilla_mm,0)
