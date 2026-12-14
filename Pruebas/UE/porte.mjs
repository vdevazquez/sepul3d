// Cuatro intervenciones observadas en una partida privada, sin datos de jugador.
// El controlador nativo vuelve a calcular rodeo, apoyos y brazo. Solo los
// pivotes del GLB en reposo son datos del cliente.
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {persona,sueloVisual} from '../../PrototipoWeb/figuras.js'
import {places,dist} from '../../PrototipoWeb/geo.js'
import {caso,montar,V} from '../Porte/mesa.mjs'

const ruta=s=>new URL('../../'+s,import.meta.url)
function escribir(nombre,texto){
    if(process.argv.includes('--comprobar'))
        assert(readFileSync(ruta(nombre),'utf8')===texto,'Regenerar '+nombre+' con porte.mjs')
    else writeFileSync(ruta(nombre),texto)
}
const limpio=x=>{assert(Number.isFinite(x));return String(+x.toFixed(12))}
const vector=q=>[-100*q.z,100*q.x,100*q.y]
const punto=o=>vector(o.getWorldPosition(V()))
const p3=p=>[100*p[1],100*p[0],100*sueloVisual(p)]
const giro=q=>[q.z,-q.x,-q.y,q.w]
const ori=o=>giro(o.getWorldQuaternion(o.quaternion.clone()))
const escala=o=>{const s=o.getWorldScale(V());return [s.z,s.x,s.y]}
const pivote=o=>[...punto(o),...ori(o),...escala(o)]
const mallas=o=>{const partes=[];o.traverseVisible(b=>{if(b.isMesh)partes.push(b)});return partes}
const personaBase=persona('elvira')
personaBase.updateMatrixWorld(true)
const piezas=mallas(personaBase)
const matriz=['// Generado por Pruebas/UE/porte.mjs sobre el orden de FIG1.',
    '// Transformaciones de las diez piezas rígidas en el GLB de Elvira. NEU en cm.',
    'inline constexpr Marco Reposo[] = {']
assert.equal(piezas.length,11)
for(let i=0;i<10;i++){
    const o=piezas[i]
    assert(escala(o).every(x=>Math.abs(x-1)<1e-10))
    matriz.push('    {{'+punto(o).map(limpio).join(',')+'},{'+ori(o).map(limpio).join(',')+'}}, // '+o.name)
}
matriz.push('};','inline constexpr P Cabeza={'+vector(piezas[1].position).map(limpio).join(',')+'};',
    'inline constexpr unsigned Cantidades[] = {'+piezas.map(o=>o.geometry.attributes.position.count).join(',')+'};')
escribir('Source/Sepulveda/Nucleo/Reposo.inl',matriz.join('\n')+'\n')

const lineas=[]
const reg=(...args)=>lineas.push(args.flat(Infinity).map(limpio).join(' '))
let total=0
for(const carga of [false,true])for(const id of [1,2]){
    const una=caso(id,carga),m=montar(una),d=m.w.data
    const {w,p,actor,saco,stage}=m,ins=p.inspeccion,fecha=p.duracion
    assert(d.s.ramal&&!ins.apartado,'Las cuatro tomas de referencia parten del ramal, sin paso previo')
    const base=places[carga?'corral':'puesto']
    m.operar(0)
    const mula=stage.nodes.mula.getObjectByName('Saco '+id)
    const mesa=stage.nodes[carga?'corral':'puesto'].getObjectByName('Saco '+id)
    const observados=w.state.activos.map(k=>[k,w.pos[k]]).filter(([,v])=>dist(v,d.m)<10)
    if(!carga)for(let i=0;i<w.state.cola;++i)observados.push(['fila'+i,w.pos['fila'+i]])
    reg(+carga,id-1,p3(d.m),d.ma,p3(base),d.t,+(d.s.sacos[id===1?'S2':'S1']==='mula'))
    reg(pivote(mula),pivote(mesa),+(d.s.sacos[id===1?'S2':'S1']===(carga?'corral':'horno')))
    reg(observados.length)
    for(const [k,v] of observados){
        const modelo=k.startsWith('fila')?25+Number(k.slice(4)):['ines','domingo','sancha','martin','yusuf','lope','sol'].indexOf(k)
        assert(modelo>=0)
        reg(p3(v),modelo,-stage.nodes[k].rotation.y)
    }
    const c=ins.cesion
    reg(c?[100*c.largo,100*c.atras,c.inicio,c.fin,100*c.separacion]:[0,0,0,0,0])
    reg(fecha,100*ins.margen,ins.ruta.length,ins.ruta.map(p3))
    reg(ins.marcas.pisadas.length,ins.marcas.pisadas)
    const partes=mallas(actor)
    assert.equal(partes.length,piezas.length)
    const t=[...new Set([0,.53,1.36,ins.marcas.toma,ins.marcas.levantar,ins.marcas.salida,...ins.marcas.pisadas,ins.marcas.llegada,ins.marcas.deja,fecha,
        ...Array.from({length:Math.floor(fecha*4)},(_,j)=>(j+1)/4)])].sort((a,b)=>a-b)
    reg(t.length)
    let instante=0
    for(const tiempo of t){
        m.operar(tiempo)
        reg(tiempo,punto(actor),-actor.rotation.y,pivote(saco),ins.cerrar,
            [7,9,0,1,2,4,3,5].map(i=>punto(partes[i])),actor.userData.palmas.map(punto))
        // Recorrer los cuatro paños con un paso primo y un origen móvil.
        // La serie larga cambia de punto incluso si se repite una pose.
        const testigos=[]
        for(const k of [2,3,4,5]){
            const o=partes[k],p=o.geometry.attributes.position
            const grupo=k%2===0?544:368
            assert.equal(p.count,grupo)
            for(let t=0;t<7;t++)testigos.push(vector(V().fromBufferAttribute(
                p,(103*(instante%grupo)+t*137)%grupo).applyMatrix4(o.matrixWorld)))
        }
        reg(testigos)
        total++
        instante++
    }
    m.terminar()
    const camaras=[[16/9,false],[16/9,true],[9/16,false],[9/16,true]]
    reg(camaras.length)
    for(const [aspecto,suave] of camaras){
        const toma=montar(una,{aspecto,suave})
        reg(aspecto,+suave,t.length)
        for(const tiempo of t) {
            toma.operar(tiempo)
            reg(tiempo,punto(toma.cam),vector(toma.cam.getWorldDirection(V())).map(v=>v/100))
        }
        toma.terminar()
    }
}
escribir('Pruebas/UE/porte.txt',lineas.join('\n')+'\n')
console.log('   Dos sacos · cuatro maniobras de la partida web, '+total+' instantes y once grupos de Elvira.')
