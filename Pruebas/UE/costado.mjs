// Posiciones de partida de la prueba de reserva. Se comparan por separado
// el paso previo y el primer cuadro de la carga. No se modifica la partida.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {mula,sueloVisual} from '../../PrototipoWeb/figuras.js'
import {World} from '../../PrototipoWeb/motor.js'
import {places,dist} from '../../PrototipoWeb/geo.js'
import {recorrerFigura} from '../Figuras/exportar.mjs'
import {preparar} from '../Porte/reserva.mjs'
import {montar,V} from '../Porte/mesa.mjs'

const partida=process.argv[2]==='--partida'
const ruta=s=>new URL('../../'+s,import.meta.url)
function escribir(nombre,texto){
    if(partida||process.argv.includes('--comprobar'))
        assert(readFileSync(ruta(nombre),'utf8')===texto,'Regenerar '+nombre+' con costado.mjs')
    else writeFileSync(ruta(nombre),texto)
}
const limpio=x=>{assert(Number.isFinite(x));return String(+x.toFixed(12))}
const vector=q=>[-100*q.z,100*q.x,100*q.y]
const punto=o=>vector(o.getWorldPosition(V()))
const p3=p=>[100*p[1],100*p[0],100*sueloVisual(p)]
const giro=q=>[q.z,-q.x,-q.y,q.w]
const ori=o=>giro(o.getWorldQuaternion(o.quaternion.clone()))
const pivote=o=>[...punto(o),...ori(o)]
function grupos(raiz){
    const partes=[]
    raiz.updateMatrixWorld(true)
    recorrerFigura(raiz,o=>{if(!o.name.startsWith('Saco '))partes.push(o)})
    assert.equal(partes.length,18)
    return partes
}
const piezas=grupos(mula())
const matriz=['// Generado por Pruebas/UE/costado.mjs en el orden de FIG1.',
    '// Pivotes originales de las 18 piezas del animal. NEU en cm.',
    'inline constexpr Marco ReposoMula[] = {']
for(const o of piezas){
    assert(o.getWorldScale(V()).toArray().every(x=>Math.abs(x-1)<1e-10))
    matriz.push('    {{'+punto(o).map(limpio).join(',')+'},{'+ori(o).map(limpio).join(',')+'}}, // '+o.name)
}
matriz.push('};','inline constexpr unsigned CantidadesMula[] = {'+piezas.map(o=>o.geometry.attributes.position.count).join(',')+'};')
escribir('Source/Sepulveda/Nucleo/Bestia.inl',matriz.join('\n')+'\n')

const lineas=[]
const reg=(...args)=>lineas.push(args.flat(Infinity).map(limpio).join(' '))
let total=0,pasos=0,poses=0
function* intervenciones(){
    if(partida){
        const estado=JSON.parse(readFileSync(process.argv[3],'utf8')),tipo=process.argv[4]
        if(!/^(cargar|descargar)S[12]$/.test(tipo))throw Error('Indica cargarS1, cargarS2, descargarS1 o descargarS2.')
        const num=Number(tipo.at(-1)),carga=tipo.startsWith('cargar'),id=carga?'corral':'ines'
        const w=new World(structuredClone(estado)),r=w.act(id,tipo)
        if(!r.ok)throw Error('La partida no permite este acto. '+(r.texto||'Comprueba el estado de los sacos y la cercanía de la mula.'))
        if(!estado.lab)throw Error('La prueba con el suelo LiDAR necesita la capa de estudio.')
        yield [{tipo,estado,num,carga,id},0,-1]
        return
    }
    for(const carga of [true,false])for(const id of [1,2])
    for(const radio of [1.73,2.4,3.8,5.3])for(let a=0;a<360;a+=30){
        const c=preparar(carga,id,radio,a)
        if(c)yield [c,radio,a]
    }
}
for(const [c,radio,a] of intervenciones()){
    const {carga,num:id}=c
    const m=montar(c),{w,p,d,stage}=m,ins=p.inspeccion,r=ins.apartado
    const base=places[carga?'corral':'puesto']
    m.operar(0)
    const animal=stage.nodes.mula
    const mesa=stage.nodes[carga?'corral':'puesto'].getObjectByName('Saco '+id)
    const observados=w.state.activos.map(k=>[k,w.pos[k]]).filter(([,v])=>dist(v,d.m)<10)
    if(!carga)for(let i=0;i<w.state.cola;++i)observados.push(['fila'+i,w.pos['fila'+i]])
    reg(+carga,id-1,radio,a,p3(d.m),d.ma,p3(base),d.t,+(d.s.sacos[id===1?'S2':'S1']==='mula'))
    reg(p3(d.p),p3(carga?base:w.pos.ines),d.yaw,+d.lab,+d.s.ramal,+d.s.auxilio,pivote(mesa))
    reg(+(d.s.sacos[id===1?'S2':'S1']===(carga?'corral':'horno')),observados.length)
    for(const [k,v] of observados){
        const modelo=k.startsWith('fila')?25+Number(k.slice(4)):['ines','domingo','sancha','martin','yusuf','lope','sol'].indexOf(k)
        assert(modelo>=0&&modelo<32)
        reg(p3(v),modelo,-stage.nodes[k].rotation.y)
    }
    const solidos=w.solid.filter(o=>dist(o[0],d.m)<5.4)
    reg(solidos.length)
    for(const [q,b,,caja] of solidos)reg(p3(q),100*b,caja?100*caja.l:0,caja?Math.atan2(caja.a,caja.b):0)
    reg(r?r.trancos:0,p3(r?.destino||d.m),p.preparar,100*ins.margen,p.duracion)
    if(r){
        pasos++
        const partes=grupos(animal)
        const instantes=[-p.preparar,...ins.marcas.cascos,...Array.from({length:8*r.trancos},(_,i)=>(i+.5)*.87/8-p.preparar),0].sort((a,b)=>a-b)
        reg(instantes.length)
        for(const t of instantes){
            m.operar(t)
            assert.equal(ins.actor.visible,t>=0)
            reg(t,punto(m.cam),vector(m.cam.getWorldDirection(V())).map(v=>v/100))
            reg(partes.map(o=>pivote(o)),animal.userData.apoyos.map(o=>100*o.userData.vuelo))
            poses++
        }
    }
    m.terminar()
    total++
}
const texto=total+'\n'+lineas.join('\n')+'\n'
if(partida)process.stdout.write(texto)
else {
    assert(total>0&&pasos>0)
    escribir('Pruebas/UE/costado.txt',texto)
    console.log('   '+total+' posiciones de reserva. '+pasos+' pasos de la mula, '+poses+' capturas de pivotes con el reloj de Three.js.')
}
