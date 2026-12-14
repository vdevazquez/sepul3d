/** Casos sintéticos. Se añade la fila y el corral completos a las mismas
 * disposiciones radiales del control de variantes. Emplazar no es llegar a pie.
 */
import {montar,V,huella,red} from './mesa.mjs'
import {World,bearing,offset} from '../../PrototipoWeb/motor.js'
import {PLANO} from '../../PrototipoWeb/continuidad.js'
import {dist,places,wall,nearObstacle} from '../../PrototipoWeb/geo.js'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'

const rel=r=>new URL(r,import.meta.url)
const origen=['../Mision/Partidas/05_Camino_del_Trigo.json','../Mision/Partidas/06_Ultima_entrega.json']
export function preparar(carga,num,radio,az,plano=PLANO){
 const d=JSON.parse(readFileSync(rel(origen[carga?0:1])))
 const id=carga?'corral':'ines',u=carga?'corral':'mula'
 d.plano=plano;d.s.sacos={S1:u,S2:u};d.s.auxilio=radio>4.4;d.s.ramal=false
 const lugar=offset(places[id],az*Math.PI/180,radio)
 d.m=lugar.slice();d.ma=bearing(d.m,d.p)
 const w=new World(d)
 if(wall(d.m,.57,d.lab)||dist(d.p,d.m)<.79||w.solid.some(o=>nearObstacle(d.m,o,.57)))return
 const tipo=(carga?'cargar':'descargar')+'S'+num
 if(!new World(structuredClone(d)).act(id,tipo).ok)return
 return {tipo,estado:d,num,carga,ajuste:dist(lugar,d.m),id}
}
function reserva(c,radio,az,hz,suave){
 const m=montar(c,{suave}),p=m.p,{actor,saco,margen,ruta,apartado}=p.inspeccion
 const r={tipo:c.tipo,radio,az,ajuste:red(c.ajuste),duracion:red(p.duracion),margen,ruta:ruta.map(q=>q.map(red)),
  muestras:0,ocultas:0,tapaMaxima_s:0,cortes:0,cruces:[],error_mm:0,preparacion:null}
 const {w,d,stage,cam}=m,{nodes}=stage,z=d.s
 const firma=huella(d),cliente=nodes.fila0
 if(apartado){
  const desplazamiento=dist(d.m,apartado.destino)
  const previa=r.preparacion={duracion:p.preparar,origen:d.m.map(red),destino:apartado.destino.map(red),
       trancos:apartado.trancos,desplazamiento:red(desplazamiento),muestras:0,deriva_mm:0,pared:0,
       minApoyos:4,cuerpos:0,duplicados:0,desvio_camara_mm:0}
  const apoyos=new Map(),lente=V(),mula=nodes.mula
  const primera=cliente?.position.clone()
  for(let i=0;i<Math.ceil(p.preparar*60);i++){
   const t=i/60-p.preparar
   m.operar(t);previa.muestras++
   if(!i)lente.copy(cam.position)
   previa.desvio_camara_mm=Math.max(previa.desvio_camara_mm,red(lente.distanceTo(cam.position)*1e3))
   if(actor.visible||saco.visible||!mula.visible)previa.cuerpos++
   const q=[mula.position.x,-mula.position.z]
   if(wall(q,.569,d.lab)||wall([cam.position.x,-cam.position.z],.16,d.lab,cam.position.y))previa.pared++
   if(primera)assert(primera.distanceTo(cliente.position)<.001)
   for(let id of [1,2]){
    const cantidad=['corral','mula','puesto'].map(k=>nodes[k]).filter(o=>o.visible&&o.getObjectByName('Saco '+id).visible).length
    if(cantidad!==1)previa.duplicados++
   }
   for(const a of mula.userData.apoyos){
    if(!a.userData.plantado){apoyos.delete(a);continue}
    const q=a.getWorldPosition(V()),antes=apoyos.get(a)
    if(!antes)apoyos.set(a,q)
    else previa.deriva_mm=Math.max(previa.deriva_mm,red(q.distanceTo(antes)*1e3))
   }
   previa.minApoyos=Math.min(previa.minApoyos,apoyos.size)
  }
  assert.equal(huella(d),firma)
  assert.equal(p.inspeccion.marcas.cascos.length,3*apartado.trancos)
  assert(desplazamiento<1.65&&p.preparar>0)
 }
 let ciego=0
 for(let i=0;i<=Math.ceil(hz*p.duracion);i++){
  const t=Math.min(p.duracion,i/hz)
  const q=m.medir(t)
  r.muestras++
  if(q.cruces.length||q.entorno.length)r.cruces.push({t:red(t),pares:[...q.cruces,...q.entorno]})
  if(q.golpe)r.cortes++
  if(!q.rayos.includes('saco')){r.ocultas++;ciego++}else ciego=0
  r.tapaMaxima_s=Math.max(r.tapaMaxima_s,red(ciego/hz))
  if(q.cerrar>.9999)r.error_mm=Math.max(r.error_mm,red(1e3*Math.max(...q.palmas)))
 }
 m.terminar();m.terminar()
 assert.equal(huella(w.data),firma)
 assert.equal(z.sacos.S1,z.sacos.S2)
 if(apartado){
    assert(dist([nodes.mula.position.x,-nodes.mula.position.z],d.m)<.00001)
    assert.equal(nodes.mula.getObjectByName('Saco '+c.num).visible,!c.carga)
 }
 return r
}
function principal(){
 const fuentes=[...origen,'reserva.mjs','mesa.mjs','../Mision/Decision/contactos.js',...['motor','porte','figuras','apartarMula','cederPaso','geo','continuidad'].map(f=>'../../PrototipoWeb/'+f+'.js')]
 const sha=r=>createHash('sha256').update(readFileSync(rel(r))).digest('hex')
 const suave=process.argv.includes('--suave')
 const hz=Number(process.env.HZ||8),plano=Number(process.env.PLANO||PLANO)
 const datos={metodo:'Partidas 05 y 06 con una colocación sintética. Se excluyen obstáculos del centro y acciones no autorizadas por World. Los huecos se comprueban entre los triángulos de las mallas al portar. La maniobra previa de la mula se evalúa siempre a 60 Hz contra los muros y por el apoyo de los cascos. Las pruebas de cancelación permiten volver a usar las copias iniciales. La duración de ocultación es una estimación por muestras consecutivas.',
  camara:suave?'reducida':'normal',planoInicial:plano,planoAplicado:PLANO,frecuencia_Hz:hz,huellas:Object.fromEntries(fuentes.map(k=>[k,sha(k)])),casos:[]}
 const f=process.env.FILTRAR?new RegExp(process.env.FILTRAR):null
 let fuera=0
 for(let carga of [true,false])for(let n of [1,2])for(let radio of [1.73,2.4,3.8,5.3])for(let a=0;a<360;a+=30){
   const c=preparar(carga,n,radio,a,plano)
   if(!c){fuera++;continue}
   if(f&&!f.test([c.tipo,radio,a].join('/')))continue
   const k=reserva(c,radio,a,hz,suave)
   const {preparacion:p}=k
   datos.casos.push(k)
   if(k.cruces.length||k.cortes||!k.margen||k.error_mm>5||p&&(p.duplicados||p.pared||p.minApoyos<2||p.cuerpos||p.deriva_mm>.005))console.log('Revisar',JSON.stringify(k).slice(0,650))
   if(datos.casos.length%20===0)console.log('Casos',datos.casos.length)
 }
 const total=(xs,g)=>xs.reduce((a,b)=>a+g(b),0)
 const c=datos.casos,p=c.filter(a=>a.preparacion).map(a=>a.preparacion)
 const resumen=datos.resumen={activos:c.length,excluidos:fuera,muestras:total(c,k=>k.muestras),
  conAjusteDePlano:c.filter(k=>k.ajuste>0).length,maniobras:p.length,instantesPaso:total(p,k=>k.muestras),
  sinHueco:c.filter(k=>!k.margen).length,cruces:total(c,k=>k.cruces.length),posicionesConCruce:c.filter(k=>k.cruces.length).length,
  cortes:total(c,k=>k.cortes),ocultas:total(c,k=>k.ocultas),tapaMaxima_s:Math.max(0,...c.map(k=>k.tapaMaxima_s)),error_mm:Math.max(0,...c.map(k=>k.error_mm)),
  deriva_mm:Math.max(0,...p.map(k=>k.deriva_mm)),minApoyos:Math.min(4,...p.map(k=>k.minApoyos)),
  incidenciasPrevias:total(p,k=>k.duplicados+k.pared+k.cuerpos)}
 console.log(resumen)
 for(const k of fuentes)assert.equal(sha(k),datos.huellas[k],k)
 if(process.argv.includes('--guardar'))writeFileSync(process.env.SALIDA||rel('Reservas'+(plano===PLANO?'':plano)+(suave?'Reducida':'')+'.json'),JSON.stringify(datos,null,1)+'\n')
 assert(c.length>0&&resumen.sinHueco+resumen.cortes+resumen.cruces+resumen.incidenciasPrevias===0)
 assert(resumen.error_mm<5.001&&resumen.deriva_mm<.005&&resumen.minApoyos>=2)
}
if(pathToFileURL(process.argv[1]).href===import.meta.url)principal()
