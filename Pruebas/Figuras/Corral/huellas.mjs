/** Comparar la huella solicitada por el porte con la que se dibuja de verdad.
 * El reloj varía a propósito para detectar dependencias del paso anterior. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {montar,caso,V} from '../../Porte/mesa.mjs'

const ruta=k=>new URL(k,import.meta.url)
const fuentes=['huellas.mjs','../../Porte/mesa.mjs',
    ...['figuras','motor','porte','cederPaso','apartarMula'].map(k=>'../../../PrototipoWeb/'+k+'.js')]
const firmas=Object.fromEntries(fuentes.map(k=>[k,createHash('sha256').update(readFileSync(ruta(k))).digest('hex')]))
const informe={firmas,node:process.version,controles:[],brazos:[]}
const {max,min,hypot,ceil,PI}=Math
for(const carga of [true,false])for(const num of [1,2]){
    const c=caso(num,carga),m=montar(c),p=m.p,{actor}=m
    const anterior=actor.userData.porte
    let indicacion
    actor.userData.porte=gesto=>{
        indicacion=gesto
        return anterior(gesto)
    }
    for(const hz of [7,20,60]){
        const q={caso:c.tipo,hz,maximo_mm:0,sobre1mm:0,apoyos:0,deriva_mm:0,total:0}
        const fijos=[]
        for(let i=0;i<=ceil(hz*p.duracion);i++){
            const t=min(p.duracion,i/hz)
            m.operar(t)
            assert(indicacion.tiempo===t)
            for(let j=0;j<2;j++){
                const [x,z]=indicacion.huellas[j]
                const b=actor.userData.apoyos[j],r=b.position
                const err=hypot(x-r.x,z-r.z)*1000
                const w=b.getWorldPosition(V())
                if(b.userData.plantado){
                    if(fijos[j])q.deriva_mm=max(q.deriva_mm,1000*w.distanceTo(fijos[j]))
                    fijos[j]=w
                    q.apoyos++
                }else fijos[j]=null
                q.maximo_mm=max(q.maximo_mm,err)
                if(err>1)q.sobre1mm++
                q.total++
            }
        }
        informe.controles.push(q)
        console.log(c.tipo,hz,q.total,q.apoyos,q.maximo_mm,q.deriva_mm)
    }
    const brazos=actor.userData.palmas.map(o=>[o.parent.parent,o.parent,o])
    const q={caso:c.tipo,hz:120,desde_s:0,hasta_s:1.35,
        giroLocal_grados_s:[0,0],giroMundo_grados_s:[0,0],picoDePalma_m_s:0}
    const previos=brazos.map(()=>[])
    for(let i=0;i<=Math.round(q.hz*q.hasta_s);i++){
        const t=i/q.hz
        m.operar(t)
        for(const [j,conjunto] of brazos.entries()){
            const prev=previos[j]
            const palma=conjunto[2].getWorldPosition(V())
            if(i)q.picoDePalma_m_s=max(q.picoDePalma_m_s,palma.distanceTo(prev[2])*q.hz)
            prev[2]=palma
            for(let k=0;k<2;k++){
                const o=conjunto[k],local=o.quaternion.clone(),mundo=o.getWorldQuaternion(o.quaternion.clone())
                if(i){
                    const a=prev[k].local.angleTo(local)*180/PI*q.hz
                    const b=prev[k].mundo.angleTo(mundo)*180/PI*q.hz
                    q.giroLocal_grados_s[k]=max(q.giroLocal_grados_s[k],a)
                    q.giroMundo_grados_s[k]=max(q.giroMundo_grados_s[k],b)
                }
                prev[k]={local,mundo}
            }
        }
    }
    informe.brazos.push(q)
    actor.userData.porte=anterior
    m.terminar()
}
function suma(k){return informe.controles.reduce((n,q)=>n+q[k],0)}
function pico(k){return max(...informe.controles.map(q=>q[k]))}
informe.totales={huellas:suma('total'),apoyos:suma('apoyos'),sobre1mm:suma('sobre1mm'),
    maximo_mm:pico('maximo_mm'),deriva_mm:pico('deriva_mm')}
console.log(informe.totales)
assert.equal(informe.totales.sobre1mm,0)
assert(informe.totales.maximo_mm<.01)
if(process.argv.includes('--guardar'))writeFileSync(ruta('Huellas.json'),JSON.stringify(informe,
    (k,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n')
