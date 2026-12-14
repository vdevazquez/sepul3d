// Repetir el encuentro con el cantero, incluida la transición entre dos
// réplicas seguidas de la misma persona. El receptor de la mirada es la cámara
// en primera persona. Medimos el eje del rostro, sin inferir las pupilas.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {World,bearing} from '../../../PrototipoWeb/motor.js'
import {persona,personaFila,rumboFila} from '../../../PrototipoWeb/figuras.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
const [registro,archivo,salida,variante]=process.argv.slice(2)
if(!salida)throw Error('Indica Recorrido.json, partida de Beltrán y destino de las mediciones.')
const fuentes=variante?new URL('./',pathToFileURL(resolve(variante,'actuacion.js'))):new URL('../../../PrototipoWeb/',import.meta.url)
const guion=JSON.parse(readFileSync(registro))
const juego=JSON.parse(readFileSync(archivo))
const hash=f=>createHash('sha256').update(readFileSync(f)).digest('hex')
const f=guion.fps_salida
const preg=guion.eventos.find(o=>o.nombre==='08_Pregunta')
const resp=guion.eventos.find(o=>o.nombre==='08_Beltran')
const fin=guion.entradas.find(([n,k,tecla])=>n>resp.cuadro&&k==='press'&&tecla==='Escape')[0]
assert.equal(guion.ruta,'silencio')
assert.equal(preg.t,resp.t)
assert.equal(juego.t,preg.t)
assert.deepEqual(juego.p,preg.p)
assert.equal(juego.yaw,preg.yaw)
const w=new World(juego)
assert.deepEqual(w.data.p,preg.p)
const antes=JSON.stringify(juego)
const view=w.camera(0,true,false)
const posicion=persona('elvira').position.clone()
const V=(...p)=>new posicion.constructor(...p)
const cam=V(view.position[0],view.z,-view.position[1])
const r=rad=>+(rad*180/Math.PI).toFixed(3)
const mm=x=>+(1000*x).toFixed(3)
const stage={nodes:{},cam:{position:cam},opt:{eye:true}}
const posiciones=[]
for(let i=-1;i<w.state.cola;i++){
 const id=i<0?'ines':'fila'+i,o=i<0?persona('ines'):personaFila(i)
 const pt=w.pos[id],siguiente=i>0?w.pos['fila'+(i-1)]:w.pos.ines
 const suelo=situar(o,pt,i<0?bearing(pt,juego.p):rumboFila(i,pt,siguiente))
 o.userData.animate(juego.t,0,0,false,suelo)
 o.updateMatrixWorld(true)
 stage.nodes[id]=o
 const h=o.getObjectByName('Cabeza y tocado')
 const punto=q=>h.localToWorld(V(0,.01,-q))
 function medir() {
   const p=punto(.12),normal=punto(1).sub(punto(0)).normalize()
   const u=cam.clone().sub(p).normalize()
   return {eje3:r(normal.angleTo(u)),horizontal:r(normal.setY(0).angleTo(u.setY(0)))}
 }
 posiciones.push({id,h,medir})
}
const muestra=()=>Object.fromEntries(posiciones.map(({id,medir})=>[id,medir()]))
const base=muestra()
const o=stage.nodes.fila0
const cabeza=o.getObjectByName('Cabeza y tocado')
const bolsa=o.getObjectByName('Puesto · bolsa')
const palma=o.getObjectByName('Jubón, manto y cinto').children.filter(q=>q.name==='Manga')[1].getObjectByName('Antebrazo y mano')
const posicionesBase=()=>[cabeza,bolsa,palma].flatMap(o=>o.getWorldPosition(V()).toArray().map(mm))
const origen=posicionesBase()
const archivoJS=new URL('actuacion.js',fuentes)
const modulo=existsSync(archivoJS)&&variante!=='-'?await import(archivoJS):null
const versiones=modulo?Object.fromEntries(['actuacion','espera','vestuario'].map(k=>[k,hash(new URL(k+'.js',fuentes))])):null
let anterior
const serie=[]
for(let n=preg.cuadro;n<fin+Math.ceil(f*.48);n++){
 const u=(n-preg.cuadro)/f
 const dialogo=n>=fin?null:'fila0'
 const restaurar=modulo?.prepararActores(stage,w,{dialogo,reloj:juego.t+u,segundos:(n-(n<resp.cuadro?preg:resp).cuadro)/f})
 const q=cabeza.getWorldQuaternion(cabeza.quaternion.clone()).normalize()
 const mano=palma.localToWorld(V(0,-.287,-.008))
 const angulo=r(q.angleTo(anterior?.q??q))
 const deltaMano=mm(mano.distanceTo(anterior?.mano??mano))
 serie.push({n,orientacion:muestra(),angulo,deltaMano,relativo:bolsa.worldToLocal(mano.clone()).toArray().map(mm)})
 anterior={q,mano}
 restaurar?.()
 assert.deepEqual(muestra(),base)
 assert.deepEqual(posicionesBase(),origen)
}
assert.equal(JSON.stringify(juego),antes)
modulo?.liberarActores(stage)
const transicion=serie.find(q=>q.n===resp.cuadro)
const resumen={guion:hash(registro),partida:hash(archivo),versiones,fps:f,primero:preg.cuadro,
 respuesta:resp.cuadro,fin,espera:base,alResponder:transicion,
 mayorGiro:serie.reduce((x,y)=>x.angulo>y.angulo?x:y).angulo,
 mayorDesplazamiento_mm:Math.max(...serie.map(y=>y.deltaMano))}
console.log(resumen.primero,resumen.respuesta,resumen.fin,resumen.mayorGiro,resumen.mayorDesplazamiento_mm,transicion)
writeFileSync(salida,JSON.stringify({...resumen,serie}))
