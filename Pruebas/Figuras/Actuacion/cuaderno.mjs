/** Cambios de interlocutor, repetición de testimonio y pausa del cuaderno. */
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {World,bearing} from '../../../PrototipoWeb/motor.js'
import {persona,personaFila,rumboFila} from '../../../PrototipoWeb/figuras.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
import {V} from '../../Porte/mesa.mjs'
import {fuentes,guardar} from './registro.mjs'
import {prepararActores,liberarActores} from '../../../PrototipoWeb/actuacion.js'
const archivo=new URL('../../Mision/Decision/Resultados/Silencio/03_La_bolsa_del_cantero.json',import.meta.url)
const {PI}=Math
const n=x=>Math.round(x*1e5)/1e5
const hz=+(process.env.HZ||30)
const informe={hz,firmas:fuentes([import.meta.url,archivo]),series:{}}
const planes=[
 ['fila0',2.41],['ines',2.45],['fila0',2.20],['fila0',.79],['fila1',.88],['ines',.55],['fila0',.067],['ines',.033],['fila0',2.17],
 ['cuaderno',3.3],[null,.64],['fila0',1.14],['ines',.145],[null,.432],['fila0',.74],[null,.47]
]
for(const ojo of [true,false]){
 const w=new World(JSON.parse(readFileSync(archivo))),d=w.data
 const eye=w.camera(0,true,false)
 const cam=V(eye.position[0],eye.z,-eye.position[1])
 const st={nodes:{},cam:{position:cam},opt:{eye:ojo}}
 const q=informe.series[ojo?'ojo':'exterior']={lector:ojo,estables:0,muestras:0,turnos:[],picos:{}}
 const actores=[]
 for(let i=-2;i<Math.min(3,w.state.cola);i++){
    const id=i===-2?'elvira':i===-1?'ines':'fila'+i,o=i<0?persona(id):personaFila(i)
    const p=i===-2?d.p:w.pos[id],siguiente=i>0?w.pos['fila'+(i-1)]:w.pos.ines
    const suelo=situar(o,p,i===-2?d.a:i<0?bearing(p,d.p):rumboFila(i,p,siguiente))
    o.userData.animate(d.t,0,0,i===-2&&d.s.ramal,suelo)
    o.updateMatrixWorld(true)
    st.nodes[id]=o
    if(ojo&&i===-2){o.visible=false;continue}
    const h=o.getObjectByName('Cabeza y tocado')
    const m=o.getObjectByName('Jubón, manto y cinto')
    const ante=m.children.filter(b=>b.name==='Manga').map(b=>b.getObjectByName('Antebrazo y mano'))
    const registrar=()=>{
        o.updateMatrixWorld(true)
        const rostro=h.getWorldQuaternion(h.quaternion.clone()).normalize()
        const manos=ante.map(b=>b.localToWorld(V(0,-.287,-.008)))
        const cuerpo=m.getWorldQuaternion(m.quaternion.clone()).normalize()
        const pies=o.userData.apoyos.map(b=>b.matrixWorld.clone())
        return {rostro,manos,cuerpo,pies,geometria:h.geometry}
    }
    actores.push({id,o,h,m,ante,registrar,base:registrar()})
 }
 const inicio=JSON.stringify(d)
 let reloj=d.t,previo=null
 let contador=0
 for(const [id,duracion] of planes){
    const pausa=id==='cuaderno'
    const p={id,duracion,tic:contador,picos:{}}
    q.turnos.push(p)
    let fotoFija
    for(let i=0;i<Math.round(duracion*hz);i++,contador++){
      if(!pausa)reloj+=1/hz
      const deshacer=prepararActores(st,w,{dialogo:pausa?null:id,reloj,segundos:i/hz})
      const estado=actores.map(a=>a.registrar())
      if(previo){
        for(const [k,a] of actores.entries()){
          const anterior=previo[k],actual=estado[k]
          const pico=(nombre,dato)=>{
             const actualizar=res=>{
                const v=res[nombre]
                if(!v||v.max<dato)res[nombre]={max:dato,tic:contador,i,actor:a.id}
             }
             actualizar(q.picos);actualizar(p.picos)
             if(!i){actualizar(q.transiciones??={});actualizar(p.transicion??={})}
             if(pausa&&i>0)assert(dato<1e-4,'Pose en movimiento al consultar el cuaderno')
          }
          pico('cabeza_g',actual.rostro.angleTo(anterior.rostro)*180/PI)
          pico('tronco_g',actual.cuerpo.angleTo(anterior.cuerpo)*180/PI)
          for(let j=0;j<2;j++)pico('mano_mm',actual.manos[j].distanceTo(anterior.manos[j])*1000)
          for(let j=0;j<2;j++)assert(a.base.pies[j].equals(actual.pies[j]))
        }
      }
      if(pausa){
        const firma=actores.map(a=>a.h.geometry.attributes.position.array.slice())
        if(fotoFija)for(let k=0;k<actores.length;k++)assert.deepEqual(firma[k],fotoFija[k])
        fotoFija=firma
        q.estables++
      }
      previo=estado
      deshacer()
      for(const a of actores){
        const recuperada=a.registrar()
        assert(recuperada.geometria===a.base.geometria)
        assert.deepEqual(recuperada.rostro,a.base.rostro)
        for(let j=0;j<2;j++)assert(recuperada.manos[j].distanceTo(a.base.manos[j])<1e-8)
      }
      q.muestras++
    }
 }
 liberarActores(st)
 assert.equal(JSON.stringify(d),inicio)
 console.log(ojo?'ojo':'exterior',q.muestras,q.estables,JSON.stringify({picos:q.picos,cambios:q.transiciones},(k,v)=>typeof v==='number'?n(v):v))
}
guardar('cuaderno',informe,[import.meta.url,archivo])
for(const q of Object.values(informe.series)){
 assert.equal(q.estables,Math.round(hz*3.3))
 // Regresión al salir de una charla y abrir otra con un solo clic.
 // Antes variaba 59,74 grados y la mano recorría 442 mm de golpe.
 if(hz>=30){
    assert(q.transiciones.cabeza_g.max<14)
    assert(q.transiciones.mano_mm.max<65)
 }
}
