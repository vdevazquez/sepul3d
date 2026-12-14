// Posición y esfuerzo durante los portes. Sin alterar cámara, malla ni guion.
// MANIOBRAS=/posturas node esfuerzo.mjs Recorrido.json esfuerzo.json
import {existsSync,readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {montar,caso,V} from '../../Porte/mesa.mjs'
import assert from 'node:assert/strict'
const [registro,destino]=process.argv.slice(2)
if(!destino)throw Error('Indica el registro de partida y el destino del análisis')
const porGesto=registro==='--por-gesto'
const ref=porGesto?null:JSON.parse(readFileSync(registro))
const huella=d=>createHash('sha256').update(d).digest('hex')
const fuentes={}
if(porGesto)for(const nombre of ['porte','figuras','locomocion','vestuario','actuacion']){
 const url=new URL('../../../PrototipoWeb/'+nombre+'.js',import.meta.url)
 if(existsSync(url))fuentes[nombre]=huella(readFileSync(url))
}
const mm=x=>Math.round(x*10000)/10
const angulo=x=>Math.round(x*1800/Math.PI)/10
const pos=o=>o.getWorldPosition(V())
const puntos=o=>o.toArray().map(mm)
const gestos=[]
for(const n of [1,2])for(const carga of [true,false]){
 const inicio='Viaje_'+n+'_'+(carga?'cargar':'entregar')+'_'
 const partida=caso(n,carga)
 const m=montar(partida)
 const {actor:a,saco:s,p}=m
 const desde=porGesto?{nombre:inicio+'inicio',cuadro:0,fraccion:0,porte:p.duracion}:ref.eventos.find(o=>o.nombre===inicio+'inicio')
 const fin=porGesto?{cuadro:Math.ceil(p.duracion*30)}:ref.eventos.find(o=>o.nombre===inicio+'fin')
 assert.equal(desde.fraccion+0,0,'El primer cuadro no coincide con el arranque')
 const {toma,levantar,salida,llegada,deja,pisadas}=p.inspeccion.marcas
 assert.ok(Math.abs(desde.porte-p.duracion)<1e-6,'No coincide la duración en partida y banco')
 const cabeza=a.getObjectByName('Cabeza y tocado'),t=cabeza.parent
 const [mi,md]=a.userData.palmas, [bi,bd]=a.userData.apoyos
 const serie=[]
 for(let f=desde.cuadro;f<fin.cuadro;f++){
  const segundo=(f-desde.cuadro)/30
  m.operar(segundo)
  const base=pos(a)
  const relativo=o=>a.worldToLocal(o.clone())
  const camara=o=>{const q=o.clone().project(m.cam);return [Math.round((1+q.x)*576),Math.round((1-q.y)*324)]}
  const dedos=[mi,md].map(o=>{
   const mano=pos(o),codo=pos(o.parent),hombro=pos(o.parent.parent)
   return {mano:puntos(relativo(mano)),codo:puntos(relativo(codo)),hombro:puntos(relativo(hombro)),
     codoGrados:angulo(mano.clone().sub(codo).angleTo(hombro.clone().sub(codo))),brazo_mm:mm(hombro.distanceTo(mano)),
     codoPx:camara(codo),manoPx:camara(mano)}
  })
  const valores={f,t:+segundo.toFixed(5),palmas:+p.inspeccion.cerrar.toFixed(4),enMula:+p.inspeccion.peso.toFixed(4),
    espalda:angulo(-t.rotation.x),cervical:angulo(-t.rotation.x-cabeza.rotation.x),
    raiz:puntos(base),saco:puntos(relativo(pos(s))),cabeza:puntos(relativo(pos(cabeza))),pelvis:puntos(relativo(pos(t))),
    pies:[bi,bd].map(o=>puntos(relativo(pos(o)))),brazos:dedos,
    sacoPx:camara(pos(s)),cabezaPx:camara(pos(cabeza)),pelvisPx:camara(pos(t))}
  serie.push(valores)
 }
 const tiempo={toma,salida,llegada,deja}
 const u={viaje:n,carga,desde:desde.cuadro,fin:fin.cuadro,t:tiempo,pisadas,serie}
 if(porGesto) {
  u.partida=huella(JSON.stringify(partida.estado))
  u.duracion=p.duracion
  if(levantar!==undefined)tiempo.levantar=levantar
 }
 m.terminar()
 console.log(desde.nombre,desde.cuadro,fin.cuadro,serie.length)
 gestos.push(u)
}
writeFileSync(destino,JSON.stringify({frecuencia:30,gestos,...(porGesto?{fuentes,origen:'inicio de cada gesto'}:{})}))
