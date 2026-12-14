// Inspección rápida del giro junto al carro, el agarre y el apoyo.
// Conserva las siluetas y las intersecciones de la misma pose, antes de soltarla.
import {montar,caso,huella} from '../../Porte/mesa.mjs'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const leer=k=>readFileSync(new URL(k,import.meta.url))
const archivos=['apoyos.mjs','siluetas.js','contactos.js','../../Porte/mesa.mjs',
    ...['figuras','porte','cederPaso','pisadas','motor','geo'].map(k=>'../../../PrototipoWeb/'+k+'.js')]
const fuentes=()=>Object.fromEntries(archivos.map(k=>[k,createHash('sha256').update(leer(k)).digest('hex')]))
const medir=Function('return ('+leer('siluetas.js')+'\n)')()(1152,648)
const datos={plataforma:'Node '+process.version,fuentes:fuentes(),resolucion:[1152,648],hz:60,maniobras:{}}
for(const carga of [true,false])for(const n of [1,2]){
    const c=caso(n,carga),m=montar(c),p=m.p.inspeccion
    const salida=datos.maniobras[c.tipo]={partida:huella(c.estado),inicio:p.marcas.toma,apoyo:p.marcas.deja,puntos:[]}
    const elegidos=[0,.25,.35,22/60,23/60,.4,25/60,p.marcas.toma,.85,p.marcas.salida,p.marcas.llegada]
    const marcas=new Set(elegidos.map(t=>Math.round(t*60)))
    const apoyo=Math.round(p.marcas.deja*60)
    for(let i=apoyo-6;i<=apoyo+6;i++)marcas.add(i)
    try{
        for(let i=0;i<Math.ceil(m.p.duracion*60);i++){
            if(!marcas.has(i)){m.operar(i/60);continue}
            const r=m.medir(i/60),s=medir(m.stage)
            assert(Math.abs(r.t-i/60)<.0001)
            salida.puntos.push({i,t:r.t,cierre:r.cerrar,cruces:r.cruces,entorno:r.entorno,palmas:r.palmas,
                pixeles:Object.fromEntries(Object.entries(s.partes).map(([k,v])=>[k,v.visible]))})
        }
        assert.equal(salida.puntos.length,marcas.size)
    }finally{m.terminar()}
    const restos=m.stage.scene.children.filter(o=>o.name.startsWith('Traslado · ')||o.name==='Elvira · porte')
    assert.equal(restos.length,0)
}
assert.deepEqual(fuentes(),datos.fuentes)
console.log(JSON.stringify(datos,null,1))
