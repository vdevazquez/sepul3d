/** Intercambio de mallas por pose para Blender. Las piezas permanecen editables.
 * Los vértices se expresan en metros locales. No se exportan calles ni personas
 * ajenas a esta prueba. La posición de la raíz se omite para trabajar en origen. */
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {persona} from '../../../PrototipoWeb/figuras.js'
import {World} from '../../../PrototipoWeb/motor.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
import {vestuario} from './vestuario.mjs'

const ruta=s=>new URL(s,import.meta.url)
const leer=s=>readFileSync(ruta(s))
const hash=s=>createHash('sha256').update(leer(s)).digest('hex')
const datos={vestuario:hash('vestuario.mjs'),figuras:hash('../../../PrototipoWeb/figuras.js'),poses:[]}
const {sin,cos,atan2}=Math
for(const [nombre,ticks,accion] of [['En reposo',36,''],['A pie',48,'recto'],['Pregunta',39,'sol'],['Escucha',39,'sol']]){
    const a=persona('elvira')
    const w=accion==='sol'?new World(JSON.parse(leer('../../../Pruebas/Mision/Partidas/02_Antes_del_pacto.json'))):new World()
    w.data.lab=true
    w.configure(false,true)
    const b=w.pos[accion]
    for(let i=0;i<ticks;i++){
        const [x,y]=w.data.p
        const g=b?atan2(b[0]-x,b[1]-y)-w.data.yaw:0
        w.step(1/60,accion==='recto'?{y:1}:b&&i<ticks-18?{x:sin(g)*.47,y:cos(g)*.47}:{})
        const {p,a:rumbo,t,s}=w.data
        const suelo=situar(a,p,rumbo)
        a.userData.animate(t,w.speed,0,s.ramal,suelo)
    }
    const estudio=vestuario(a)
    const {t,s}=w.data
    const v=b?a.worldToLocal(a.position.clone().set(b[0],0,-b[1])):a.position.clone().set(0,0,-1)
    estudio.presentar({t,velocidad:w.speed,mirada:atan2(-v.x,-v.z)*.72,pregunta:Number(nombre==='Pregunta'),
        escucha:Number(nombre==='Escucha'),ramal:s.ramal})
    const piezas=[]
    function reunir(o,padre=-1){
        const id=piezas.length
        const p={nombre:o.name,padre,matriz:o===a?o.matrix.clone().identity().toArray():o.matrix.toArray()}
        if(o.isMesh){
            const g=o.geometry,h=g.attributes
            p.vertices=Array.from(h.position.array)
            p.indices=Array.from(g.index.array)
            p.cromia=Array.from(h.color.array)
            p.hilo=Array.from(h.hilo.array)
        }
        piezas.push(p)
        for(const ni of o.children)if(ni.visible)reunir(ni,id)
    }
    reunir(a)
    datos.poses.push({nombre,piezas})
    estudio.liberar()
}
if(!process.argv[2])throw Error('Indica la ruta temporal del intercambio')
writeFileSync(process.argv[2],JSON.stringify(datos))
